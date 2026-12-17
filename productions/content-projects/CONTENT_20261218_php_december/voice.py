"""Opt-in synthesis of the editorial script. Keep receipts under the media checkout."""
from base import HERE, ROOT, MEDIA, OUT, data, digest, sys
import argparse
from concurrent.futures import ThreadPoolExecutor

def lines():
    return data(HERE/"lines.json")

def verified(k):
    rec=OUT/"voice"/k
    proof=data(rec/"verified.json")
    for f in proof['files']:
        assert digest(rec / f["path"].split("/")[-1]) == f["sha256"].lower()
    line=lines()[k]
    assert proof['speaker']==line['speaker'] and line["reading"] in data(rec/"request.json")["contents"][0]["parts"][0]["text"]
    return rec/"voice.wav"

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("keys",nargs="*")
    p.add_argument("--generate",action="store_true")
    a=p.parse_args()
    for path in ["tools/studio/dialogue_narration.py","productions/SHORT_20261021_dots_cloud_benefits/gemini_voice_trial.py"]:
        assert digest(ROOT/path)==digest(MEDIA/path)
    sys.path.insert(0,str(MEDIA))
    from tools.studio.dialogue_narration import synthesize
    def do(k):
        line=lines()[k]
        if a.generate:
            synthesize(OUT/"voice"/k,line["reading"],line["speaker"],profile="conversational_v3")
        print(k,data(verified(k).parent/"verified.json")["seconds"],flush=True)
    keys=a.keys or list(lines())
    do(keys[0])
    with ThreadPoolExecutor(max_workers=2) as pool:
        for n in range(1,len(keys),2):
            list(pool.map(do,keys[n:n+2]))
