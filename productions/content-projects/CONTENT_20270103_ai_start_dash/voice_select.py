"""Audit frozen inputs and losslessly select the 15 approved-script lines. Offline only."""
import hashlib
import io
import wave
from narrate import BASE, HERE, tts, json

# Seconds in original pickup sessions. Drop their closing guard sentence.
CUTS = {
    "05": ("take-f", 0, 4.21), "06": ("take-m", 0.21, 3.26),
    "07": ("take-f", 4.79, 7.36), "08": ("take-m", 6.85, 10.29),
    "09": ("take-m", 11.72, 12.64), "12": ("take-f", 8.02, 8.65),
    "13": ("take-m", 14.44, 16.39), "14": ("take-f", 9.25, 11.17),
}


def save_once(path, data):
    if not path.exists():
        with path.open("xb") as fp:
            fp.write(data)
    if path.read_bytes() != data:
        raise ValueError(f"Changed output at {path}")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def proof_for(take, speaker, text, profile):
    folder = BASE / "outputs" / take
    proof = json.loads((folder / "verified.json").read_bytes())
    for rec in proof["files"]:
        data = (BASE / rec["path"]).read_bytes()
        if sha(data) != rec["sha256"].lower() or len(data) != rec["bytes"]:
            raise ValueError("Unverified source " + take)
    if (proof["speaker"] != speaker or proof["voice"] != tts.VOICES[speaker]
            or proof["model"] != tts.pcm.MODEL
            or json.loads((folder / "request.json").read_bytes()) != tts.payload(text, speaker, profile)):
        raise ValueError("Unexpected voice or transcript " + take)
    return proof


def select(revision):
    rows = json.loads((HERE / "lines.json").read_bytes())
    pickups = json.loads((HERE / "retakes.json").read_bytes())
    plan = json.loads((BASE / "plan.json").read_bytes())
    if plan["lines"] != rows:
        raise ValueError("Audio plan changed")
    receipts = {r["id"]: proof_for(r["id"], r["speaker"], r["reading"], plan["profile"]) for r in rows}
    cuts = dict(CUTS)
    if revision == 2:
        cuts.update({"00": ("open-m", 0.0, 3.23), "01": ("open-f", 0.0, 1.0),
                     "12": ("open-f", 1.72, 2.49)})
    for name, group in pickups.items():
        if revision == 1 and name.startswith("open-"):
            continue
        speaker, = {rows[int(key)]["speaker"] for key in group}
        text = "\n\n".join(group.values()) + "\n\nそれじゃあ、また明日ね。"
        receipts[name] = proof_for(name, speaker, text, "quoted_dialogue_v2")
    target = BASE / ("selected02" if revision == 2 else "selected")
    target.mkdir(exist_ok=True)
    clips = []
    for row in rows:
        idx = row["id"]
        take, start, end = cuts.get(idx, (idx, 0, receipts[idx]["seconds"]))
        reading = pickups[take][idx] if take != idx else row["reading"]
        if take == "open-f" and idx == "12":
            reading = reading.split("　")[0]
        src = BASE / "outputs" / take / "voice.wav"
        data = src.read_bytes()
        original_sha = sha(data)
        a, b = round(start * 24000), round(end * 24000)
        with wave.open(io.BytesIO(data)) as source:
            if (source.getparams()[:3] != (1, 2, 24000)
                    or not 0 <= a < b <= source.getnframes()
                    or source.getnframes() != round(receipts[take]["seconds"] * 24000)):
                raise ValueError("Incorrect WAV or timing " + take)
            source.setpos(a)
            pcm = source.readframes(b - a)
            if take in pickups:
                output = io.BytesIO()
                with wave.open(output, "w") as clip:
                    clip.setparams(source.getparams())
                    clip.writeframes(pcm)
                data = output.getvalue()
        name = idx + ".wav"
        save_once(target / name, data)
        with wave.open(str(target / name)) as out:
            if out.readframes(out.getnframes()) != pcm:
                raise ValueError("PCM mismatch " + idx)
        clips.append(dict(id=idx, file=name, speaker=row["speaker"], voice=receipts[take]["voice"],
                          reading=reading, take=take, source_sha256=original_sha, sample_range=[a,b],
                          bytes=len(data), seconds=(b-a)/24000, sha256=sha(data)))
        print(idx, name, round((b-a)/24000, 3), take)
    meta = dict(model=tts.pcm.MODEL, submitted=len(receipts), sample_rate=24000, channels=1, bits=16,
                total_tokens=sum(proof["usage"]["totalTokenCount"] for proof in receipts.values()),
                seconds=sum(row["seconds"] for row in clips), clips=clips)
    save_once(target / "manifest.json", (json.dumps(meta, ensure_ascii=False, indent=2) + "\n").encode())
    print(meta["total_tokens"], meta["seconds"])


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--revision", type=int, choices=(1, 2), default=2)
    select(parser.parse_args().revision)
