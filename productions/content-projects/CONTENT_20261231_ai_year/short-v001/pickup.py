"""One replacement question. Keep all earlier recordings."""
from narrate import HERE,OUT,tts
import json,time
def one(n,profile):
    r=json.loads((HERE/f'retakes{min(n,5)}.json').read_bytes())['0']
    prev=OUT/f'00-r{n-1}'
    if n==6:
        assert json.loads((prev/'submission.json').read_bytes())['status']=='rejected'
    else:assert (prev/'verified.json').exists()
    time.sleep(max(0,23+ (OUT/f'00-r{n-1}'/'request.json').stat().st_mtime-time.time()))
    print(tts.synthesize(OUT/f'00-r{n}',r['reading'],r['speaker'],profile=profile)['seconds'])


if __name__=='__main__':
    import sys
    # Explicitly select an iteration. #5 was rejected and is retained as a request only.
    n=int(sys.argv[1]);assert n in (4,6)
    one(n,{4:'conversational_v3',6:'quoted_dialogue_v2'}[n])
