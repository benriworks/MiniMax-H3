"""Edit the seven local WAV effects. All sounds are delivered by Sound."""

from pathlib import Path
import numpy as np
import json, sys
from scipy.io import wavfile
from scipy.signal import resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d

H = Path(__file__).resolve().parent
O = H.parents[2] / "outputs" / "content-projects" / H.name
P = O / "_private"
SR = 48000


def mix(version):
    master = np.zeros((30 * SR, 2), np.float64)
    cues = []

    def clip(key, place, mark, peak, *, speed=100, pans=(0, 0), reverse=False, until=None, fade=0.12):
        rate, src = wavfile.read(P / (key + ".wav"))
        assert rate == SR and src.dtype == np.int16 and src.shape[1] == 2
        a = src.astype(float)
        if speed != 100:
            a = resample_poly(a, 100, speed, axis=0)
        reference = round(mark * SR * 100 / speed)
        if reverse:
            a = a[::-1].copy()
            reference = len(a) - 1 - reference
        i = round(place * SR) - reference
        stop = round(SR * until) if until else len(master)
        start = max(0, i)
        a = a[start - i : stop - i].copy()
        span = len(a)
        t = np.linspace(0, 1, span)
        a *= 10 ** (peak / 20) / abs(a).max()
        pan = np.interp(t, [0, 0.73, 1], [*pans, pans[1]])
        a[:, 0] *= 1 - np.maximum(0, pan)
        a[:, 1] *= 1 + np.minimum(0, pan)
        attack = 240 if i >= 0 else min(18000, span // 6)
        a[:attack] *= np.linspace(0, 1, attack)[:, None]
        n = min(round(SR * fade), span // 3)
        a[-n:] *= np.linspace(1, 0, n)[:, None]
        master[start : start + span] += a
        cues.append(
            dict(
                key=key,
                place=place,
                mark=mark,
                peak=peak,
                speed=speed,
                pans=pans,
                reverse=reverse,
                trim_start_samples=start - i,
                out_start=start,
                out_end=start + span,
                fade=fade,
            )
        )

    clip("abyss", 0, 2.0, -14, speed=83, until=22.4, fade=0.7)
    clip(
        "accelerate", 1.1, 0.2, -13, speed=141, pans=(-0.86, 0.33), reverse=True, until=1.19, fade=0.085
    )
    clip("facet", 1.10, 0.125, -7, pans=(-0.3, 0.5))
    clip("dust", 4.2, 1.85, -12, speed=134, pans=(-0.79, 0.95))
    clip("accelerate", 4.2, 0.21, -12, speed=78, pans=(-0.55, 0.88))
    clip("facet", 4.2, 0.125, -10, speed=71, pans=(0.55, -0.5))
    clip("gate", 6.5, 0.22, -8.9, speed=81)
    clip("vacuum", 9.0, 2.90, -6.4, speed=80, pans=(0.44, -0.18))
    clip("accelerate", 9.0, 0.13, -5, speed=82, pans=(0.4, -0.61))
    for i, (hit, speed, pan) in enumerate([(11, 117, -0.83), (14, 97, 0.85), (16, 79, -0.33)]):
        clip(
            "accelerate",
            hit,
            0.13,
            -9.4,
            speed=148 - i * 18,
            reverse=True,
            pans=(pan, -pan),
            until=hit + 0.14,
        )
        clip(
            "gate",
            hit,
            0.22 if version == "v01" else 0.28,
            -5.0 + i * 0.45,
            speed=speed,
            pans=(-pan * 0.27, pan * 0.28),
        )
        clip("dust", hit, 1.45, -15, speed=190 - i * 9, pans=(pan, -pan))
    clip("accelerate", 17.85, 0.12, -8.5, speed=73, pans=(0.75, -0.6), until=22.36, fade=0.68)
    clip("facet", 18.12, 0.125, -10, speed=62, pans=(0.60, -0.65), until=22.37)
    clip("dust", 20.48, 1.85, -11, speed=102, pans=(-0.82, 0.76), until=22.38)
    clip("vacuum", 22.395, 2.90, -5.8, speed=82, until=22.4, fade=0.029)
    clip("impact", 23.0, 0.165 if version == "v01" else 0.249, -2.85, fade=0.85)
    clip("gate", 23, 0.22 if version == "v01" else 0.28, -10.5, speed=72)
    clip("dust", 24.8, 1.74, -13.2, speed=76, pans=(0.54, -0.52), fade=1.1)
    clip("facet", 25.12, 0.125, -13.0, speed=91, pans=(-0.11, 0.22), fade=0.83)
    master[round(SR * 22.4) : 23 * SR] = 0
    master[23 * SR : 23 * SR + 96] *= np.linspace(0, 1, 96)[:, None]
    master[-SR:] *= np.linspace(1, 0, SR)[:, None]
    # Preserve dynamic range. Apply a linked peak ceiling only to the loudest transients.
    master *= 1.42
    env = maximum_filter1d(np.max(abs(master), axis=1), 3041)
    gain = uniform_filter1d(np.minimum(1.0, 0.765 / np.maximum(env, 0.001)), 1441)
    master *= gain[:, None]
    assert abs(master).max() < 0.79
    dst = O / version
    dst.mkdir(parents=True, exist_ok=True)
    assert not (dst / "theater.wav").exists()
    wavfile.write(dst / "theater.wav", SR, np.rint(master * 32767).astype("<i2"))
    (dst / "events.json").write_text(json.dumps(cues, indent=2), encoding="utf8")


if __name__ == "__main__":
    mix(sys.argv[1])
