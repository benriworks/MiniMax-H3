"""Review the delivered files, not just their intermediate timeline."""
import sys,hashlib,json,subprocess
from pathlib import Path
from scipy.io import wavfile
import numpy as np
import cv2

def ff(*args):
    return subprocess.check_output(['ffmpeg','-v','error','-xerror','-nostdin',*map(str,args)])
def test(path,n,wav):
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(path)]))
    video,audio=info['streams']
    assert (video['width'],video['height'],video['r_frame_rate'],video['codec_name'])==(2160,3840,'24/1','h264')
    assert audio['codec_name']=='aac' and audio['sample_rate']=='48000' and audio['channels']==2
    assert abs(float(video['duration'])-n)<.002 and abs(float(audio['duration'])-n)<.003
    samples=ff('-i',path,'-an','-vf','scale=108:192:flags=bilinear,format=gray','-f','rawvideo','-')
    data=np.frombuffer(samples,dtype='uint8').reshape(-1,192,108)
    assert len(data)==24*n
    mean=data.mean(axis=(1,2))
    assert np.min(mean)>12 and np.max(mean)<246
    pcm=ff('-i',path,'-vn','-f','f32le','-')
    actual=np.frombuffer(pcm,dtype='<f4').reshape(-1,2)
    hz,src=wavfile.read(wav)
    pad=len(actual)-len(src)
    corr=np.corrcoef(src[::6,0],actual[:len(src):6,0])[1,0]
    assert 0<=pad<=1024 and corr>.98,(pad,corr)
    loud=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',str(path),'-vn','-af','loudnorm=I=-16:TP=-1.5:print_format=json','-f','null','-'],stderr=subprocess.PIPE,check=True)
    log=loud.stderr.decode(errors='replace')
    m,_=json.JSONDecoder().raw_decode(log[log.rindex('{'):])
    assert float(m['input_tp'])<-.9
    record=dict(file=path.name,bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        dimensions=[2160,3840],fps=24,seconds=n,decodedFrames=len(data),
        meanLumaRange=[round(x,2) for x in (mean.min(),mean.max())],AACpad=pad,AACcorrelation=round(float(corr),6),
        audio_packet_hash=ff('-i',path,'-vn','-c:a','copy','-f','hash','-').decode().strip(),
        LUFS=float(m['input_i']),dBTP=float(m['input_tp']),LRA=float(m['input_lra']))
    print(path.name,n,record['LUFS'],record['dBTP'],record['AACcorrelation'],flush=True)
    return record,data

def main(root,version,group):
    src=root/'Renders'/version
    folder=root/'Exports'/version
    report={}
    arrays=[]
    for k,n in [('night',42),('morning',36),('full',78)]:
        path=folder/f'{k}.mp4' if group=='master' else folder/'screening'/f'{k}-4k.mp4'
        rec,arr=test(path,n,src/f'{k}-mix.wav')
        report[k]=rec
        arrays.append(arr)
    delta=np.abs(np.concatenate(arrays[:2]).astype(np.int16)-arrays[2])
    report['comparison']={'mean_differential':round(float(delta.mean()),5),'worst_frame':round(float(delta.mean(axis=(1,2)).max()),5)}
    if group=='master': assert not np.any(delta)
    else:
        assert report['comparison']['worst_frame']<4
        prev=json.loads((src/'master-qc.json').read_text())
        for k in ('night','morning','full'):assert prev[k]['audio_packet_hash']==report[k]['audio_packet_hash']
    for name in ['voice','music','fx']:
        r,x=wavfile.read(src/('night-'+name+'.wav'))
        level=int(abs(x[round(18.5*r):round(22.5*r)]).max())
        report['pausePeak_'+name]=level
        assert (level==0)==(name!='fx')
    # Measure the white core of the lamp in full-resolution frames. Thresholding
    # downsampled luma loses the dimmer evening disk against the golden halo.
    cap=cv2.VideoCapture(str(path))
    assert cap.set(cv2.CAP_PROP_POS_FRAMES,1007)
    xy=[]
    for k in (1007,1008):
        ok,frame=cap.read()
        assert ok and cap.get(cv2.CAP_PROP_POS_FRAMES)==k+1
        y,x=np.nonzero(frame[2400:3300,650:1510,0]>185)
        assert 45000<len(x)<90000
        xy.append([round(float(x.mean()+650),3),round(float(y.mean()+2400),3)])
    cap.release()
    report['lightCenterPx']=xy
    report['lightDriftPx']=round(float(np.linalg.norm(np.diff(np.array(xy),axis=0))),4)
    assert report['lightDriftPx']<1
    dest=src/(group+'-qc-4k.json')
    with dest.open('x',encoding='utf8') as f:json.dump(report,f,indent=2)
    print('Verified',group,report['comparison'],xy,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]),*sys.argv[2:])
