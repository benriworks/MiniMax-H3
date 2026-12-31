"""One replacement question. Keep both earlier recordings."""
from narrate import HERE,OUT,tts
import json,time
if __name__=='__main__':
    r=json.loads((HERE/'retakes3.json').read_bytes())['0']
    assert (OUT/'05-r2'/'verified.json').exists()
    time.sleep(max(0,23+ (OUT/'05-r2'/'request.json').stat().st_mtime-time.time()))
    print(tts.synthesize(OUT/'00-r3',r['reading'],r['speaker'],profile='conversational_v3')['seconds'])
