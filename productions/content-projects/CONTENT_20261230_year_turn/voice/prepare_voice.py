"""Make separate mono takes from local, unaltered Sound narrations.

Timing changes use gaps between phrases or a marked crossfade inside a held vowel.
Source matching uses file hashes so private filenames never enter the public log.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export(root, plan, output):
    by_hash = {digest(p): p for p in (root / "original").glob("*.wav")}
    takes = {}
    results = {}
    for block in plan["blocks"]:
        name = block["id"]
        pieces = []
        for take, start, end, gap, trim_db in block["cuts"]:
            source = plan["origins"][take]
            path = by_hash[source["sha256"]]
            if path.stat().st_size != source["bytes"]:
                raise ValueError("Source size differs for " + name)
            rate, wave = wavfile.read(path)
            if wave.dtype != np.int16 or rate != 48000:
                raise ValueError("Expected 48 kHz PCM16 source")
            mono = wave.astype(np.float64)
            if mono.ndim == 2:
                mono = mono.mean(axis=1)
            lo, hi = round(start * rate), round(end * rate)
            if not (0 <= lo < hi <= len(mono)) or gap < 0:
                raise ValueError("Invalid interval for " + name)
            phrase = mono[lo:hi] * 10 ** (trim_db / 20)
            for edit in sorted(block.get("vowel_edits", []), reverse=True):
                origin, start_sample, skip, overlap = edit
                if origin != take or not lo <= start_sample < hi:
                    continue
                a = start_sample - lo
                b = a + skip
                blend = np.linspace(0, 1, overlap)
                bridge = phrase[a:a+overlap] * (1 - blend) + phrase[b:b+overlap] * blend
                phrase = np.concatenate([phrase[:a], bridge, phrase[b+overlap:]])
            f = min(round(rate * 0.008), len(phrase) // 2)
            fade = np.linspace(0, 1, f)
            phrase[:f] *= fade
            phrase[-f:] *= fade[::-1]
            pieces.extend((phrase, np.zeros(round(rate * gap))))
        joined = np.concatenate(pieces)
        # Short, explicitly auditioned room-noise spans only. Preserve breaths.
        for left, right in block.get("soften_gaps_s", []):
            a, b = round(left * rate), round(right * rate)
            if not 0 <= a < b <= len(joined):
                raise ValueError("Invalid pause for " + name)
            edge = min(round(0.045 * rate), (b - a) // 2)
            gain = np.full(b - a, 10 ** (-15 / 20))
            gain[:edge] = np.linspace(1, gain[0], edge)
            gain[-edge:] = gain[:edge][::-1]
            joined[a:b] *= gain
        peak = np.max(np.abs(joined))
        gain = 10 ** (-4 / 20) * 32767 / peak
        samples = np.rint(joined * gain).astype("<i2")
        if rate % 100:
            raise ValueError("Need integral 10 ms windows")
        n = rate // 100
        x = samples.astype(float) / 32768
        rms = np.sqrt(np.mean(x[:len(x) // n * n].reshape(-1, n) ** 2, axis=1))
        active = np.flatnonzero(rms >= 10 ** (-45 / 20))
        breaks = np.flatnonzero(np.diff(active) >= 20)
        spans = [[int(a) / 100, (int(b) + 1) / 100] for a, b in zip(
            active[np.r_[0, breaks + 1]], active[np.r_[breaks, len(active) - 1]]
        )]
        dest = output / (name + ".wav")
        if dest.exists():
            raise FileExistsError(dest)
        takes[name] = rate, samples, dest
        results[name] = dict(
            rate_hz=rate, samples=len(samples), seconds=round(len(samples) / rate, 6),
            gain_db=round(float(20 * np.log10(gain)), 3),
            active_10ms_rms_m45_dbfs=spans,
        )
    output.mkdir(parents=True, exist_ok=True)
    for name, (rate, samples, dest) in takes.items():
        with dest.open("xb") as stream:
            wavfile.write(stream, rate, samples)
        results[name].update(bytes=dest.stat().st_size, sha256=digest(dest))
    return results


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("root", type=Path, help="Voice folder containing original/ with matching WAV files")
    cli.add_argument("output", type=Path, help="Output folder. Existing files are protected.")
    cli.add_argument("--plan", type=Path, default=Path(__file__).with_name("takes.json"))
    args = cli.parse_args()
    data = json.loads(args.plan.read_text(encoding="utf-8"))
    print(json.dumps(export(args.root, data, args.output), ensure_ascii=False, indent=2))
