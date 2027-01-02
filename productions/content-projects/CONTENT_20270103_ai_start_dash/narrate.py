"""Record one approved Japanese conversation via the same Studio voices as AI2027."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from tools.studio import dialogue_narration as tts

BASE = Path("E:/CodexMedia/Projects/AIStartDash/Audio/v001/voice")
tts.ROOT = tts.pcm.ROOT = BASE


def record():
    lines = json.loads((HERE / "lines.json").read_bytes())
    plan = dict(model=tts.pcm.MODEL, profile="conversational_v3",
                maximum_requests=len(lines), voices=tts.VOICES, lines=lines)
    BASE.mkdir(exist_ok=True)
    frozen = BASE / "plan.json"
    if not frozen.exists():
        with frozen.open("x", encoding="utf-8") as f:
            json.dump(plan, f, ensure_ascii=False, indent=2)
    if plan != json.loads(frozen.read_bytes()):
        raise ValueError("Frozen conversation has changed")
    last = 0
    for index, row in enumerate(lines):
        if row["id"] != f"{index:02}":
            raise ValueError("Check conversation order")
        out = BASE / "outputs" / row["id"]
        if not out.exists():
            time.sleep(max(0, 22.3 + last - time.monotonic()))
            last = time.monotonic()
        result = tts.synthesize(out, row["reading"], row["speaker"], profile=plan["profile"])
        print(row["id"], result["voice"], round(result["seconds"], 3), flush=True)


if __name__ == "__main__":
    record()
