"""End-to-end tests on actual decoded pictures and audio, in the locked 24 fps time base."""
from reel import *
import argparse, collections
import numpy as np
import cv2
cv2.setNumThreads(1)
PCM_RATE=48000
PCM_N=TOTAL*PCM_RATE//FPS

def packets(p,sel):
    cmd=['ffprobe','-v','error','-select_streams',sel,'-show_packets',
         '-show_entries','packet=pts,dts,duration,size,flags','-of','json',p]
    packets=json.loads(run(*cmd,stdout=sp.PIPE).stdout)['packets']
    return [(int(a['pts']),int(a['dts']),int(a['duration']),int(a['size']),a['flags']) for a in packets]

def pcm(p):
    samples=ff('-xerror','-i',p,'-map','0:a:0','-c:a','pcm_s32le','-f','s32le','-',stdout=sp.PIPE).stdout
    return np.frombuffer(samples,dtype='<i4').reshape(-1,2)
def digest(array):return hashlib.sha256(array.tobytes()).hexdigest()
def audio(p,ref=MASTER):
    data=next(x for x in inspect(p)['streams'] if x['codec_type']=='audio')
    assert (data['codec_name'],data['channels'],data['sample_rate'])==('aac',2,'48000'),p
    assert data['duration_ts']==PCM_N and data['start_pts']==0 and data['time_base']=='1/48000'
    bitstream=audio_sha(p)
    assert bitstream==TRACK==audio_sha(ref)
    a=packets(p,'a:0')
    assert a==packets(ref,'a:0')
    assert sum(r[2] for r in a)+a[0][0]==PCM_N
    x=pcm(p);y=pcm(ref)
    assert len(x)>=PCM_N and np.array_equal(x,y)
    # Hash all codec output as well as just the 179 s presentation interval.
    secs=x[:PCM_N].astype('float32').reshape(-1,PCM_RATE,2)/2**31
    peak=float(abs(secs).max());power=(secs**2).mean(1)
    return dict(aac_sha=bitstream,packets=len(a),first_pts=a[0][0],last_pts=a[-1][0],last_duration=a[-1][2],
                presentation_samples_per_channel=PCM_N,decoded_samples_per_channel=len(x),matches_reference=True,
                pcm_s32le_sha=digest(x),presented_s32le_sha=digest(x[:PCM_N]),peak=peak,
                silent_seconds=[int(i) for i in np.where(power.max(axis=1)<1.e-9)[0]])

def validation(p,landscape=False):
    """Check every decoded frame, the H.264 display order, scene boundaries and sample-accurate AAC."""
    info=inspect(p)
    video,a=info['streams']
    size=(1920,1080) if landscape else (1080,1920)
    assert size==(video['width'],video['height'])
    assert video['codec_name']=='h264' and video['pix_fmt']=='yuv420p'
    assert video['avg_frame_rate']=='24/1' and video['r_frame_rate']=='24/1'
    assert video['time_base']=='1/12288' and video['start_pts']==0
    assert video['duration_ts']==TOTAL*512 and int(video['nb_frames'])==TOTAL
    assert math.isclose(float(info['format']['duration']),TOTAL/FPS,abs_tol=1e-6)
    assert all(video[k]=='bt709' for k in ['color_space','color_transfer','color_primaries'])
    vp=packets(p,'v:0')
    times=sorted(v[0] for v in vp)
    assert times==list(range(0,TOTAL*512,512))
    assert all(v[2]==512 for v in vp)
    assert all(vp[k][1]-vp[k-1][1]==512 for k in range(1,len(vp)))
    if not landscape:
        keys={q[0]//512 for q in vp if 'K' in q[4]}
        assert all(c.start in keys for c in CUTS.values())
    # The error-on-decode option covers both streams. It also catches failures
    # concealed by a player which would skip forward to the next keyframe.
    ff('-xerror','-err_detect','explode','-i',p,'-map','0:v:0','-map','0:a:0','-f','null','-')
    audio_result=audio(p)
    return dict(name=p.name,sha256=sha(p),bytes=p.stat().st_size,size=size,rate=24,display_frames=len(vp),
                pts_step=512,time_base=video['time_base'],seconds=179,codec='H.264 / AAC',decode='passed',audio=audio_result)

def luminance_frames(p,w,h):
    cmd=['ffmpeg','-v','error','-xerror','-nostdin','-threads','4','-filter_threads','2','-i',p,
        '-an','-vf',f'scale={w}:{h}:flags=area,format=gray','-fps_mode','passthrough','-pix_fmt','gray',
        '-threads','1','-f','rawvideo','-']
    with sp.Popen([str(k) for k in cmd],stdout=sp.PIPE) as proc:
        try:
            while True:
                part=proc.stdout.read(w*h)
                if not part:break
                if len(part)!=w*h:raise EOFError(p)
                yield np.frombuffer(part,'uint8').reshape(h,w)
        finally:
            if proc.poll() is None:proc.stdout.close()
        if proc.wait():raise RuntimeError(p)

def scan(p,landscape=False):
    shape=(320,180) if landscape else (180,320)
    prev=None;values=[]
    for v in luminance_frames(p,*shape):
        mu=float(v.mean());sigma=float(v.std());mad=0. if prev is None else float(cv2.absdiff(v,prev).mean())
        values.append((mu,sigma,mad))
        prev=v
    levels=np.array(values)
    assert len(levels)==TOTAL
    by_shot=[]
    for n,c in CUTS.items():
        row=levels[c.start:c.stop]
        d=row[1:,2]
        by_shot.append(dict(cut=n,frames=c.length,average=round(row[:,0].mean(),2),minimum=round(row[:,0].min(),2),
              maximum=round(row[:,0].max(),2),boundary=round(row[0,2],3),median_motion=round(np.median(d),3),
              max_motion=round(d.max(),3),max_local_frame=int(np.argmax(d))+2,
              same_downsampled_luma=[int(i)+2 for i in np.where(d==0)[0]],
              near_flat=[int(i)+1 for i in np.where(row[:,1]<1.5)[0]]))
    return by_shot,levels

def viz_data(p,landscape=False):
    v=validation(p,landscape)
    by_shot,level=scan(p,landscape)
    np.savetxt(QC/(p.stem+'_luma.csv'),level,fmt='%.4f',delimiter=',',header='mean,stddev,mad',comments='')
    v['analysis']=by_shot
    v['near_flat']=sum(len(k['near_flat']) for k in by_shot)
    v['same_downsampled_luma']=sum(len(k['same_downsampled_luma']) for k in by_shot)
    jput(QC/(p.stem+'_audit.json'),v)
    print(v['name'],v['sha256'],v['near_flat'],v['same_downsampled_luma'],flush=True)
    return v

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('which',choices=['sound','cg','pair','both'])
    args=a.parse_args()
    QC.mkdir(exist_ok=True,parents=True)
    if args.which=='sound':
        assert sha(MASTER)==SOURCE_SHA
        print(audio(SOURCE/'master.m4a'))
    if args.which in ('cg','both'):viz_data(CG)
    if args.which in ('pair','both'):viz_data(AB,True)
