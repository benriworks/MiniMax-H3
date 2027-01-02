"""Edit recorded takes in sample time. Supply the local Audio/v001 folder."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from tools.studio.music_mix import default_bgm_bed, DEFAULT_BGM_PROFILE

RATE = 48000
SECONDS = 43.2
N = round(SECONDS * RATE)
SOURCES = {
    "take1": "4076b5c4fab6d44072f82d6c4ca09c6f32826ec3d9b78a18ecb2a5b68011bbaa",
    "take2": "afcd14c5ad7f443de715ce0a878a5c1089004d02f64f27e688e3ebd20efb381f",
    "bed": "768817106d983bb02f1e736c7084be6ed8ea68fc2b5ac67456fc24da5ba43d59",
    "box": "9d1f30be4cfaa060a0f6923e8b541f0a7de392ab37f8a4681ccf02d0ca7d9982",
    "door": "8254f0d872e3a224d3e55b3e5007900075eb6a9df4f97daf8fe87256fdf1659d",
    "sign": "eb179243158718cc5d1ad69c715482172910e0956894267ebc07e3627db10c6d",
    "key": "8f31677670a19d7695d7c8df7d7a7b156cacad858bb56de76aa2f5439416d0ad",
}
# Input, in, out, timeline in. Half-open intervals.
VOICE = [
    ("take2", 0.040, 2.675, 0.040),
    ("take2", 2.715, 5.215, 2.715),
    ("take2", 5.315, 9.365, 5.315),
    ("take2", 10.950, 13.280, 9.590),
    ("take2", 13.400, 17.080, 13.400),
    ("take2", 17.110, 20.360, 17.110),
    ("take1", 20.330, 21.570, 20.330),
    ("take2", 21.875, 24.205, 21.875),
    ("take1", 25.295, 26.505, 24.515),
    ("take2", 26.160, 28.035, 26.160),
    ("take2", 28.090, 31.420, 28.090),
    ("take2", 31.510, 34.820, 31.510),
    ("take2", 34.865, 38.535, 34.865),
    ("take2", 38.595, 42.995, 38.595),
]
# Last field is the desired 20 ms RMS of the strongest part before overall gain.
FX = [
    ("door", 1.320, 2.455, 11.820, -24),
    ("box", 1.550, 3.080, 14.450, -28),
    ("box", 4.000, 5.545, 18.870, -27),
    ("sign", 1.450, 1.900, 22.980, -29),
    ("key", 2.600, 4.840, 32.330, -27),
]

def gain(db):
    return 10**(db/20)

def get_stems(src):
    data = {}
    for path in src.glob("*.wav"):
        sig = hashlib.sha256(path.read_bytes()).hexdigest()
        keys = [name for name, value in SOURCES.items() if sig == value]
        if not keys:
            continue
        name = keys[0]
        with wave.open(str(path), "rb") as file:
            assert (file.getframerate(), file.getnchannels(), file.getsampwidth()) == (RATE, 2, 2)
            buf = np.frombuffer(file.readframes(file.getnframes()), "<i2").reshape(-1, 2)
        x = buf.astype(np.float32) / 32768
        if name != "bed":
            fc = 65 if name.startswith("take") else 88
            x = sosfilt(butter(2, fc, "highpass", fs=RATE, output="sos"), x, axis=0)
        data[name] = x
    assert data.keys() == SOURCES.keys(), SOURCES.keys()-data.keys()
    return data

def edit(data, rows, voice):
    stem = np.zeros((N,2), dtype=np.float32)
    records, spans = [], []
    for key, lo, hi, pos, *target in rows:
        x = data[key][round(lo*RATE):round(hi*RATE)].copy()
        length = len(x)
        assert length == round((hi-lo)*RATE)
        window = RATE//50
        rms = np.sqrt(np.mean(x[:length//window*window].reshape(-1, 2*window)**2, axis=1))
        if voice:
            mask = np.flatnonzero(rms > gain(-46))
            first, last = pos + mask[0]/50, pos + (mask[-1]+1)/50
            spans.append([round(first, 4), round(last, 4)])
            volume = gain(-22.0) / np.quantile(rms[mask], .78)
        else:
            volume = gain(target[0]) / rms.max()
        # Suppress individual very short key impacts without raising the camera noise.
        x *= volume
        if not voice:
            x = .37 * np.tanh(x/.37)
        fade = min(round(RATE*(.016 if voice else .045)),length//4)
        env = np.sin(np.linspace(0, np.pi/2, fade))**2
        x[:fade] *= env[:,None]
        x[-fade:] *= env[::-1,None]
        start = round(pos*RATE)
        stem[start:start+length] += x
        records.append(dict(source=key, trim=[lo,hi], start=pos, end=round(pos+hi-lo,4),
                            gain_db=round(20*math.log10(volume), 3)))
    return stem, records, spans

def measure(pcm):
    p = subprocess.run(["ffmpeg","-hide_banner","-nostdin","-nostats","-f","s16le",
        "-ar",str(RATE),"-ac","2","-i","pipe:0","-af","loudnorm=I=-16:TP=-1.8:LRA=9:print_format=json",
        "-f","null","-"], input=pcm.tobytes(), capture_output=True, check=True)
    raw = json.loads(p.stderr[p.stderr.rindex(b"{"):p.stderr.rindex(b"}")+1])
    return {k:float(raw["input_"+k]) for k in ("i","tp","lra")}

def pcm16(x):
    assert np.isfinite(x).all()
    return np.rint(x.clip(-.9999,.9999)*32767).astype("<i2")

def compose(src, output=None, report=None):
    sources = get_stems(src)
    voice, vr, spans = edit(sources, VOICE, True)
    fx, fr, _ = edit(sources, FX, False)
    music = default_bgm_bed(sources["bed"]*.79, SECONDS, spans, sample_rate=RATE)
    raw = voice + fx + music
    pre = measure(pcm16(raw))
    correction = -16.0 - pre["i"]
    mix = raw * gain(correction)
    # Soft knee at -4.4 dBFS, upper asymptote -2.05 dBFS.
    mag = np.abs(mix)
    hot = mag>.60
    mix[hot] = np.sign(mix[hot]) * (.60+.19*np.tanh((mag[hot]-.60)/.19))
    pcm = pcm16(mix)
    result = measure(pcm)
    assert result["tp"] <= -1.5 and abs(result["i"]+16) < 1, result
    record = dict(rate=RATE, channels=2, sample_frames=N, seconds=SECONDS, sources=SOURCES,
                  narrator=vr, active_voice=spans, camera=fr, bed_profile=dict(DEFAULT_BGM_PROFILE),
                  bed_input_gain=.79, global_gain_db=round(correction, 3), pre=pre, final=result,
                  soft_knee_samples=int(hot.sum()))
    print(pre,result,record["soft_knee_samples"],spans)
    if output is not None:
        if output.exists() or (report and report.exists()):
            raise FileExistsError("Use new output paths.")
        with output.open("xb") as handle, wave.open(handle,"wb") as f:
            f.setparams((2,2,RATE,N,"NONE","not compressed"))
            f.writeframes(pcm.tobytes())
        with wave.open(str(output),"rb") as f:
            assert f.getnframes()==N and f.readframes(N)==pcm.tobytes()
        record["mix_sha256"]=hashlib.sha256(output.read_bytes()).hexdigest()
        print(record["mix_sha256"])
        if report:
            with report.open("x",encoding="utf8") as f:
                json.dump(record,f,ensure_ascii=False,indent=2)
                f.write("\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory",type=Path)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--report",type=Path)
    args=parser.parse_args()
    compose(args.directory,args.output,args.report)
