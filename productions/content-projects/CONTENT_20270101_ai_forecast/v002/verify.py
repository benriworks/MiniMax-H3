"""Read exported frames and audio, validate the independent delivery package."""
from art import *
import PIL,platform
def asset(p):
    return dict(path=p.relative_to(HOME).as_posix(),bytes=p.stat().st_size,sha256=digest(p))
def main():
    plan=load(HERE/'edit.json')
    m=EXP/(NAME+'.mp4')
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,nb_frames,width,height,avg_frame_rate,duration,sample_rate,channels','-of','json',m]))['streams']
    vid,aud=streams
    n=plan['frames']
    assert (vid['width'],vid['height'],vid['codec_name'],vid['avg_frame_rate'],int(vid['nb_frames']))==(1080,1920,'h264','24/1',n)
    assert aud['codec_name']=='aac' and int(aud['sample_rate'])==48000 and aud['channels']==2
    assert all(abs(float(s['duration'])-n/24)<.03 for s in streams)
    ff('-v','error','-xerror','-i',m,'-map','0:v:0','-map','0:a:0','-f','null','-')
    meter=loud(m)
    assert -18<=float(meter['input_i'])<=-14 and float(meter['input_tp'])<=-1
    assert [r['rank'] for r in plan['turns'] if r['type']=='rank']==[5,4,3,2,1]
    assert all(abs(b-a-.25)<.001 for a,b in plan['sfx_hits'])
    sel=[r['first']+int((r['stop']-r['first'])*fraction) for r in plan['turns'] for fraction in (.17,.72)]
    tt=[round(k/24,4) for k in sel]
    indices=[(row['first']-1,row['first']+1,row['first']+7,row['stop']-1) for row in plan['turns'] if row['type']=='rank']
    ranks=[i for group in indices for i in group]
    small={}
    cap=cv.VideoCapture(str(m));bad=[];previous=None;deltas=[];cnt=0
    for i in range(n):
        ok,f=cap.read();assert ok
        thumb=cv.resize(f,(90,160),interpolation=cv.INTER_AREA)
        if previous is not None:deltas.append(round(float(cv.absdiff(thumb,previous).mean()),4))
        previous=thumb
        if thumb.std()<6:bad.append(i)
        if i in sel+ranks:
            small[i]=cv.resize(f,(216,384),interpolation=cv.INTER_AREA)
        cnt+=1
    assert not bad and cnt==n
    cap.release()
    for name,ids,cols in [('review',sel,7),('transitions',ranks,4)]:
        mosaic=np.concatenate([np.concatenate([small[k] for k in ids[j:j+cols]],axis=1) for j in range(0,len(ids),cols)])
        assert cv.imwrite(str(FR/(name+'.jpg')),mosaic)
    segments=[]
    a=pcm(m,1).ravel()
    for t in plan['turns']:
        f,l=t['first'],t['stop']
        rms=round(10*np.log10(np.mean(a[f*1000:l*1000]**2)).item(),3)
        segments.append(dict(index=t['i'],rms_dbfs=rms,changed=sum(1 for v in deltas[f:l-1] if v>.025),frames=l-f))
        assert rms>-38 and segments[-1]['changed']>(l-f)*.55
    files=sorted(EXP.glob(NAME+'*'))
    assert len(files)==5
    inputs=[OSRC/'kimono.png',OLD/plan['score'],OLD/plan['jingle']]
    usages={}
    for clip in ['greet','him','her','goodbye']:
        folder=OSRC/clip;source=folder/'source.mp4'
        meta=load(folder/'generation.json')
        assert digest(source)==meta['sha256'] and meta['image_sha256']==digest(OSRC/'kimono.png')
        inputs.append(source)
        usages[clip]=dict(seconds=meta['seconds'],provider_seconds=meta['provider_seconds'],usage=meta['usage'])
    for clip in ['lab','world','robots']:
        folder=SRC/clip;source=folder/'source.mp4'
        meta=load(folder/'generation.json')
        assert digest(source)==meta['sha256'] and meta['prompt_sha256']==digest(HERE/'cuts'/(clip+'.json'))
        inputs.append(source)
        usages[clip]=dict(seconds=meta['seconds'],provider_seconds=meta['provider_seconds'],usage=meta['usage'])
    for row in plan['turns']:
        for c in row['caps']:
            assert c['end']>c['start']
            for line in c['text'].split('\n'):
                assert stamp(line,68,'white',6,INK).width<=895,line
        if row['edition']=='v001':
            frozen=HOME/'Renders/v001/cut01'/f"shot-{row['i']:02}.mp4"
            assert digest(frozen)==digest(REN/'cut01'/frozen.name)
            inputs.append(frozen)
    for item in load(HERE.parent/'inputs.json')['outputs']:
        assert digest(HOME/item['path'])==item['sha256']
    inputs.extend(HOME/'Audio'/t['edition']/'outputs'/t['take']/'voice.wav' for t in plan['turns'])
    save(HERE/'inputs.json',dict(inputs=list(map(asset,inputs)),h3=usages,outputs=list(map(asset,files)),python=platform.python_version(),pillow=PIL.__version__,cv=cv.__version__,numpy=np.__version__,ffmpeg=ff('-version').stdout.decode().splitlines()[0],fonts={f:digest(Path('C:/Windows/Fonts')/f) for f in ['NotoSansJP-VF.ttf','NotoSerifJP-VF.ttf']}))
    qc=dict(streams=streams,decoded=cnt,low_variance_frames=bad,loudness=meter,segments=segments,transition_samples=ranks,review_seconds=tt,caption_states=sum(len(t['caps']) for t in plan['turns']),credits='Original Sound score and double taiko, Gemini voices',submitted_to_youtube=False,user_approved=False)
    save(HERE/'qc.json',qc)
    print(streams, cnt, meter['input_i'],meter['input_tp'],qc['caption_states'],flush=True)
if __name__=='__main__':main()
