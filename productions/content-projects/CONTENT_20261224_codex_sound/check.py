"""Offline checks for the 30 fps Codex Sound short. No original audio files required."""

import argparse
import hashlib
import json
import math
import re
import subprocess
from fractions import Fraction
from pathlib import Path

import cv2
import numpy as np


def probe(path):
    result = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-of",
            "json",
            "-show_entries",
            "format=duration,format_name:stream=codec_type,codec_name,width,height,"
            "pix_fmt,avg_frame_rate,r_frame_rate,nb_frames,sample_rate,channels,start_time,duration",
            str(path),
        ]
    )
    data = json.loads(result)
    v, a = ([s for s in data["streams"] if s["codec_type"] == kind] for kind in ("video", "audio"))
    if len(v) != 1 or len(a) != 1:
        raise ValueError("Expected one video and one audio stream")
    v, a = v[0], a[0]
    duration = float(data["format"]["duration"])
    timing = {
        "audio_minus_video_s": round(float(a["duration"]) - float(v["duration"]), 6),
        "video_start_s": float(v["start_time"]),
        "audio_start_s": float(a["start_time"]),
        "frames_vs_duration_s": round(int(v["nb_frames"]) / 30 - duration, 6),
    }
    ok = (
        "mp4" in data["format"]["format_name"].split(",")
        and (v["codec_name"], v["width"], v["height"], v["pix_fmt"]) == ("h264", 1080, 1920, "yuv420p")
        and Fraction(v["avg_frame_rate"]) == Fraction(v["r_frame_rate"]) == 30
        and (a["codec_name"], int(a["sample_rate"]), a["channels"]) == ("aac", 48000, 2)
        and max(map(abs, timing.values())) <= 1 / 30
    )
    return {"format": data["format"], "video": v, "audio": a, "timing": timing, "ok": ok}


def decode(path):
    # Decode both streams from beginning to end. The audio filter only measures levels.
    p = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostdin",
            "-nostats",
            "-xerror",
            "-err_detect",
            "explode",
            "-i",
            str(path),
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-af",
            "ebur128=peak=true:framelog=verbose",
            "-f",
            "null",
            "-",
        ],
        stderr=subprocess.PIPE,
        check=True,
    )
    summary = p.stderr.decode("utf-8", "replace").rsplit("Summary:", 1)[-1]

    def value(label):
        m = re.search(r"\b" + label + r":\s*(-?[0-9.]+|-inf)\s", summary)
        if not m:
            raise ValueError("Missing ebur128 measurement for " + label)
        number = float(m[1])
        return number if math.isfinite(number) else None

    peak = value("Peak")
    return {
        "full_decode": True,
        "integrated_lufs": value("I"),
        "true_peak_dbtp": peak,
        "lra_lu": value("LRA"),
        "ok": peak is not None and peak < 0,
    }


def compare(path):
    """Compare decoded BGR content only. Titles, waveform and badges are outside the ROI."""
    captures = [cv2.VideoCapture(str(path)) for _ in range(2)]
    errors = []
    try:
        for _ in range(90):
            if not captures[1].grab():
                raise ValueError("The second A/B segment is missing")
        for _ in range(90):
            xr, yr = (cap.read() for cap in captures)
            if not (xr[0] and yr[0]):
                raise ValueError("Incomplete A/B segment")
            errors.append(float(cv2.absdiff(xr[1][360:1280], yr[1][360:1280]).mean()))
    finally:
        for cap in captures:
            cap.release()
    return {
        "starts_frame": [0, 90],
        "pairs": len(errors),
        "crop_y_half_open": [360, 1280],
        "mean_mae_8bit": round(float(np.mean(errors)), 4),
        "max_mae_8bit": round(max(errors), 4),
        "worst_pair_index": int(np.argmax(errors)),
        "mean_limit": 3,
        "per_frame_limit": 8,
        "ok": np.mean(errors).item() <= 3 and max(errors) <= 8,
    }


def onset(samples, target, layered=False):
    """Isolated attacks use a 5% local peak crossing. The FX overlaps an upward sweep."""
    rate = 48000
    start, end = round((target - 0.25) * rate), round((target + 0.30) * rate)
    if start < 0 or end > len(samples):
        raise ValueError(f"Invalid onset window at {target}s")
    window = samples[start:end]
    peak = float(np.max(np.abs(window)))
    method = "5% of local absolute peak across channels"
    if layered:
        # Locate the sharpest high-frequency energy increase over adjacent 10 ms windows.
        energy = np.mean(np.diff(window, axis=0) ** 2, axis=1)
        smooth = np.convolve(energy, np.ones(480) / 480, "valid")
        offset = int(np.argmax(smooth[480:] - smooth[:-480])) + 480
        method = "maximum 10 ms first-difference energy rise, layered impact estimate"
    else:
        offset = int(np.argmax(np.abs(window).max(axis=1) >= 0.05 * peak))
    at = (start + offset) / rate
    tolerance = 100 if layered else 1000 / 30
    return {
        "target_s": target,
        "estimated_s": round(at, 6) if peak else None,
        "error_ms": round((at - target) * 1000, 2) if peak else None,
        "local_peak": round(peak, 5),
        "method": method,
        "tolerance_ms": round(tolerance, 3),
        "ok": peak > 0.001 and abs(at - target) * 1000 <= tolerance,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("master", type=Path)
    parser.add_argument("--fx", type=float, help="time of layered impact in seconds")
    parser.add_argument("--pop", type=float, help="time of final bubble in seconds")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    path = args.master.resolve(strict=True)
    if path == args.output.resolve():
        parser.error("The report may not overwrite the video")
    with path.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    report = {
        "file": path.name,
        "bytes": path.stat().st_size,
        "sha256": digest,
        "probe": probe(path),
        "levels": decode(path),
        "comparison": compare(path),
    }
    # Decode the actual AAC track to float PCM in memory. No intermediate file is written.
    pcm = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-ac",
            "2",
            "-ar",
            "48000",
            "-f",
            "f32le",
            "-",
        ]
    )
    samples = np.frombuffer(pcm, dtype="<f4").reshape(-1, 2)
    targets = {"glass": 1.0, "steel": 4.0, "fx": args.fx, "pop": args.pop}
    report["onsets"] = {k: onset(samples, t, k == "fx") for k, t in targets.items() if t is not None}
    report["ok"] = all(
        section["ok"]
        for section in (
            report["probe"],
            report["levels"],
            report["comparison"],
            *report["onsets"].values(),
        )
    )
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({k: report[k] for k in ("ok", "levels", "comparison", "onsets")}))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
