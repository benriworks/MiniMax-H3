"""Use the five original Sound files. No outside media or generative calls."""
from functools import lru_cache
import hashlib,json,sys
from scipy.io import wavfile
from scipy.signal import resample_poly
import numpy as np
from demo import SFX,SOUND,BASE,SOURCE,CACHE
LEDGER=json.loads((BASE/'sound/cues-v001.json').read_bytes())['files']
SR=48000
FPS=24
UNIT=SR//FPS
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
@lru_cache()
def source(key):
    p=SFX/(key+'.wav')
    assert hashfile(p)==LEDGER[p.name]['sha256']
    fs,x=wavfile.read(p)
    assert fs==SR and x.shape[1]==2 and x.dtype==np.int16
    return x.astype(np.float64)/32768.,LEDGER[p.name]['onset_sample']
def fade(y,head,tail):
    head=round(head*SR);tail=round(tail*SR)
    assert head+tail<len(y)
    if head:y[:head]*=np.sin(np.linspace(0,np.pi/2,head))[:,None]**2
    if tail:y[-tail:]*=np.cos(np.linspace(0,np.pi/2,tail))[:,None]**2
def knee(y):
    p=np.max(abs(y),axis=1)
    mask=p>.48
    y[mask]*=((.48+.235*np.tanh((p[mask]-.48)/.235))/p[mask])[:,None]
def data():
    timeline=np.zeros((9*SR,2))
    events=[]
    # Original onset is the first sample reaching 5% of peak, not the file start.
    for key,frame,level,length,tail in [('camera',34,10.,.52,.035),('game',58,3.5,.24,.05),
                    ('lock',82,6.,.41,.065),('charge',96,1.8,1.70,.095),('launch',134,2.25,82/24,.56)]:
        raw,attack=source(key)
        start=0 if key=='charge' else max(0,attack-2400)
        stop=min(len(raw),attack+round(length*SR))
        y=raw[start:stop]*10**(level/20)
        fade(y,min(attack-start,144)/SR,tail)
        if key in ('lock','camera'):knee(y)
        offset=frame*UNIT-(attack-start)
        timeline[offset:offset+len(y)]+=y
        events.append(dict(name=key,frame=frame,time=frame/FPS,attack_24k=frame*1000,
                           file_sha256=LEDGER[key+'.wav']['sha256'],slice_48k=[start,stop],gain_db=level,
                           start_sample_48k=offset,attack_sample_48k=attack,fade_out_s=tail))
    extras={}
    for name,key,off,count,level,edge in [('click','lock',-720,13536,4.,.002),
                ('notify','game',-2,11232,2.,.00004),('tick','game',864,3648,-3.,.006)]:
        raw,attack=source(key)
        y=raw[attack+off:attack+off+count]*10**(level/20)
        fade(y,edge,min(.046,.36*len(y)/SR))
        if name=='click':knee(y)
        extras[name]=y
        events.append(dict(name=name,source=key,source_sample_48k=attack+off,source_count_48k=count,gain_db=level))
    # Allow 1.8 dB for downsampling overshoot on the mechanical transients.
    return {'intro':timeline*10**(-1.8/20),**extras},events
def resample(y):
    z=resample_poly(y,1,2,axis=0,window=('kaiser',10.))
    assert abs(z).max()<.82
    return np.rint(z*32767).astype(np.int16)
def export(dest):
    outputs={}
    stems,events=data()
    dest.mkdir(parents=True,exist_ok=True)
    for k,x in stems.items():
        p=dest/f'{k}.wav'
        if p.exists():raise FileExistsError(p)
        z=resample(x)
        wavfile.write(p,24000,z)
        peak=20*np.log10(abs(z.astype(float)).max()/32768)
        assert np.array_equal(z,wavfile.read(p)[1])
        outputs[k]=dict(sha256=hashfile(p),bytes=p.stat().st_size,peak_dbfs=round(peak,3),
            duration=len(z)/24000,samples=len(z),onset_5pct=int(np.flatnonzero(abs(z).max(1)>=.05*abs(z).max())[0]))
        print(k,outputs[k]['duration'],peak)
    ledger=dict(sr=24000,stereo=True,intro_trim_db=-1.8,inputs=events,outputs=outputs)
    if dest==SOUND:
        (SOURCE/'sound.json').write_text(json.dumps(ledger,indent=2)+'\n',encoding='utf8')
    return ledger
if __name__=='__main__':export(CACHE/'listen01' if '--proof' in sys.argv else SOUND)
