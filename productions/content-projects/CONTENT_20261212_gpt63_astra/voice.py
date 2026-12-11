from register import D, O
import hashlib, requests, json, sys, io, wave, time

sys.path.insert(0, str(D.parents[2]))
from tools.studio.editorial_captions import speech_text

voices = {"m": (10000, 1.145, 1.075), "f": (10005, 1.12, 1.08)}


def lines():
    result = {}
    for row in (D / "dialogue.txt").read_text().splitlines():
        if row.startswith("#"):
            current = result[row[2:]] = []
            continue
        left, _, read = row.partition(" / ")
        key, speaker, *display = left.split(" ", 2)
        info = dict(
            id=key,
            speaker=speaker,
            text=display[0].replace("|", "\n") if display else "",
            speech=speech_text("", read),
        )
        if speaker in voices:
            v, spd, inton = voices[speaker]
            identity = json.dumps([read, v, spd, inton, "Nemo-0.26.0"], ensure_ascii=False)
            info["file"] = key + "-" + hashlib.sha256(identity.encode()).hexdigest()[:10]
        current.append(info)
    return result


if __name__ == "__main__":
    base = "http://127.0.0.1:50121/"
    assert requests.get(base + "version").json() == "0.26.0"
    for kind, blocks in lines().items():
        duration = 0
        for row in blocks:
            if row["speaker"] == "-":
                continue
            path = O / "voice" / row["file"]
            fn = path.with_suffix(".wav")
            if not fn.exists():
                v, spd, inton = voices[row["speaker"]]
                q = requests.post(
                    base + "audio_query", params={"text": row["speech"], "speaker": v}, timeout=30
                ).json()
                q.update(
                    speedScale=spd,
                    intonationScale=inton,
                    prePhonemeLength=0.065,
                    postPhonemeLength=0.10,
                    outputSamplingRate=24000,
                    pauseLengthScale=0.8,
                )
                path.with_suffix(".json").write_text(json.dumps(q, ensure_ascii=False, indent=1))
                t = time.time()
                r = requests.post(base + "synthesis", params={"speaker": v}, json=q, timeout=100)
                r.raise_for_status()
                with wave.open(io.BytesIO(r.content), "rb") as w:
                    assert w.getframerate() == 24000 and w.getnframes() > 3000
                fn.write_bytes(r.content)
                print(row["id"], round(time.time() - t, 2), q["kana"], flush=True)
            with wave.open(str(fn), "rb") as w:
                duration += w.getnframes() / 24000
        print(kind, round(duration, 3), flush=True)
