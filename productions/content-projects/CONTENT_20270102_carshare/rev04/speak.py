"""Opt-in Gemini Japanese narration. Only script and direction go to the API."""
from pathlib import Path
import base64, hashlib, io, json, os, sys, urllib.request as http, urllib.error, wave
directory=Path(sys.argv[1])/'Audio/v004'
config=json.loads(Path(__file__).with_name(sys.argv[4]).read_text(encoding="utf8"))
target=directory/(sys.argv[2]+".wav")
model=sys.argv[3]
assert not target.exists() and not target.with_suffix('.json').exists()
utterance='\n'.join(config["reading"])
style=config["style"]
voice=config["voice"]
url='https://generativelanguage.googleapis.com/v1beta/'
if model=='gemini-3.8-flash-tts':
    url+='interactions'
    data=dict(model=model,store=False,input=[dict(type='user_input',content=[dict(type='text',text=utterance,annotations=[dict(type='speech_metadata',style=style)])])],response_format=dict(type='audio'),generation_config=dict(speech_config=[dict(voice=voice)]))
else:
    assert model in ('gemini-3.1-flash-tts-preview','gemini-2.5-flash-preview-tts','gemini-2.5-pro-preview-tts')
    url+='models/'+model+':generateContent'
    data=dict(contents=[dict(parts=[dict(text=style+"\n読み上げる本文だけを発声してください。\n\n"+utterance)])],generationConfig=dict(responseModalities=['AUDIO'],speechConfig=dict(voiceConfig=dict(prebuiltVoiceConfig=dict(voiceName=voice)))))
payload=json.dumps(data,ensure_ascii=False).encode('utf-8')
req=http.Request(url,data=payload,headers={'Content-Type':'application/json','x-goog-api-key':os.environ['GEMINI_API_KEY']})
try:
    with http.urlopen(req,timeout=165) as response:
        res=json.load(response)
except urllib.error.HTTPError as err:
    msg=json.loads(err.read()).get('error',{}).get('message','')
    print(err.code,msg.replace(os.environ['GEMINI_API_KEY'],'***')[:250])
    sys.exit(2)
if model=='gemini-3.8-flash-tts':
    result=[x for s in res['steps'] if s['type']=='model_output' for x in s['content'] if x['type']=='audio'][-1]
    raw=base64.b64decode(result["data"])
else:
    raw=base64.b64decode(res['candidates'][0]['content']['parts'][0]['inlineData']['data'])
if raw.startswith(b'RIFF'):
    with target.open("xb") as out:out.write(raw)
else:
    with target.open('xb') as out,wave.open(out,'wb') as w:
        w.setparams((1,2,24000,0,'NONE','not compressed'))
        w.writeframes(raw)
with wave.open(str(target),'rb') as w:
    meta=dict(model=model,voice=voice,seconds=w.getnframes()/w.getframerate(),hz=w.getframerate(),channels=w.getnchannels(),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),usage=res.get('usage',res.get('usageMetadata')),payload_hash=hashlib.sha256(payload).hexdigest())
with target.with_suffix('.json').open('x') as out:json.dump(meta,out,indent=2)
print(meta)
