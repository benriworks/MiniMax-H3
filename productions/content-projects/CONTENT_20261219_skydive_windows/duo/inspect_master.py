"""Decode both streams. Match exported frames against the edit and timed dialogue."""

import sys, platform, cv2, numpy as np, subprocess, json
from PIL import Image, ImageDraw
import importlib.metadata
from make import destination, name
from cut import *
from studio import render
from sound import loudness
from art import pic, MAPS, FONT


def check(kind, ver, all_frames=False):
    d = destination(kind, ver)
    p = d / (name(kind, ver) + ".mp4")
    tl = plan(kind, ver)
    short = kind == "short"
    assert json.loads((d / "timeline.json").read_bytes()) == public(tl)
    assert p.with_suffix(".srt").read_bytes() == subtitles(tl).encode("utf8")
    streams = json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(p)])
    )["streams"]
    v, a = streams
    assert (
        [v["width"], v["height"]] == tl["size"]
        and v["r_frame_rate"] == "30/1"
        and v["codec_name"] == "h264"
    )
    assert int(v["nb_frames"]) == tl["frames"] and v["color_space"] == "bt709"
    assert a["codec_name"] == "aac" and a["channels"] == 2 and a["sample_rate"] == "48000"
    assert abs(float(a["duration"]) - tl["seconds"]) < 0.055
    subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(p), "-map", "0", "-f", "null", "-"],
        check=True,
    )
    levels = loudness(p)
    il = float(levels["input_i"])
    pk = float(levels["input_tp"])
    print(kind, ver, il, pk, flush=True)
    assert -18 <= il <= -14 and pk <= -1

    def pcm(f):
        return np.frombuffer(
            subprocess.check_output(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-v",
                    "error",
                    "-xerror",
                    "-i",
                    str(f),
                    "-vn",
                    "-ac",
                    "1",
                    "-ar",
                    "24000",
                    "-f",
                    "f32le",
                    "pipe:1",
                ]
            ),
            dtype="<f4",
        )

    mix = pcm(d / "mix.wav")
    real = pcm(p)
    limit = min(len(mix), len(real))
    corr = float(np.corrcoef(mix[:limit], real[:limit])[0, 1])
    assert corr > 0.98
    transition = 469 if short else 1483
    cue = [(r["a"] + r["b"]) // 2 for r in tl["subs"]]
    samples = set(cue + [0, tl["frames"] - 1, transition - 1, transition])
    for row in tl["subs"]:
        for at in [row["a"], row["b"]]:
            samples.update([at - 1, at, at + 1])
    sizes = (270, 480) if short else (480, 270)
    w, h, c = (236, 420, 5) if short else (370, 208, 4)
    rows = (len(cue) + c - 1) // c
    board = Image.new("RGB", (w * c, (h + 19) * rows), "#142448")
    text = ImageDraw.Draw(board)
    frame = render(tl)
    cap = cv2.VideoCapture(str(p))
    i = 0
    diff = []
    changes = []
    while cap.grab():
        if i in samples or all_frames:
            ok, bgr = cap.retrieve()
            assert ok
            img = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
            ref = frame(i)

            def resize(im):
                return np.asarray(im.resize(sizes, Image.Resampling.BILINEAR))

            err = cv2.absdiff(resize(img), resize(ref))
            delta = float(err.mean())
            subs = float((err[340:404] if short else err[225:]).mean())
            diff.append([i, delta, subs])
            if i in cue:
                j = cue.index(i)
                x = j % c * w
                y = j // c * (h + 19)
                board.paste(img.resize((w, h)), (x, y))
                text.text((x + 7, y + h + 1), f"{i/30:.2f}  {tl['subs'][j]['key']}", fill="white")
            if i in (transition - 1, transition):
                point = (145, 681) if short else (198, 306)
                changes.append([i, *img.getpixel(point)])
        i += 1
    cap.release()
    assert i == tl["frames"]
    board.save(d / "frames.jpg", quality=94)
    save(d / "errors.json", diff)
    assert changes[0][2] > 150 and changes[1][2] < 95, changes
    worst = max(q[1] for q in diff)
    suberr = max(q[2] for q in diff)
    assert max(worst, suberr) < 5, (worst, suberr)
    bounds = json.loads((d / "text-bounds.json").read_bytes())
    assert all(
        0 <= r["extent"][0] < r["extent"][2] <= v["width"]
        and 0 <= r["extent"][1] < r["extent"][3] <= v["height"]
        for r in bounds
    )
    pts = json.loads((CACHE / "pts.json").read_bytes())
    grid = {round(t * 30): t for t in pts}
    interval = (298, 515) if short else (1230, 2505)
    src = [n + (1344 if short else 330) for n in range(*interval)]
    actual = [grid[MAPS["stage"][str(n)]] for n in src]
    drift = max(abs(x / 30 - y) for x, y in zip(src, actual))
    assert drift < 0.08 and sorted(actual) == actual
    result = dict(
        kind=kind,
        version=ver,
        video=info(p),
        subtitle=info(p.with_suffix(".srt")),
        timeline=info(d / "timeline.json"),
        font=info(FONT, ROOT),
        seconds=float(v["duration"]),
        audio_seconds=float(a["duration"]),
        dimensions=tl["size"],
        frames=i,
        video_codec="H.264 BT.709 30fps",
        audio_codec="AAC 48kHz stereo",
        lufs=il,
        peak_dbtp=pk,
        audio_correlation=corr,
        audio_extra_samples=len(real) - len(mix),
        scene_transition_rgb=changes,
        normal_speed_frames=interval,
        max_source_drift_seconds=drift,
        decoded=True,
        frames_matched=len(diff),
        scale=sizes,
        max_average_channel_error=worst,
        max_subtitle_region_error=suberr,
        turns=len(tl["chapters"][0]["turns"]),
        captions=len(cue),
        text_extents=len(bounds),
        music=json.loads((d / "music.json").read_bytes()),
        published=False,
        human_reviewed=False,
        user_approved=False,
    )
    save(HERE / f"qc-{kind}-{ver}.json", result)
    print(i, len(diff), changes, round(worst, 3), round(suberr, 3), round(corr, 5), flush=True)


if __name__ == "__main__":
    check(sys.argv[1], sys.argv[2], "--all" in sys.argv)
