"""Decode the encoded deliverable, validate picture and sound, and record the edit."""
from layout import *
from PIL import Image, __version__ as pillow
import re,subprocess as sp,cv2, numpy as np
import game,actors
def check(name):
    d=R/name; info=read(d/'edit.json'); src=AU/info['mix']
    p=d/'AI-Start-Dash.mp4';thumb=d/'AI-Start-Dash-thumbnail.jpg'
    probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
    v,a=probe['streams']
    assert (v['width'],v['height'],v['r_frame_rate'],v['nb_frames'],v['codec_name'])==(W,H,'24/1',str(FPS*DUR),'h264')
    assert a['sample_rate']=='48000' and a['channels']==2 and a['codec_name']=='aac'
    assert all(abs(float(c['duration'])-DUR)<.025 for c in (v,a))
    assert Image.open(thumb).size==(W,H)
    assert game._physics(1.6,.5,80)[2]=='fall' and game._physics(2.25,.5,40)[2]=='cheer'
    proc=sp.run(['ffmpeg','-hide_banner','-v','info','-xerror','-i',str(p),'-vf',
        'blackdetect=d=0.12:pic_th=0.98:pix_th=0.045,freezedetect=n=-53dB:d=1.4',
        '-af','loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,check=True)
    log=proc.stderr.decode('utf8','replace')
    levels=json.loads(re.findall(r'\{\s*"input_i".*?\}',log,re.S)[-1])
    assert -18<=float(levels['input_i'])<=-14 and float(levels['input_tp'])<=-1,levels
    warnings=[line for line in log.splitlines() if 'black_start' in line or 'freeze_' in line]
    caps=[q for l in read(src/'timeline.json') for q in l['pages']]
    assert all(0<=q['start']<q['end']<=DUR for q in caps)
    assert all(a['end']<=b['start'] for a,b in zip(caps,caps[1:]))
    assert digest(src/'captions.srt')==digest(d/'AI-Start-Dash.ja.srt')
    assert actors._complete(actors.prepare())
    groups={}
    for key in actors.LIPS:
        frames=[actors.prepare()/key/f'{i:03d}.png' for i in range(124)]
        groups[key]=dict(frames=len(frames),bytes=sum(p.stat().st_size for p in frames),
            sha256=hashlib.sha256(''.join(map(digest,frames)).encode()).hexdigest())
    files={}
    for path in [p,thumb,d/'AI-Start-Dash.ja.srt',src/'master.wav',src/'timeline.json',src/'events.json',
            *sorted(AU.glob('*.wav')),*sorted((AU/'voice/selected02').glob('*.wav')),
            *sorted((SRC/'refs/_private').glob('*.jpg')),OPEN,FONT,*sorted(HERE.glob('*.py')),HERE/'lines.json',HERE/'retakes.json']:
        key=path.relative_to(MEDIA).as_posix() if path.is_relative_to(MEDIA) else path.name
        files[key]=dict(bytes=path.stat().st_size,sha256=digest(path))
    rec=dict(duration=DUR,fps=FPS,frames=FPS*DUR,dimensions=[W,H],codec=v['codec_name'],audio=a['codec_name'],
        channels=a['channels'],rate=a['sample_rate'],lufs=float(levels['input_i']),true_peak=float(levels['input_tp']),
        decode='ok',warnings=warnings,cues=len(caps),approved_plan=True,edit=name,**{'audio_mix':info['mix']},
        python=sys.version.split()[0],pillow=pillow,opencv=cv2.__version__,numpy=np.__version__,
        ffmpeg=sp.check_output(['ffmpeg','-version']).decode().split()[2],actor_groups=groups,files=files)
    print({k:v for k,v in rec.items() if k not in ('files','actor_groups')})
    write(d/'verification.json',rec)
if __name__=='__main__':check(sys.argv[1])
