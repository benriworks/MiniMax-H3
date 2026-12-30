"""Independent checks of encoded pictures, cue timing and mix. Writes no media."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

import cv2
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate

def sha(f):
    with f.open('rb') as src:
        return hashlib.file_digest(src, 'sha256').hexdigest()

def readj(f):
    return json.loads(f.read_text('utf8'))

def verify(root, ver):
    out = root/'Exports'/ver
    renders = root/'Renders'/ver
    movie = out/f'codex-button-v{int(ver[1:]):02}.mp4'
    caps = readj(renders/'captions.json')
    cues = readj(renders/'events.json')
    assert caps['sha256']==sha(movie)
    assert cues['mix_sha256']==sha(renders/'mix.wav')
    for item in caps['captions']:
        l,y,r,b=item['box']
        assert 52<=l<r<=1028 and 54<=y<b<=1648 and item['width_px']<=item['limit_px']
    result=dict(edition=ver, file=movie.name, bytes=movie.stat().st_size, sha256=caps['sha256'],
                mix_sha256=cues['mix_sha256'], font=caps['font'], font_sha256=caps['font_sha256'],
                caption_variants=len(caps['captions']))
    video,sound = json.loads(subprocess.check_output(
        ['ffprobe','-v','error','-show_streams','-of','json',movie]))['streams']
    assert (video['codec_name'], video['width'], video['height'], video['avg_frame_rate'],
            video['pix_fmt'], video['color_space'])==('h264',1080,1920,'30/1','yuv420p','bt709')
    assert (sound['codec_name'],sound['channels'],sound['sample_rate'])==('aac',2,'48000')
    assert abs(float(video['duration'])-33.4)<.001 and abs(float(sound['duration'])-33.4)<.03
    result.update(video_seconds=float(video['duration']),audio_seconds=float(sound['duration']))
    run = subprocess.run(['ffmpeg','-v','info','-xerror','-i',movie,'-filter:a',
                          'loudnorm=print_format=json','-f','null','-'],stderr=subprocess.PIPE,check=True)
    stats=json.loads(re.search(rb'\{[^{}]*"input_i"[^{}]+\}',run.stderr).group())
    result.update(lufs=float(stats['input_i']), true_peak_dbtp=float(stats['input_tp']))
    assert result['true_peak_dbtp']<-.9
    images=cv2.VideoCapture(str(movie))
    stored=[]
    mae=[]
    frames=0
    light=[]
    for i in range(1003):
        good,frame=images.read()
        if not good:break
        assert frame.shape==(1920,1080,3)
        small=cv2.cvtColor(cv2.resize(frame,(270,480),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
        assert small.max()>45,(i,small.max())
        if i<216:
            button=small[144:336,:]
            if i<72:stored.append(button.copy())
            else:mae.append(float(cv2.absdiff(button,stored[i%72]).mean()))
        if 690<=i<=725:light.append(small.mean())
        frames+=1
    images.release()
    result.update(frames=frames,button_mae_max=round(max(mae),4),ignition_frame=int(np.argmax(light))+690)
    assert frames==1002 and max(mae)<3 and result['ignition_frame']==708
    sr,mix=wavfile.read(renders/'mix.wav')
    assert sr==48000 and mix.shape==(1603200,2)
    layers=sum(wavfile.read(renders/(name+'-stem.wav'))[1].astype(np.int32)
               for name in ('lock','charge','launch'))
    result['max_stem_sum_error_pcm16']=int(abs(layers-mix[588*1600:858*1600]).max())
    assert result['max_stem_sum_error_pcm16']<=1
    enc=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',movie,
        '-map','0:a:0','-acodec','pcm_f32le','-f','f32le','-']),dtype='<f4').reshape(-1,2)
    # Compare each local passage after lossy coding with the corresponding PCM master.
    tests=[]
    for event in cues['events']:
        onset=event['attack_sample']
        a=onset-1200
        b=onset+9000
        ref=mix[a:b].astype('f8').mean(axis=1)/32768
        sample=enc[a-960:b+960].astype('f8').mean(axis=1)
        offset=int(np.argmax(correlate(sample,ref,mode='valid')))-960
        aligned=sample[960+offset:960+offset+len(ref)]
        coeff=round(float(np.corrcoef(aligned,ref)[0,1]),5)
        assert abs(offset)<=48 and coeff>.90,(event['id'],offset,coeff)
        tests.append(dict(event=event['id'],at=event['at_s'],lag_samples=offset,correlation=coeff))
    result['aac_vs_pcm']=tests
    result['max_gap_s_7_to_11']=round(max(np.diff(np.flatnonzero(
        np.max(np.abs(enc[7*sr:11*sr]),axis=1)>.003),prepend=0,append=4*sr))/sr,4)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('project',type=Path)
    p.add_argument('version',choices=['v001','v002'])
    args=p.parse_args()
    print(json.dumps(verify(args.project,args.version),indent=2))
