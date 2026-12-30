"""Year review mix, adapted from the Skydive Paint v02 dialogue mix."""
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess

import numpy as np

from tools.studio.longform_audio import SR, read_voice, write_pcm
from tools.studio.music_mix import DEFAULT_BGM_PROFILE, default_bgm_bed


MUSIC_SHA256 = "c665e20b826b5a13a9ea26500cf8a68cd0dbd81b2a7126a38d1409a31c4b7abf"
CLIP_SECONDS = 80.0
CROSSFADE_SECONDS = 1.6
JOIN_SECONDS = 5.1
# Leave additional peak headroom for the final AAC encode.
LOUDNORM = "loudnorm=I=-15.5:TP=-2.3:LRA=8"


def ffmpeg(*args):
    return subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostdin", *args], capture_output=True, check=True
    )


def loudness(path):
    """Return FFmpeg loudnorm's original JSON fields for a WAV or the final video."""
    result = ffmpeg(
        "-i", str(path), "-vn", "-af", f"{LOUDNORM}:print_format=json", "-f", "null", "-"
    )
    return json.loads(re.findall(rb'\{\s*"input_i".*?\}', result.stderr, re.S)[-1])


def normalize(source, target):
    measurement = loudness(source)
    measured = ":".join(
        f"measured_{key}={measurement['input_' + key]}" for key in ("i", "tp", "lra", "thresh")
    )
    af = f"{LOUDNORM}:{measured}:offset={measurement['target_offset']}:linear=true"
    ffmpeg(
        "-v", "error", "-n", "-i", str(source), "-af", af, "-ar", "48000",
        "-c:a", "pcm_s16le", str(target)
    )


def music_track(path, length):
    decoded = ffmpeg(
        "-v", "error", "-i", str(path), "-t", str(CLIP_SECONDS),
        "-ar", str(SR), "-ac", "2", "-f", "f32le", "pipe:1"
    )
    pcm = np.frombuffer(decoded.stdout, dtype="<f4").reshape(-1, 2)
    overlap = round(CROSSFADE_SECONDS * SR)
    if len(pcm) <= 2 * overlap:
        raise ValueError("Music clip too short for the selected crossfade")
    music = np.empty((length, 2), dtype=np.float32)
    cursor = min(length, len(pcm))
    music[:cursor] = pcm[:cursor]
    blend = np.linspace(0, 1, overlap, dtype=np.float32)[:, None]
    repeats = 0
    while cursor < length:
        left = cursor - overlap
        count = min(len(pcm), length - left)
        music[left:cursor] *= 1 - blend
        music[left:cursor] += pcm[:overlap] * blend
        music[cursor:left + count] = pcm[overlap:count]
        cursor = left + count
        repeats += 1
    return music, repeats


def mix(turns, seconds, output_dir):
    """Keep the original 24 kHz dialogue timing and export a stereo 48 kHz master."""
    if DEFAULT_BGM_PROFILE["id"] != "explanation_v1":
        raise ValueError("This edition requires explanation_v1")
    if not math.isfinite(seconds) or seconds <= 0 or not turns:
        raise ValueError("A positive timeline and recorded dialogue are required")
    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "mix.wav"
    premaster = folder / "mix-premaster.wav"
    for output in (target, premaster, folder / "speech.wav", folder / "bed.wav"):
        if output.exists():
            raise FileExistsError(output)
    path = Path(os.environ["AI_YEAR_BGM"])
    if hashlib.sha256(path.read_bytes()).hexdigest() != MUSIC_SHA256:
        raise ValueError("Local music differs from the selected inventory copy")
    source_lufs = float(loudness(path)["input_i"])
    gain_db = -29.0 - source_lufs
    length = round(seconds * SR)
    music, repeats = music_track(path, length)
    music *= 10 ** (gain_db / 20)

    speech = np.zeros(length, dtype=np.float32)
    spans = []
    previous_stop = 0
    gains_db = []
    for turn in turns:
        start, end = turn["start"], turn["end"]
        voice = Path(turn["voice_path"])
        samples = read_voice(voice)
        first = round(start * SR)
        stop = first + len(samples)
        if not 0 <= start < end <= seconds or first < previous_stop or stop > length:
            raise ValueError("Dialogue overlaps or exceeds the cut")
        previous_stop = stop
        level = float(loudness(voice)["input_i"])
        if not math.isfinite(level):
            raise ValueError("Unmeasurable voice recording")
        gain = min(4.0, 10 ** ((-18.5 - level) / 20))
        speech[first:stop] = samples * gain
        gains_db.append(20 * math.log10(gain))
        end = max(end, min(seconds, stop / SR))
        # Keep ducking through dialogue pauses so the bed does not surge between turns.
        if spans and start - spans[-1][1] < JOIN_SECONDS:
            spans[-1][1] = max(spans[-1][1], end)
        else:
            spans.append([start, end])

    bed = default_bgm_bed(music, seconds, spans, sample_rate=SR)
    for duration, floor in ((0.62, 0.0), (3.1, 0.10)):
        n = min(length, round(duration * SR))
        bed[-n:] *= np.linspace(1, floor, n, dtype=np.float32)[:, None]
    mixed = speech[:, None] + bed
    peak = float(np.max(np.abs(mixed)))
    # Apply the same headroom to the stems and their sum to avoid clipping a saved stem.
    scale = 0.96 / max(0.96, peak, float(np.max(np.abs(speech))), float(np.max(np.abs(bed))))
    write_pcm(folder / "speech.wav", speech * scale)
    write_pcm(folder / "bed.wav", bed * scale)
    write_pcm(premaster, mixed * scale)
    normalize(premaster, target)
    return target, dict(
        track="日々是好日", credit="甘茶の音楽工房", sha256=MUSIC_SHA256,
        source_lufs=source_lufs, input_gain_db=gain_db, clip_end_seconds=CLIP_SECONDS,
        crossfade_seconds=CROSSFADE_SECONDS, repeat_count=repeats,
        gain_profile=DEFAULT_BGM_PROFILE["id"], speech_blocks_joined_under_seconds=JOIN_SECONDS,
        speech_blocks=spans, voice_gain_db=gains_db, peak_before_mix_normalization=peak,
        premaster_scale=scale, normalization=LOUDNORM, master_loudness=loudness(target),
    )
