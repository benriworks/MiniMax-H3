"""Drama shot renderer for Google Colab (Wan 2.2 TI2V-5B / Wan 2.1 T2V-1.3B, Diffusers).

The notebook writes this file to /content and imports it. Every shot becomes a new
take folder on Google Drive; existing takes are never overwritten or deleted.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))

# Pinned public revisions. wan21 reuses the BF16 UMT5 text encoder from the Wan 2.2 repo,
# the same combination the Colab L4 kingfisher run used (evidence/wan21-kingfisher.json).
ENGINES = {
    "wan22_5b": {
        "repo": "Wan-AI/Wan2.2-TI2V-5B-Diffusers",
        "revision": "b8fff7315c768468a5333511427288870b2e9635",
        "fps": 24, "landscape": (1280, 704), "portrait": (704, 1280), "multiple": 32,
        "i2v": True, "guidance": 5.0,
        "presets": {"draft": {"frames": 49, "steps": 30}, "final": {"frames": 121, "steps": 50}},
    },
    "wan21_1_3b": {
        "repo": "Wan-AI/Wan2.1-T2V-1.3B-Diffusers",
        "revision": "0fad780a534b6463e45facd96134c9f345acfa5b",
        "fps": 16, "landscape": (832, 480), "portrait": (480, 832), "multiple": 16,
        "i2v": False, "guidance": 5.0,
        "presets": {"draft": {"frames": 49, "steps": 26}, "final": {"frames": 81, "steps": 40}},
    },
}
TEXT_ENCODER = ("Wan-AI/Wan2.2-TI2V-5B-Diffusers", "b8fff7315c768468a5333511427288870b2e9635")
DEFAULT_NEGATIVE = (
    "extra fingers, deformed hands, distorted face, duplicated person, extra limbs, "
    "scene change, camera shake, flicker, jitter, morphing, oversaturated, low quality, "
    "blurry face, text, subtitles, logo, watermark"
)
SHOT_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")


def now_jst():
    return datetime.now(JST).strftime("%Y-%m-%dT%H:%M:%S%z")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def gpu_name():
    try:
        return subprocess.check_output(["nvidia-smi", "--query-gpu=name,memory.total",
                                        "--format=csv,noheader"], text=True, timeout=15).strip()
    except Exception:
        return "none"


# ---------------------------------------------------------------- downloads
def download(engine, cache_dir):
    """Fetch only the pinned files that `engine` needs. Returns (base_dir, encoder_dir)."""
    from huggingface_hub import snapshot_download
    spec = ENGINES[engine]
    cache_dir = Path(cache_dir)
    enc_dir = cache_dir / "wan22-ti2v-5b"
    if engine == "wan22_5b":
        snapshot_download(spec["repo"], revision=spec["revision"], local_dir=str(enc_dir),
                          allow_patterns=["*.json", "*.txt", "*.model", "transformer/*", "vae/*",
                                          "text_encoder/*", "tokenizer/*", "scheduler/*"])
        return enc_dir, enc_dir
    base_dir = cache_dir / "wan21-t2v-1.3b"
    snapshot_download(TEXT_ENCODER[0], revision=TEXT_ENCODER[1], local_dir=str(enc_dir),
                      allow_patterns=["text_encoder/*"])
    snapshot_download(spec["repo"], revision=spec["revision"], local_dir=str(base_dir),
                      allow_patterns=["model_index.json", "transformer/*", "vae/*", "tokenizer/*",
                                      "scheduler/*"])
    return base_dir, enc_dir


# ---------------------------------------------------------------- loading
class Engine:
    def __init__(self, name, base_dir, enc_dir, offload=True, vae_tiling=True):
        import torch
        from diffusers import AutoencoderKLWan, WanImageToVideoPipeline, WanPipeline
        from transformers import UMT5EncoderModel

        self.name, self.spec, self.offload = name, ENGINES[name], offload
        self.torch = torch
        dtype = torch.bfloat16
        encoder = UMT5EncoderModel.from_pretrained(str(Path(enc_dir) / "text_encoder"), torch_dtype=dtype,
                                                   local_files_only=True)
        vae = AutoencoderKLWan.from_pretrained(str(Path(base_dir) / "vae"), torch_dtype=torch.float32,
                                               local_files_only=True)
        extra = {"expand_timesteps": True} if name == "wan22_5b" else {}
        self.t2v = WanPipeline.from_pretrained(str(base_dir), vae=vae, text_encoder=encoder,
                                               torch_dtype=dtype, local_files_only=True, **extra)
        self.i2v = None
        if self.spec["i2v"]:
            c = self.t2v.components
            self.i2v = WanImageToVideoPipeline(tokenizer=c["tokenizer"], text_encoder=c["text_encoder"],
                                               vae=c["vae"], scheduler=c["scheduler"],
                                               transformer=c["transformer"], expand_timesteps=True)
        # diffusers 0.35.2 tiling is broken for the Wan 2.2 VAE (patch_size=2): tiled_encode skips
        # patchify (I2V crash, 12 vs 3 channels) and tiled_decode skips first_chunk/unpatchify
        # ("size of tensor a (2) must match b (4)", seen on a real Colab L4 run 2026-12-01).
        # Its untiled decode already runs frame by frame, so tile only the Wan 2.1 VAE.
        if vae_tiling and not vae.config.patch_size:
            vae.enable_tiling()
        for pipe in filter(None, (self.t2v, self.i2v)):
            pipe.set_progress_bar_config(disable=True)
        self.active = None

    def pipe(self, want_i2v):
        pipe = self.i2v if want_i2v else self.t2v
        if pipe is None:
            raise ValueError(f"{self.name} has no image-to-video mode; remove first_frame or use wan22_5b")
        if self.active is not pipe:
            if self.offload:
                pipe.enable_model_cpu_offload()  # removes the other pipe's hooks on the shared modules
            self.active = pipe
        return pipe


# ---------------------------------------------------------------- shots
def resolve_size(engine, shot):
    spec = ENGINES[engine]
    if "width" in shot or "height" in shot:
        w, h = int(shot["width"]), int(shot["height"])
    else:
        w, h = spec[shot.get("aspect", "landscape")]
    m = spec["multiple"]
    if w % m or h % m:
        raise ValueError(f"width/height must be multiples of {m} for {engine}")
    return w, h


def fit_image(path, width, height):
    """Center-crop to the target aspect, then resize. Keeps the subject centred."""
    from PIL import Image, ImageOps
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    return ImageOps.fit(img, (width, height), method=Image.LANCZOS, centering=(0.5, 0.5))


def new_take_dir(root, shot_id):
    """Create the next take folder exclusively (take_001, take_002, ...). Never reuses one."""
    shot_dir = Path(root) / shot_id
    shot_dir.mkdir(parents=True, exist_ok=True)
    nums = [int(m.group(1)) for p in shot_dir.iterdir() if (m := re.fullmatch(r"take_(\d{3,})(?:_.*)?", p.name))]
    n = max(nums, default=0) + 1
    while True:
        stamp = datetime.now(JST).strftime("%Y%m%d-%H%M%S")
        take = shot_dir / f"take_{n:03d}_{stamp}"
        try:
            take.mkdir()
            return take
        except FileExistsError:
            n += 1


def write_mp4(frames, path, fps):
    import imageio_ffmpeg
    w, h = frames[0].size
    writer = imageio_ffmpeg.write_frames(str(path), (w, h), fps=fps, codec="libx264", pix_fmt_out="yuv420p",
                                         output_params=["-crf", "18", "-movflags", "+faststart"])
    writer.send(None)
    try:
        for image in frames:
            writer.send(image.convert("RGB").tobytes())
    finally:
        writer.close()


def validate_shots(shots, engine, project_dir):
    problems = []  # a repeated id is fine: each entry becomes its own take
    for i, shot in enumerate(shots):
        sid = shot.get("id", "")
        if not SHOT_ID.fullmatch(sid):
            problems.append(f"#{i}: id '{sid}' must be letters/digits/_-. (max 64)")
        if not shot.get("prompt", "").strip():
            problems.append(f"{sid}: prompt is empty")
        if shot.get("preset", "draft") not in ENGINES[engine]["presets"]:
            problems.append(f"{sid}: preset must be draft or final")
        frames = shot.get("frames")
        if frames is not None and (int(frames) - 1) % 4:
            problems.append(f"{sid}: frames must be 4k+1 (49, 81, 121 ...)")
        if shot.get("first_frame"):
            if not ENGINES[engine]["i2v"]:
                problems.append(f"{sid}: {engine} is text-to-video only; use wan22_5b for first_frame")
            elif not (Path(project_dir) / shot["first_frame"]).is_file():
                problems.append(f"{sid}: first_frame not found: {Path(project_dir) / shot['first_frame']}")
        try:
            resolve_size(engine, shot)
        except (KeyError, ValueError) as e:
            problems.append(f"{sid}: {e}")
    return problems


def free_gpu(pipe=None):
    """Drop everything a finished or failed step may still hold on the GPU.

    A decode that fails half way leaves its per-layer frame cache on the VAE (gigabytes at 704x1280),
    because diffusers only clears it after a successful decode.
    """
    import gc
    import torch
    if pipe is not None:
        if hasattr(pipe.vae, "clear_cache"):
            pipe.vae.clear_cache()
        if hasattr(pipe, "maybe_free_model_hooks"):
            pipe.maybe_free_model_hooks()  # push the transformer/text encoder off the GPU
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def decode_in_two_tiles(vae, z, overlap=16):
    """Decode two overlapping halves along the longer side and blend them. Needs ~60% of the memory.

    Uses the VAE's normal decode for each half; its own tiled_decode is broken for Wan 2.2.
    """
    import torch
    axis = 3 if z.shape[3] >= z.shape[4] else 4
    length = z.shape[axis]
    overlap = min(overlap, length // 2)
    size = (length + overlap + 1) // 2
    first = vae.decode(z.narrow(axis, 0, size), return_dict=False)[0].float().cpu()
    second = vae.decode(z.narrow(axis, length - size, size), return_dict=False)[0].float().cpu()
    scale = first.shape[axis] // size
    start, shared = (length - size) * scale, (2 * size - length) * scale
    shape = [1] * first.ndim
    shape[axis] = shared
    ramp = ((torch.arange(shared) + 0.5) / shared).view(shape)
    seam = first.narrow(axis, start, shared) * (1 - ramp) + second.narrow(axis, 0, shared) * ramp
    rest = second.narrow(axis, shared, second.shape[axis] - shared)
    return torch.cat([first.narrow(axis, 0, start), seam, rest], dim=axis)


def decode_plan(pixels, free_gib):
    """Which decodes to try, best first. free_gib=None means CPU."""
    if free_gib is None:
        return [("fp32", False)]
    # Live tensors + weights at 704x1280: fp32 20.8 GiB, bf16 10.4 GiB. An L4 has 22 GiB, and fp32
    # ran out there on 2027-01-01, so only try fp32 with clear headroom.
    need_fp32 = 26 * pixels / (704 * 1280)
    return ([("fp32", False)] if free_gib >= need_fp32 else []) + [("bf16", False), ("bf16", True)]


def decode_latents(pipe, latents):
    """Denormalize and decode like WanPipeline does, on the GPU only (CPU only without a GPU).

    Fails fast instead of falling back to the CPU: on 2026-12-06 a 121-frame shot hung ~21 h.
    latents.pt is already saved, so a failed decode can be redone with decode_saved().
    """
    import torch
    vae = pipe.vae
    dtypes = {"fp32": torch.float32, "bf16": torch.bfloat16}
    device = "cuda" if torch.cuda.is_available() else "cpu"
    home = next(vae.parameters()).device
    latents = latents.detach().to("cpu")
    free_gpu(pipe)
    free_gib = torch.cuda.mem_get_info()[0] / 2**30 if device == "cuda" else None
    scale = vae.config.scale_factor_spatial
    errors = []

    def attempt(dtype, tiled):  # its own frame, so a failed attempt keeps no tensors alive
        vae.to(device=device, dtype=dtype)
        z = latents.to(device=device, dtype=dtype)
        shape = (1, vae.config.z_dim, 1, 1, 1)
        mean = torch.tensor(vae.config.latents_mean).view(shape).to(device, dtype)
        std = torch.tensor(vae.config.latents_std).view(shape).to(device, dtype)
        with torch.inference_mode():
            z = z * std + mean
            video = decode_in_two_tiles(vae, z) if tiled else vae.decode(z, return_dict=False)[0]
        return pipe.video_processor.postprocess_video(video.float().cpu(), output_type="pil")[0]

    try:
        for name, tiled in decode_plan(latents.shape[3] * latents.shape[4] * scale**2, free_gib):
            label = f"{device}_{name}" + ("_2tiles" if tiled else "")
            try:
                return attempt(dtypes[name], tiled), label
            except torch.cuda.OutOfMemoryError as exc:
                errors.append(f"{label}: {str(exc)[:300]}")  # text only: exc would pin GPU tensors
            free_gpu(pipe)  # after the except block, once the traceback is gone
        raise RuntimeError("decode out of GPU memory; latents.pt kept for decode_saved(). " + " | ".join(errors))
    finally:
        vae.to(device=home, dtype=torch.float32)
        free_gpu(pipe)


def decode_saved(take_dir, engine, want_i2v=False):
    """Re-decode a take's latents.pt (e.g. after a decode failure) into output.mp4 in the same take."""
    import torch
    take = Path(take_dir)
    rec = json.loads((take / "generation.json").read_text(encoding="utf-8"))
    pipe = engine.pipe(want_i2v)
    latents = torch.load(take / "latents.pt", map_location="cpu")
    frames, how = decode_latents(pipe, latents)
    video = take / "output.mp4"
    if video.exists():
        raise FileExistsError(f"{video} already exists")
    write_mp4(frames, take / "output.part.mp4", rec["fps"])
    (take / "output.part.mp4").replace(video)
    rec.update(status="done", decode=how, file="output.mp4", bytes=video.stat().st_size,
               sha256=sha256_file(video), redecoded_at=now_jst())
    rec.pop("error", None); rec.pop("traceback", None)
    (take / "generation.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    return video


def render_shot(engine, shot, project_dir, takes_root):
    torch = engine.torch
    spec = engine.spec
    preset = dict(spec["presets"][shot.get("preset", "draft")])
    frames_n = int(shot.get("frames", preset["frames"]))
    steps = int(shot.get("steps", preset["steps"]))
    width, height = resolve_size(engine.name, shot)
    seed = int(shot.get("seed", 1000))
    fps = int(shot.get("fps", spec["fps"]))
    take = new_take_dir(takes_root, shot["id"])
    record = {
        "shot_id": shot["id"], "take": take.name, "status": "running", "started_at": now_jst(),
        "engine": engine.name, "model": [spec["repo"], spec["revision"]],
        "text_encoder": list(TEXT_ENCODER), "gpu": gpu_name(),
        "mode": "i2v" if shot.get("first_frame") else "t2v",
        "prompt": shot["prompt"], "negative_prompt": shot.get("negative", DEFAULT_NEGATIVE),
        "width": width, "height": height, "frames": frames_n, "fps": fps, "steps": steps,
        "guidance_scale": float(shot.get("guidance", spec["guidance"])), "seed": seed,
        "note": shot.get("note", ""),
    }
    (take / "generation.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    t0 = time.monotonic()
    try:
        kwargs = dict(prompt=record["prompt"], negative_prompt=record["negative_prompt"], width=width,
                      height=height, num_frames=frames_n, num_inference_steps=steps,
                      guidance_scale=record["guidance_scale"],
                      generator=torch.Generator(device="cpu").manual_seed(seed))
        if shot.get("first_frame"):
            src = Path(project_dir) / shot["first_frame"]
            image = fit_image(src, width, height)
            image.save(take / "first_frame.png")
            record["first_frame_source"] = str(src)
            record["first_frame_sha256"] = sha256_file(src)
            kwargs["image"] = image
        pipe = engine.pipe(bool(shot.get("first_frame")))
        kwargs["output_type"] = "latent"
        with torch.inference_mode():
            latents = pipe(**kwargs).frames
        record["inference_seconds"] = round(time.monotonic() - t0, 1)
        # Keep the expensive denoised latents so a decode failure never costs a re-render.
        latents = latents.detach().to("cpu")
        torch.save(latents, take / "latents.pt")
        t1 = time.monotonic()
        frames, record["decode"] = decode_latents(pipe, latents)
        record["decode_seconds"] = round(time.monotonic() - t1, 1)
        if len(frames) != frames_n:
            raise RuntimeError(f"expected {frames_n} frames, got {len(frames)}")
        part = take / "output.part.mp4"
        write_mp4(frames, part, fps)
        video = take / "output.mp4"
        part.replace(video)
        frames[0].save(take / "frame_first.jpg", quality=92)
        frames[len(frames) // 2].save(take / "frame_mid.jpg", quality=92)
        frames[-1].save(take / "frame_last.jpg", quality=92)
        record.update(status="done", file="output.mp4", bytes=video.stat().st_size,
                      sha256=sha256_file(video), duration_seconds=round(frames_n / fps, 3))
    except Exception as exc:
        record.update(status="failed", error=f"{type(exc).__name__}: {exc}",
                      traceback=traceback.format_exc(limit=6))
    free_gpu(engine.active)  # a failed shot must not starve the next one
    if torch.cuda.is_available():
        record["gpu_free_gib_after"] = round(torch.cuda.mem_get_info()[0] / 2**30, 2)
    record["finished_at"] = now_jst()
    record["total_seconds"] = round(time.monotonic() - t0, 1)
    (take / "generation.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return take, record


def render_all(engine, shots, project_dir, takes_root, log=print):
    results = []
    for i, shot in enumerate(shots, 1):
        log(f"[{now_jst()}] {i}/{len(shots)} {shot['id']} start")
        take, rec = render_shot(engine, shot, project_dir, takes_root)
        msg = f"done {rec.get('inference_seconds')}s -> {take}" if rec["status"] == "done" else f"FAILED {rec['error']}"
        log(f"[{now_jst()}] {i}/{len(shots)} {shot['id']} {msg}")
        results.append((take, rec))
        with open(Path(takes_root) / "takes_log.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({k: rec.get(k) for k in ("shot_id", "take", "status", "engine", "mode", "seed",
                                                         "frames", "steps", "inference_seconds", "sha256",
                                                         "finished_at", "error")}, ensure_ascii=False) + "\n")
    return results


def disk_free_gb(path="/content"):
    return round(shutil.disk_usage(path).free / 1e9, 1)
