"""Build a new pair of MP4 masters and SRTs without replacing a previous cut."""

from cut import *
import sys, subprocess, tempfile, time, shutil
import studio, sound


def destination(kind, ver):
    return OUT / "review" / ("winter-" + ver) / kind


def name(kind, ver):
    return "skydive-winter-" + kind + "-" + ver


def build(kind, ver):
    assert ver in ["v01", "v02", "v03"] and kind in PLAN
    clip()
    for item in studio.actors.LIB:
        assert sha(MOTIONS / item["path"]) == item["sha256"]
    dst = destination(kind, ver)
    assert not dst.exists(), dst
    dst.parent.mkdir(exist_ok=True, parents=True)
    stage = Path(tempfile.mkdtemp(prefix="writing-" + kind + "-", dir=dst.parent))
    tl = plan(kind, ver)
    base = name(kind, ver)
    save(stage / "timeline.json", public(tl))
    (stage / (base + ".srt")).write_bytes(subtitles(tl).encode("utf8"))
    wav, music = sound.mix(
        tl,
        stage,
        source_path=__import__("os").environ["SKY_MUSIC"],
        music_spec=dict(sha256=MUSIC_HASH, title="日々是好日", author="甘茶の音楽工房"),
        revision=True,
    )
    save(stage / "music.json", music)
    studio.AUDIT.clear()
    frame = studio.render(tl)
    movie = stage / (base + ".mp4")
    args = [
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
        "%dx%d" % tuple(tl["size"]),
        "-framerate",
        "30",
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
        str(movie),
    ]
    print("begin", base, flush=True)
    with subprocess.Popen(args, stdin=subprocess.PIPE) as enc:
        for n in range(tl["frames"]):
            im = frame(n)
            assert list(im.size) == tl["size"]
            enc.stdin.write(im.tobytes())
            if n % 600 == 0:
                print(n, flush=True)
        enc.stdin.close()
        if enc.wait() != 0:
            raise ValueError("FFmpeg encoding failed")
    save(stage / "text-bounds.json", list(studio.AUDIT.values()))
    stage.rename(dst)
    print(info(dst / movie.name), flush=True)


if __name__ == "__main__":
    build(*sys.argv[1:])
