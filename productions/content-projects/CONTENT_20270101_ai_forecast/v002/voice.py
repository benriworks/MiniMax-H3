"""Record only the six changed lines in the established Aoede / Charon voices."""
from pathlib import Path
import sys,time,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[3]))
from tools.studio import dialogue_narration as tts
BASE=Path('E:/CodexMedia/Projects/AI2027/Audio/v002')
tts.ROOT=tts.pcm.ROOT=BASE
def record(plan):
    data=json.loads((HERE/plan).read_bytes())
    saved=BASE/plan
    if not saved.exists():
        with saved.open('xb') as f:f.write((HERE/plan).read_bytes())
    assert json.loads(saved.read_bytes())==data
    prev=0
    for key,row in sorted(data.items()):
        out=BASE/'outputs'/key
        if not out.exists():
            time.sleep(max(0,22.5+prev-time.monotonic()))
            prev=time.monotonic()
        obj=tts.synthesize(out,row['reading'],row['speaker'],profile='conversational_v3')
        print(key,obj['voice'],round(obj['seconds'],3),flush=True)
if __name__=='__main__':record(sys.argv[1] if len(sys.argv)>1 else 'script.json')
