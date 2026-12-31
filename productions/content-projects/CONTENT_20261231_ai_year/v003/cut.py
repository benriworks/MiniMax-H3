"""2026 feature: edit from verified PCM takes, never the mixed masters."""
from pathlib import Path
import os,sys,hashlib,subprocess,math,wave
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path[:0]=[str(HERE.parent/'v002'),str(ROOT)]
sys.path.append(str(HERE.parent))
from timeline import align,protected,load,save,sources,srt_at
from tools.studio.editorial_captions import phrase_lines
from tools.studio.longform_audio import SR,read_voice,write_pcm
import numpy as np
import mix
HOME=Path('E:/CodexMedia/Projects/AIYear2026')
EX,REN,FR,AUD,SRC=[HOME/v/'v003' for v in ('Exports','Renders','Frames','Audio','Source')]
NAME='AI-2026-v003'
FPS=24
# Source family, take, optional first and exclusive last pages for v002.
BLOCKS=[
 ['N0','N1','N2','N3'],
 ['H1:3','H2'], ['H3','H4'], ['H5','J3'],
 ['J4','H7:3','H8:0:2'],['H8:2','H9:1','H10'],['J6','H12'],
 ['H13','H14'], ['N16','J8'], ['N4','N5','N6','H18'],
 ['H19:0:2','H20','N7','N8','N9','N10'],
 ['H21:0:1','N15'], ['H23','H24:0:3','N11'], ['N14','N12','N13']]
MARKS=[9,27,41.75,60.75,73.25,85,107.75,119.25,135.75,148,179,218.5,232,252.5,270]
NAMES=protected+('Claude Duet','Anthropic','OpenAI','デュエット','エンジニア','リサーチプレビュー','AIアシスタント','チャット','出版社','請求書','コードレビュー')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def relative(f):return f.relative_to(HOME).as_posix()
def take(code,rough=False):
    i,*bounds=map(int,code[1:].split(':'))
    if code[0]=='H':
        src=load(HERE.parent/'v002/timeline.json')['turns'][i]
        f=HOME/src['voice_path']
        pages=src['captions'][slice(*(bounds+[None] if len(bounds)==1 else bounds or [None]))]
        lo,hi=round(pages[0]['start']-src['start'],3),round(pages[-1]['end']-src['start'],3)
        unit=[p['text'] for p in pages]
        event='question' if i in (7,9) else 'chapter'
        scene=[p['scene'] for p in pages]
    else:
        version='v003' if code[0]=='N' else 'short-v001'
        d=HERE.parent/version
        retakes=load(d/'retakes.json')
        src=retakes.get(str(i),load(d/'lines.json')[i])
        suffix='-r2' if str(i) in retakes else ''
        f=HOME/'Audio'/version/'outputs'/f'{i:02}{suffix}'/'voice.wav'
        if rough and not f.exists():f=f.parents[1]/f'{i:02}'/'voice.wav'
        lo=hi=0
        unit=src['units'] if code[0]=='N' else [src['display']]
        event=src.get('event','chapter')
        scene=[src.get('scene',{'browsing':14,'review':21,'dot':16}.get(event,-1))]*len(unit)
    meta=load(f.parent/'verified.json')
    assert sha(f)==meta['files'][0]['sha256'].lower() and meta['speaker']==src['speaker']
    duration=meta['seconds']
    if not hi or abs(duration-hi)<.002:hi=duration
    speed=1.2
    tag=f.parent.name
    target=AUD/'tempo'/(code.replace(':','_')+'-'+tag+'.wav')
    if not target.is_file():
        target.parent.mkdir(exist_ok=True)
        subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-n','-i',str(f),'-af',
          f'atrim=start={lo}:end={hi},asetpts=PTS-STARTPTS,atempo={speed}','-ar',str(SR),'-ac','1',str(target)],check=True)
    signal=read_voice(target)
    duration=len(signal)/SR
    if code[0]=='H':
        edges=[max(0,round((p['start']-src['start']-lo)/speed,3)) for p in pages]+[duration]
    else:
        edges=align([dict(text=u,read=u) for u in unit],signal,duration)
    pages=[]
    for ix,u in enumerate(unit):
        if len(u)>24 and '\n' not in u:
            splits=[j+1 for j,c in enumerate(u) if c in '、。' and 6<j<len(u)-5]
            if splits:
                k=min(splits,key=lambda x:abs(len(u)/2-x))
                u=u[:k]+'\n'+u[k:]
        for before,after in [('メモリ機能で','過去の会話'),('アップロードしたファイルや','生成したファイル'),
                             ('Claude Codeで','セッションの経緯'),('サブエージェントの','バックグラウンド実行'),
                             ('Google スプレッドシート向けの','連携機能')]:
            u=u.replace(before+after,before+'\n'+after)
        lines=phrase_lines(u,1750,68,protected=NAMES)
        assert len(lines)<=2 and ''.join(lines)==unit[ix].replace('\n',''),(code,u,lines)
        pages.append(dict(text='\n'.join(lines),scene=scene[ix],start=edges[ix],end=edges[ix+1]))
    return dict(key=code,event=event,speaker=src['speaker'],original=relative(f),source_span=[lo,hi],tempo=speed,
                voice_path=relative(target),duration=duration,captions=pages)
def edit(rough=False):
    turns=[]
    for m,block in enumerate(BLOCKS):
        first=round(MARKS[m]*FPS)
        bridge=12 if m in range(1,12) else 0
        last=round(MARKS[m+1]*FPS)-bridge
        rows=[take(c,rough) for c in block]
        lens=np.array([math.ceil(c['duration']*FPS)+2 for c in rows])
        spare=last-first-sum(lens)
        print(m,round(spare/FPS,2),[(c['key'],round(c['duration'],2)) for c in rows],flush=True)
        if not rough:assert spare>=0
        weights={0:[.6,.7,1.65,3.05],9:[2.6,1.5,1.4,1],13:[1,.7,4]}.get(m,[1]*len(rows))
        edges=(np.cumsum(lens)+first+np.rint(np.cumsum(weights)*spare/sum(weights))).astype(int)
        for j,(row,end) in enumerate(zip(rows,edges)):
            start=(first+(0 if not m and not j else 2))/FPS
            row.update(idx=len(turns),month=m,first=first,last=int(end),start=start,end=start+row['duration'],bridge=0)
            for cap in row['captions']:
                for k in ['start','end']:cap[k]=round(cap[k]+start,5)
            first=int(end)
            turns.append(row)
        turns[-1]['bridge']=bridge
    return turns
def master(rows):
    d=AUD/'master'
    d.mkdir(exist_ok=False)
    length=round(MARKS[-1]*SR)
    path=Path(os.environ['AI_YEAR_BGM'])
    assert sha(path)==mix.MUSIC_SHA256 and mix.DEFAULT_BGM_PROFILE['id']=='explanation_v1'
    startmusic=round(rows[1]['start']*SR)
    music,loops=mix.music_track(path,length-startmusic)
    music*=10**((-29.-float(mix.loudness(path)['input_i']))/20)
    speech=np.zeros(length,np.float32)
    fx=np.zeros((length,2),np.float32)
    def effect(name,start,gain):
        f=AUD/'opening'/(name+'.wav')
        with wave.open(str(f),'rb') as a:
            assert a.getnchannels()==2 and a.getframerate()==SR and a.getsampwidth()==2
            wav=np.frombuffer(a.readframes(a.getnframes()),'<i2').reshape(-1,2)/32768.
        fx[start:start+len(wav)]+=wav*gain
    effect('intro',0,.94)
    effect('notify',round(NOTIFY*SR),.53)
    effect('click',round(CLICK*SR)-434,.5)
    cursor=0
    for row in rows:
        f=HOME/row['voice_path']
        gain=min(4.,10**((-18.5-float(mix.loudness(f)['input_i']))/20))
        data=read_voice(f)
        pos=round(row['start']*SR)
        assert pos>=cursor and pos+len(data)<=row['last']*1000
        cursor=pos+len(data)
        speech[pos:cursor]=data*gain
        row['gain_db']=round(20*math.log10(gain),4)
        if row['bridge']:effect('tick',(row['last']+3)*1000,.49)
    bed=np.zeros_like(fx)
    bed[startmusic:]=mix.default_bgm_bed(music,len(music)/SR,[[0,rows[-1]['end']-startmusic/SR]],sample_rate=SR)
    n=round(SR*2.8)
    bed[-n:]*=np.linspace(1.,0.,n)[:,None]
    bed[round((CLICK+.09)*SR):]=0
    whole=speech[:,None]+bed+fx
    scale=.956/max(.956,float(abs(whole).max()),float(abs(speech).max()))
    for name,data in [('speech',speech),('music',bed),('effects',fx),('premaster',whole)]:
        write_pcm(d/(name+'.wav'),data*scale)
    mix.normalize(d/'premaster.wav',d/'mix.wav')
    return dict(credit='甘茶の音楽工房「日々是好日」',sha256=mix.MUSIC_SHA256,profile='explanation_v1',
                onset=startmusic/SR,loops=loops,notify=NOTIFY,click=CLICK,scale=scale,loudness=mix.loudness(d/'mix.wav'))
NOTIFY=263.875
CLICK=269.375
if __name__=='__main__':
    preview='preview' in sys.argv
    rows=edit(preview)
    if not preview:
        prior=load(HERE/'timeline.json') if 'reflow' in sys.argv else None
        if prior:
            old=prior['turns']
            assert len(rows)==len(old)
            for a,b in zip(rows,old):
                assert [x['text'].replace('\n','') for x in a['captions']]==[x['text'].replace('\n','') for x in b['captions']]
                a['gain_db']=b['gain_db']
                assert dict(a,captions=[])==dict(b,captions=[])
        srt='';i=0
        for c in rows:
            for cap in c['captions']:
                i+=1
                srt+=f"{i}\n{srt_at(cap['start'])} --> {srt_at(cap['end'])}\n{cap['text']}\n\n"
        (EX/(NAME+'-ja.srt')).write_text(srt,encoding='utf8')
        data=dict(fps=FPS,seconds=MARKS[-1],chapters=[0]+MARKS[1:-1],turns=rows)
        data['audio']=prior['audio'] if prior else master(rows)
        save(HERE/'timeline.json',data)
