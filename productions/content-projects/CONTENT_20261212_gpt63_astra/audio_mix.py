"""24 fps masters. PCM first, with a 24 kHz sample clock for action."""

import subprocess, math, sys, json
import numpy as np
from scipy.signal import butter, sosfilt
from voice import O, D, lines
from tools.studio.music_mix import default_bgm_bed
from tools.studio.longform_audio import music, music_bright, read_voice, write_pcm
from tools.studio.editorial_captions import phrase_lines, PROTECTED
from pathlib import Path

FPS = 24
SR = 24000
T = SR // FPS


def release(kind):
    return O / "release/v01" / kind


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def stamp(t):
    v = round(t * 1000)
    return f"{v//3600000:02}:{v//60000%60:02}:{v//1000%60:02},{v%1000:03}"


def plan(kind):
    short = kind == "short"
    seq = lines()[kind]
    cursor = 0
    for r in seq:
        key = r["id"]
        r["start"] = cursor
        if key in ("play", "demo"):
            n = 54 if key == "play" else 144
            r.update(lead=0, samples=0)
        else:
            size = 60 if short else 48
            keep = PROTECTED + (
                "GPT-6.3 Astra",
                "OpenAI",
                "1.4秒",
                "0.68秒",
                "0.72秒",
                "Responses API",
                "50％",
                "1.337秒",
                "2.737秒",
                "24時間",
                "11.2ポイント",
                "100万トークン",
                "78.5％",
                "67.3％",
            )
            t = phrase_lines(r["text"], 862 if short else 1640, size, protected=keep)
            assert t == r["text"].split("\n") and len(t) <= 2, (key, t)
            w = read_voice(O / "voice" / (r["file"] + ".wav"))
            lead = 3 if short else 4
            if key == "serve":
                lead = 8
            tail = 6 if short else 9
            if r["speaker"] == "m" and "？" in r["text"]:
                tail = 4 if short else 5
            if key in (
                "diff",
                "diff2",
                "elapsed",
                "elapsed2",
                "net",
                "above",
                "replay",
                "ask",
                "ask2",
                "list",
                "rates",
                "calc",
                "score",
                "score2",
                "guard",
                "notice",
                "triple",
                "done",
                "where",
                "source",
                "beats",
            ):
                tail += 6
            if key in ("stail", "out"):
                tail += 31 if short else 51
            n = lead + math.ceil(len(w) / T) + tail
            r.update(lead=lead, samples=len(w))
        cursor += n
        r.update(n=n, end=cursor)
    return seq, cursor


def effect(typ):
    rng = np.random.default_rng(3138)
    t = np.arange(SR * 2) / SR

    def tone(f, env, k=1):
        return np.sin(np.pi * 2 * f * t) * np.exp(-env * t) * k

    if typ == "bell":

        def bell(freq):
            return (
                0.65 * tone(freq, 4)
                + 0.21 * tone(freq * 2.001, 5)
                + 0.09 * tone(3.02 * freq, 7)
                + 0.12 * tone(freq * 1.002, 3)
            ) * np.minimum(t * 160, 1)

        return (bell(830.61) + np.roll(bell(1244.51), 3600)) * 0.26
    if typ == "woosh":
        a = sosfilt(
            butter(2, [320, 4400], fs=SR, btype="bandpass", output="sos"), rng.normal(0, 1, len(t))
        )
        return a * np.exp(-(((t - 0.16) / 0.11) ** 2)) * 0.047
    if typ == "tick":
        return 0.084 * (tone(1120, 98) + tone(720, 58))
    # The serve, rebound and return share the three official marker offsets.
    hit = typ in ("serve", "return")
    f = {"serve": 185, "bounce": 116, "return": 213}[typ]
    a = sosfilt(
        butter(2, [350, 6400 if hit else 1250], fs=SR, btype="bandpass", output="sos"),
        rng.normal(0, 1, len(t)),
    )
    main = np.sin(2 * np.pi * (f * t + 1.7 * (1 - np.exp(-t * 85)))) * np.exp(-t * 43)
    a = 0.4 * main + (0.32 if hit else 0.13) * a * np.exp(-t * 89) + tone(444 if hit else 334, 59, 0.20)
    if hit:
        a += tone(684, 34, 0.11) + tone(1320, 83, 0.12) + tone(861, 65, 0.115)
    a = a * np.minimum(t * 2000, 1)
    return 0.68 * (a + np.roll(a, 1400) * 0.10 + np.roll(a, 2940) * 0.07 + np.roll(a, 4220) * 0.04)


def append(dst, x, t, pan=0, vol=1.0):
    a = round(t * SR)
    b = min(a + len(x), len(dst))
    dst[a:b] += vol * x[: b - a, None] * np.array([1 - pan, 1 + pan])


def test_audio():
    a = np.zeros((SR * 6, 2), np.float32)
    append(a, effect("bell"), 2)
    return a


def meter(f):
    z = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-hide_banner",
            "-i",
            str(f),
            "-vn",
            "-af",
            "loudnorm=I=-16:TP=-1.8:LRA=8:print_format=json",
            "-f",
            "null",
            "-",
        ],
        stderr=subprocess.PIPE,
        encoding="utf8",
        check=True,
    ).stderr
    return json.loads(z[z.rindex("{") : z.rindex("}") + 1])


def mix(kind):
    seq, n = plan(kind)
    dr = release(kind)
    s = O / "stems"
    save(dr / "timeline.json", seq)
    vocals = np.zeros(n * T, dtype=np.float32)
    fx = np.zeros((n * T, 2), np.float32)
    captions = []
    spans = []
    cues = []
    for r in seq:
        key = r["id"]
        start = r["start"] / FPS
        end = r["end"] / FPS
        if key == "play":
            for sec, typ, pan in [
                (0.34, "serve", -0.24),
                (1.02, "bounce", 0.03),
                (1.74, "return", 0.24),
            ]:
                append(fx, effect(typ), start + sec, pan, 0.77)
                cues.append([key, typ, start + sec])
        elif key == "demo":
            fx[r["start"] * T : r["end"] * T] = test_audio()
            cues.append([key, "bell", start + 2])
        else:
            w = read_voice(O / "voice" / (r["file"] + ".wav"))
            # Level each recorded line using its active 20-ms intervals.
            power = np.mean(w[: len(w) // 480 * 480].reshape(-1, 480) ** 2, axis=1)
            gain = 0.127 / np.sqrt(power[power > power.max() * 0.004].mean())
            x = w * gain
            x = np.where(
                np.abs(x) < 0.5, x, np.sign(x) * (0.5 + 0.26 * np.tanh((np.abs(x) - 0.5) / 0.26))
            )
            a = (r["start"] + r["lead"]) * T
            vocals[a : a + len(w)] = x
            spans.append((a / SR, (a + len(w)) / SR))
            captions.append(
                f'{len(captions)+1}\n{stamp(start)} --> {stamp(min(end,spans[-1][1]+.4))}\n{r["text"]}\n'
            )
            if key in ("net", "front", "persist", "plans", "guy", "drop", "back"):
                append(fx, effect("woosh"), start, 0, 0.66)
            if key in ("diff", "diff2", "elapsed", "elapsed2", "score2", "triple", "done", "calc"):
                append(fx, effect("tick"), start + 0.24)
            if key == "replay":
                append(fx, effect("bell"), start + 1, 0, 0.60)
            if key == "serve":
                append(fx, effect("serve"), 0.052, -0.05, 0.75)
    (dr / "captions.srt").write_text("\n".join(captions))
    length = n / FPS
    save(dr / "audio.json", dict(profile="explanation_v1", sr=SR, speech=spans, cues=cues))
    bed = (music_bright if kind == "short" else music)(length, fade_in_seconds=0, fade_out_seconds=0)
    # Merge short gaps to avoid music pumping between speakers.
    groups = []
    for a, b in spans:
        if groups and a - groups[-1][1] < 1.6:
            groups[-1][1] = b
        else:
            groups.append([a, b])
    groups[0][0] = 0
    bed = default_bgm_bed(bed, length, groups)
    # Leave only the test sounds in the listening windows.
    for r in seq:
        if r["id"] in ("demo", "play"):
            a = r["start"] * T
            b = r["end"] * T
            bed[a:b] = 0
            u = min(SR // 2, a)
            v = min(SR // 2, len(bed) - b)
            bed[a - u : a] *= np.linspace(1, 0, u)[:, None]
            bed[b : b + v] *= np.linspace(0, 1, v)[:, None]
    bed *= 0.82
    for name, x in [("narration", vocals), ("music", bed), ("fx", fx)]:
        write_pcm(s / (kind + "-" + name + ".wav"), x)
    mixfile = s / (kind + "-mix.wav")
    write_pcm(mixfile, bed + fx + vocals[:, None])
    l = meter(mixfile)
    gain = -16 - float(l["input_i"])
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(mixfile),
            "-af",
            f"volume={gain:.3f}dB,alimiter=limit=0.76:attack=5:release=55:level=0:latency=1,aresample=48000",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(dr / "mix.m4a"),
        ],
        check=True,
    )
    print(kind, n, length, meter(dr / "mix.m4a"), flush=True)


if __name__ == "__main__":
    write_pcm(O / "stems/test.wav", test_audio())
    for k in sys.argv[1:]:
        mix(k)
