"""Conform Aoede takes and original location sounds to the picture at 48 kHz."""
from pathlib import Path
import hashlib,sys,json,wave
import numpy as np
from scipy.signal import resample_poly,butter,sosfilt,correlate
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'sound'))
import mix as m
R=m.RATE
base=Path(sys.argv[1])
root=base/'Audio/v004'
timing=json.loads((here/'timing.json').read_text())
m.SECONDS=timing['frames']/30
m.N=timing['frames']*1600
def take(i):
    p=root/f'aoede0{i}.wav'
    info=json.loads(p.with_suffix('.json').read_text())
    assert hashlib.sha256(p.read_bytes()).hexdigest()==info['sha256']
    with wave.open(str(p),'rb') as w:
        assert w.getframerate()==24000 and w.getnchannels()==1 and w.getsampwidth()==2
        x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('float64')/32768
    x=sosfilt(butter(2,72,'highpass',fs=R,output='sos'),resample_poly(x,2,1))
    return np.column_stack((x,x))
def extend(x):
    # Repeat a section of the user's existing bed. Match the rhythm before joining.
    diff=m.N-len(x)
    ref=round(31.1*R);over=round(.65*R)
    start=ref-diff-round(R*1.1)
    def mono(a):return a.mean(axis=1)[::8]
    q=mono(x[ref:ref+over])
    a=mono(x[start:ref-diff+round(1.1*R)+over])
    loc=int(np.argmax(correlate(a,q,'valid',method='fft')))*8+start
    fade=(.5-.5*np.cos(np.pi*np.linspace(0,1,over)))[:,None]
    y=np.concatenate((x[:ref],x[ref:ref+over]*(1-fade)+x[loc:loc+over]*fade,x[loc+over:]))
    if len(y)>m.N:
        y=y[len(y)-m.N:]
    else:y=np.pad(y,((m.N-len(y),0),(0,0)))
    return y,dict(reference=ref,repeat=loc,overlap=over)
def run():
    out=base/'Audio'/sys.argv[2]
    out.mkdir(exist_ok=True)
    dest=out/'mix.wav'
    assert not (out/'audio-edit.json').exists()
    stems=m.get_stems(base/'Audio/v001')
    narr={str(i):take(i) for i in {r[0] for r in timing['voice']}}
    voice,vr,spans=m.edit(narr,[(str(i),a,b,p) for i,a,b,p in timing['voice']],True)
    fx,fr,_=m.edit(stems,timing['fx'],False)
    bed,join=extend(stems['bed'])
    bg=m.default_bgm_bed(bed*.61,m.SECONDS,spans,sample_rate=R)
    raw=voice+fx+bg
    pre=m.measure(m.pcm16(raw));buf=raw*m.gain(-16-pre['i'])
    ix=np.abs(buf)>.60
    buf[ix]=np.sign(buf[ix])*(.60+.19*np.tanh((np.abs(buf[ix])-.60)/.19))
    pcm=m.pcm16(buf);meter=m.measure(pcm)
    assert abs(meter['i']+16)<.6 and meter['tp']<=-1.4
    if dest.exists():
        with wave.open(str(dest),'rb') as w:assert w.getnframes()==m.N and w.readframes(m.N)==pcm.tobytes()
    else:
        with dest.open('xb') as fd,wave.open(fd,'wb') as w:
            w.setparams((2,2,R,m.N,'NONE','not compressed'));w.writeframes(pcm.tobytes())
    meta=dict(frames=timing['frames'],speech=vr,spans=spans,fx=fr,join=join,meter=meter,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    with (out/'audio-edit.json').open('x') as outp:json.dump(meta,outp,indent=2)
    print(meter,join,spans)
if __name__=='__main__':run()
