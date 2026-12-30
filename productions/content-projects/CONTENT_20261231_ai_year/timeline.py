import sys, json, hashlib, math, re
from pathlib import Path
from narrate import HERE, HOME, OUT, tts
from tools.studio.editorial_captions import phrase_lines, PROTECTED
from tools.studio.longform_audio import read_voice,SR
import numpy as np
FPS=24
VOICE=HOME/'Audio/v001'
SRC=HOME/'Source/v001'
EXP=HOME/'Exports/v001'
REN=HOME/'Renders/v001'
FR=HOME/'Frames/v001'
def load(file):return json.loads(file.read_bytes())
def save(file,data):file.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
rows=load(HERE/'lines.json')
pages=load(HERE/'pages.json')
sources=load(HERE/'sources.json')['sources']
scene_ids=[-1,-1,0,1,2,3,4,5,6,8,9,10,10,12,13,14,14,16,17,18,19,20,21,22,23,24,24]
changes={8:(2,7),12:(1,11),16:(1,15)}
def weight(s):
    for x,y in [('ChatGPT','チャットジーピーティー'),('Claude Code','クロードコード'),('Images 2.0','イメージズニテンゼロ'),('Deep Research','ディープリサーチ'),('2026','ニセンニジュウロク')]:s=s.replace(x,y)
    return len(s)+1.7*len(re.findall('[。？！]',s))+.55*len(re.findall('[、一-龯]',s))
def caption(i,wav,start,dur):
    parts=pages[i]
    assert ''.join(parts)==rows[i]['display']
    weights=np.cumsum(list(map(weight,parts)))
    cuts=[0.]
    if wav is not None:
        power=np.sqrt(np.mean(wav[:len(wav)//240*240].reshape(-1,240)**2,axis=1))
        amp=np.convolve(power,np.ones(10)/10,mode='same')
    for j,w in enumerate(weights[:-1]):
        ideal=dur*w/weights[-1]
        at=ideal
        if wav is not None:
            radius=min(.84,dur*.11)
            ix=np.arange(len(power))
            allow=(abs(ix/100-ideal)<radius)&(ix/100>=cuts[-1]+.94)&(ix/100<=dur-.94*(len(parts)-1-j))
            if allow.any():
                score=abs(ix/100-ideal)/radius+np.minimum(amp*86,2)
                at=int(np.argmin(np.where(allow,score,1e6)))/100
        cuts.append(at)
    cuts+=[dur]
    result=[]
    for j,s in enumerate(parts):
        lines=phrase_lines(s,1690,56,protected=PROTECTED+('Claude Code','Deep Research','ChatGPT Space','Images 2.0','定員30人'))
        assert len(lines)<=2 and cuts[j+1]>cuts[j],(i,s,lines)
        sc=scene_ids[i]
        if i==3 and j==0:sc=0
        if i in changes and j>=changes[i][0]:sc=changes[i][1]
        result.append(dict(text='\n'.join(lines),start=round(start+cuts[j],4),end=round(start+cuts[j+1],4),scene=sc))
    return result
def schedule(preview=False):
    plan=[]
    frame=0
    for i,row in enumerate(rows):
        f=OUT/f'{i:02}'/'voice.wav'
        wave=None
        if not preview:
            assert (f.parent/'verified.json').is_file(),f
            proof=tts.synthesize(f.parent,row['reading'],row['speaker'],profile='conversational_v3')
            wave=read_voice(f)
            dur=len(wave)/SR
            assert abs(dur-proof['seconds'])<.001 and proof['voice']==tts.VOICES[row['speaker']]
        else: dur=weight(row['display'])/7
        start=frame/FPS+(.64 if i==0 else .09)
        end=start+dur
        nextframe=math.ceil((end+(1.72 if i==26 else .18 if i in [0,11,15,25] else .38))*FPS)
        cue=dict(idx=i,speaker=row['speaker'],month=row['month'],first=frame,last=nextframe,start=start,end=end,voice_path=str(f),captions=caption(i,wave,start,dur))
        plan.append(cue)
        frame=nextframe
    seq=[v['scene'] for row in plan for v in row['captions']]
    assert sorted(set(seq))==list(range(-1,25)) and seq==sorted(seq)
    return plan
def srt_at(t):
    ms=round(t*1000)
    return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
def finish():
    from mix import mix
    plan=schedule()
    seconds=plan[-1]['last']/FPS
    out=VOICE/'master'
    target,metadata=mix(plan,seconds,out)
    j=0;subs=''
    for row in plan:
        row['voice_path']=Path(row['voice_path']).relative_to(HOME).as_posix()
        for c in row['captions']:
            j+=1;subs+=f"{j}\n{srt_at(c['start'])} --> {srt_at(c['end'])}\n{c['text']}\n\n"
    save(HERE/'timeline.json',dict(fps=FPS,seconds=seconds,music=metadata,turns=plan))
    (EXP/'AI-2026-ja.srt').write_text(subs,encoding='utf8')
    print(len(plan),j,seconds,target)
if __name__=='__main__':finish()
