"""Use recorded stems only. Align isolated effects, words, media and the original score."""
from layout import *
import subprocess as sp, re, wave
import numpy as np
from scipy.signal import resample_poly
from tools.studio.music_mix import default_bgm_bed, DEFAULT_BGM_PROFILE
from tools.studio.editorial_captions import phrase_lines, PROTECTED
SR=48000
sample=lambda t:round(SR*t)
def pcm(path):
    data=sp.check_output(['ffmpeg','-loglevel','error','-i',str(path),'-ar',str(SR),'-ac','2','-f','f32le','-'])
    return np.frombuffer(data,'<f4').reshape(-1,2).copy()
def save(p,data):
    assert np.isfinite(data).all()
    with wave.open(str(p),'wb') as f:
        f.setparams((2,2,SR,0,"NONE",""))
        f.writeframes((np.clip(data,-1,1)*32767).astype('<i2').tobytes())
def fading(x,t=.008):
    n=min(sample(t),len(x)//2)
    x=x.copy()
    x[:n]*=np.linspace(0,1,n)[:,None]
    x[-n:]*=np.linspace(1,0,n)[:,None]
    return x
def tempo(pcm,ratio):
    data=sp.check_output(['ffmpeg','-v','error','-ar','48000','-ac','2','-f','f32le','-i','-','-af',f'atempo={ratio}','-f','f32le','-'],input=pcm.astype('f').tobytes())
    return np.frombuffer(data,'f').reshape(-1,2)
def rms(x):
    return float(np.sqrt((x*x).mean()))
def db(g):
    return 10**(g/20)
def level(x):
    return float(20*np.log10(max(1e-8,abs(x).max())))
def add(x,y,t):
    a=sample(t);n=min(len(y),len(x)-a)
    x[a:a+n]+=y[:n]
def norm(x,dbfs):
    # RMS of audible segments, excluding recording head and tail.
    a=x[:len(x)//960*960].reshape(-1,1920)
    loud=a[(a*a).mean(1)>.00018]
    return x * db(dbfs)/rms(loud)
START=[7.07,10.20,11.46,19.19,21.97,27.33,31.59,35.37,38.55,44.23,46.75,48.55,53.63,54.94,56.97]
# Audio starts, in seconds. Caption changes inside one voice are refined in the valleys.
CAP=[
 ["今年こそ\nゲームを作りたい。","何から始める？"],
 ["この5つ！"],
 ["Claude Proか\nChatGPT Pro。","使いたい\nフロンティアモデルと","利用上限を\n確認して選ぼう。"],
 ["ゲーム開発に、\n動画編集もしたいな。"],
 ["なら、起動したままに\nできるパソコンで、","離席中に\n動画を書き出そう。"],
 ["ChatGPTのセミナーや、","Claudeのアンバサダー\n主催イベントへ。"],
 ["最初にAIに\n何て頼んだか、","聞いてみよう。"],
 ["まず、遊べる1画面だけ\n作ってみよう！"],
 ["スペースキーでジャンプ。","穴を1つ越えたらゴール。"],
 ["遊んでみて！"],["あっ、ここ難しい！"],["じゃあ、穴の幅を\n半分にしよう。"],
 ["いけた！"],["最初のプレイヤー、\n見つけた！"],["あなたは今日、\n何を作る？"]]
SPLIT={0:[.61],2:[.403,.73],4:[.57],5:[.43],6:[.615],8:[.50]}
def prepvoice(d):
    records=read(HERE/'lines.json')
    voice=np.zeros((sample(DUR),2),dtype='f')
    timeline=[]
    for i,row in enumerate(records):
        p=AU/'voice/selected02'/(row['id']+'.wav')
        check=read(AU/'voice/selected02/manifest.json')['clips'][i]
        assert row['speaker']==check['speaker'] and check['id']==row['id']
        assert digest(p)==check['sha256']
        raw=pcm(p)
        # RMS gate only finds centres. Leave soft consonants and natural decays in place.
        a=np.where(abs(raw[:,0])>.010)[0]
        src=max(0,a[0]-sample(.08)); end=min(len(raw),a[-1]+sample(.116))
        x=raw[src:end]
        begin=START[i]-(a[0]-src)/SR
        limit=(START+[DUR])[i+1]-.12-begin
        ratio=max(1,len(x)/(limit*SR))
        if ratio>1:
            x=tempo(x,ratio+.007)
        assert ratio<1.30, (i,ratio)
        x=fading(norm(x,-17.7))
        add(voice,x,begin)
        length=len(x)/SR
        cap=CAP[i]
        assert ''.join(cap).replace('\n','')==''.join(row['caption']), (i,row,cap)
        prev=0; cuts=[]
        for frac in SPLIT.get(i,[]):
            cx=sample(length*frac)
            edge=min(range(cx-7680,cx+7681,480),key=lambda n:rms(x[n-1200:n+1200])+.023*abs(n-cx)/7680)
            cuts.append(edge/SR)
        pages=[]
        for j,txt in enumerate(cap):
            lines=phrase_lines(txt,886,68,protected=PROTECTED+('Claude Pro','ChatGPT Pro','フロンティアモデル'))
            assert len(lines)<=2,(i,lines)
            stop=cuts[j] if j<len(cuts) else min((START+[DUR+.1])[i+1]-.11-begin,length+.35)
            if i in [1,2,4,6,8,12]:stop=min(stop,{1:11,2:19,4:27,6:35,8:44,12:54.9}[i]-begin)
            pages.append(dict(start=round(begin+prev,3),end=round(begin+stop,3),text=txt))
            prev=stop
        timeline.append(dict(id=row['id'],speaker=row['speaker'],voice=check['voice'],start=round(begin,4),
                             stop=round(begin+length,4),ratio=ratio,sha256=digest(p),pages=pages))
        print(row['id'],round(begin,3),round(begin+length,3),round(ratio,3),[c["start"] for c in pages])
    save(d/"dialogue.wav",voice)
    write(d/"timeline.json",timeline)
    def stamp(t):
        ms=round(t*1000)
        return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'
    with (d/'captions.srt').open('x',encoding='utf8') as f:
        for j,c in enumerate((c for row in timeline for c in row['pages']),1):
            f.write(f"{j}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}\n\n")
    return voice,timeline
def effects(d):
    out=np.zeros((sample(DUR),2),dtype='f')
    op=pcm(OPEN)
    add(out,op*.91,0)
    snd=next(AU.glob('*-8s-*.wav'))
    fx=pcm(snd)
    events=[]
    def cue(name,start,a,b,peak,rate=1,source=fx):
        y=source[sample(a):sample(b)].copy()
        if rate!=1:y=resample_poly(y,100,round(100*rate),axis=0)
        y=fading(y,.012); y*=db(peak-level(y))
        add(out,y,start)
        events.append(dict(what=name,at=start,part=[a,b],pitch_rate=rate,peak=peak))
    cue("headline",1.36,.37,.72,-14,1.13)
    for i,t in enumerate(STEPS):
        cue("step "+str(i+1),t-.10,.37,.75,-11,.89+i*.075)
    cue("prototype keys",38.52,.05,2.55,-18,1,op)
    cue("run",41.95,4.78,5.06,-13,1,op)
    cue("jump",45.60,3.06,3.36,-13,1.12)
    cue("miss",46.49,4.61,4.92,-12,.56,fx[::-1])
    cue("width",49.62,.37,.77,-17,.72)
    cue("lock",50.96,4.79,5.07,-15,.82,op)
    cue("jump",51.85,3.06,3.36,-13,1.12)
    cue("land",52.86,4.8,5.1,-17,.73,op)
    cue("finish",53.5,3.065,4.4,-11,1.03)
    save(d/"effects.wav",out)
    write(d/"events.json",events)
    return out
def mix(d):
    d.mkdir(exist_ok=False)
    v,lines=prepvoice(d)
    fx=effects(d)
    raw=pcm(next(AU.glob('*-54.1s-*.wav')))
    n=sample(DUR-MUSIC_AT)
    bg=np.zeros_like(v)
    track=np.zeros((n,2),dtype='f')
    track[:min(n,len(raw))]=raw[:n]*db(-26.8)/rms(raw)
    runs=[]
    for q in lines:
        a,b=q['start']-MUSIC_AT,q['stop']-MUSIC_AT
        if runs and a-runs[-1][1]<1.04:runs[-1][1]=b
        else:runs.append([a,b])
    bed=default_bgm_bed(track,DUR-MUSIC_AT,runs,sample_rate=SR)
    # Cap all brief recoveries to keep the bed stable in pauses.
    t=np.arange(len(track))/SR
    gain=np.minimum(1,np.interp(t,[0,1.8,2.1,49,50,53.7],[.78,.78,.35,.35,.42,1]))
    limit=2.06*gain[:,None]*np.abs(track)
    bed=np.clip(bed,-limit,limit)
    add(bg,bed,MUSIC_AT)
    save(d/"music.wav",bg)
    total=v+fx+bg
    y=np.tanh(total*1.01)*.93
    save(d/"premaster.wav",y)
    def render(filt,dest):
        cmd=['ffmpeg','-v','info','-n','-i',str(d/'premaster.wav'),'-af',filt,'-ar','48000','-ac','2']
        r=sp.run(cmd+dest,capture_output=True,check=True)
        return json.loads(re.findall(r'\{\s*"input_i".*?\}',r.stderr.decode(errors='replace'),re.S)[-1])
    f='loudnorm=I=-15.8:TP=-1.7:LRA=9:print_format=json'
    src=render(f,['-f','null','-'])
    f+=f":measured_I={src['input_i']}:measured_LRA={src['input_lra']}:measured_TP={src['input_tp']}:measured_thresh={src['input_thresh']}:offset={src['target_offset']}:linear=true"
    stats=render(f,[str(d/'master.wav')])
    print(stats)
    write(d/'mix.json',dict(profile=dict(DEFAULT_BGM_PROFILE),groups=runs,levels=stats))
if __name__=='__main__':mix(AU/sys.argv[1])
