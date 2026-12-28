"""C06. Follow four lens rims on the original with per-actor bidirectional sparse flow."""
from finish import *
import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d
cv.setNumThreads(2)
SPOT=CACHE/'cast'/'crosslight01'
PRIOR=Cut(6,'r50b',42)

# Approximate centres in the native frame, not biometric points. Use the rim
# either side of the bridge. Correct optical flow in the middle of the dolly.
MARKS={1:[[290,831],[354,814],[707,831],[761,818]],
       63:[[313,800],[394,775],[712,805],[777,786]],
       120:[[254,770],[348,746],[724,790],[806,771]]}
def load_frames(src,start):
    stream=cv.VideoCapture(str(src),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
    try:
        stream.set(cv.CAP_PROP_POS_FRAMES,start)
        for j in range(120):
            ok,a=stream.read()
            assert ok and int(stream.get(1))==start+j+1 and a.shape==(1920,1080,3)
            yield a
    finally:stream.release()

def flow(a,b,p):
    # Account for scale as the guard walks forward. Fit to the lenses and the
    # lip of the helmet, not the moving prop, the light or the distant wall.
    c=p.mean(0)
    d=np.linalg.norm(p[0]-p[1])
    mask=np.zeros(a.shape,'u1')
    cv.ellipse(mask,tuple(np.rint(c-[0,.15*d]).astype(int)),(round(1.18*d),round(.84*d)),-12,0,360,255,-1)
    pts=cv.goodFeaturesToTrack(a,100,.002,4,mask=mask,blockSize=5)
    win=dict(winSize=(21,21),maxLevel=2,criteria=(3,21,.005))
    v,m,e=cv.calcOpticalFlowPyrLK(a,b,pts,None,**win)
    u,z,g=cv.calcOpticalFlowPyrLK(b,a,v,None,**win)
    keep=m.ravel()&z.ravel()&(np.linalg.norm(pts-u,axis=2).ravel()<.81)&(e.ravel()<19)
    x=pts[keep>0];y=v[keep>0]
    mat,k=cv.estimateAffinePartial2D(x,y,method=cv.RANSAC,ransacReprojThreshold=1.7)
    assert mat is not None and k.sum()>4
    return p@mat[:,:2].T+mat[:,2],int(k.sum())

def follow():
    out=SPOT/'rims.npz'
    if out.exists():raise FileExistsError(out)
    assert sha(MASTER)==SOURCE_SHA
    gray=[cv.cvtColor(a[525:960],cv.COLOR_BGR2GRAY) for a in load_frames(MASTER,PRIOR.start)]
    pivots=[(1,63),(63,120)]
    pts=np.zeros((120,4,2));stats=[];drift=[]
    for i,j in pivots:
        for n in [0,2]:
            q=[]
            for start,end,step in ((i,j,1),(j,i,-1)):
                a=np.array(MARKS[start][n:n+2],float)-[0,525]
                path=[a]
                for f in range(start,end,step):
                    a,k=flow(gray[f-1],gray[f-1+step],a)
                    stats.append(k);path.append(a)
                drift.extend(np.linalg.norm(a+[0,525]-MARKS[end][n:n+2],axis=1))
                q.append(np.array(path)[::step]+[0,525])
            w=np.linspace(0,1,j-i+1)[:,None,None]
            pts[i-1:j,n:n+2]=q[0]*(1-w)+q[1]*w
    # Do not convert compression shimmer into a head movement.
    smooth=gaussian_filter1d(pts,1.4,axis=0,mode='nearest')
    SPOT.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(out,raw=pts,centres=smooth,source=SOURCE_SHA,drift=drift,inliers=stats)
    print('LK correspondences min/median',min(stats),np.median(stats),'drift before correction',np.array(drift).round(2))
    print('Rims original',smooth[[0,20,40,62,80,100,119]].round(1))

def reflection():
    # The second lens of each guard reflects a narrow warm patch. Measure
    # only the outboard strips, away from the pupil and nose bridge.
    out=SPOT/'reflection.npz'
    if out.exists():raise FileExistsError(out)
    r=np.load(SPOT/'rims.npz')
    assert r['source']==sha(MASTER)==SOURCE_SHA
    samples=[]
    for a,p in zip(load_frames(MASTER,PRIOR.start),r['centres']):
        values=[]
        for j in (1,3):
            u=p[j]-p[j-1];v=np.array([-u[1],u[0]])
            y,x=np.meshgrid(np.linspace(-.37,.167,58),np.linspace(.149,.305,10))
            xy=p[j]+x[...,None]*u+y[...,None]*v
            tile=cv.remap(a,xy.astype('f'),None,cv.INTER_LINEAR)
            z=cv.cvtColor(tile,cv.COLOR_BGR2GRAY)
            bottom=(z>87)
            bounds=np.where(bottom,y,-.41).max(1)
            idx=bounds>-.39
            values.append([np.percentile(z,94),np.median(bounds[idx]) if idx.any() else -.21,idx.sum()])
        samples.append(values)
    a=np.array(samples)
    # Clamp before smoothing because a dark housing can occupy one strip.
    envelope=gaussian_filter1d(np.clip(a[:,:,:2],[80,-.19],[161,.11]),2.9,axis=0,mode='nearest')
    print('Outer band at ten frames',np.round(envelope[::12],3).tolist())
    np.savez_compressed(out,src=SOURCE_SHA,ref=sha(SPOT/'rims.npz'),raw=a,envelope=envelope)

def regions(a,pts):
    result=[]
    for j,(x,y) in enumerate(pts):
        l=j//2*2
        gaze=(pts[l+1]-pts[l])
        u=gaze*.42;v=np.array([-u[1],u[0]])
        grid=np.linspace(-1,1,45,dtype='f')
        X,Y=np.meshgrid(grid,grid)
        xy=np.array([x,y])+X[...,None]*u+Y[...,None]*v
        tile=cv.remap(a,xy.astype('f'),None,cv.INTER_LINEAR)
        # Per-lens upper and lower quantiles provide a repeatable measurement
        # of reflected skylight. Do not score the eyes by pupil detection.
        values=cv.cvtColor(tile,cv.COLOR_BGR2GRAY)
        inside=X*X+Y*Y<.7
        result.append([np.median(values[inside&(Y<-.28)]),np.percentile(values[inside],94),
                       np.median(values[inside&(Y>.22)]),np.median(values[inside])])
    return result

def read(tag):
    a=np.load(SPOT/f'{tag}-project.npz')
    assert a['rims'].shape==(120,4,2)
    return a['rims']
def light(path,start,rims):
    return np.array([regions(a,p) for a,p in zip(load_frames(path,start),rims)])
def check(full):
    m=np.load(SPOT/'rims.npz')
    ref=m['centres']
    print('Ref samples',np.median(light(MASTER,PRIOR.start,ref),axis=0))
    result={'anchor_frames':list(MARKS),'min_flow_inliers':int(m['inliers'].min()),
            'max_uncorrected_drift':round(float(m['drift'].max()),3)}
    for c in ([PRIOR,CUTS[6]] if full else [PRIOR]):
        rims=read(c.tag)
        lengths=np.linalg.norm(rims-ref,axis=2)
        projected=np.load(SPOT/f'{c.tag}-project.npz')
        assert projected['scene']==sha(c.scene) and projected['seen'].shape==(120,4)
        seen=projected['seen'].sum(0)
        if c.tag!=PRIOR.tag:
            assert np.all(seen==120)
            tested=jget(SPOT/f'{c.tag}-checks.json')
            assert tested['scene']==sha(c.scene) and tested['pairs']==4320 and not tested['contacts']
            assert not jget(ROOT/'qa'/'parapet'/f'threshold-6-{c.tag}.json')
            result['shield_pairs']=tested['pairs']
        a=light(clip(c)[0],0,rims)
        result[c.ident]=dict(visible_frames=seen.tolist(),median_centre_error=np.round(np.median(lengths,axis=0),3).tolist(),
            mean_centre_error=round(float(lengths.mean()),4),p90_centre_error=round(float(np.percentile(lengths,90)),4),
            luma_upper_p94_lower_all=np.median(a,axis=0).tolist())
        print(c.ident,result[c.ident])
    if full:
        result['source_luma_upper_p94_lower_all']=np.median(light(MASTER,PRIOR.start,ref),axis=0).tolist()
        result['source']=SOURCE_SHA
        result['take']=CUTS[6].ident
        result['output']=sha(clip(CUTS[6])[0])
        dest=QC/('patrol-'+result['take']+'-'+result['output'][:12]+'.json')
        if dest.is_file():assert jget(dest)==result
        else:jput(dest,result)
        print('Verified',dest.name)

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='follow':follow()
    elif mode=='reflection':reflection()
    elif mode in ['before','check']:check(mode=='check')
    else:raise ValueError(mode)
