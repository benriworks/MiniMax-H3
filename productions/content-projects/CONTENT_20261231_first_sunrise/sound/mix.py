"""Rebuild the 29 s Japanese voice and original effects entirely offline."""
from __future__ import annotations
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly, find_peaks
from scipy.ndimage import uniform_filter1d, maximum_filter1d

HERE = Path(__file__).resolve().parent
SR = 48000
FPS = 30
LENGTH = 29 * SR
TAKE = 'take-03'
LEVEL = -15.1


def sample(sec):
    return int(round(sec * SR))


def db(x):
    return 10. ** (x / 20.)


def rdf(x):
    return float(np.sqrt(np.mean(x*x)))


def gain(x):
    return 20. * np.log10(max(1e-12, float(x)))


def smooth(x, seconds):
    return uniform_filter1d(x, sample(seconds), mode='nearest')


def ramp(x):
    y = np.clip(x, 0., 1.)
    return y*y*(3.-2.*y)


def band(x, lo, hi, n=2):
    return sosfilt(butter(n, [lo, hi], btype='bandpass', fs=SR, output='sos'), x)


def normal(x, level):
    return x * (db(level) / rdf(x))


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def measure(x):
    # Analyse the actual sample stream and read integrated loudness and dBTP.
    proc = subprocess.run(['ffmpeg','-nostdin','-v','info','-hide_banner',
        '-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0',
        '-af','loudnorm=print_format=json','-f','null','-'],
        input=x.astype('<f4').tobytes(), stderr=subprocess.PIPE, check=True)
    result = json.loads(proc.stderr[proc.stderr.rfind(b'{'):proc.stderr.rfind(b'}')+1])
    return {k:float(result[v]) for k,v in (
        ('lufs','input_i'),('dbtp','input_tp'),('lra','input_lra'))}


def question(y):
    """Lift the final vowel a little without changing the sample count.

    A pitch-synchronous overlap-add for the last mora of this particular
    reading. Timings are relative to 'take-03/line-1.wav' after trimming.
    """
    peaks=find_peaks(y, distance=sample(.0038),height=.13)[0]
    peaks=peaks[(peaks>sample(1.930)) & (peaks<sample(2.107))]
    periods=np.diff(peaks)
    if len(peaks)<19 or min(periods)<sample(.0043) or max(periods)>sample(.0073):
        raise ValueError('Retune the final vowel for the new source recording')
    window=np.zeros_like(y)
    shifted=np.zeros_like(y)
    pos=float(peaks[0])
    while pos<=peaks[-1]:
        k=np.argmin(abs(peaks-pos))
        base=int(peaks[k])
        radius=periods[min(k,len(periods)-1)]
        offsets=np.arange(-radius,radius+1)
        kernel=np.hanning(2*radius+1)
        target=round(pos)+offsets
        window[target]+=kernel
        shifted[target]+=kernel*y[base+offsets]
        ratio=1.+.435*ramp((pos/SR-1.974)/.122)
        pos+=radius/ratio
    t=np.arange(len(y))/SR
    blend=ramp((t-1.95)/.015)*ramp((2.108-t)/.007)
    rise=shifted/np.maximum(1e-4,window)
    return y*(1.-blend)+rise*blend


def read_voice(base,edition):
    lines = json.loads((HERE/(TAKE+'.json')).read_text('utf8'))
    bus = np.zeros(LENGTH)
    for item in lines:
        path = base/'v001'/TAKE/(item['id']+'.wav')
        sr, raw = wavfile.read(path)
        assert sr == 16000 and raw.dtype == np.int16 and raw.ndim == 1
        y = raw.astype(float)/32768
        # Trim the 0.7s+ tail added to every utterance. Leave the consonants alone.
        source_ix = np.flatnonzero(np.abs(y) >= 80./32768.)
        beg, stop = max(0,source_ix[0]-320), min(len(y),source_ix[-1]+641)
        y = resample_poly(y[beg:stop], 3, 1, window=('kaiser',8.6))
        t = np.arange(len(y))/SR
        y *= ramp(t/.009)*ramp((t[-1]-t)/.018)
        if edition=='v002' and item['id']=='line-1':
            y=question(y)
        y = sosfiltfilt(butter(2,85,btype='highpass',fs=SR,output='sos'),y)
        # Tame brittle sibilants and add a little low midrange.
        y += .11*band(y,190,490,1)-.17*band(y,4500,7500,1)
        y = normal(y,-20)
        envelope = np.sqrt(np.maximum(1e-16,smooth(y*y,.035)))
        reduction = np.maximum(1.,envelope/db(-17.))**(-.46)
        y = normal(y*smooth(reduction,.017),-20.)
        start = sample(item['start'])-int(3*(source_ix[0]-beg))
        ix = np.flatnonzero(np.abs(y)>np.max(np.abs(y))*0.005)
        end = (start+ix[-1]+1)/SR
        assert end <= item['end']+.01, (item['id'],end)
        assert not np.any(bus[start:start+len(y)])
        bus[start:start+len(y)] = y
        item.update(sample_rate=sr,source_sha256=sha(path),source_bytes=path.stat().st_size,
                    raw_seconds=len(raw)/sr,source_range=[int(beg),int(stop)],placed_sample=start,
                    onset_s=round((start+ix[0])/SR,6),offset_s=round(end,6))
    return np.column_stack((bus,bus)),lines


def effects():
    rng = np.random.default_rng(20270101)
    out = np.zeros((LENGTH,2))
    cues = []

    def put(key,on,track,pan=0.):
        i=sample(on)
        assert 0<=i and i+len(track)<=len(out)
        if track.ndim==1:
            track=track[:,None]*np.sqrt([1.-pan,1.+pan])
        out[i:i+len(track)]+=track
        cues.append(dict(source=key,on=on,end=round((i+len(track))/SR,5)))

    def spray(times, count, low, high):
        # Micro-bursts of whitewater. Broad dispersed impacts, no note sequence.
        splashes = np.zeros(len(times))
        for i in range(count):
            start=rng.integers(0,len(times)-1)
            n=min(len(times)-start,sample(rng.uniform(.015,.15)))
            audio=rng.standard_normal(n)
            tt=np.linspace(0.,1.,n)
            splashes[start:start+n]+=audio*(1.-np.exp(-tt*75))*np.exp(-tt*5.)
        return band(splashes,low,high)

    def sea(on,duration,first):
        # Slowly breaking crests: deep swell, curling water, foam, sand hiss.
        t=np.arange(sample(duration))/SR
        fade=ramp(t/(.018 if first else .77))*ramp((duration-t)/(.84 if first else .53))
        def layer():
            z=normal(band(rng.standard_normal(len(t)),77,500),-37.)
            for peak in ([.14,1.63] if first else [1.30,4.06,5.40]):
                dt=t-peak
                e=np.exp(-np.abs(dt)/np.where(dt<0,.23,.82))
                swell=normal(band(rng.standard_normal(len(t)),48,230),-27.8)
                roll=normal(band(rng.standard_normal(len(t)),265,1850),-33.5)
                foam=normal(band(rng.standard_normal(len(t)),820,6800),-38.5)
                z+=e*(swell+roll)
                z+=(.46+e)*foam*ramp((dt+.13)/.28)*ramp((2.0-dt)/1.35)
            z+=normal(spray(t,int(1120*duration),350,5300),-42.2)
            return z
        center=layer()
        stereo=np.column_stack([.87*center+.5*layer() for _ in range(2)])
        put('sea',on,stereo*fade[:,None])

    def air(on,span,level,pan,reverse=False):
        t=np.arange(sample(span))/sample(span)
        phase=1.-t if reverse else t
        w=rng.standard_normal(len(t))
        y=normal(band(w,74,910),-1.)*(1.-phase)**1.4
        y+=normal(band(w,465,4200),-8.5)*phase**2
        y+=normal(band(w,46,125),-2.6)*np.exp(-((t-.56)/.17)**2)
        env=ramp(t/.56)*ramp((1.-t)/.48)
        pos=pan*(2*phase-1.)
        put('air',on,normal(y,level)[:,None]*np.sqrt(np.column_stack([1.-pos,1.+pos]))*env[:,None])

    sea(.0,3.03,True)
    air(1.99,1.07,-30.,.40)
    air(5.43,.47,-34.,.15)
    air(9.22,.78,-33.,.42)
    # Scatter soft pinpricks out to both sides of the direct ray.
    for on in [13.23,14.35,15.56,16.65,17.40]:
        width=rng.uniform(.36,.69)
        t=np.arange(sample(width))/SR
        cloud=np.zeros((len(t),2))
        for _ in range(8):
            p=rng.uniform(-.83,.83)
            t0=rng.uniform(.015,.21)
            f0=rng.uniform(1480,4250)
            q=band(rng.standard_normal(len(t)),.60*f0,1.3*f0,3)
            burst=ramp((t-t0)/.016)*np.exp(-np.maximum(0,t-t0)/rng.uniform(.015,.068))
            cloud+=(q*burst)[:,None]*np.sqrt([1.-p,1.+p])
        put('scatter',on,normal(cloud,-43.)*ramp((width-t)/.11)[:,None])
    air(18.42,.92,-35.,.10,True)
    air(22.80,1.03,-34.,.44,True)
    sea(22.89,6.11,False)
    return out,cues


def build(base,edition):
    folder = base/edition
    folder.mkdir(exist_ok=True,parents=True)
    for leaf in ('mix.wav','voice.wav','effects.wav','timeline.json'):
        if (folder/leaf).exists():
            raise FileExistsError(folder/leaf)
    voice, lines = read_voice(base, edition)
    fx,cues=effects()
    if edition=='v002':
        # The first hiss and the last wash are heard alone. Dip the water
        # during speech with a broad release after both bookend utterances.
        t=np.arange(LENGTH)/SR
        for line in (lines[0],lines[-1]):
            envelope=(ramp((t-line['start']+.105)/.145)
                      *ramp((line['offset_s']+.34-t)/.34))
            fx*=db(-4.25*envelope)[:,None]
    initial=measure(voice+fx)
    scalar=db(LEVEL-initial['lufs'])
    # Linked, non-clipping peak control. Apply exactly the same gain to stems.
    for _ in range(3):
        bound=maximum_filter1d(np.max(np.abs(voice+fx),axis=1)*scalar,sample(.014))
        scale=np.minimum(1.,db(-2.3)/np.maximum(bound,1e-8))
        control=smooth(scale,.010)[:,None]*scalar
        master=(voice+fx)*control
        result=measure(master)
        if abs(result['lufs']-LEVEL)<.1:
            break
        scalar*=db(LEVEL-result['lufs'])
    assert -16.<result['lufs']<-14. and result['dbtp']<-1., result
    report=dict(edition=edition,source=TAKE,channels=2,rate=SR,samples=LENGTH,
                lines=lines,cues=cues,measurements={},artifacts={})
    for key,arr in (('voice',voice*control),('effects',fx*control),('mix',master)):
        assert np.max(np.abs(arr))<1 and np.isfinite(arr).all()
        path=folder/(key+'.wav')
        with path.open('xb') as f:
            wavfile.write(f,SR,np.rint(arr*32768.).astype('<i2'))
        sr,decoded=wavfile.read(path)
        assert sr==SR and decoded.shape==(LENGTH,2)
        report['measurements'][key]=measure(decoded.astype(float)/32768.)
        report['artifacts'][key]=dict(bytes=path.stat().st_size,sha256=sha(path))
    with (folder/'timeline.json').open('x',encoding='utf8') as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
    print(report['measurements'])
    print([(x['id'],x['onset_s'],x['offset_s']) for x in lines])


if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('audio',type=Path)
    arg.add_argument('edition',choices=['v001','v002'])
    opts=arg.parse_args()
    build(opts.audio,opts.edition)
