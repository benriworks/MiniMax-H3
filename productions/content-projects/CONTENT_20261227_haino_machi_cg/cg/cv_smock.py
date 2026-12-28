"""Measure the lit surfaces of the seated scientist in a 540x960 proxy.

The masks are the projected labels on the CGI. On the reference they define
a region for comparison, not an independent segmentation of the original.
"""
from finish import *
import cv2 as cv,numpy as np
cv.setNumThreads(2)
CAST=CACHE/'cast'
NAMES='background skin neck eyes goggles sleeveR sleeveL gloves trousers front wool buttons respirator lapel smock panel hair other guest'.split()

def selected(path,index,first):
    v=cv.VideoCapture(str(path))
    assert v.isOpened()
    if first:assert v.set(cv.CAP_PROP_POS_FRAMES,first)
    frames=[]
    for i in range(1,int(max(index))+1):
        assert v.grab()
        if i not in index:continue
        ok,a=v.retrieve()
        assert ok
        frames.append(cv.resize(a,(540,960),interpolation=cv.INTER_AREA))
    v.release()
    return np.stack(frames)

def sample(n,tag):
    c=Cut(n,tag,54)
    data=np.load(CAST/f'white_{n}_{tag}.npz')
    assert sha(c.scene)==str(data['scene'])
    ix=data['index']
    orig=selected(MASTER,ix,c.start)
    cg=selected(clip(c)[0],ix,0)
    return c,data,ix,orig,cg

def measure(n,tag):
    c,data,ix,orig,cg=sample(n,tag)
    folder=QC/'smock'
    folder.mkdir(exist_ok=True,parents=True)
    summary=[];report={}
    for f,mask,im,render in zip(ix,data['masks'],orig,cg):
        gray=np.array([cv.cvtColor(q,cv.COLOR_BGR2GRAY) for q in [im,render]],np.float32)
        rough=np.stack([np.abs(g-cv.GaussianBlur(g,(0,0),2.57)) for g in gray])
        for j,k in enumerate(NAMES):
            size=3 if j in (1,2,3,4,11,12) else 7
            keep=cv.erode(np.uint8(mask==j),np.ones((size,size),'u1')).astype(bool)
            if keep.sum()<69:continue
            v=[]
            for index,a in enumerate([im,render]):
                y=gray[index,keep]
                v.append(np.r_[np.percentile(y,[20,50,88]),np.median(a[keep][:,::-1],axis=0),np.percentile(rough[index,keep],78)])
            summary.append(dict(frame=int(f),area=k,size=int(keep.sum()),value=np.round(v,3).tolist()))
    print('SHOT',c.ident,len(ix),flush=True)
    for name in NAMES:
        values=[item['value'] for item in summary if item['area']==name]
        if not values:continue
        v=np.median(values,axis=0)
        report[name]=v.tolist()
        print(name,len(values),*(list(np.int32(x[:6]))+[round(float(x[6]),1)] for x in v),flush=True)
    jput(folder/f'solar-{c.ident}.json',dict(scene=sha(c.scene),input=sha(MASTER),
         measurement='proxy 540x960 p20 p50 p88 R G B detail78',sections=report,poses=summary))
if __name__=='__main__':
    for item in sys.argv[1:]:
        n,tag=item.split(':')
        measure(int(n),tag)
