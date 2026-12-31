"""Only rerecord specified lines. Keep the original audio tree intact."""
from voices import HERE, OUT, tts
import time, json
if __name__=='__main__':
    for k,row in json.loads((HERE/'retakes.json').read_bytes()).items():
        folder=OUT/f'{int(k):02}-r2'
        if not folder.exists():
            time.sleep(23)
        proof=tts.synthesize(folder,row['reading'],row['speaker'],profile='quoted_dialogue_v2')
        print(k,proof['voice'],round(proof['seconds'],2),flush=True)
