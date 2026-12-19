"""Check the exported master, including all caption states and scene boundaries."""

import json, subprocess, sys, platform
import cv2, numpy as np
import importlib.metadata as pk
from PIL import Image, ImageDraw
from edit import timeline, public, FONT, ROOT
from art import frame, CACHE, FPS, MAPS
from material import OUT, HERE, save, info, source_frame
from sound import loudness


def validate(ver):
    dest = OUT / "review" / ("paint-" + ver)
    film = dest / f"skydive-paint-{ver}.mp4"
    data = timeline(ver)
    assert json.loads((dest / "timeline.json").read_bytes()) == public(data)
    streams = json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(film)])
    )["streams"]
    v, a = streams
    assert (v["codec_name"], v["width"], v["height"], v["pix_fmt"], v["r_frame_rate"]) == (
        "h264",
        1920,
        1080,
        "yuv420p",
        "30/1",
    )
    assert (a["codec_name"], a["channels"], int(a["sample_rate"])) == ("aac", 2, 48000)
    assert abs(float(a["duration"]) - float(v["duration"])) <= 0.08
    assert int(v["nb_frames"]) == data["frames"]
    subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(film), "-map", "0", "-f", "null", "-"],
        check=True,
    )
    measure = loudness(film)
    lufs = float(measure["input_i"])
    tp = float(measure["input_tp"])
    print(ver, "Loudness", lufs, tp, flush=True)
    if not (-18 <= lufs <= -14 and tp <= -1.0):
        raise ValueError("Audio limits")
    cue_pts = [(s["a"] + s["b"]) // 2 for s in data["subs"]]
    markers = [
        0,
        6.28,
        8.58,
        10.48,
        17.15,
        21.35,
        25.25,
        32.77,
        36.14,
        37,
        39.5,
        41.7,
        44,
        52,
        53,
        54.5,
        55.07,
        58,
        60.43,
        61.83,
        63.94,
        69,
        73.1,
        78.92,
        81.78,
        87.4,
        92,
        94.5,
        99.2,
        104,
        111.77,
        114,
    ]
    if ver != "v01":
        markers += [26.87, 27.97, 29.03, 30.72, 58.6, 101.25]
    checks = set(cue_pts)
    for t in markers:
        n = round(t * FPS)
        checks.update([n - 1, n, n + 1])
    checks = {x for x in checks if 0 <= x < data["frames"]}
    # Map a given source presentation time to each real-time frame through the change.
    pts = json.loads((CACHE / "pts.json").read_bytes())
    actual = {round(f * FPS): f for f in pts}
    measured_pts = [
        actual[MAPS["stage"][str(source_frame(n))]] for n in range(52 * FPS, round(94.5 * FPS))
    ]
    max_drift = max(abs(t - (52 + n / FPS)) for n, t in enumerate(measured_pts))
    assert sorted(measured_pts) == measured_pts and max_drift < 0.08, max_drift
    sub_sheet = Image.new("RGB", (4 * 400, 9 * 242), "#172c4c")
    title = ImageDraw.Draw(sub_sheet)
    destqc = dest / "screen-check"
    destqc.mkdir(exist_ok=True)
    changes = []
    n = 0
    cap = cv2.VideoCapture(str(film))
    errors = []
    while cap.grab():
        if n in checks:
            ok, bgr = cap.retrieve()
            assert ok
            img = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
            expected = frame(n, data)
            small = lambda im: np.asarray(im.resize((480, 270), Image.Resampling.BILINEAR))
            diff = cv2.absdiff(small(img), small(expected))
            errors.append([n, round(diff.mean(), 3), round(diff[226:].mean(), 3)])
            if n in cue_pts:
                i = cue_pts.index(n)
                x = i % 4 * 400
                y = i // 4 * 242
                sub_sheet.paste(img.resize((400, 225)), (x, y))
                title.text(
                    (x + 6, y + 226), f"{i+1:02d}   {n/FPS:.2f}s   {data['subs'][i]['key']}", fill="white"
                )
            if n in (
                0,
                54 * 30 + 15,
                55 * 30 + 6,
                60 * 30 + 12,
                60 * 30 + 13,
                80 * 30 + 26,
                82 * 30,
                93 * 30,
            ):
                img.save(destqc / f"{n}.jpg", quality=96)
            if n in (1812, 1813):
                changes.append([n, *img.getpixel((198, 307))])
        n += 1
    cap.release()
    sub_sheet.save(destqc / "summary.jpg", quality=92)
    save(destqc / "errors.json", errors)
    assert n == data["frames"] and len(checks) == len(errors)
    assert max(max(row[1:]) for row in errors) < 4.0, max(errors, key=lambda x: max(x[1:]))
    assert changes[0][2] > 150 and changes[1][2] < 90, changes
    result = dict(
        version=ver,
        video=info(film),
        srt=info(film.with_suffix(".srt")),
        timeline=info(dest / "timeline.json"),
        frames=n,
        duration=float(v["duration"]),
        video_stream="1920x1080 H.264 30fps yuv420p BT.709",
        audio_stream="AAC 48000Hz stereo",
        audio_seconds=float(a["duration"]),
        integrated_lufs=lufs,
        true_peak_dbtp=tp,
        subtitles=len(cue_pts),
        samples=len(errors),
        decoded=True,
        max_sample_rgb_delta=max(x[1] for x in errors),
        at_1x=[52, 94.5],
        source_pts_max_drift_seconds=round(max_drift, 5),
        sky_color_transition_frames_rgb=changes,
        takes=[t["audio"] for t in data["chapters"][0]["turns"]],
        font=info(FONT, ROOT),
        music=json.loads((dest / "mix.json").read_bytes()),
        python=platform.python_version(),
        cv2=cv2.__version__,
        ffmpeg=subprocess.check_output(["ffmpeg", "-version"]).decode().splitlines()[0],
        packages={
            k: pk.version(k) for k in ("numpy", "Pillow", "budoux", "playwright", "markdown-it-py")
        },
        human_listen="pending",
        user_approved=False,
        published=False,
    )
    save(HERE / f"qc-{ver}.json", result)
    print(n, len(errors), changes, max_drift, result["video"])


if __name__ == "__main__":
    validate(sys.argv[1])
