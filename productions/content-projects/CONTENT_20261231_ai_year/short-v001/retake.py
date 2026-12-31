"""Record authorized pronunciation fixes only, retaining all original takes."""
from narrate import HERE, OUT, tts
import json,time
if __name__=='__main__':
    rows=json.loads((HERE/'retakes.json').read_bytes())
    while not (OUT/'13'/'verified.json').exists():time.sleep(1)
    for k,row in rows.items():
        folder=OUT/f'{int(k):02}-r2'
        if not folder.exists(): time.sleep(23)
        proof=tts.synthesize(folder,row['reading'],row['speaker'],profile='conversational_v3')
        print(k,proof['voice'],proof['seconds'],flush=True)
