"""4K streaming derivative for a 100 MiB per-file transfer ceiling."""
from pathlib import Path
import subprocess
import json

p = Path(__file__).resolve().parents[3] / "outputs" / "content-projects" / Path(__file__).resolve().parent.name / "v02"
primary = p / "prism-theater-v02.mp4"
copy = p / "prism-theater-v02-4k.mp4"

def audio_id(f):
    return subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(f), "-vn", "-c:a", "copy", "-f", "hash", "-"])

def main():
    subprocess.run([
        "ffmpeg", "-hide_banner", "-nostdin", "-v", "error", "-n", "-i", str(primary),
        "-c:v", "h264_nvenc", "-preset", "p7", "-tune", "hq", "-rc", "vbr", "-multipass", "fullres",
        "-b:v", "23500k", "-maxrate", "26M", "-bufsize", "22M", "-rc-lookahead", "28",
        "-spatial-aq", "1", "-aq-strength", "7", "-bf", "3", "-g", "60",
        "-c:a", "copy", "-movflags", "+faststart", str(copy),
    ], check=True)
    assert copy.stat().st_size < 100 * 1024**2
    assert audio_id(primary) == audio_id(copy)
    print("4K streaming derivative", copy.stat().st_size, flush=True)
    checks = p / "review-4k"
    checks.mkdir(exist_ok=True)
    from verify import verify
    verify(copy, checks)

if __name__ == "__main__":
    main()
