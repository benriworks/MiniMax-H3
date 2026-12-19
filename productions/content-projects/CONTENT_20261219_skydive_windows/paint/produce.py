"""Render a separately versioned private review master with AAC and timed captions."""

import os, sys, subprocess, time, tempfile
from pathlib import Path
from edit import timeline, write_subs, public
from art import frame, AUDIT, FPS
from voice import OUT
from material import save, info, clip, MUSIC_HASH
from sound import mix


def run(version):
    assert version in ("v01", "v02", "v03")
    clip()
    dest = OUT / "review" / ("paint-" + version)
    assert not dest.exists(), dest
    dest.parent.mkdir(exist_ok=True, parents=True)
    stage = Path(tempfile.mkdtemp(prefix="pending-" + version + "-", dir=dest.parent))
    tl = timeline(version)
    save(stage / "timeline.json", public(tl))
    name = "skydive-paint-" + version
    write_subs(tl, stage / (name + ".srt"))
    wav, track = mix(
        tl,
        stage,
        source_path=os.environ["SKY_MUSIC"],
        music_spec=dict(sha256=MUSIC_HASH, title="日々是好日", author="甘茶の音楽工房"),
        revision=version != "v01",
    )
    save(stage / "mix.json", track)
    mp4 = stage / (name + ".mp4")
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-nostdin",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1920x1080",
        "-framerate",
        str(FPS),
        "-i",
        "pipe:0",
        "-i",
        str(wav),
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-c:v",
        "h264_nvenc",
        "-profile:v",
        "high",
        "-preset",
        "p5",
        "-rc",
        "vbr",
        "-cq",
        "16",
        "-b:v",
        "0",
        "-g",
        "60",
        "-c:a",
        "aac",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        str(mp4),
    ]
    timer = time.monotonic()
    print("start", version, flush=True)
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
        for n in range(tl["frames"]):
            enc.stdin.write(frame(n, tl).tobytes())
            if not n % 450:
                print(n, round(time.monotonic() - timer, 1), flush=True)
        enc.stdin.close()
        if enc.wait() != 0:
            raise ValueError("Encoding error")
    save(stage / "text.json", list(AUDIT.values()))
    stage.rename(dest)
    print(info(dest / mp4.name), len(AUDIT), flush=True)


if __name__ == "__main__":
    run(sys.argv[1])
