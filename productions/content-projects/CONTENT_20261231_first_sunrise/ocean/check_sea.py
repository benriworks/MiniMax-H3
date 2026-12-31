"""Decode all frames, compare hashes, and measure motion in the sea and sun."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import cv2

def check(folder):
    manifest=json.loads((folder/'sea.json').read_text('utf8'))
    frames=manifest['frames']
    assert len(frames)==270
    assert len(set(f['sha256'] for f in frames))==270
    assert manifest['fps']==30
    assert manifest['resolution']==[1080,1920]
    last=None
    motion=[]
    tops=[]
    for i,f in enumerate(frames):
        assert i==f['frame']
        data=(folder/f'{i:04d}.png').read_bytes()
        assert hashlib.sha256(data).hexdigest()==f['sha256']
        assert f['bytes']==len(data)
        bgr=cv2.imdecode(np.frombuffer(data,np.uint8),cv2.IMREAD_COLOR)
        assert bgr.shape==(1920,1080,3)
        g=bgr[:1000,518:531,1].mean(axis=1)
        # The red disk's top has a larger green transition than the wispy clouds.
        k=int(round(f['y']-178/1.028))
        sel=np.arange(k-16,k+17)
        top=sel[np.argmax(g[sel-3]-g[sel+3])]
        tops.append((int(top),int(k)))
        sea=cv2.cvtColor(bgr[1060:1700],cv2.COLOR_BGR2GRAY)
        if last is not None:motion.append(float(cv2.absdiff(last,sea).mean()))
        last=sea
    obs=np.asarray(tops)
    assert (np.diff(obs[:,1])<=0).all()
    peak=float(np.max(np.abs(obs[:,0]-obs[:,1])))
    assert min(motion)>0
    print(json.dumps(dict(frames=len(frames),raw_bytes=sum(f['bytes'] for f in frames),
         first=frames[0]['sha256'],last=frames[-1]['sha256'],
         sea_mean_abs_diff=np.round(np.percentile(motion,[0,50,100]),4).tolist(),
         measured_top_px={i:tops[i][0] for i in (0,30,60,89,90,170,269)},
         max_top_error_px=peak,renderer=manifest['gpu'],
         manifest_sha256=hashlib.sha256((folder/'sea.json').read_bytes()).hexdigest()),
         indent=2))
    assert peak<=4

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    check(p.parse_args().folder)
