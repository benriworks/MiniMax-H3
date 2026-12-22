"""Check a recovered MP4 against the remote manifest, then probe the stream."""
import argparse
import hashlib
import json
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("manifest", type=Path)
p.add_argument("video", type=Path)
p.add_argument("--job", required=True)
a = p.parse_args()
m = json.loads(a.manifest.read_text(encoding="utf-8-sig"))
if m["job"] != a.job:
    p.error("manifest job mismatch")
if a.video.stat().st_size != m["bytes"]:
    p.error("size mismatch")
with a.video.open("rb") as f:
    digest = hashlib.file_digest(f, "sha256").hexdigest()
if digest.lower() != m["sha256"].lower():
    p.error("SHA-256 mismatch")
ffprobe = shutil.which("ffprobe")
if not ffprobe:
    p.error("ffprobe missing")
meta = json.loads(subprocess.check_output(
    [ffprobe, "-v", "error", "-count_frames", "-show_streams", "-show_format",
     "-of", "json", str(a.video.resolve())], timeout=60))
streams = [s for s in meta["streams"] if s["codec_type"] == "video"]
if len(streams) != 1 or "mp4" not in meta["format"]["format_name"].split(","):
    p.error("expected MP4 with one video stream")
s = streams[0]
w, h = m["resolution"] if "resolution" in m else (m["width"], m["height"])
fps = Fraction(str(m["fps"]))
frames = int(m["frames"])
if (s["width"], s["height"]) != (w, h) or Fraction(s["avg_frame_rate"]) != fps or int(s["nb_read_frames"]) != frames:
    p.error("video dimensions, frame rate, or decoded frame count mismatch")
if abs(float(meta["format"]["duration"]) - frames / float(fps)) > 1 / float(fps):
    p.error("duration mismatch")
print(json.dumps(dict(job=a.job, width=w, height=h, fps=str(fps), frames=frames, sha256=digest)))
