"""Reconstruct the edited frames, compare decoded MP4 frames at 1/4 scale and compare AAC to the mix."""

import json
import subprocess
import sys
import cv2
import numpy as np
from PIL import Image
from art import frame
from edit import timeline, public
from material import OUT, HERE, info, save, clip


def verify(version):
    clip()
    current = timeline(version)
    src = OUT / "review" / ("paint-" + version)
    delivery = src / f"skydive-paint-{version}.mp4"
    qc = json.loads((HERE / f"qc-{version}.json").read_bytes())
    assert info(delivery) == qc["video"]
    assert public(current) == json.loads((src / "timeline.json").read_bytes())
    cap = cv2.VideoCapture(str(delivery))
    diffs = []
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        n = len(diffs)
        actual = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
        expected = frame(n, current)

        def down(pic):
            return np.asarray(pic.resize((480, 270), Image.Resampling.BILINEAR))

        diff = cv2.absdiff(down(actual), down(expected))
        diffs.append((float(diff.mean()), float(diff[226:].mean())))
        if n % 900 == 0:
            print(n, flush=True)
    cap.release()
    assert len(diffs) == current["frames"]

    def decode(path):
        pcm = subprocess.check_output(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-xerror",
                "-i",
                str(path),
                "-vn",
                "-ar",
                "24000",
                "-ac",
                "1",
                "-f",
                "f32le",
                "pipe:1",
            ]
        )
        return np.frombuffer(pcm, dtype="<f4")

    target = decode(src / "mix.wav")
    audio = decode(delivery)
    assert len(target) == current["seconds"] * 24000 and abs(len(audio) - len(target)) < 1440
    corr = float(np.corrcoef(audio[: len(target)], target)[0, 1])
    worst = np.max(diffs, axis=0).tolist()
    print(len(diffs), worst, corr, flush=True)
    assert worst[0] < 4.0 and worst[1] < 4.0 and corr > 0.98
    save(
        HERE / f"all-frames-{version}.json",
        dict(
            video=qc["video"],
            frames_compared=len(diffs),
            scaled_size=[480, 270],
            subtitle_y_from=226,
            metric="Mean absolute difference per channel, 8-bit RGB",
            maximum_frame_average=worst[0],
            maximum_subtitle_region_average=worst[1],
            worst_frame=int(np.argmax(np.asarray(diffs)[:, 0])),
            audio_corr_24k_mono=corr,
            sample_difference=len(audio) - len(target),
            human_reviewed=False,
        ),
    )


if __name__ == "__main__":
    verify(sys.argv[1])
