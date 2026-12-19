"""Read saved Aoede takes. Only --generate with explicit new IDs can call the TTS provider."""

from pathlib import Path
import argparse, hashlib, importlib.util, json, os, time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MEDIA = Path(os.environ.get("SKY_MEDIA_ROOT", ROOT))
OUT = MEDIA / "outputs/content-projects" / HERE.parent.name
LINES = json.loads((HERE / "lines.json").read_bytes())
ADAPTER = "productions/SHORT_20261021_dots_cloud_benefits/gemini_voice_trial.py"


def sha(p):
    with Path(p).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def voice_dir(key):
    return OUT / "voice" / LINES[key]["rev"] / key


def verified(key):
    path = voice_dir(key) / "Aoede"
    record = json.loads((path / "verified.json").read_bytes())
    assert record["voice"] == "Aoede" and record["sample_rate"] == 24000
    for f in record["files"]:
        p = path / Path(f["path"]).name
        assert sha(p) == f["sha256"].lower() and p.stat().st_size == f["bytes"], key
    req = json.loads((path / "request.json").read_bytes())
    assert req["contents"][0]["parts"][0]["text"].endswith(LINES[key]["read"])
    return path / "voice.wav", record["duration_seconds"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*", choices=None)
    parser.add_argument("--generate", action="store_true")
    args = parser.parse_args()
    if args.generate:
        if not args.names:
            parser.error("Specify new keys")
        assert sha(ROOT / ADAPTER) == sha(MEDIA / ADAPTER)
        spec = importlib.util.spec_from_file_location("adapter", MEDIA / ADAPTER)
        adapter = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(adapter)
    last = 0
    for key in args.names or LINES:
        dest = voice_dir(key)
        if args.generate and not (dest / "Aoede").exists():
            assert LINES[key]["rev"] != "v01"
            dest.mkdir(exist_ok=True, parents=True)
            time.sleep(max(0, 22 + last - time.monotonic()))
            last = time.monotonic()
            adapter.synthesize(dest, LINES[key]["read"], "Aoede")
        print(key, verified(key)[1], flush=True)


if __name__ == "__main__":
    main()
