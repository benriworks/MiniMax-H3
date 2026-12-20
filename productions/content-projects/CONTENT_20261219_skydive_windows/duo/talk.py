"""Versioned Charon and Aoede dialogue, separate from the original narrator."""
import os,sys,json,time,hashlib,argparse
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
MEDIA=Path(os.environ.get("SKY_MEDIA_ROOT",ROOT)).resolve()
OUT=MEDIA/"outputs/content-projects"/HERE.parent.name
BASE=HERE.parent/"paint"
sys.path[:0]=[str(BASE),str(ROOT)]
from material import info,save,sha,clip
TEXT=json.loads((HERE/"dialogue.json").read_bytes())
AUDIO=OUT/"voice/duo-v03"
MOTIONS=Path(os.environ["WINTER_LIBRARY"])
def take(key):
    line=TEXT[key]
    target=AUDIO/key
    assert target.resolve().is_relative_to(AUDIO.resolve())
    proof=json.loads((target/"verified.json").read_bytes())
    assert proof["speaker"]==line["speaker"] and proof["voice"]==dict(male="Charon",female="Aoede")[line["speaker"]]
    for item in proof["files"]:
        p=target/Path(item["path"]).name
        assert sha(p)==item["sha256"].lower() and p.stat().st_size==item["bytes"]
    request=json.loads((target/"request.json").read_bytes())
    assert "<transcript>\n"+line["reading"]+"\n</transcript>" in request["contents"][0]["parts"][0]["text"]
    return target/"voice.wav",proof

def main():
    pr=argparse.ArgumentParser()
    pr.add_argument("--generate",action="store_true")
    pr.add_argument("keys",nargs="*")
    args=pr.parse_args()
    if args.generate:
        clip()
        for dep in ["tools/studio/dialogue_narration.py","productions/SHORT_20261021_dots_cloud_benefits/gemini_voice_trial.py"]:
            assert sha(ROOT/dep)==sha(MEDIA/dep)
        sys.path.insert(0,str(MEDIA))
        from tools.studio.dialogue_narration import synthesize
    last=0
    for k in args.keys or TEXT:
        row=TEXT[k]
        target=AUDIO/k
        if args.generate and not target.exists():
            time.sleep(max(0,22.1+last-time.monotonic()))
            last=time.monotonic()
            synthesize(target,row["reading"],row["speaker"],profile="conversational_v3")
        _,proof=take(k)
        print(k,proof["voice"],round(proof["seconds"],3),flush=True)
if __name__=="__main__": main()
