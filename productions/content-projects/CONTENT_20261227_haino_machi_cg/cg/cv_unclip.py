"""Locate the black gloves during the opening of the chest strap, C25.

The hand windows come from staging notes. Estimate local centroids of
the darkest fabric, with a compact kernel so the sleeve does not lead the
movement. Stop where the far hand disappears behind the actor. Also record
motion energy in the catch region, separate from the larger hand windows.
"""
from reel import *
import cv2 as cv
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
CAST=CACHE/'cast'
F=np.arange(1,55)
PINS=np.array([
    [1,478,984,586,988],[8,480,985,590,986],[10,481,984,592,987],
    [11,467,981,611,988],[13,416,968,678,982],[15,407,966,705,979],
    [17,400,965,711,976],[19,392,939,705,947],[21,376,908,716,909],
    [23,382,855,732,862],[25,391,812,755,825],[27,417,787,807,796],
    [29,433,802,845,814],[31,425,843,868,871],[33,430,917,883,947],
    [35,416,1011,901,1025],[37,429,1084,904,1104],[39,440,1133,851,1155]
],dtype=float)
def centers(gray,xy):
    u,v=map(round,xy)
    r=67
    a=gray[v-r:v+r+1,u-r:u+r+1]
    y,x=np.mgrid[-r:r+1,-r:r+1]
    assert a.shape==x.shape
    # Opening and closing reject stray salt noise and single-pixel hardware.
    kernel=cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5))
    q=cv.morphologyEx(a,cv.MORPH_CLOSE,kernel)
    q=cv.morphologyEx(q,cv.MORPH_OPEN,kernel)
    weight=np.clip((13.-q)*.10,0.,1.)**1.56
    index=(x*x+y*y<47**2)
    used=(weight[index]>.31).sum()
    strength=np.percentile(q[index],87)-np.percentile(q[index],12)
    if used<470 or strength<3:return [np.nan,np.nan,used,strength]
    center=np.zeros(2)
    for sigma in (33.,28.,25.):
        r2=(x-center[0])**2+(y-center[1])**2
        count=cv.moments(weight*np.exp(-.5*r2/sigma**2))
        if count['m00']<136.:return [np.nan,np.nan,used,strength]
        center=np.array([count['m10'],count['m01']])/count['m00']-r
    if np.linalg.norm(center)>31:return [np.nan,np.nan,used,strength]
    return [u+center[0],v+center[1],used,strength]
def observe():
    assert sha(MASTER)==SOURCE_SHA
    anchors=PchipInterpolator(PINS[:,0],PINS[:,1:])(np.arange(1,40)).reshape(-1,2,2)
    cap=cv.VideoCapture(str(MASTER))
    assert cap.set(cv.CAP_PROP_POS_FRAMES,CUTS[25].start)
    rows=[];luma=[];prev=None
    for f,window in enumerate(anchors,1):
        ok,img=cap.read()
        assert ok
        g=cv.cvtColor(img,cv.COLOR_BGR2GRAY)
        hits=[centers(g,z) for z in window]
        if f>=33:hits[0][:2]=[np.nan]*2
        rows.append(hits)
        region=g[893:1043,337:786]
        luma.append(float(cv.absdiff(region,prev).mean()) if f>1 else 0.)
        prev=region.copy()
    cap.release()
    rows=np.array(rows)
    print('visible',np.isfinite(rows[:,:,0]).sum(0),'opening differences',np.round(luma[:16],2))
    for k in (0,8,10,12,14,17,20,23,25,27,29,32,34,36,38):
        print(k+1,rows[k,:,:2].round(1).ravel())
    out=CAST/'unclip_cv.npz'
    evidence=dict(pins=PINS,source=SOURCE_SHA,opencv=cv.__version__,measure=rows,difference=luma)
    if out.exists():
        old=np.load(out)
        assert all(np.array_equal(old[k],v,equal_nan=True) if k not in ('source','opencv') else str(old[k])==v for k,v in evidence.items())
    else:np.savez_compressed(out,**evidence)
def tx(M,x):return x@M[...,:3,:3].swapaxes(-1,-2)+M[...,None,:3,3]
def uv(P,x):
    a=tx(P,x)
    w=(x*P[...,None,3,:3]).sum(-1)+P[...,None,3,3]
    return a[...,:2]/w[...,None]*[540,-960]+[540,960]
def project(d):
    a=tx(d['wrist'],d['hand'])*.001
    return uv(d['project'][:,None],a)
def compare(tag):
    d=dict(np.load(CAST/f'unclip_{tag}.npz'))
    assert str(d['source'])==sha(BUILD/tag/'25.blend')
    obs=np.load(CAST/'unclip_cv.npz')
    assert str(obs['source'])==SOURCE_SHA
    a=obs['measure'][:,:,:2]
    # One observable per hand. This is a proxy for pose only, not anatomical data.
    pts=project(d)
    keep=d['zones']==5
    p=np.stack([pts[:,i,keep[i]].mean(1) for i in (0,1)],axis=1)[:len(a)]
    fore=pts[:len(a)].mean(2)
    p=.52*p+.48*fore
    delta=np.linalg.norm(a-p,axis=-1)
    details={}
    for i in [0,1]:
        values=delta[:,i]
        mid,high,peak=np.nanpercentile(values,[50,95,100])
        details['RL'[i]]=dict(n=int(np.isfinite(values).sum()),median=mid,p95=high,max=peak)
        print(tag,'RL'[i],details['RL'[i]]['n'],np.round([mid,high,peak],2))
    dst=QC/'palm'/f'belt-{tag}.json'
    dst.parent.mkdir(exist_ok=True,parents=True)
    jput(dst,dict(original=SOURCE_SHA,scene=str(d['source']),measured=details,
        note='Distance in full frame px from local dark-fabric center to a proxy from projected palm and fingers.'))
if __name__=='__main__':
    if len(sys.argv)==1:observe()
    else:
        for tag in sys.argv[1:]:compare(tag)
