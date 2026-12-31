#!/usr/bin/env python3
"""Emit a one-shot Colab CLI payload that renders drama shots with drama_colab.py.

Offline only: no API calls. Usage:
  python3 build_drama_payload.py JOB shots.json [--image NAME=path ...] > run.py
Then on the CLI host: colab --auth=oauth2 exec -s JOB --timeout 900 -f run.py

Safety (added after 2026-12-06, when a hung shot kept an L4 assigned ~21 h because the
controlling PC session died before it could stop the runtime):
- The payload starts a watchdog thread in the Colab kernel itself. At --max-minutes it kills the
  render and calls google.colab.runtime.unassign(), so the GPU is released even if nobody is
  watching. It writes /content/JOB/released_by_watchdog.json first.
- The worker skips any shot that would start after the deadline minus a margin.
- Each finished take is appended to takes/takes_log.jsonl right away; download each take as soon
  as it appears there, before the watchdog can release the VM.
Results land in /content/JOB/takes/<shot>/take_*/ and /content/JOB/done.json (verify_video.py format,
for the first successful shot) plus /content/JOB/results.json for all shots.
"""
import argparse
import base64
import json
import re
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
p = argparse.ArgumentParser()
p.add_argument("job")
p.add_argument("shots", type=Path)
p.add_argument("--engine", default="wan22_5b", choices=["wan22_5b", "wan21_1_3b"])
p.add_argument("--image", action="append", default=[], help="NAME=local/path, referenced as inputs/NAME in shots")
p.add_argument("--max-minutes", type=int, default=45,
               help="the VM releases its own GPU this many minutes after submission (default 45)")
a = p.parse_args()
if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", a.job):
    p.error("invalid job identifier")
shots = json.loads(a.shots.read_text(encoding="utf-8"))
images = {}
for item in a.image:
    name, _, path = item.partition("=")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", name) or not path:
        p.error("--image must be NAME=path")
    images[name] = base64.b64encode(Path(path).read_bytes()).decode("ascii")
for s in shots:
    ff = s.get("first_frame")
    if ff and ff.removeprefix("inputs/") not in images:
        p.error(f"{s['id']}: first_frame {ff} needs --image {ff.removeprefix('inputs/')}=path")

lib = (here.parent / "drama_colab.py").read_text(encoding="utf-8")
worker = r'''
import json, os, sys, threading, time, traceback
from pathlib import Path
job_dir = Path(sys.argv[1]); engine_name = sys.argv[2]
sys.path.insert(0, str(job_dir))
import drama_colab as dc
shots = json.loads((job_dir / "shots.json").read_text(encoding="utf-8"))
t_start = time.monotonic(); phase = {"name": "download"}
def beat():
    while True:
        time.sleep(45)
        print(f"heartbeat phase={phase['name']} elapsed={time.monotonic()-t_start:.0f}s", flush=True)
threading.Thread(target=beat, daemon=True).start()
problems = dc.validate_shots(shots, engine_name, job_dir)
if problems:
    print("invalid shots:", problems, flush=True); sys.exit(2)
print("gpu", dc.gpu_name(), "disk_free_gb", dc.disk_free_gb(str(job_dir)), flush=True)
t0 = time.monotonic(); base, enc = dc.download(engine_name, "/content/hf")
timings = {"download": round(time.monotonic() - t0, 1)}
print("downloaded", timings, flush=True)
phase["name"] = "load"; t0 = time.monotonic()
engine = dc.Engine(engine_name, base, enc, offload=True, vae_tiling=True)
timings["load"] = round(time.monotonic() - t0, 1)
print("loaded", timings, flush=True)
phase["name"] = "render"
deadline = float(os.environ["RENDER_DEADLINE_EPOCH"])
results = []
for i, shot in enumerate(shots):
    # rough guard: never start a shot with under 12 minutes left before the watchdog
    if time.time() > deadline - 12 * 60:
        print(f"skip {shot['id']}: too close to the self-release deadline", flush=True)
        results.append((job_dir, {"shot_id": shot["id"], "status": "skipped", "error": "deadline"}))
        continue
    results += dc.render_all(engine, [shot], job_dir, job_dir / "takes", log=lambda m: print(m, flush=True))
out = []
for take, rec in results:
    out.append(dict(rec, take_dir=str(take)))
(job_dir / "results.json").write_text(json.dumps({"timings": timings, "shots": out}, ensure_ascii=False, indent=2))
done = next((r for r in out if r.get("status") == "done"), None)
if done:
    import shutil
    shutil.copyfile(Path(done["take_dir"]) / "output.mp4", job_dir / "output.mp4")
    (job_dir / "done.json").write_text(json.dumps({"job": job_dir.name, "file": "output.mp4", "bytes": done["bytes"],
        "sha256": done["sha256"], "resolution": [done["width"], done["height"]], "frames": done["frames"],
        "fps": done["fps"], "gpu": done["gpu"]}))
print("finished", json.dumps([(r["shot_id"], r["status"], r.get("inference_seconds"), r.get("error")) for r in out],
      ensure_ascii=False), flush=True)
sys.exit(0 if all(r.get("status") == "done" for r in out) else 1)
'''

# Everything below is printed as pure ASCII (!a), so the payload is valid UTF-8 whatever the console
# encoding is. On 2026-12-31 a payload redirected through a cp932 console could not be read by the
# Colab CLI, and the L4 that had been allocated was wasted.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="ascii", errors="strict", newline="\n")
print("import base64, json, os, subprocess, sys, importlib.metadata as md\nfrom pathlib import Path")
print(f"job = {a.job!r}")
print("d = Path('/content') / job")
print("d.mkdir(exist_ok=True)")
print("with (d / 'submitted').open('x', encoding='utf-8') as f: f.write(job)")
print(f"MAX_SECONDS = {a.max_minutes * 60}")
print("""import threading, time, signal
DEADLINE = time.time() + MAX_SECONDS
(d / 'release_deadline.json').write_text(json.dumps({'deadline_epoch': DEADLINE, 'max_seconds': MAX_SECONDS}))
_worker = {'proc': None}
def _self_release():
    while time.time() < DEADLINE:
        time.sleep(min(30, max(1, DEADLINE - time.time())))
        if (d / 'released_by_watchdog.json').exists():
            return
    try:
        (d / 'released_by_watchdog.json').write_text(json.dumps({'at_epoch': time.time()}))
        if _worker['proc'] is not None and _worker['proc'].poll() is None:
            os.killpg(_worker['proc'].pid, signal.SIGKILL)
    finally:
        from google.colab import runtime
        runtime.unassign()
threading.Thread(target=_self_release, daemon=True, name='self-release').start()
print('self-release armed: GPU is given back', MAX_SECONDS // 60, 'minutes after submission', flush=True)""")
print(f"(d / 'drama_colab.py').write_text({lib!a}, encoding='utf-8')")
print(f"(d / 'worker.py').write_text({worker!a}, encoding='utf-8')")
print(f"(d / 'shots.json').write_text({json.dumps(shots, ensure_ascii=False)!a}, encoding='utf-8')")
print("(d / 'inputs').mkdir(exist_ok=True)")
for name, data in images.items():
    print(f"(d / 'inputs' / {name!r}).write_bytes(base64.b64decode({data!r}))")
print("""keep = [f"{x.metadata['Name']}=={x.version}" for x in md.distributions() if (x.metadata.get('Name') or '').lower() in {'torch','torchvision','torchaudio','triton'}]
(d / 'keep-torch.txt').write_text('\\n'.join(keep) + '\\n')
print('phase=deps', flush=True)
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', '-c', str(d / 'keep-torch.txt'),
    'diffusers==0.35.2', 'transformers==4.57.6', 'accelerate>=1.2,<2', 'huggingface_hub[hf_xet]>=0.34,<1',
    'ftfy>=6.1', 'sentencepiece>=0.1.99', 'imageio-ffmpeg>=0.5'], check=True, timeout=600)
print('phase=worker', flush=True)""")
print(f"env = dict(os.environ, PYTHONUNBUFFERED='1', HF_HUB_DISABLE_PROGRESS_BARS='1', TOKENIZERS_PARALLELISM='false', RENDER_DEADLINE_EPOCH=str(DEADLINE))")
print(f"with subprocess.Popen([sys.executable, '-u', str(d / 'worker.py'), str(d), {a.engine!r}], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True) as proc:")
print("    _worker['proc'] = proc")
print("    for line in proc.stdout: print(line.rstrip()[-2000:], flush=True)")
print("    code = proc.wait()")
print("print('exit', code, flush=True)")
print("if code: raise RuntimeError('render had failures; inspect results.json; do not resubmit blindly')")
