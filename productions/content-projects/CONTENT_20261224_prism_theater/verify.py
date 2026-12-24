"""Review copies and masters. Recheck timing on decoded AAC, not on the edit list."""

import numpy as np, cv2, subprocess, json, hashlib, re, sys
from pathlib import Path


def verify(f, result_dir=None):
    if result_dir is None:
        result_dir = f.parent
    meta = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f)]
        )
    )
    v, a = meta["streams"]
    w, h = v["width"], v["height"]
    assert (w, h) == ((1920, 1080) if "v01" in f.name else (3840, 2160))
    assert (v["codec_name"], v["pix_fmt"], a["codec_name"], a["sample_rate"], a["channels"]) == (
        "h264",
        "yuv420p",
        "aac",
        "48000",
        2,
    )
    assert int(v["nb_frames"]) == 900 and v["avg_frame_rate"] == "30/1"
    assert all(
        abs(float(item["duration"]) - 30) < 0.001 and float(item["start_time"]) == 0 for item in [v, a]
    )
    test = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "info",
            "-nostdin",
            "-xerror",
            "-hide_banner",
            "-nostats",
            "-i",
            str(f),
            "-map",
            "0:v",
            "-map",
            "0:a",
            "-af",
            "ebur128=peak=true:framelog=verbose",
            "-f",
            "null",
            "-",
        ],
        stderr=subprocess.PIPE,
        check=True,
    )
    log = test.stderr.decode(errors="replace")
    lufs = float(re.findall(r"\bI:\s*(-?[\d.]+) LUFS", log)[-1])
    tp = float(re.findall(r"Peak:\s*(-?[\d.]+) dBFS", log)[-1])
    print("levels", lufs, tp, flush=True)
    assert tp < -0.95 and -21 < lufs < -12.5
    pcm = np.frombuffer(
        subprocess.check_output(
            ["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ar", "48000", "-ac", "2", "-"]
        ),
        dtype="<f4",
    ).reshape(-1, 2)

    def window(t1, t2):
        return pcm[round(t1 * 48000) : round(t2 * 48000)]

    def peak(t1, t2):
        return np.max(abs(window(t1, t2))).item()

    peaks = {}
    for hit in [1.1, 11, 14, 16, 23]:
        # Identify a sharp onset by the rise in first-difference RMS over 5 ms.
        d = np.diff(
            window(hit - 0.11, hit + 0.13), axis=0, prepend=window(hit - 0.11, hit - 0.11 + 1 / 48000)
        )
        rms = (np.mean(d.reshape(-1, 480) ** 2, axis=1)) ** 0.5
        r = rms - np.r_[rms[0], rms[:-1]]
        t = round((np.argmax(r) - 22) * 5, 2)
        peaks[str(hit)] = float(t)
    print("attacks (ms)", peaks, flush=True)
    safety = peak(22.42, 22.98)
    assert safety < 0.001
    frames = [
        0,
        33,
        126,
        194,
        228,
        266,
        272,
        288,
        323,
        330,
        352,
        418,
        480,
        530,
        567,
        590,
        626,
        660,
        677,
        690,
        698,
        725,
        793,
        857,
        899,
    ]
    samples = []
    cap = cv2.VideoCapture(str(f))
    brightness = []
    for i in range(900):
        assert cap.grab()
        if i in frames:
            im = cap.retrieve()[1]
            samples.append(cv2.resize(im, (352, 198), interpolation=cv2.INTER_AREA))
            brightness.append([i, round(float(np.mean(samples[-1])), 2)])
    assert not cap.grab()
    cap.release()
    cv2.imwrite(
        str(result_dir / "storyboard.jpg"),
        np.vstack([np.hstack(samples[j : j + 5]) for j in range(0, 25, 5)]),
    )
    qc = dict(
        file=f.name,
        bytes=f.stat().st_size,
        sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
        pixels=[w, h],
        frames=900,
        seconds=30,
        av_start_s=[float(x["start_time"]) for x in [v, a]],
        sample_rate=48000,
        channels=2,
        decode=True,
        lufs=lufs,
        true_peak_dbtp=tp,
        estimated_sharp_attack_difference_ms=peaks,
        silence_22_42_to_22_98_peak=safety,
        brightness=brightness,
        left_right_correlation=float(np.corrcoef(pcm.T)[0, 1]),
    )
    (result_dir / "verification.json").write_text(json.dumps(qc, indent=2), encoding="utf8")
    print("verified", f.name, qc["bytes"])


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
