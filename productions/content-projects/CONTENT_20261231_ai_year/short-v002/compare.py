"""Re-time the existing portrait cut with sample-exact, unaccelerated speech."""
from pathlib import Path
import argparse
import shutil
import sys
import wave

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / 'short-v001'
sys.path.insert(0, str(ORIGINAL))
import sequence as seq
import numpy as np

# Capture the immutable source paths before loading the renderer. Its worker
# processes import the same module, so every output is in the new edition.
old = seq.load(ORIGINAL / 'edit.json')
original_files = {r['path']: r for r in seq.load(ORIGINAL / 'inputs.json')['records']}
original_exports = seq.EXP
original_audio = seq.AUD
recordings = [seq.folder(i) for i in range(len(old['turns']))]
old_name = seq.NAME
seq.HERE = HERE
seq.NAME = 'AI-2026-Short-v002'
seq.V = 'short-v002'
seq.SPEED = 1.0
seq.FR, seq.EXP, seq.REN, seq.AUD, seq.SRC = [
    seq.HOME / d / seq.V for d in ('Frames','Exports','Renders','Audio','Source')]
inputs = []
cuts = []


def prove(path, label=None):
    name = label or path.relative_to(seq.HOME).as_posix()
    item = dict(path=name, **seq.digest(path))
    assert item == original_files[name], name
    inputs.append(item)


def natural_audio(i):
    folder = recordings[i]
    take = folder.name
    assert Path(old['turns'][i]['voice_path']).stem == take
    proof = seq.load(folder / 'verified.json')
    assert proof['speaker'] == seq.rows[i]['speaker']
    assert seq.rows[i]['reading'] in (folder / 'request.json').read_text(encoding='utf8')
    for item in proof['files']:
        f = original_audio / item['path']
        prove(f)
        assert item['sha256'].lower() == inputs[-1]['sha256']

    # Apply the v001 edge silence rules to the original, not the 1.2x render.
    # Copy the retained 16-bit samples directly, without atempo or resampling.
    source = folder / 'voice.wav'
    samples = seq.read_voice(source)
    rate = seq.SR
    assert abs(len(samples) / rate - proof['seconds']) < .00001
    voiced = np.flatnonzero(np.abs(samples) > .0035)
    start = int(min(round(.110 * rate), max(0, voiced[0] - round(.055 * rate))))
    stop = int(max(len(samples) - round(.110 * rate),
                   min(len(samples), voiced[-1] + round(.080 * rate))))
    path = seq.AUD / 'clean' / (take + '.wav')
    path.parent.mkdir(exist_ok=True)
    with wave.open(str(source), 'rb') as raw:
        assert (raw.getnchannels(), raw.getsampwidth(), raw.getframerate()) == (1, 2, rate)
        raw.setpos(start)
        pcm = raw.readframes(stop - start)
    if not path.exists():
        with wave.open(str(path), 'wb') as w:
            w.setparams((1, 2, rate, 0, 'NONE', 'not compressed'))
            w.writeframes(pcm)
    with wave.open(str(path), 'rb') as w:
        assert w.getframerate() == rate and w.readframes(w.getnframes()) == pcm
    clipped = seq.read_voice(path)
    assert np.array_equal(samples[start:stop], clipped)
    cuts.append(dict(take=take, voice=proof['voice'], source_samples=len(samples),
                     start_sample=start, stop_exclusive=stop, pcm_equal=True))
    return path, clipped


seq.audio = natural_audio
import encode
import check


def strip(plan):
    return [(r['scene'], r['speaker'], r['cut'] - r['first'],
             [c['text'] for c in r['captions']]) for r in plan['turns']]


def prepare():
    if (HERE / 'edit.json').exists():
        raise FileExistsError('Existing master. Use a new render folder with --replay.')
    for f in ['art.py','check.py','edit.json','encode.py','sequence.py',
              'lines.json','retakes.json','retakes5.json']:
        prove(ORIGINAL / f, 'short/' + f)
    for key in original_files:
        if key.startswith('Source/v001/quotes/'):
            prove(seq.HOME / key)
        elif key.startswith('year/'):
            prove(HERE.parent / key[5:], key)
        elif key.startswith('repo/'):
            prove(HERE.parents[3] / key[5:], key)
        elif key.startswith('Exports/short-v001/'):
            prove(seq.HOME / key)
    seq.finish()
    current = seq.load(HERE / 'edit.json')
    assert len(cuts) == len(current['turns']) == 14
    assert strip(old) == strip(current)
    for k in ['sha256','gain_profile','clip_end_seconds','crossfade_seconds','input_gain_db']:
        assert old['music'][k] == current['music'][k]
    for s in ['-thumbnail.jpg','-title.txt','-description.txt']:
        target = seq.EXP / (seq.NAME + s)
        src = original_exports / (old_name + s)
        with target.open('xb') as dst:
            dst.write(src.read_bytes())
        assert seq.digest(target) == seq.digest(src)
    copy = (ORIGINAL / 'YOUTUBE_JA.md').read_text(encoding='utf8')
    copy = copy.replace('ショート v001', 'ショート v002（等倍）')
    copy = copy.replace('short-v001/AI-2026-Short-v001','short-v002/AI-2026-Short-v002')
    (HERE/'YOUTUBE_JA.md').write_text(copy, encoding='utf8')
    seq.save(seq.SRC/'source-audit.json', dict(inputs=inputs, cuts=cuts))
    for r in current['turns']:
        print(r['idx'], round(r['start'], 2), round(r['end'], 2), flush=True)


def deliver():
    src = seq.REN / 'a'
    name = seq.NAME + '.mp4'
    qc = seq.load(src / 'qc.json')
    assert qc['subtitles'] == 23 and qc['transitions'] == 11
    for p, dest in [(src/name, seq.EXP/name),(src/'qc.json', HERE/'qc.json')]:
        with p.open('rb') as reader, dest.open('xb') as writer:
            shutil.copyfileobj(reader,writer)
        assert seq.digest(p) == seq.digest(dest)
    assert qc['media'] == seq.digest(seq.EXP / name)
    for p in original_exports.glob(old_name+'*'):
        prove(p)
    record = seq.load(seq.SRC/'source-audit.json')
    record.update(base='16b610936fcfb2731d4fc08cc0b6231b87bc4d52',
                  original='short-v001', playback_rate=1.0, source_rate=seq.SR,
                  new_api_requests=0, unchanged_previous_exports=True,
                  same_scene_order_speakers_caption_text_and_transition_lengths=True,
                  script=seq.digest(Path(__file__)))
    record['outputs'] = [dict(path=p.relative_to(seq.HOME).as_posix(), **seq.digest(p))
                         for d in [seq.EXP,seq.AUD/'clean',seq.AUD/'master'] for p in sorted(d.iterdir())]
    seq.save(HERE/'inputs.json',record)
    print('verified', qc['media'])


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--replay')
    args = cli.parse_args()
    if not args.replay:
        prepare()
    version = args.replay or 'a'
    if not version.isalnum():
        raise ValueError(version)
    encode.encode(version)
    check.check_movie(version)
    if not args.replay:
        deliver()
