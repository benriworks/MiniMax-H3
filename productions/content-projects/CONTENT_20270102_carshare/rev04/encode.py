"""Encode the completed portrait and check both the file and decoded picture."""
import os,cv2 as cv,sys,subprocess as sp,numpy as np,json,hashlib,shutil,wave
from pathlib import Path
from picture import board,samples,shots,cards,f,FRAMES,FPS,idx
from scipy.signal import correlate,correlation_lags
root=Path(sys.argv[1]);v=sys.argv[2];job=Path(__file__).parent
r=root/'Renders'/v;e=root/'Exports'/v; wav=root/'Audio/v004/mix.wav'
mp=e/('carshare-'+v+'.mp4')
def get(*args):return sp.check_output(args)
if 'review' in sys.argv:
    r=r/'review';r.mkdir(exist_ok=True);mp=e/'carshare-review.mp4'
if 'encode' in sys.argv:
    # Explicit full-range MJPEG -> limited-range Rec.709, remove all source metadata.
    sp.run(['ffmpeg','-n','-nostdin','-loglevel','error','-i',root/'Renders'/v/'film.avi','-i',wav,'-map','0:v','-map','1:a','-map_metadata','-1','-vf','scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p','-c:v','h264_nvenc','-preset','p6','-tune','hq','-rc','vbr','-cq','26' if 'review' in sys.argv else '18','-b:v','3800k' if 'review' in sys.argv else '10500k','-maxrate','4700k' if 'review' in sys.argv else '18M','-bufsize','6M' if 'review' in sys.argv else '25M','-g','60','-bf','3','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',mp],check=True)
    print(mp.name,mp.stat().st_size,flush=True)
if 'qc' in sys.argv:
    stream=json.loads(get('ffprobe','-v','error','-of','json','-show_entries','stream=duration,codec_name,r_frame_rate,width,height,nb_frames,sample_rate,channels',mp))['streams']
    video,audio=stream; assert all(abs(float(meta['duration'])-FRAMES/FPS)<.02 for meta in stream)
    assert (video['width'],video['height'],video['r_frame_rate'],video['codec_name'],audio['sample_rate'],audio['channels'])==(1080,1920,'30/1','h264','48000',2)
    pick=sorted(set([0,FRAMES-1]+samples+[f(s[0])+d for s in shots+cards for d in (-1,0) if f(s[0])+d>=0]+list(range(0,FRAMES,15))))
    cap=cv.VideoCapture(str(mp))
    pics={};last=None;diff=[];black=[];center_blank=[];n=0
    while True:
        ok,p=cap.read()
        if not ok:break
        if n in pick:pics[n]=cv.resize(p,(270,480),interpolation=cv.INTER_AREA)
        g=cv.cvtColor(cv.resize(p,(90,160),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
        if g.max()<60:black.append(n)
        if np.mean(g[49:93,8:82]<10)>.91:center_blank.append(n)
        if last is not None:diff.append(float(cv.absdiff(g,last).mean()))
        last=g;n+=1
    cap.release()
    assert n==FRAMES and not black
    check=[max(0,j-1) for j in range(1,n-15) if max(diff[j:j+15])<.3]
    def is_still(n):
        shot=shots[idx(shots,n)]
        return shot[1].startswith('@') or shot[2]==shot[3]
    holds=len(check)
    check=[k for k in check if not any(is_still(z) for z in range(k,k+16))]
    def grid(name,nums,width,cols):
        path=r/(name+'.jpg')
        if path.exists():return
        cv.imwrite(str(path),board([pics[j] for j in nums],cols,width),[1,94])
    grid('quick',samples,235,6)
    for part in range(0,len(pick),24):
        grid(f'check{part//24}',pick[part:part+24],228,6)
    with wave.open(str(wav)) as w:
        ref=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).mean(axis=1)
    dec=np.frombuffer(get('ffmpeg','-v','error','-xerror','-i',mp,'-vn','-ac','1','-ar','48000','-f','s16le','-'),np.int16).astype('float64')[:len(ref)]
    assert len(ref)==FRAMES*1600 and len(dec)==len(ref)
    lags=[]
    for a in np.arange(0,59,2):
        x=ref[48000*a:48000*(a+2)];y=dec[48000*a:48000*(a+2)]
        lag=int(correlation_lags(len(x),len(y))[np.argmax(correlate(x,y))])
        lags.append(lag)
    assert max(map(abs,lags))<=2
    p=sp.run(['ffmpeg-skill','check',mp,'--platform','shorts','--content','--lufs','-16','--json'],capture_output=True)
    if not (r/'shorts.json').exists():(r/'shorts.json').write_bytes(p.stdout)
    meter=sp.run(['ffmpeg','-hide_banner','-nostats','-i',mp,'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=8:print_format=json','-f','null','-'],capture_output=True)
    stats=json.JSONDecoder().raw_decode(meter.stderr[meter.stderr.rfind(b'{'):].decode('utf8'))[0]
    with mp.open('rb') as fd:digest=hashlib.file_digest(fd,'sha256').hexdigest()
    summary=dict(file=mp.name,sha256=digest,bytes=mp.stat().st_size,streams=stream,frames=n,black=black,center_blank=center_blank,static_windows=holds,unexpected_static=check,lag_samples=lags,lufs=stats['input_i'],peak=stats['input_tp'],skill_exit=p.returncode,contact_frames=pick)
    assert -18<=float(summary['lufs'])<=-14 and float(summary['peak'])<=-1
    with (r/'qc.json').open('x') as fd:json.dump(summary,fd,indent=2)
    print({k:v for k,v in summary.items() if k!='contact_frames'})
    if p.returncode:print(p.stderr.decode('utf8','replace')[:350])
