"""Check the encoded deliverable and compare each subtitle state against its layout."""
import hashlib
from visual import *
import json
from mix import loudness
def digest(path):
    return dict(bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
def check_movie(path):
    meta=load(HERE/'timeline.json')
    plan=meta['turns']
    count=plan[-1]['last']
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,color_space,color_primaries,color_transfer,width,height,pix_fmt,r_frame_rate,avg_frame_rate,sample_rate,channels,nb_frames,start_time,duration:format=duration,size','-of','json',str(path)]))
    v,a=data['streams']
    assert int(v['nb_frames'])==count and (v['width'],v['height'],v['pix_fmt'])==(1920,1080,'yuv420p')
    assert v['codec_name']=='h264' and a['codec_name']=='aac' and int(a['sample_rate'])==48000 and a['channels']==2
    assert all(abs(float(x['duration'])-meta['seconds'])<.025 for x in (v,a))
    assert all(v[k]=='bt709' for k in ('color_space','color_primaries','color_transfer'))
    assert count==6480 and v['avg_frame_rate']=='24/1' and v['r_frame_rate']=='24/1'
    assert sum(x['bridge'] for x in plan)==132 and {c['scene'] for x in plan for c in x['captions']}==set(range(-1,24))
    subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(path),'-map','0:v','-map','0:a','-f','null','-'],check=True)
    lvl=loudness(path)
    assert -18<=float(lvl['input_i'])<=-14 and float(lvl['input_tp'])<=-1
    print(v,a,lvl,flush=True)
    checks={}
    for row in plan:
        assert row['tempo']==1.2
        for c in row['captions']:
            frame=round((c['start']+c['end'])*FPS/2)
            checks[frame]=(row,c)
    m=Image.new('RGB',(4*416,math.ceil(len(checks)/4)*236))
    cap=cv2.VideoCapture(str(path));ix=0;results=[]
    marks=[3,34,58,82,96,134,167,214]+[f for row in plan if row['bridge'] for f in (row['last']+2,row['last']+6,row['last']+11)]+[6331,6336,6458,6465,6479]
    contact=Image.new('RGB',(5*260,math.ceil(len(marks)/5)*148))
    while cap.grab():
        if ix in marks:
            ok,frame=cap.retrieve()
            assert ok
            j=marks.index(ix)
            contact.paste(Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)).resize((258,145)),(j%5*260,j//5*148))
        if ix in checks:
            ok,bgr=cap.retrieve();assert ok
            row,c=checks[ix]
            ref=Image.new('RGB',(1920,1080))
            subtitle(ref,row,c)
            observed=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)
            gray=lambda a:cv2.cvtColor(a[895:1055,80:1840],cv2.COLOR_RGB2GRAY)>145
            g0=gray(np.asarray(ref));g1=gray(observed)
            iou=float((g0&g1).sum()/(g0|g1).sum())
            if iou<.88:raise ValueError((ix,iou))
            j=len(results);m.paste(Image.fromarray(observed).resize((413,233),Image.Resampling.LANCZOS),(416*(j%4),236*(j//4)))
            results.append(dict(frame=ix,scene=c['scene'],iou=round(iou,4)))
        ix+=1
    cap.release()
    contact.save(FR/'encoded-transitions.jpg',quality=94)
    assert len(results)==len(checks) and ix==count
    frames=FR if path.parent.name=='b' else path.parent
    m.save(frames/'encoded.jpg',quality=95)
    m.resize((m.width//2,m.height//2)).save(frames/'encoded-small.jpg',quality=92)
    qc=dict(media=digest(path),metadata=data,loudness=lvl,decoded_frames=ix,subtitle_iou=results,all_subtitles=len(checks),user_approved=False,published=False)
    save((HERE if path.parent.name=='b' else path.parent)/'qc.json',qc)
    print('decoded',ix,'captions',len(results),min(x['iou'] for x in results))
if __name__=='__main__':check_movie(Path(sys.argv[1]))
