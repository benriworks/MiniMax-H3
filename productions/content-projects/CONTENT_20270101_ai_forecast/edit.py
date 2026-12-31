"""Assemble verified dialogue, timed chapter stings and the original score at 24 fps."""
from pathlib import Path
import sys, json, subprocess, hashlib, math, re
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from tools.studio.editorial_captions import phrase_lines
from tools.studio.music_mix import default_bgm_bed
from tools.studio.longform_audio import SR,write_pcm,read_voice
HOME=Path("E:/CodexMedia/Projects/AI2027")
AUD,SRC,EXP,FR,REN,CACHE=[HOME/f/'v001' for f in ('Audio','Source','Exports','Frames','Renders','Cache')]
FPS=24
NAME='AI-2027-Best5-v001'
def load(p):return json.loads(p.read_bytes())
def save(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ff(*args):
    return subprocess.run(['ffmpeg','-nostdin','-hide_banner',*map(str,args)],capture_output=True,check=True)
def loud(p):
    res=ff('-i',p,'-vn','-af','loudnorm=I=-15.5:TP=-2.2:LRA=9:print_format=json','-f','null','-')
    return json.loads(re.findall(rb'\{\s*"input_i".*?\}',res.stderr,re.S)[-1])
def pcm(p,n=2,af='anull'):
    b=ff('-loglevel','error','-i',p,'-af',af,'-ar',SR,'-ac',n,'-f','f32le','pipe:1').stdout
    return np.frombuffer(b,dtype='<f4').reshape(-1,n).copy()
def db(x):return 10**(x/20)
def speech(key,row):
    root=AUD/'outputs'/key
    rec=load(root/'verified.json')
    assert rec['speaker']==row['speaker']
    assert all(digest(AUD/item['path'])==item['sha256'].lower() for item in rec['files'])
    assert row['reading'] in (root/'request.json').read_text(encoding='utf8')
    p=root/'voice.wav'
    v=read_voice(p)
    active=np.flatnonzero(abs(v)>.004)
    x=v[max(0,active[0]-1400):active[-1]+1750].copy()
    x[:150]*=np.linspace(0,1,150)
    x[-380:]*=np.linspace(1,0,380)
    target=-17.8 if row['type']=='rank' else -18.7
    x*=min(db(target-float(loud(p)['input_i'])),5.5)
    return x
def timestamp(t):
    ms=round(t*1000)
    return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'
def make(folder):
    rows=load(HERE/'lines.json')
    ret=load(HERE/'retakes.json')
    captions=[
      ['あけまして\nおめでとうございます！'],
      ['2027年','僕らのAI進化予想\nベスト5！'],
      ['まずは、第5位！'],
      ['同時通訳。','海外の友達にも、\n僕の声で、','笑い方までそのまま\n届くかも。'],
      ['第4位！'],
      ['動画の部分編集。','私が振り向くところだけ、\n雪を降らせて、','なんてね。'],
      ['第3位！'],
      ['電波が届かなくても、','スマホの中のAIが、','初日の出を見て\n二人が笑った瞬間を、','探してくれる。'],
      ['第2位！'],
      ['家事ロボット。','洗濯物をたたんで、','家族ごとに仕分ける\nところまで任せたいな。'],
      ['そして、第1位！'],
      ['旅のAIエージェント。','飛行機が欠航したら、','次の便と、\n泊まれるホテルを、','先回りして提案。'],
      ['私がOKすれば、','まとめて予約を\n変更できるんだね！'],
      ['みんなの1位はどれ？','今年もよろしくね！']]
    takes=load(HERE/'selection.json')
    seg=[]; signals=[]; srt=[]; cursor=0
    for i,row in enumerate(rows):
        key=takes[i]
        if key.endswith('b'):row['reading']=ret[key[:2]]
        v=speech(key,row)
        rank=row['type']=='rank'
        begin=cursor/FPS
        lead=.38 if rank else (.27 if i==0 else .055)
        voice=begin+lead
        end=voice+len(v)/SR
        gap=.73 if i==13 else (.17 if rank else .115)
        stop=max(cursor+(36 if rank else 0),math.ceil((end+gap)*FPS))
        pages=captions[i]
        for page in pages:
            assert phrase_lines(page,874,61,('AIエージェント','同時通訳','初日の出'))==page.split('\n'),page
        weights=[len(p.replace('\n','')) for p in pages]
        points=[0]
        for j,percent in enumerate(np.cumsum(weights)[:-1]/sum(weights)):
            nominal=percent*len(v)
            options=np.arange(max(0,int(nominal-.38*SR)),min(len(v),int(nominal+.38*SR)),240)
            def cost(k):
                z=v[max(0,k-700):k+700]
                return np.mean(z**2)**.5+.024*abs(k-nominal)/SR
            points.append(int(min(options,key=cost)))
        points.append(len(v))
        caps=[]
        for j,page in enumerate(pages):
            a=begin if j==0 else voice+points[j]/SR
            b=stop/FPS if j==len(pages)-1 else voice+points[j+1]/SR
            caps.append(dict(start=round(a,4),end=round(b,4),text=page))
            srt.append(f'{len(srt)+1}\n{timestamp(a)} --> {timestamp(b)}\n{page}\n')
        turn=dict(i=i,take=key,first=cursor,stop=stop,voice=round(voice,5),end=round(end,5),duration=(stop-cursor)/FPS,caps=caps,rank=row['rank'],speaker=row['speaker'],type=row['type'],reading=row['reading'])
        signals.append((round(voice*SR),v))
        seg.append(turn);cursor=stop
        print(i,key,round(begin,3),round(turn['duration'],3),[round(c['start']-begin,2) for c in caps])
    sec=cursor/FPS;n=cursor*(SR//FPS)
    speechbus=np.zeros(n,np.float32)
    for pos,v in signals:speechbus[pos:pos+len(v)]=v
    bg=AUD/'music-56s-fa16746d5ddf.wav'
    gong=AUD/'music-1.6s-4f976e5cfc5f.wav'
    assert 41<sec<58
    # Fit the original underscore to the actual edit while preserving its pitch.
    music=pcm(bg,af=f'atempo={56/sec:.7f},apad=pad_dur=1')[:n]*db(-22-float(loud(bg)['input_i']))
    spans=[(seg[0]['voice'],seg[-1]['end'])]
    bed=default_bgm_bed(music,sec,spans,sample_rate=SR)
    bed[-int(.90*SR):]*=np.linspace(1,.05,int(.9*SR))[:,None]
    sfx=np.zeros_like(bed)
    raw=pcm(gong)
    # The original strikes land at ~0.15 and ~0.28. Leave their attacks intact.
    a=raw[round(.147*SR):round(.278*SR)].copy()
    a[-480:]*=np.linspace(1,0,480)[:,None]
    b=raw[round(.278*SR):].copy()
    b[:58]*=np.linspace(0,1,58)[:,None]
    b[round(.18*SR):]*=np.linspace(1,.0,len(b)-round(.18*SR))[:,None]**2
    markers=[]
    for row in seg:
        if row['type']!='rank':continue
        off=row['first']/FPS
        markers.append([round(off+.04,4),round(off+.29,4)])
        for delay,x,gain in ((.04,a,.49),(.29,b,.78 if row['rank']==1 else .65)):
            k=round((off+delay)*SR)
            sfx[k:k+len(x)]+=gain*x
    bus=speechbus[:,None]+sfx+bed
    norm=.93/np.max(abs(bus))
    folder.mkdir(exist_ok=False,parents=True)
    for fname,signal in [('dialogue',speechbus),('taiko',sfx),('bed',bed),('premaster',bus)]:
        write_pcm(folder/(fname+'.wav'),signal*norm)
    pre=folder/'premaster.wav';meter=loud(pre)
    data=':'.join('measured_'+k+'='+meter['input_'+k] for k in ('i','lra','tp','thresh'))
    filt=f"loudnorm=I=-15.5:TP=-2.2:LRA=9:{data}:offset={meter['target_offset']}:linear=true"
    ff('-v','error','-n','-i',pre,'-af',filt,'-ar','48000','-c:a','pcm_s16le',folder/'master.wav')
    record=dict(fps=FPS,seconds=sec,frames=cursor,turns=seg,sfx_hits=markers,profile='explanation_v1',score=bg.name,jingle=gong.name,folder=folder.name,meter=loud(folder/'master.wav'))
    save(folder/'edit.json',record)
    (folder/'ja.srt').write_text('\n'.join(srt),encoding='utf8')
    print('total',sec,record['meter']['input_i'],record['meter']['input_tp'])
if __name__=='__main__':make(AUD/sys.argv[1])
