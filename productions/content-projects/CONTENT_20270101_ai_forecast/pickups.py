from narrate import HERE, BASE, tts, json, time
if __name__=="__main__":
    rows=json.loads((HERE/'lines.json').read_bytes())
    replacements=json.loads((HERE/'retakes.json').read_bytes())
    for key,speech in replacements.items():
        out=BASE/'outputs'/(key+'b')
        if not out.exists():time.sleep(22.4)
        try:
            result=tts.synthesize(out,speech,rows[int(key)]['speaker'],profile='conversational_v3')
            print(key,result['seconds'],flush=True)
        except Exception as exc:
            print(key,str(exc)[:90],flush=True)
            if 'unknown' in str(exc):raise
