"""Same established speakers as the 2026 retrospective, separate immutable project."""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]))
from tools.studio import dialogue_narration as tts
HOME = Path('E:/CodexMedia/Projects/AI2027')
BASE = HOME/'Audio/v001'
tts.ROOT = tts.pcm.ROOT = BASE
if __name__=='__main__':
    rows=json.loads((HERE/'lines.json').read_bytes())
    plan=dict(voices=tts.VOICES,profile='conversational_v3',model=tts.pcm.MODEL,lines=rows)
    frozen=BASE/'plan.json'
    if not frozen.exists():
        with frozen.open('x',encoding='utf8') as f: json.dump(plan,f,ensure_ascii=False,indent=2)
    assert plan==json.loads(frozen.read_bytes())
    prev=0
    for i,row in enumerate(rows):
        dst=BASE/'outputs'/f'{i:02}'
        if not dst.exists():
            time.sleep(max(0,prev+22.3-time.monotonic()))
            prev=time.monotonic()
        try:
            r=tts.synthesize(dst,row['reading'],row['speaker'],profile=plan['profile'])
            print(i,r['voice'],r['seconds'],flush=True)
        except Exception as exc:
            print(i, type(exc).__name__,str(exc)[:80],flush=True)
            if i==0 or 'unknown' in str(exc): raise
