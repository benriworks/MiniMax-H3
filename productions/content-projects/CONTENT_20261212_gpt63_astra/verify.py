"""Validate a muxed release, including the AAC timing in both listening exercises."""

import hashlib, json, sys, subprocess
import cv2, numpy as np
from audio_mix import O, meter, release, plan, save, FPS

cv2.setNumThreads(1)


def digest(p):
    with p.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def check(kind):
    dr = release(kind)
    fn = dr / f"gpt63-astra-{kind}-v01.mp4"
    width, height = (1080, 1920) if kind == "short" else (1920, 1080)
    seq, n = plan(kind)
    assert seq == json.loads((dr / "timeline.json").read_text())
    ink = json.loads((dr / "ink.json").read_text())
    for msg, x, y, w, h in ink:
        assert x >= 0 and y >= 0 and x + w <= width and y + h <= height, (msg, x, y, w, h)
    captions = (dr / "captions.srt").read_text().strip().split("\n\n")
    assert [r["text"] for r in seq if r["samples"]] == [c.split("\n", 2)[2] for c in captions]
    probe = json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", "-of", "json", "-show_streams", str(fn)])
    )
    v, a = probe["streams"]
    assert (
        v["codec_name"],
        v["width"],
        v["height"],
        v["pix_fmt"],
        v["avg_frame_rate"],
        int(v["nb_frames"]),
    ) == ("h264", width, height, "yuv420p", "24/1", n)
    assert (a["codec_name"], int(a["sample_rate"]), a["channels"]) == ("aac", 48000, 2)
    assert abs(float(v["duration"]) - float(a["duration"])) < 1 / FPS
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(fn),
            "-map",
            "0:v",
            "-map",
            "0:a",
            "-f",
            "null",
            "-",
        ],
        check=True,
    )
    l = meter(fn)
    assert -18 <= float(l["input_i"]) <= -14 and float(l["input_tp"]) <= -1
    track = np.frombuffer(
        subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(fn),
                "-vn",
                "-ar",
                "48000",
                "-ac",
                "1",
                "-f",
                "f32le",
                "-",
            ]
        ),
        np.float32,
    )
    marks = []
    for key, sound, t in json.loads((dr / "audio.json").read_text())["cues"]:
        center = round(t * 48000)
        window = track[center - 2400 : center + 2400]
        arrival = int(np.flatnonzero(np.abs(window) > 0.016)[0]) - 2400
        assert abs(arrival) < 240, (sound, t, arrival)
        marks.append([sound, round(t, 5), round(t + arrival / 48000, 5)])
    # Decode the exact rendered frames shown to viewers.
    targets = {r["start"] + int(0.65 * r["n"]): r["id"] for r in seq}
    targets[n - 10] = "credit"
    if kind == "full":
        start = next(r["start"] for r in seq if r["id"] == "demo")
        for j in [47, 48, 95, 96]:
            targets[start + j] = "chime" + str(j)
    cap = cv2.VideoCapture(str(fn))
    thumbs = []
    for i in range(n):
        assert cap.grab(), i
        if i in targets:
            ok, im = cap.retrieve()
            assert ok
            name = targets[i]
            if name in (
                "credit",
                "chime47",
                "chime48",
                "chime95",
                "chime96",
                "front",
                "persist",
                "play",
            ):
                cv2.imwrite(str(O / f"qa/{kind}-actual-{name}.jpg"), im)
            assert im.std() > 12
            thumbs.append(
                cv2.resize(
                    im, (189, 336) if kind == "short" else (336, 189), interpolation=cv2.INTER_AREA
                )
            )
    assert not cap.grab()
    cap.release()
    cols = 4
    for page, i in enumerate(range(0, len(thumbs), cols * 4)):
        tiles = thumbs[i : i + cols * 4]
        while len(tiles) % cols:
            tiles.append(np.zeros_like(thumbs[0]))
        cv2.imwrite(
            str(O / f"qa/decoded-{kind}-{page}.jpg"),
            np.vstack([np.hstack(tiles[z : z + cols]) for z in range(0, len(tiles), cols)]),
        )
    checks = dict(
        filename=fn.name,
        sha256=digest(fn),
        bytes=fn.stat().st_size,
        decoded_frames=n,
        seconds=n / FPS,
        video=f"H.264 {width}x{height} yuv420p 24 fps",
        audio="AAC 48 kHz stereo",
        lufs_i=float(l["input_i"]),
        dbtp=float(l["input_tp"]),
        dialogue_captions=len(captions),
        all_text_rects=len(ink),
        sound_expected_detected_seconds=marks,
        decode_errors=0,
        review_samples=len(thumbs),
    )
    print(checks)
    save(dr / "checks.json", checks)


if __name__ == "__main__":
    for kind in sys.argv[1:]:
        check(kind)
