"""Calculate the portrait edit from verified PCM. This module never submits TTS."""
from pathlib import Path
import hashlib,sys,json,subprocess,math,os
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[3]))
sys.path.append(str(HERE.parent))
from tools.studio.editorial_captions import phrase_lines, PROTECTED
from tools.studio.longform_audio import read_voice,SR,write_pcm
from mix import mix,loudness
HOME=Path('E:/CodexMedia/Projects/AIYear2026')
V='short-v001'
FR,EXP,REN,AUD,SRC=[HOME/d/V for d in ('Frames','Exports','Renders','Audio','Source')]
NAME='AI-2026-Short-v001'
FPS=24
SPEED=1.2
def load(p):return json.loads(p.read_bytes())
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def digest(p):return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
sources=load(HERE.parent/'sources.json')['sources']
rows=load(HERE/'lines.json')
fixes=load(HERE/'retakes.json')
for k,r in fixes.items():rows[int(k)]=r
finals=load(HERE/'retakes5.json')
for k,r in finals.items():rows[int(k)]=r
def folder(i):return AUD/'outputs'/(f'{i:02}-r6' if str(i) in finals else f'{i:02}-r2' if str(i) in fixes else f'{i:02}')
def ts(t):
    k=round(t*1000)
    return f'{k//3600000:02}:{k//60000%60:02}:{k//1000%60:02},{k%1000:03}'
def pages(i):
    r=rows[i];units=r['units']
    assert ''.join(units)==r['display']
    protected=PROTECTED+('Claude Code','agent teams','Intelligent UI','REVIEW.md','GPT-6','/goal','/usage','/loop','スケジュールタスク','サブエージェント','バックグラウンド実行')
    lines=phrase_lines('\n'.join(units),866,59,protected)
    assert len(units)==len(lines),(i,lines)
    n={1:2,2:2,5:1,7:1,8:1,9:2,10:1,12:2,13:1}.get(i,2)
    return ['\n'.join(x) for x in (lines[:n],lines[n:]) if x]
def audio(i):
    f=folder(i)
    proof=load(f/'verified.json')
    assert proof['speaker']==rows[i]['speaker']
    for item in proof['files']:
        assert digest(AUD/item['path'])['sha256']==item['sha256'].lower()
    assert rows[i]['reading'] in (f/'request.json').read_text(encoding='utf8')
    p=AUD/'tempo'/(f.name+'.wav')
    p.parent.mkdir(exist_ok=True)
    if not p.exists():
        subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-n','-i',str(f/'voice.wav'),'-af','atempo=1.20','-c:a','pcm_s16le','-ar','24000','-ac','1',str(p)],check=True)
    wave=read_voice(p);duration=len(wave)/SR
    assert abs(duration-proof['seconds']/SPEED)<.055
    voiced=np.flatnonzero(np.abs(wave)>.0035)
    start=min(round(.110*SR),max(0,voiced[0]-round(.055*SR)))
    stop=max(len(wave)-round(.110*SR),min(len(wave),voiced[-1]+round(.080*SR)))
    cut=wave[start:stop]
    target=AUD/'clean'/p.name
    target.parent.mkdir(exist_ok=True)
    if not target.exists():write_pcm(target,cut)
    data=read_voice(target)
    assert len(data)==len(cut) and abs(data-cut).max()<.00008
    return target,data
def plan(preflight=False):
    out=[];cursor=0
    for i,r in enumerate(rows):
        s=r['scene'];caps=pages(i)
        if preflight:wave=None;duration=4;voice=''
        else:
            path,wave=audio(i);duration=len(wave)/SR;voice=path.relative_to(HOME).as_posix()
        wipe=8 if 2<=i<=12 else 0
        start=(cursor+wipe)/FPS+(.18 if i==0 else .024)
        stop=start+duration
        end=math.ceil((stop+(.96 if i==13 else .135 if i in (0,12) else .060))*FPS)
        edges=[start]
        if len(caps)>1:
            guess=duration*{1:.58,2:.56,5:.42,7:.38,8:.425,9:.57,10:.36,12:.515,13:.36}[i]
            if wave is not None:
                a=wave[:len(wave)//240*240].reshape(-1,240)
                rms=(a**2).mean(axis=1)**.5
                sm=np.convolve(rms,np.ones(7)/7,mode='same')
                t=np.arange(len(sm))/100
                keep=(t>.84)&(t<duration-.89)&(abs(t-guess)<.57)
                score=np.minimum(1,sm/.035)+((t-guess)/.56)**2
                if keep.any():guess=float(t[np.argmin(np.where(keep,score,1e6))])
            edges.append(start+guess)
        edges.append(stop)
        captions=[dict(text=x,start=round(edges[j],5),end=round(edges[j+1],5)) for j,x in enumerate(caps)]
        out.append(dict(idx=i,scene=s,speaker=r['speaker'],first=cursor,cut=cursor+wipe,last=end,start=start,end=stop,voice_path=voice,captions=captions))
        cursor=end
    return out
def finish():
    turns=plan()
    sec=turns[-1]['last']/FPS
    print('duration',sec,flush=True)
    t=[dict(r,voice_path=str(HOME/r['voice_path'])) for r in turns]
    target,meta=mix(t,sec,AUD/'master')
    cues=[c for r in turns for c in r['captions']]
    srt='\n\n'.join(f"{j+1}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}" for j,c in enumerate(cues))+'\n'
    (EXP/(NAME+'-ja.srt')).write_text(srt,encoding='utf8')
    save(HERE/'edit.json',dict(fps=FPS,seconds=sec,tempo=SPEED,turns=turns,music=meta))
    print('captions',len(cues),'output',target)
if __name__=='__main__':finish()
