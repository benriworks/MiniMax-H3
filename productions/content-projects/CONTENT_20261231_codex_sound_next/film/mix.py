"""Frame-accurate edit of six local Sound WAV files. No sound generation."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
SR = 48000
FPS = 30
TOTAL = 1002
PER_FRAME = SR // FPS
ENTRY = 588
EXIT = 858
CUES = json.loads((HERE.parent / 'sound/cues-v001.json').read_text(encoding='utf8'))['files']
CUTS = [
    # id, source, first audible frame or exact sample / 1600, gain, after attack, fade-out
    ('A', 'camera', 18, 10.0, 1.05, .12),
    ('B', 'game', 90, 3.5, .76, .12),
    ('C', 'launch', 162, 2.0, 1.82, .33),
    ('lock_solo', 'lock', 333, 6.0, .93, .12),
    ('charge_solo', 'charge', 405, 1.3, 2.42, .12),
    ('launch_solo', 'launch', 495, 2.0, 2.97, .43),
    ('lock_mix', 'lock', 633, 6.0, .93, .12),
    ('charge_mix', 'charge', 654 + 11632 / PER_FRAME, 2.0, 2.48, .13),
    ('launch_mix', 'launch', 708, 3.0, 5.0, .43),
    ('D', 'cat', 906, 12.0, 1.59, .12)
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_float(path, data):
    assert np.max(np.abs(data)) < .90
    wavfile.write(path, SR, np.rint(data*32768).astype(np.int16))


def mix(media, edition):
    output = media / 'Renders' / edition
    output.mkdir(parents=True, exist_ok=True)
    for filename in ['mix.wav', 'events.json', 'lock-stem.wav', 'charge-stem.wav', 'launch-stem.wav']:
        if (output / filename).exists():
            raise FileExistsError(output / filename)
    soundtrack = np.zeros((TOTAL * PER_FRAME, 2))
    layers = np.zeros(((EXIT-ENTRY) * PER_FRAME, 2))
    cues = []
    plan = list(CUTS)
    if edition != 'v001':
        plan[3:3] = [
            ('A_reprise', 'camera', 237, 10.0, 1.05, .12),
            ('B_reprise', 'game', 285, 3.5, .76, .12),
        ]
    for key, kind, f, gain, seconds, fade in plan:
        path = media / 'Audio/v001' / f'{kind}.wav'
        cue = CUES[path.name]
        assert sha(path) == cue['sha256']
        sr, x = wavfile.read(path)
        assert sr == SR and x.dtype == np.int16 and x.shape[1] == 2
        attack = cue['onset_sample']
        destination = round(f*PER_FRAME)
        source = max(0, attack - round(.10 * SR)) if kind != 'charge' else 0
        stop = min(len(x), attack + round(seconds*SR))
        y = x[source:stop].astype(float)/32768 * 10**(gain/20)
        fade_in = min(attack-source, 144)
        fade_out = round(fade*SR)
        y[:fade_in] *= np.linspace(0,1,fade_in)[:,None]
        y[-fade_out:] *= np.linspace(1,0,fade_out)[:,None]
        limit = kind in {'camera', 'lock'}
        if limit:
            # Only round the very short metallic peaks, keeping stereo intact.
            m = np.max(abs(y), axis=1)
            above = m > .49
            y[above] *= ((.49+.245*np.tanh((m[above]-.49)/.245))/m[above])[:,None]
        start = destination - attack + source
        end = start + len(y)
        assert start >= 0 and end <= len(soundtrack)
        soundtrack[start:end] += y
        rec = dict(id=key, sound=kind, sha256=cue['sha256'], source_sample=source,
                   source_stop_exclusive=stop, source_attack_sample=attack,
                   start_sample=start, stop_exclusive=end, attack_sample=destination,
                   attack_frame=f, at_s=destination/SR, start_s=start/SR, gain_db=gain,
                   stereo_soft_knee=limit, fade_in_samples=fade_in, fade_out_samples=fade_out)
        if key.endswith('_mix'):
            layer = np.zeros_like(layers)
            layer[start-ENTRY*PER_FRAME:end-ENTRY*PER_FRAME] = y
            layers += layer
            file = output / f'{kind}-stem.wav'
            write_float(file, layer)
            rec.update(stem_file=file.name, stem_sha256=sha(file))
        cues.append(rec)
    assert np.array_equal(layers,soundtrack[ENTRY*PER_FRAME:EXIT*PER_FRAME])
    write_float(output/'mix.wav',soundtrack)
    info = dict(edition=edition, frame_rate=FPS, frame_count=TOTAL, sample_rate=SR, stereo=True,
                stem_start_s=ENTRY/FPS, stem_end_s=EXIT/FPS, master_gain_db=0,
                mix_sha256=sha(output/'mix.wav'), peak_dbfs=20*np.log10(abs(soundtrack).max()),
                events=cues)
    (output/'events.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')
    print(output, info['peak_dbfs'])


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('media',type=Path)
    p.add_argument('edition')
    args = p.parse_args()
    mix(args.media,args.edition)
