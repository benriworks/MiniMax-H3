"""Emit a one-shot Colab kernel payload. No API calls here."""
import argparse
import re
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("job")
a = p.parse_args()
if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", a.job):
    p.error("invalid job identifier")
source = Path(__file__).with_name("wan21_l4_render.py").read_bytes()
print("import os, subprocess, sys\nfrom pathlib import Path")
print(f"job = {a.job!r}")
print("folder = Path('/content') / job")
print("folder.mkdir(exist_ok=True)")
print("with (folder / 'submitted').open('x', encoding='utf-8') as f: f.write(job)")
print("script = folder / 'render.py'")
print(f"script.write_bytes({source!r})")
print("env = dict(os.environ, VIDEO_JOB_ID=job, PYTHONUNBUFFERED='1')")
print("with subprocess.Popen([sys.executable, '-u', str(script)], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as proc:")
print("    for line in proc.stdout: print(line.rstrip(), flush=True)")
print("    if proc.wait(): raise RuntimeError('render failed; inspect progress.json; do not resubmit')")
