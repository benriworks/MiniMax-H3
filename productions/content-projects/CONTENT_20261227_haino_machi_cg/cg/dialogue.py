"""Find the recorded speech inside the finished local master, then animate from the isolated takes."""
from config import *
import subprocess as sp
import numpy as np
from scipy import signal
import wave
HZ=24000
def read(f,speed=1):
    if speed!=1 or 's3-news' in str(f):
        cmd=['ffmpeg','-v','error','-i',str(f),'-af',f'aresample=48000,atempo={speed:.3f},aresample=24000',
             '-ar',str(HZ),'-ac','1','-f','s16le','-']
        return np.frombuffer(sp.check_output(cmd),'<i2').astype(float)/32768
    with wave.open(str(f),'rb') as w:
        assert (w.getnchannels(),w.getframerate(),w.getsampwidth())==(1,HZ,2)
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
def envelope(x,at,n):
    # 22ms look-ahead for the lower lip. Reject breath noise and lone sibilants.
    h=HZ//24
    q=signal.sosfiltfilt(signal.butter(3,[136,1600],fs=HZ,btype='bandpass',output='sos'),x)
    v=signal.sosfiltfilt(signal.butter(3,[392,1220],fs=HZ,btype='bandpass',output='sos'),x)
    x1=np.pad(q,(h*96,h*96));x2=np.pad(v,(h*96,h*96))
    amp=[]
    for j in range(limits(n)[1]-limits(n)[0]):
        off=j*h-round((at-limits(n)[0]/24)*HZ)+h*96
        a=x1[off-165:off+1165];b=x2[off-165:off+1165]
        amp.append(np.sqrt(np.mean(.375*a*a+.625*b*b)))
    z=np.array(amp)
    z=np.clip(z/np.percentile(z,94),0,1)**.663
    z=np.clip(np.convolve(z,[.17,.686,.144],mode='same')*1.068-.043,0,1)
    return np.round(z,5).tolist()
def measure():
    master=read(SOURCE/'voice.wav')
    results={}
    for n,ref,speed,guess in [(19,'s3-news/3-7-trim.wav',1,90.25),(20,'s3-news/3-8-trim.wav',1,95.25),
                          (21,'s3-news/3-9-trim.wav',1.062,100.25),(33,'s4-lastwords/part1.wav',1,160.2),
                          (34,'s4-lastwords/part2.wav',1,164.3)]:
        path=MEDIA/'audio'/ref
        x=read(path,speed)
        i0=int((guess-1.02)*HZ)
        y=master[i0:i0+len(x)+int(2.843*HZ)]
        corr=signal.correlate(y,x,mode='valid',method='fft')
        pos=np.argmax(corr)
        time=(i0+int(pos))/HZ
        rate=np.corrcoef(y[pos:pos+len(x)],x)[0,1]
        e=envelope(x,time,n)
        results[n]={'recording':ref,'sha':sha(path),'timing_factor':speed,'start':time,'end':time+len(x)/HZ,
                    'offset':time-limits(n)[0]/24,'waveform_similarity':round(float(rate),5),'jaw':e}
        print(n,round(time,5),round(rate,4),round(time+len(x)/HZ,3),round(time-limits(n)[0]/24,4),''.join('.-=+#'[min(4,int(k*5))] for k in e))
    jput(SOURCE/'dialogue.json',results)
if __name__=='__main__':measure()
