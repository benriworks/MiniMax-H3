"""Full decode followed by checks on the encoded captions and the eleven interstitials."""
from art import *
def check_movie(version):
    path=REN/version/(NAME+'.mp4')
    plan=load(HERE/'edit.json')
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,pix_fmt,r_frame_rate,avg_frame_rate,sample_rate,channels,nb_frames,start_time,duration:format=duration,size','-of','json',str(path)]))
    v,a=info['streams']
    count=round(FPS*plan['seconds'])
    assert int(v['nb_frames'])==count and (v['width'],v['height'],v['pix_fmt'])==(1080,1920,'yuv420p')
    assert v['codec_name']=='h264' and a['codec_name']=='aac' and int(a['sample_rate'])==48000 and a['channels']==2
    assert all(abs(float(s['duration'])-plan['seconds'])<.025 for s in (v,a))
    subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(path),'-map','0:v','-map','0:a','-f','null','-'],check=True)
    lvl=loudness(path)
    assert -18<=float(lvl['input_i'])<=-14 and float(lvl['input_tp'])<=-1
    print(v,a,lvl,flush=True)
    checks={};markers=[]
    for r in plan['turns']:
        assert ''.join(c['text'].replace('\n','') for c in r['captions'])==rows[r['idx']]['display']
        for c in r['captions']:
            checks[round((c['start']+c['end'])*FPS/2)]=(r,c)
        if r['first']!=r['cut']:
            markers.append(r['first']+4)
            checks[markers[-1]]=(r,None)
    assert len(markers)==11
    n=0; results=[]; previews=[]
    cap=cv2.VideoCapture(str(path))
    while cap.grab():
        if n in checks:
            ok,arr=cap.retrieve();assert ok
            frame=cv2.cvtColor(arr,cv2.COLOR_BGR2RGB)
            r,c=checks[n]
            if c:
                im=Image.new('RGB',(W,H),NIGHT)
                captions(im,c['text'],accent(r['idx']))
                y0,y1=1310,1540
            else:
                im=bridge(r['idx'],4)
                y0,y1=590,1180
            mask=lambda f:cv2.cvtColor(f[y0:y1,30:980],cv2.COLOR_RGB2GRAY)>140
            g=mask(frame);h=mask(np.asarray(im))
            iou=float((g&h).sum()/(g|h).sum())
            assert iou>.91,(n,iou)
            results.append(dict(frame=n,idx=r['idx'],kind='caption' if c else 'transition',iou=round(iou,5)))
            previews.append(Image.fromarray(frame).resize((360,640),Image.Resampling.LANCZOS))
        n+=1
    cap.release()
    assert n==count and len(results)==len(checks)
    sheet=Image.new('RGB',(4*360,640*math.ceil(len(results)/4)),NIGHT)
    for j,pic in enumerate(previews):sheet.paste(pic,((j%4)*360,(j//4)*640))
    sheet.save(FR/('encoded-'+version+'.jpg'),quality=95)
    sheet.resize((800,round(sheet.height*800/sheet.width))).save(FR/('review-'+version+'.jpg'),quality=94)
    qc=dict(media=digest(path),metadata=info,loudness=lvl,decoded_frames=n,samples=results,subtitles=len(checks)-11,transitions=11,edition=version,user_approved=False,published=False)
    save(REN/version/'qc.json',qc)
    print('frames',n,'subtitles',len(checks)-11,'markers',len(markers),'min IoU',min(x['iou'] for x in results))
if __name__=='__main__':check_movie(sys.argv[1])
