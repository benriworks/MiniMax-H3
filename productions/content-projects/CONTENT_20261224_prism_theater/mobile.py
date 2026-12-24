from pathlib import Path
import sys, subprocess, json

p = (
    Path(__file__).resolve().parents[3]
    / "outputs"
    / "content-projects"
    / Path(__file__).resolve().parent.name
    / "v02"
)
source = p / "prism-theater-v02.mp4"
m = p / "prism-theater-v02-mobile.mp4"
if not m.exists():
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-hide_banner",
            "-loglevel",
            "error",
            "-n",
            "-i",
            str(source),
            "-vf",
            "scale=1920:1080:flags=lanczos",
            "-c:v",
            "h264_nvenc",
            "-preset",
            "p6",
            "-rc",
            "vbr",
            "-cq",
            "19",
            "-b:v",
            "7500k",
            "-maxrate",
            "14M",
            "-bufsize",
            "16M",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            str(m),
        ],
        check=True,
    )
subprocess.run(
    ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(m), "-f", "null", "-"], check=True
)


def soundtrack(f):
    return subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-i",
            str(f),
            "-vn",
            "-c:a",
            "copy",
            "-f",
            "hash",
            "-",
        ]
    )


v, a = json.loads(
    subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(m)])
)["streams"]
assert (v["width"], v["height"], v["nb_frames"], v["duration"], a["duration"]) == (
    1920,
    1080,
    "900",
    "30.000000",
    "30.000000",
)
assert soundtrack(m) == soundtrack(source)
print("1080p mobile checked", m.stat().st_size, flush=True)
