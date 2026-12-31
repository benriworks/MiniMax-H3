#!/usr/bin/env python3
"""Run on the allocated Colab L4 as a fresh Python process, with VIDEO_JOB_ID set."""
import concurrent.futures
import hashlib
import importlib.metadata as md
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time
import urllib.request

MODEL = ("Wan-AI/Wan2.1-T2V-1.3B-Diffusers", "0fad780a534b6463e45facd96134c9f345acfa5b")
T5 = ("Wan-AI/Wan2.2-TI2V-5B-Diffusers", "b8fff7315c768468a5333511427288870b2e9635")
JOB = os.environ["VIDEO_JOB_ID"]
if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", JOB):
    raise ValueError("invalid VIDEO_JOB_ID")
OUT = Path("/content") / JOB
BASE = OUT / "wan21"
ENC = OUT / "shared-umt5-bf16"
PROGRESS = OUT / "progress.json"
WIDTH, HEIGHT, FRAMES, FPS, STEPS, SEED = 832, 480, 49, 16, 26, 712401
PROMPT = ("A single small common kingfisher rests side-on on a gently bowed reed above a quiet pond. "
          "Its iridescent teal-blue back catches the early morning light, copper-orange breast, "
          "long dark beak, tiny feet wrapped around the reed. Medium close-up, the whole bird remains "
          "in frame, soft blurred reeds and pale water behind it. The bird slowly turns its head "
          "toward the glinting water and settles. Subtle ripples, warm rim light, restrained natural "
          "colors. A continuous locked-off wildlife documentary shot, fine feather detail.")
NEGATIVE = ("two birds, multiple birds, extra beak, duplicated wings, deformed feet, human, jumping, "
            "scene change, camera shake, flicker, aggressive motion, oversaturated, text, logo, watermark")

# Each entry is an exact file in the pinned public revision. LFS verification for
# the large weights uses published SHA-256, streamed alongside the transfer.
FILES = {
    "model_index.json": (400, ""), "scheduler/scheduler_config.json": (751, ""),
    "tokenizer/special_tokens_map.json": (7079, ""), "tokenizer/spiece.model": (4548313, ""),
    "tokenizer/tokenizer.json": (16837459, ""), "tokenizer/tokenizer_config.json": (61758, ""),
    "transformer/config.json": (465, ""),
    "transformer/diffusion_pytorch_model-00001-of-00002.safetensors": (4998781576, "6d011927dbd2cc8afe53d57abab04a8fd86f615d83324770d985fb058ece3a24"),
    "transformer/diffusion_pytorch_model-00002-of-00002.safetensors": (677289072, "b92ec2309b1f239af6f746431815a881afcc938abb26a4f08d9a2fd6c892f872"),
    "transformer/diffusion_pytorch_model.safetensors.index.json": (73296, ""),
    "vae/config.json": (724, ""),
    "vae/diffusion_pytorch_model.safetensors": (507591892, "d6e524b3fffede1787a74e81b30976dce5400c4439ba64222168e607ed19e793"),
    "text_encoder/config.json": (855, ""),
    "text_encoder/model-00001-of-00003.safetensors": (4935812536, "a8e861969c7433e707cc5a74065d795d36cca07ec96eb6763eb4083df7248f58"),
    "text_encoder/model-00002-of-00003.safetensors": (4983103192, "d57d948ece4837d850b7a859a4415121d57cacf8b9ee1d4db200c67f592902d7"),
    "text_encoder/model-00003-of-00003.safetensors": (1442935480, "0da9ee284e21d1406df708788db1d502d95d75f69faa25cd26151bf8829b7c5f"),
    "text_encoder/model.safetensors.index.json": (22476, ""),
}


def save_json(path, value):
    tmp = path.with_suffix(".new")
    tmp.write_text(json.dumps(value), encoding="utf-8")
    tmp.replace(path)


def progress(phase, detail):
    save_json(PROGRESS, {"phase": phase, "detail": detail})


def fetch(name):
    size, digest = FILES[name]
    target, source = (ENC, T5) if name.startswith("text_encoder/") else (BASE, MODEL)
    destination = target / name
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".part")
    received, checksum = 0, hashlib.sha256()
    for attempt in range(3):
        url = f"https://huggingface.co/{source[0]}/resolve/{source[1]}/{name}?download=true&r={time.time_ns()}"
        headers = {"User-Agent": "wan-colab-render/1", "Accept-Encoding": "identity"}
        if received:
            headers["Range"] = f"bytes={received}-"
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=45) as response:
                if response.status == 200:
                    received, checksum = 0, hashlib.sha256()
                elif response.status != 206 or not response.headers.get("Content-Range", "").startswith(f"bytes {received}-"):
                    raise OSError("unexpected range")
                with temporary.open("ab" if received else "wb") as stream:
                    while block := response.read(4 * 1024 * 1024):
                        if received + len(block) > size:
                            raise OSError("unexpected size")
                        stream.write(block)
                        checksum.update(block)
                        received += len(block)
            if received == size and (not digest or checksum.hexdigest() == digest):
                temporary.replace(destination)
                return
            if received >= size:
                received, checksum = 0, hashlib.sha256()
        except Exception:
            if received >= size:
                received, checksum = 0, hashlib.sha256()
        time.sleep(1 + attempt)
    raise RuntimeError("artifact transfer failed: " + name)


def model_download():
    needed = sum(size for size, _ in FILES.values())
    if shutil.disk_usage(OUT).free < needed + 2_000_000_000:
        raise RuntimeError("not enough VM disk for selected files")
    configs = [name for name in FILES if not name.endswith(".safetensors")]
    weights = [name for name in FILES if name.endswith(".safetensors")]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(fetch, configs))
        def config(root, name):
            return json.loads((root / name).read_text())
        index = config(BASE, "model_index.json")
        enc_cfg = config(ENC, "text_encoder/config.json")
        transformer = config(BASE, "transformer/config.json")
        if (index.get("_class_name") != "WanPipeline"
                or index.get("text_encoder") != ["transformers", "UMT5EncoderModel"]
                or enc_cfg.get("torch_dtype") != "bfloat16" or enc_cfg.get("d_model") != 4096
                or transformer.get("num_layers") != 30 or transformer.get("text_dim") != 4096
                or config(BASE, "vae/config.json").get("_class_name") != "AutoencoderKLWan"
                or config(BASE, "scheduler/scheduler_config.json").get("flow_shift") != 3.0):
            raise RuntimeError("unexpected pinned component configuration")
        for i, future in enumerate(concurrent.futures.as_completed([pool.submit(fetch, name) for name in weights]), 1):
            future.result()
            progress("download", f"verified {i}/{len(weights)} weight files")
    return needed


def install():
    venv = OUT / "venv"
    quiet = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    subprocess.run([sys.executable, "-m", "venv", "--without-pip", "--system-site-packages", str(venv)],
                   timeout=60, **quiet)
    python = str(venv / "bin/python")
    frozen = []
    for dist in md.distributions():
        name = (dist.metadata.get("Name") or "").lower()
        if name in {"torch", "torchvision", "torchaudio", "triton"} or name.startswith("nvidia-"):
            frozen.append(f"{name}=={dist.version}")
    constraints = OUT / "torch-constraints.txt"
    constraints.write_text("\n".join(frozen) + "\n")
    subprocess.run([python, "-m", "pip", "--disable-pip-version-check", "install", "--no-input",
                    "--retries", "2", "--timeout", "30", "-c", str(constraints),
                    "diffusers==0.35.2", "transformers==4.57.6", "accelerate>=1.2,<2",
                    "huggingface_hub>=0.34,<1", "ftfy>=6.1", "sentencepiece>=0.1.99",
                    "imageio-ffmpeg>=0.5"], timeout=360, **quiet)
    return python


def worker():
    clock = time.monotonic
    timings = {"deps": float(os.environ["VIDEO_DEPS_SECONDS"])}
    begin = clock()
    progress("download", "checking pinned model components")
    total = model_download()
    timings["download"] = round(clock() - begin, 3)

    begin = clock()
    progress("load", "loading text encoder, transformer and VAE")
    os.environ["HF_HUB_OFFLINE"] = "1"
    import torch
    from diffusers import AutoencoderKLWan, WanPipeline
    from transformers import UMT5EncoderModel
    import imageio_ffmpeg
    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        raise RuntimeError("CUDA BF16 unavailable")
    gpu = torch.cuda.get_device_name(0)
    if not re.search(r"\bL4\b", gpu):
        raise RuntimeError("L4 required")
    encoder = UMT5EncoderModel.from_pretrained(str(ENC / "text_encoder"), torch_dtype=torch.bfloat16,
                                                 local_files_only=True, use_safetensors=True)
    vae = AutoencoderKLWan.from_pretrained(str(BASE / "vae"), torch_dtype=torch.float32,
                                           local_files_only=True, use_safetensors=True)
    pipe = WanPipeline.from_pretrained(str(BASE), vae=vae, text_encoder=encoder,
                                       torch_dtype=torch.bfloat16, local_files_only=True, use_safetensors=True)
    pipe.enable_model_cpu_offload()
    pipe.vae.enable_tiling()
    pipe.set_progress_bar_config(disable=True)
    timings["load"] = round(clock() - begin, 3)

    begin = clock()
    progress("inference", f"step 0/{STEPS}")
    def on_step(_pipe, step, _timestep, values):
        progress("inference", f"step {step + 1}/{STEPS}")
        return values
    with torch.inference_mode():
        frames = pipe(prompt=PROMPT, negative_prompt=NEGATIVE, width=WIDTH, height=HEIGHT,
                      num_frames=FRAMES, num_inference_steps=STEPS, guidance_scale=5.0,
                      generator=torch.Generator(device="cpu").manual_seed(SEED),
                      callback_on_step_end=on_step, output_type="pil").frames[0]
    if len(frames) != FRAMES or any(image.size != (WIDTH, HEIGHT) for image in frames):
        raise RuntimeError("unexpected generated frames")
    timings["inference"] = round(clock() - begin, 3)
    begin = clock()
    progress("encode", "writing H.264 MP4")
    temporary = OUT / "output.part.mp4"
    writer = imageio_ffmpeg.write_frames(str(temporary), (WIDTH, HEIGHT), fps=FPS, codec="libx264",
                                         pix_fmt_out="yuv420p", output_params=["-crf", "18", "-movflags", "+faststart"])
    writer.send(None)
    try:
        for image in frames:
            writer.send(image.convert("RGB").tobytes())
    finally:
        writer.close()
    if temporary.stat().st_size < 1000:
        raise RuntimeError("empty video")
    digest = hashlib.sha256(temporary.read_bytes()).hexdigest()
    video = OUT / "output.mp4"
    temporary.replace(video)
    timings["encode"] = round(clock() - begin, 3)
    save_json(OUT / "done.json", {"job": JOB, "file": "output.mp4", "bytes": video.stat().st_size,
              "sha256": digest, "gpu": gpu, "resolution": [WIDTH, HEIGHT], "frames": FRAMES, "fps": FPS,
              "steps": STEPS, "seed": SEED, "downloaded_bytes": total, "timings_seconds": timings,
              "model": list(MODEL), "shared_text_encoder": list(T5)})
    progress("done", "MP4 and SHA-256 manifest ready")


def main():
    os.umask(0o077)
    if sys.argv[1:] == ["--worker"]:
        try:
            worker()
        except Exception as exc:
            # Print error categories and source locations only; downloader exceptions can include signed URLs.
            tb = exc.__traceback__
            while tb.tb_next:
                tb = tb.tb_next
            detail = type(exc).__name__ + " at " + os.path.basename(tb.tb_frame.f_code.co_filename) + ":" + str(tb.tb_lineno)
            if isinstance(exc, RuntimeError) and str(exc).startswith(("artifact transfer failed: ", "not enough VM disk", "unexpected pinned", "L4 required", "CUDA BF16 unavailable", "unexpected generated", "empty video")):
                detail += " " + str(exc)
            progress("failed", detail)
            return 1
        return 0
    gpu = subprocess.check_output(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                                  stderr=subprocess.DEVNULL, timeout=15, text=True).strip()
    if not re.fullmatch(r"(NVIDIA )?L4", gpu):
        raise RuntimeError("requires exactly one NVIDIA L4")
    OUT.mkdir(exist_ok=True)
    if any((OUT / name).exists() for name in ("done.json", "output.mp4", "progress.json")):
        raise RuntimeError("job ID already used")
    begin = time.monotonic()
    progress("deps", "preparing isolated Python packages")
    print("phase=deps preparing isolated Python packages", flush=True)
    python = install()
    env = dict(os.environ, VIDEO_DEPS_SECONDS=str(round(time.monotonic() - begin, 3)),
               HF_HUB_DISABLE_PROGRESS_BARS="1", HF_HUB_DISABLE_IMPLICIT_TOKEN="1",
               TOKENIZERS_PARALLELISM="false", PYTHONUNBUFFERED="1")
    proc = subprocess.Popen([python, str(Path(__file__).resolve()), "--worker"], env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    limits = {"deps": 90, "download": 1200, "load": 400, "inference": 1500, "encode": 120, "done": 30, "failed": 30}
    previous, phase_start = "", time.monotonic()
    try:
        while True:
            state = json.loads(PROGRESS.read_text())
            phase = state["phase"]
            if phase != previous:
                phase_start, previous = time.monotonic(), phase
            print(f"phase={phase} {state['detail']} elapsed={time.monotonic()-begin:.0f}s", flush=True)
            if time.monotonic() - phase_start > limits[phase]:
                raise RuntimeError("phase deadline: " + phase)
            try:
                code = proc.wait(timeout=15)
                state = json.loads(PROGRESS.read_text())
                print(f"phase={state['phase']} {state['detail']}", flush=True)
                return code if code else int(not (OUT / "done.json").is_file())
            except subprocess.TimeoutExpired:
                pass
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()


if __name__ == "__main__":
    sys.exit(main())
