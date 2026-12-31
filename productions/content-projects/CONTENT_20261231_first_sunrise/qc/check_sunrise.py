"""Independent QC of this production's trusted 29-second exports."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import cv2
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate

ROOT=Path("E:/CodexMedia/Projects/FirstSunrise2027")
FRAMES=870
SR=48000
FPS=30
SECONDS=29
POINTS=(0,18,50,63,75,89,101,125,164,178,208,246,271,279,291,327,379,
        392,407,437,468,503,532,555,577,615,651,679,690,701,719,740,768,812,845,869)
TRANSITIONS=(385,386,387,388,389,390,553,554,555,556)

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def record(path, data):
    with path.open('x',encoding='utf8') as f:
        json.dump(data,f,allow_nan=False,indent=2,ensure_ascii=False)
        f.write('\n')

def run_skill(directory,label,*args):
    exe=shutil.which("ffmpeg-skill") or str(Path.home()/"AppData/Local/ffmpeg-skill/bin/ffmpeg-skill.exe")
    result=subprocess.run([exe,*map(str,args),"--json"],cwd=directory,capture_output=True,timeout=200)
    if result.stderr:
        (directory/(label+'.txt')).write_bytes(result.stderr)
    doc=json.loads(result.stdout)
    record(directory/(label+'.json'),doc)
    if result.returncode and not doc.get('checks'):
        raise RuntimeError(doc.get('error','FFmpeg skill failed'))
    return doc

def stream_test(movie,folder,fail):
    meta=json.loads(subprocess.check_output(
        ['ffprobe','-v','error','-show_streams','-of','json',movie],timeout=100))
    record(folder/'streams.json',meta)
    streams=meta['streams']
    assert len(streams)==2
    v,a=[next(s for s in streams if s['codec_type']==kind) for kind in ('video','audio')]
    if (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],v['pix_fmt'])!=('h264',1080,1920,'30/1','yuv420p'):
        fail.append('Unexpected video stream')
    if (a['codec_name'],a['channels'],int(a['sample_rate']))!=('aac',2,SR):
        fail.append('Unexpected audio stream')
    durations=[float(s['duration']) for s in (v,a)]
    if abs(durations[0]-SECONDS)>.001 or abs(durations[1]-SECONDS)>.023:
        fail.append('Unexpected duration')
    if any(abs(float(s['start_time']))>.001 for s in (v,a)):
        fail.append('Nonzero stream origin')
    pts=json.loads(subprocess.check_output(
        ['ffprobe','-v','error','-select_streams','v:0','-show_frames',
         '-show_entries','frame=best_effort_timestamp_time','-of','json',movie],timeout=150))
    times=np.asarray([float(f['best_effort_timestamp_time']) for f in pts['frames']])
    if len(times)!=FRAMES:
        fail.append('Unexpected video frame count')
    edge=float(np.max(np.abs(times-np.arange(len(times))/FPS))*1000.)
    if edge>.5:
        fail.append('Unexpected video time stamps')
    return dict(video_s=durations[0],audio_s=durations[1],decoded_pts=len(times),
                max_pts_error_ms=round(edge,5),dimensions=[v['width'],v['height']],fps=v['avg_frame_rate'],
                color=v.get('color_space'),video=v['codec_name'],audio=a['codec_name'],sr=int(a['sample_rate']))

def skill_test(movie,folder,fail):
    checks=run_skill(folder,"shorts","check",movie,"--platform","youtube-shorts","--content")
    rows={row['id']:row for row in checks['checks']}
    notes={k:v['status']+' '+str(v.get('value','')) for k,v in rows.items() if v['status'] in ['WARN','FAIL']}
    for k,v in rows.items():
        if v['status']=='FAIL':
            fail.append('ffmpeg-skill '+k+' '+str(v.get('value')))
    peak=float(rows['true_peak']['measured'])
    if peak>-1:
        fail.append('True peak above -1 dBTP')
    return dict(status=checks['status'],lufs=rows['loudness']['measured'],dbtp=peak,review=notes)

def visual_test(movie,folder,fail):
    cap=cv2.VideoCapture(str(movie))
    assert cap.isOpened()
    prev=None
    motion=[]
    black=[]
    count=0
    sampled=[]
    bright=[]
    light={}
    cuts=[]
    while True:
        ok,im=cap.read()
        if not ok:
            break
        assert im.shape==(1920,1080,3)
        # Simulate a 360-pixel phone preview without sharpening.
        small=cv2.resize(im,(360,640),interpolation=cv2.INTER_AREA)
        gray=cv2.cvtColor(small,cv2.COLOR_BGR2GRAY)
        if count in POINTS:
            sampled.append(small)
        if count in TRANSITIONS:
            cuts.append(np.vstack((small[45:140],small[402:516])))
        if count in (208,246,327,379,468,532,615,651):
            # Absolute probes at the center of the optical cross section.
            def rgb(x,y):
                return np.rint(im[y-2:y+3,x-2:x+3].mean(axis=(0,1))[::-1]).astype(int).tolist()
            light[count]=dict(site=rgb(782,1050),noon=rgb(782,955),
                              morning_entry=rgb(219,1050),morning_exit=rgb(735,1050))
        bright.append(float(gray.mean()))
        if np.max(gray)<22 or np.count_nonzero(gray>=28)<gray.size*.008:
            black.append(count)
        if prev is not None:
            motion.append(float(cv2.absdiff(gray,prev).mean()))
        prev=gray
        count+=1
    cap.release()
    if count!=FRAMES:
        fail.append('Incomplete video decode')
    if black:
        fail.append('Black frame candidate')
    static=[]
    first=None
    for i,d in enumerate(motion+[999.]):
        if d<.015 and first is None:
            first=i
        if d>=.015 and first is not None:
            if i-first>=15:
                static.append([first,i])
            first=None
    # Labels are outside the video image so even the margins can be checked.
    for i in range(0,len(sampled),9):
        sheet=np.full((3*675,3*364,3),19,dtype=np.uint8)
        for j,frame in enumerate(sampled[i:i+9]):
            x=(j%3)*364+2
            y=(j//3)*675
            sheet[y:y+640,x:x+360]=frame
            frame_num=POINTS[i+j]
            cv2.putText(sheet,f'{frame_num:03} / {frame_num/30:.2f}s',(x+7,y+662),
                        cv2.FONT_HERSHEY_SIMPLEX,.55,(220,220,220),1,cv2.LINE_AA)
        path=folder/f'phone-{1+i//9:02}.jpg'
        assert cv2.imwrite(str(path),sheet,[cv2.IMWRITE_JPEG_QUALITY,96])
    record(folder/'motion.json',dict(luma=bright,delta=motion,samples=POINTS,light_rgb=light))
    cutsheet=np.vstack([np.hstack(cuts[i:i+2]) for i in range(0,len(cuts),2)])
    assert cv2.imwrite(str(folder/'transitions.jpg'),cutsheet,[cv2.IMWRITE_JPEG_QUALITY,97])
    return dict(frames=count,black_candidates=black,static_ranges_0_5s=static,sampled=len(sampled),
                min_mean_luma=round(min(bright),3),max_mean_luma=round(max(bright),3),
                delta_p0_p50_p100=np.round(np.percentile(motion,[0,50,100]),4).tolist())

def text_test(layout,fail):
    meta=json.loads(layout.read_text(encoding='utf8'))
    assert meta['frames']==FRAMES and meta['rate']==FPS
    labels=meta['labels']
    edges=np.asarray([l['box'] for l in labels])
    safe=[int(x) for x in (*edges.min(axis=0)[:2],*edges.max(axis=0)[2:])]
    if safe[0]<52 or safe[1]<110 or safe[2]>952 or safe[3]>1618:
        fail.append('Review caption bounds')
    overlaps=[]
    for i,a in enumerate(labels):
        for b in labels[:i]:
            start=max(a['start'],b['start'])
            end=min(a['end'],b['end'])
            if end<start:
                continue
            x,y,u,v=a['box']
            l,t,r,s=b['box']
            if min(u,r)>max(x,l) and min(v,s)>max(y,t):
                overlaps.append([a['display'],b['display'],start,end])
    return dict(count=len(labels),bounds=safe,smallest_size=min(l['size'] for l in labels),
                potential_overlap=overlaps)

def pcm(path,encoded=False):
    sr,arr=wavfile.read(path)
    assert sr==SR and arr.ndim==2 and arr.shape[1]==2
    assert np.issubdtype(arr.dtype,np.signedinteger)
    assert (0<=len(arr)-SECONDS*SR<1024 if encoded else len(arr)==SECONDS*SR)
    return arr[:SECONDS*SR].astype('float64')/float(2**(arr.dtype.itemsize*8-1))

def xcorr(a,b,start,stop):
    """Lag of decoded signal a relative to reference b, searched within 50ms."""
    left,right=round(start*SR),round(stop*SR)
    radius=round(.050*SR)
    lo=max(0,left-radius)
    hi=min(len(a),right+radius)
    aa=a[lo:hi].mean(axis=1)
    bb=b[left:right].mean(axis=1)
    corr=correlate(aa,bb,mode="valid",method="fft")
    k=int(np.argmax(corr))
    lag=k+lo-left
    power=np.linalg.norm(aa[k:k+len(bb)])*np.linalg.norm(bb)
    return int(lag),float(corr[k]/max(power,1e-12))

def rms(x):
    return 10*math.log10(max(1e-12,float(np.mean(x*x))))

def audio_test(movie,stems,folder,fail):
    manifest=json.loads((stems/'timeline.json').read_text(encoding='utf8'))
    assert len(manifest['lines'])==7
    for key,value in manifest['artifacts'].items():
        path=stems/(key+'.wav')
        assert path.stat().st_size==value['bytes'] and digest(path)==value['sha256']
    master,voice,fx=[pcm(stems/(key+'.wav')) for key in ('mix','voice','effects')]
    residual=float(np.max(np.abs(master-voice-fx))*32768.)
    if residual>1:
        fail.append('Mix differs from declared voice and effects')
    run_skill(folder,"extract","edit",movie,"-o",folder/'decoded.wav')
    a=pcm(folder/'decoded.wav',True)
    lines=[]
    for item in manifest['lines']:
        start,stop=item['onset_s'],item['offset_s']
        lag,score=xcorr(a,master,start,stop)
        lagvoice,vscore=xcorr(a,voice,start,stop)
        region=slice(round(start*SR),round(stop*SR))
        lines.append(dict(id=item['id'],start=start,end=stop,
                          frames=[round(start*FPS),round(stop*FPS)],master_lag_samples=lag,
                          master_corr=round(score,6),voice_lag_samples=lagvoice,voice_corr=round(vscore,6),
                          voice_over_fx_db=round(rms(voice[region])-rms(fx[region]),2)))
        if abs(lag)>32 or score<.96 or abs(lagvoice)>SR//FPS:
            fail.append('Voice sync '+item['id'])
    cues=[]
    for event in manifest['cues']:
        lag,score=xcorr(a-voice,fx,event['on'],event['end'])
        cues.append(dict(source=event['source'],start=event['on'],lag_samples=lag,
                         corr=round(score,5)))
        if score>.5 and abs(lag)>SR//FPS:
            fail.append('Effects sync '+event['source'])
    record(folder/'decoded_sync.json',dict(voice=lines,effects=cues))
    return dict(stem_error_lsb=residual,voice=lines,
                effects_cues=len(cues),min_effects_corr=min(r['corr'] for r in cues),
                max_effects_lag_samples=max(abs(r['lag_samples']) for r in cues),
                mix_sha256=manifest['artifacts']['mix']['sha256'])

def run(root,version,number):
    movie=root/'Exports'/version/f'sunrise-v{int(version[1:]):02}.mp4'
    stems=root/'Audio'/version
    assert all(f.is_file() for f in (movie,stems/'mix.wav',stems/'timeline.json'))
    folder=root/'Renders'/version/'qc'/f'run-{number:02}'
    folder.mkdir(parents=True,exist_ok=False)
    for key in ('TMP','TEMP','TMPDIR'):
        os.environ[key]=str(folder)
    fail=[]
    summary=dict(version=version,file=movie.name,bytes=movie.stat().st_size,sha256=digest(movie),failures=fail)
    summary['streams']=stream_test(movie,folder,fail)
    summary['skill']=skill_test(movie,folder,fail)
    print(summary['skill'],flush=True)
    summary['video']=visual_test(movie,folder,fail)
    summary['text']=text_test(root/'Renders'/version/'layout.json',fail)
    print(summary['video'],flush=True)
    summary['audio']=audio_test(movie,stems,folder,fail)
    record(folder/'summary.json',summary)
    print(folder)
    print('failures',fail)
    return int(bool(fail))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('version',choices=['v001','v002'])
    parser.add_argument('--run',type=int,default=1)
    parser.add_argument('--root',type=Path,default=ROOT)
    args=parser.parse_args()
    raise SystemExit(run(args.root.resolve(),args.version,args.run))
