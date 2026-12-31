"""Audit encoded RGB landmarks and the sample-aligned WAV before parent assembly."""
import json,subprocess
import cv2,numpy as np
from scipy.io import wavfile
from demo import button,FR,OUT,SOUND,HERE,ROOT,SOURCE
from edit_sound import source,fade,knee,SR,hashfile,resample,data
def rec(p):return dict(bytes=p.stat().st_size,sha256=hashfile(p))
def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
         'stream=codec_name,profile,width,height,color_space,color_range,color_transfer,color_primaries,pix_fmt,nb_frames,r_frame_rate,time_base,duration,start_time',
         '-of','json',str(path)]))['streams']
def verify():
    file=OUT/'intro.mp4'
    stream,=probe(file)
    assert [stream[x] for x in ['width','height','color_space','color_range','pix_fmt','codec_name']]==[1920,1080,'bt709','tv','yuv420p','h264']
    # Only the matrix and range were retained by this encoder. Log the other two explicitly.
    for field in ('color_transfer','color_primaries'):
        if field not in stream:stream[field]='unknown'
        assert stream[field] in ('unknown','bt709')
    assert int(stream['nb_frames'])==216 and stream['r_frame_rate']=='24/1' and float(stream['duration'])==9.
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(file),'-f','null','-'],check=True)
    v=cv2.VideoCapture(str(file));pm=0
    checks=[0,9,10,33,34,44,58,82,89,90,96,112,133,134,135,147,181,203,204,215]
    sheet=np.zeros((5*227,4*402,3),np.uint8)
    switch={};flash={};frames={};first={}
    while True:
        ok,x=v.read()
        if not ok:break
        if pm in checks:
            j=checks.index(pm);l=402*(j%4);t=227*(j//4)
            sheet[t:t+225,l:l+400]=cv2.resize(x,(400,225),interpolation=cv2.INTER_AREA)
        if pm<90:
            B,G,R=cv2.split(x[230:960,:940])
            warm=np.logical_and(np.logical_and(R>185,G>133),R.astype(float)-B>45)
            if pm%24 in (9,10,11):switch[pm]=int(warm.sum())
            view=cv2.resize(x[:,:880],(220,270),interpolation=cv2.INTER_AREA)
            if pm<24:first[pm]=view
            else:frames[pm]=float(cv2.absdiff(view,first[pm%24]).mean())
        elif pm in (133,134,135,203,204,205):
            flash[pm]=round(float(x.mean()),3)
        pm+=1
    v.release()
    assert pm==216 and max(frames.values())<3.
    assert all(switch[f]>switch[f-1]*2 for f in (10,34,58,82))
    assert all(flash[f]>flash[f-1] and flash[f]>flash[f+1] for f in (134,204))
    assert cv2.imwrite(str(FR/'check-encoded.jpg'),sheet,[cv2.IMWRITE_JPEG_QUALITY,96])
    poses=[button(j/25) for j in range(26)]
    assert all(im.size==(700,720) and im.mode=='RGB' for im in poses)
    info=json.loads((SOURCE/'sound.json').read_text(encoding='utf8'))
    expected,events=data()
    for key,record in info['outputs'].items():
        p=SOUND/(key+'.wav')
        rate,x=wavfile.read(p)
        assert rate==24000 and x.dtype==np.int16 and x.shape==(record['samples'],2)
        assert record['sha256']==hashfile(p) and np.array_equal(x,resample(expected[key]))
    # Check isolated transients. The charge deliberately overlaps the jet ignition by 117 ms.
    error={}
    for v in events:
        if 'frame' not in v:continue
        key=v['name']
        raw,attack=source(key)
        a,b=v['slice_48k'];seg=raw[a:b]*10**(v['gain_db']/20)
        fade(seg,min(attack-a,144)/SR,v['fade_out_s'])
        if key in ('camera','lock'):knee(seg)
        y=np.zeros((9*SR,2))
        i=v['start_sample_48k'];y[i:i+len(seg)]=seg
        z=np.abs(resample(y*10**(-1.8/20)).astype(float)).max(1)
        sample=int(np.flatnonzero(z>=z.max()*.05)[0])
        error[key]=dict(measured_sample_24k=sample,delta_ms=round((sample-v['frame']*1000)/24,3))
        assert abs(error[key]['delta_ms'])<5
    assert np.max(abs(expected['intro'][:SR]))==0
    scene=json.loads((SOURCE/'scene.json').read_text(encoding='utf8'))
    check=dict(movie=rec(file),stream=stream,frames=pm,inspection=checks,warm_pixels=switch,brightness=flash,
      samples_per_frame=1000,repeat_mae_max=round(max(frames.values()),3),first_second_silent=True,
      shot_timing='0-89 switch; 90-215 orbital camera; 134 ignition; 204 departure',
      isolated_onsets=error,audio=info,render=scene,font=rec(ROOT/'studio/public/template-assets/NotoSansJP-Variable.ttf'),
      button_poses=len(poses),user_approved_movie=False)
    (HERE/'qc.json').write_text(json.dumps(check,indent=2)+'\n',encoding='utf8')
    print(check['movie'],error,max(frames.values()),flash)
if __name__=='__main__':verify()
