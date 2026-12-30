"""Sample-accurate cue sheet, separate voice, room and final tone. No H3 soundtrack."""
from pathlib import Path
import json,sys,subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly
R=48000

def mix(root,part,version):
    base=root/'Audio/v001'
    out=root/'Renders'/version
    out.mkdir(parents=True,exist_ok=True)
    seconds=42 if part=='night' else 36
    stems={k:np.zeros((seconds*R,2)) for k in ('voice','fx','music')}
    events=[]
    revised=version!='v001'
    def add(name,start,gain=0,lo=0,length=None,edges=(.015,.06),pan=0,rate=1):
        voice=name[0].isupper()
        ch='voice' if voice else 'music' if name in ('chord','piano') else 'fx'
        path=base/('voice' if voice else 'fx')/(name+'.wav')
        hz,s=wavfile.read(path)
        assert hz==R and s.dtype==np.int16,(path,hz,s.dtype)
        s=s.astype(float)/32768
        if s.ndim==1:s=np.column_stack((s,s))
        if voice:
            s=sosfilt(butter(2,74,'highpass',fs=R,output='sos'),s,axis=0)
            block=np.sqrt(np.mean(s[:len(s)//960*960].reshape(-1,1920)**2,axis=1))
            rms=np.sqrt(np.mean(block[block>.012]**2))
            gain+=float(-19-20*np.log10(rms))
        i=round(lo*R)
        s=s[i:i+round(length*R)] if length else s[i:]
        if rate!=1:s=resample_poly(s,1000,round(rate*1000),axis=0)
        a=round(start*R)
        if voice:
            assert len(s)+a<=seconds*R
        s=s[:seconds*R-a]
        for at,fade in enumerate(edges):
            n=min(len(s),int(fade*R))
            if n:
                ramp=np.sin(np.linspace(0,np.pi/2,n))**2
                if at:s[-n:]*=ramp[::-1,None]
                else:s[:n]*=ramp[:,None]
        s*=np.array([1-max(0,pan),1+min(0,pan)])*10**(gain/20)
        stems[ch][a:a+len(s)] += s
        events.append(dict(sound=name,track=ch,start=start,end=round(start+len(s)/R,5),offset=lo,gainDb=round(gain,3),pan=pan,rate=rate))
    if part=='night':
        add('N1',.78)
        add('N2',6.25)
        add('N3',12.70 if revised else 12.78,length=5.8 if revised else None,edges=(.015,.026))
        add('N4',22.50 if revised else 22.385)
        add('N5',33.35)
        add('pour',0,-5,.14,1.77,(.04,.21),.08)
        add('slide',2.85,-4)
        add('spring',4.76,-17,.1,3.55,(.73,.48))
        add('summer',7.57,-20,.4,2.89,(.4,.46),-.14)
        add('ice',8.47,-2,pan=.09)
        add('autumn',9.43,-20,0,2.89,(.54,.45),.12)
        add('winter',11.8,-16,0,3.45,(.58,.46))
        add('blow',13.63,-19,pan=.08)
        add('winter',14.8,-8,0,10,(.5,1.35))
        add('winter',23.8,-17,0,9.76,(1.1,1.33))
        add('clink',26.34,-4,pan=-.12)
        add('slide',31.01,-9,.13,1.57,(.25,.17))
        add('winter',32.8,-22,0,9.2,(.7,1.32))
        add('piano',38,-13,edges=(.006,.65))
    else:
        add('M1',.62)
        add('M2',5.57)
        add('M3',13.63,lo=0,length=3.95)
        add('M3',19.17,lo=4.12,length=3.87,edges=(.015,.078))
        add('M4',26.52)
        add('sparrows',0,-12,.4,7.6,(.35,1.55))
        add('pour',5.44,-10,.05,1.62,(.09,.17),-.14)
        add('pour',6.82,-11,.15,3.15,(.15,.21),-.06)
        add('sparrows',8.67,-16,.1,6.8,(.74,1.65))
        add('grill',12.3,-5,0,3.65,(.24,.24))
        add('sparrows',14.35,-23,.15,6.48,(1.05,1.6))
        add('blow',14.67,-15)
        add('laugh',18.67,-11,pan=.19)
        add('smile',18.83,-23,pan=-.19)
        add('grill',19.41,-7,0,3.65,(.25,.3))
        add('turn',23.12,-1)
        add('sparrows',24.25,-14,.33,7.65,(1.54,1.58))
        add('clink',28.84,-5)
        add('chord',30.06,-14,edges=(.01,.86))
    if part=='night':
        bed=stems['voice'][int(R*18.5):int(R*22.5)]
        print("memory pause peak",round(np.max(abs(bed)),5))
        if revised:assert not np.any(bed)
    bus=sum(stems.values())
    # Clean soft knee for isolated sharp porcelain/wood transients.
    def limit(x):
        return np.where(abs(x)>.53,np.sign(x)*(.53+.24*np.tanh((abs(x)-.53)/.24)),x)
    bus=limit(bus*10**((2.9 if part=='night' else 2.2)/20))
    for k,x in {**stems,'mix':bus}.items():
        path=out/f'{part}-{k}.wav'
        with path.open('xb') as stream:
            wavfile.write(stream,R,np.rint(np.clip(x,-1,1)*32767).astype('<i2'))
    (out/f'{part}-events.json').write_text(json.dumps(events,indent=2),encoding='utf8')
    print(part,'peak',round(20*np.log10(np.max(abs(bus))),3))
if __name__=='__main__':
    for p in ('night','morning'):mix(Path(sys.argv[1]),p,sys.argv[2])
