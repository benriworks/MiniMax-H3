"""Freeze one dialogue plan and submit only unrecorded lines. Never resubmit uncertain calls."""
from pathlib import Path
import json,time,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[3]))
from tools.studio import dialogue_narration as tts
HOME=Path('E:/CodexMedia/Projects/AIYear2026')
BASE=HOME/'Audio/short-v001'
tts.ROOT=tts.pcm.ROOT=BASE
OUT=BASE/'outputs'
def record():
    lines=json.loads((HERE/'lines.json').read_bytes())
    plan=dict(model=tts.pcm.MODEL,profile="conversational_v3",maximum_requests=len(lines),voices=tts.VOICES,lines=lines)
    frozen=BASE/'plan.json'
    if frozen.exists():
        assert plan==json.loads(frozen.read_bytes())
    else:
        with frozen.open('x',encoding='utf8') as fp:json.dump(plan,fp,ensure_ascii=False,indent=2)
    last=0
    for index,row in enumerate(lines):
        folder=OUT/f'{index:02}'
        if not folder.exists():
            time.sleep(max(0,22.2+last-time.monotonic()))
            last=time.monotonic()
        proof=tts.synthesize(folder,row['reading'],row['speaker'],profile=plan['profile'])
        print(index,proof['voice'],round(proof['seconds'],2),flush=True)
if __name__=='__main__':record()
