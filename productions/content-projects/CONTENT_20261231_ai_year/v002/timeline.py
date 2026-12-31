"""Technical edition. Keep the audio of each take whole and derive chapters from caption boundaries."""
import sys, math, re, json
import numpy as np
from pathlib import Path
from narrate import HERE, HOME, BASE as VOICE, OUT, tts
from tools.studio.editorial_captions import phrase_lines, PROTECTED, phrase_units
from tools.studio.longform_audio import read_voice, SR
sys.path.append(str(HERE.parent))
FPS=24
SRC=HOME/'Source/v001'
EXP=HOME/'Exports/v002'
REN=HOME/'Renders/v002'
FR=HOME/'Frames/v002'
NAME='AI-2026-tech-v002'
def load(path): return json.loads(path.read_bytes())
def save(path,data): path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
rows=load(HERE/'lines.json')
retakes=load(HERE/'retakes.json')
for k,r in retakes.items(): rows[int(k)]=r
def take_folder(i):return OUT/(f'{i:02}-r2' if str(i) in retakes else f'{i:02}')
sources=load(HERE.parent/'sources.json')['sources']
protected=PROTECTED+('Claude Code','Claude Mods','ChatGPT Images 2.0','ChatGPT Work','ChatGPT Space','agent teams',
    'サブエージェント','メインエージェント','ファイル','File Library','ChatGPT for Excel','Google スプレッドシート',
    'インタラクティブ','Intelligent UI','UIコンポーネント','You should know','Deep Research','Remote Control','REVIEW.md',
    'GPT-6','バックグラウンド','ホットリロード','Medium','リサーチプラン','スケジュールタスク','デフォルトブランチ',
    'クラウドコンピューター','/code-review','/loop','/goal','/diff','/usage','/clear','/rewind','/recap')
def month(s): return 0 if s<0 else s//2+1
def weight(s):
    return sum(2.6 if c in '。？' else 1.72 if '\u4e00'<=c<='\u9fff' else .15 if c in 'ャュョゃゅょァィゥェォ' else 1 for c in s)
def align(pages,wave,duration):
    # 10-ms Japanese speech energy, prefer silence at product changes.
    w=np.cumsum([weight(p['read']) for p in pages])
    est=duration*w/w[-1]
    if wave is None:return [0]+list(est)
    y=wave[:len(wave)//240*240].reshape(-1,240)
    power=np.sqrt((y*y).mean(1))
    amp=np.convolve(power,np.ones(9)/9,mode='same')
    times=np.arange(len(amp))/100
    edges=[0.]
    for j,t in enumerate(est[:-1]):
        strong=pages[j]['text'][-1] in '。？'
        radius=min(1.05 if strong else .77, duration*.16)
        valid=(abs(times-t)<=radius)&(times>edges[-1]+.92)&(times<duration-.95*(len(pages)-j-1))
        penalty=np.clip(amp/max(.006,np.quantile(amp,.78)*.32),0,1)
        cost=(abs(times-t)/radius)**1.5+penalty*(1.2 if strong else .75)
        edge=float(times[np.argmin(np.where(valid,cost,1e5))]) if valid.any() else float(t)
        edges.append(edge)
    return edges+[duration]
def take(i,first,preview=False):
    row=rows[i];pages=row['pages']
    assert row['display']==''.join(p['text'] for p in pages)
    assert row['reading']==''.join(p['read'] for p in pages)
    folder=take_folder(i)
    wav=folder/'voice.wav'
    if preview:
        wave=None;duration=weight(row['reading'])/9.
    else:
        assert (folder/'verified.json').is_file()
        proof=tts.synthesize(folder,row['reading'],row['speaker'],profile='conversational_v3')
        wave=read_voice(wav)
        duration=len(wave)/SR
        assert abs(duration-proof['seconds'])<.001 and proof['voice']==tts.VOICES[row['speaker']]
    start=first/FPS+(.5 if i==0 else .08)
    end=start+duration
    hold=1.75 if i==len(rows)-1 else .19 if row['display'].endswith('？') else .34
    last=math.ceil((end+hold)*FPS)
    edges=align(pages,wave,duration)
    manual=HERE/'align.json'
    if not preview and manual.exists():
        for key,t in load(manual).get(str(i),{}).items(): edges[int(key)]=t
    caps=[]
    for j,page in enumerate(pages):
        text=page['text']
        if len(text)>29 and '、' in text:
            pivots=[k+1 for k,c in enumerate(text) if c=='、' and 9<=k<len(text)-9]
            if pivots:
                a=min(pivots,key=lambda k:abs(len(text)/2-k))
                text=text[:a]+'\n'+text[a:]
        lines=phrase_lines(text,1660,56,protected=protected)
        assert len(lines)<=2 and edges[j+1]>edges[j] and ''.join(lines)==page['text'],(i,j,lines)
        caps.append(dict(text='\n'.join(lines),start=round(start+edges[j],5),end=round(start+edges[j+1],5),scene=page['scene']))
    return dict(idx=i,speaker=row['speaker'],first=first,last=last,start=start,end=end,
                voice_path=wav.relative_to(HOME).as_posix(),captions=caps)
def schedule(preview=False,partial=False):
    plan=[]
    for i in range(len(rows)):
        if partial and not (take_folder(i)/'verified.json').exists():break
        plan.append(take(i,plan[-1]['last'] if plan else 0,preview))
    seq=[v['scene'] for row in plan for v in row['captions']]
    assert seq==sorted(seq)
    if not partial: assert sorted(set(seq))==list(range(-1,25))
    return plan
def srt_at(t):
    ms=round(t*1000)
    return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
def finish():
    from mix import mix
    plan=schedule()
    seconds=plan[-1]['last']/FPS
    turns=[dict(t,voice_path=str(HOME/t['voice_path'])) for t in plan]
    target,metadata=mix(turns,seconds,VOICE/'master')
    subs='';chapters={0:0.0};j=0
    for row in plan:
        for c in row['captions']:
            chapters.setdefault(month(c['scene']),c['start'])
            j+=1;subs+=f"{j}\n{srt_at(c['start'])} --> {srt_at(c['end'])}\n{c['text']}\n\n"
    save(HERE/'timeline.json',dict(fps=FPS,seconds=seconds,music=metadata,chapters=chapters,turns=plan))
    (EXP/(NAME+'-ja.srt')).write_text(subs,encoding='utf8')
    print('lines, captions, duration',len(plan),j,seconds,target)
if __name__=='__main__':finish()
