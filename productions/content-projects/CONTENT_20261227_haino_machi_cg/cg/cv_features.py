"""Performer measurements, in pixels of the 1080 x 1920 camera negative.
OpenCV tracks local contrast and rejects occlusions by forward/backward consistency.
Coordinates, confidence, residuals and iris sizes stay on the media drive.
"""
from config import *
import numpy as np,cv2 as cv
from scipy.ndimage import gaussian_filter1d as blur
from scipy.interpolate import PchipInterpolator
import time
cv.setNumThreads(3)
OUT=CACHE/'cast'
ACTOR=STORE/'Source'/VERSION/'Performance'
EYES=[([33,246,161,160,159,158,157,173,133],[33,7,163,144,145,153,154,155,133]),
      ([263,466,388,387,386,385,384,398,362],[263,249,390,373,374,380,381,382,362])]
TOP=[78,191,80,81,82,13,312,311,310,415,308]
BOTTOM=[78,95,88,178,87,14,317,402,318,324,308]
BROWS=[[70,63,105,66,107,46,53,52,65,55],[300,293,334,296,336,276,283,282,295,285]]
EDGE=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
MASKED=(25,26,29,31,32,35)
def smooth(x,a,b):
    p=np.clip((x-a)/(b-a),0,1)
    return p*p*(3.-2*p)
def norm(x):return np.linalg.norm(x,axis=-1)
def sm(x,width):return blur(x,width,axis=0,mode='nearest')
def optflow(a,b,p,q,d):
    rng=max(7,min(32,int(.09*d)))
    options=dict(winSize=(rng*2+1,)*2,maxLevel=3,
           criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,18,.026),flags=cv.OPTFLOW_USE_INITIAL_FLOW,minEigThreshold=5e-5)
    f=np.float32(p).copy()
    g=np.float32(q).copy()
    z,on,err=cv.calcOpticalFlowPyrLK(a,b,f,g,**options)
    w=on.ravel().astype(float)
    y,ok,er=cv.calcOpticalFlowPyrLK(b,a,z,f.copy(),**options)
    w*=ok.ravel()
    w*=np.exp(-(norm(y-f)/(.38+.0051*d))**2)
    w*=np.exp(-(norm(z-q)/(1.1+.054*d))**2)
    # OpenCV leaves the error field unspecified where status is zero.
    error=np.where(on.ravel()!=0,err.ravel(),0.)
    w*=np.exp(-(np.clip(error,-1.e4,1.e4)/21.)**2)
    w=np.nan_to_num(w,nan=0.)
    return np.nan_to_num(z-f),w

def dark_disc(gray,p,j):
    # Contrast changes between the phone and the plant, so use the gradient of
    # the limbus only between the two canthi, on the sides of the visible disc.
    up,down=EYES[j]
    pupil=468+5*j
    mid=p[pupil,:2].copy()
    dist=norm(p[up[0],:2]-p[up[-1],:2])
    u=(p[up[-1],:2]-p[up[0],:2])/max(dist,1) * (1 if not j else -1)
    v=np.array([-u[1],u[0]])
    gap=np.dot(p[down[4],:2]-p[up[4],:2],v)
    prior=norm(p[pupil+1,:2]-p[pupil+3,:2])*.5
    r=prior
    if min(dist,r)<4 or not all(np.isfinite(mid)):
        return [*mid,r,0.,gap]
    # Two symmetric arcs rather than an entire disc: lashes would bias the result.
    x,y,rad=np.meshgrid(np.linspace(-.457,.457,13),np.linspace(-.378,.378,11),np.linspace(.77,1.23,7),indexing='ij')
    x=x.ravel();y=y.ravel();rad=rad.ravel()
    a=np.linspace(-.42,.42,5)
    ang=np.r_[a,a+np.pi]
    def intensity(k):
        fx=x[:,None]+(rad[:,None]+k)*np.cos(ang)[None]
        fy=y[:,None]+(rad[:,None]+k)*np.sin(ang)[None]
        ix=np.float32(mid[0]+r*(fx*u[0]+fy*v[0]))
        iy=np.float32(mid[1]+r*(fx*u[1]+fy*v[1]))
        return cv.remap(gray,ix,iy,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE).astype(float)
    outside=intensity(.143)
    inside=intensity(-.156)
    sides=(outside-inside).reshape(len(x),2,-1).mean(-1)
    score=sides.mean(-1)*.79+sides.min(-1)*.21-138*x*x-92*y*y-139*(rad-1)**2
    m=score.argmax()
    conf=smooth(score[m],10,51)*smooth(gap/r,.38,.942)
    obs=mid+(u*x[m]+v*y[m])*r*conf
    rad=r*(1+conf*(rad[m]-1))
    return [*obs,rad,conf,gap]

def pass1(n):
    data=np.load(OUT/f'features_{n:02d}.npz')
    xyz=data['xyz'];used=data['used'].copy()
    if used.sum()<3:
        print('Custom profile or mask tracking required',n);return
    # Large jumps contain an unrelated face in fast crowd scenes.
    t=np.flatnonzero(used)
    strength=norm(xyz[t,33,:2]-xyz[t,263,:2])
    if len(t)>8 and n in [9,11,16,18,32]:
        ok=(strength>np.percentile(strength,50)*.298)
        used[t[~ok]]=False
    frames=len(used);t=np.flatnonzero(used)
    if len(t)<3:return
    xyz=PchipInterpolator(t,xyz[used])(np.clip(np.arange(frames),t.min(),t.max()))
    pts=xyz[:,:,:2].copy()
    sizes=norm(pts[:,33]-pts[:,263])
    prev=None;offset=np.zeros_like(pts);trust=np.zeros_like(pts[:,:,0]);irises=[]
    a,b=limits(n)
    cap=cv.VideoCapture(str(MASTER));cap.set(cv.CAP_PROP_POS_FRAMES,a)
    for i in range(frames):
        ok,im=cap.read();assert ok
        g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
        irises.append([dark_disc(g,pts[i],j) for j in range(2)])
        if i and used[i] and used[i-1]:
            step,w=optflow(prev,g,pts[i-1],pts[i],sizes[i])
            offset[i]=step;trust[i]=w
        prev=g
    cap.release()
    # Batch least squares over time per feature. The optical-flow term is robust
    # to dropped landmarks, with its influence diminishing behind an occluder.
    def integrate(weights):
        main=np.ones_like(trust);off=-weights
        main[:-1]+=weights[1:];main+=weights
        rhs=pts.copy();rhs+=weights[:,:,None]*offset;rhs[:-1]-=weights[1:,:,None]*offset[1:]
        u=np.zeros_like(pts)
        for i in range(1,frames):
            mult=off[i]/main[i-1];main[i]-=mult*off[i];rhs[i]-=mult[:,None]*rhs[i-1]
        u[-1]=rhs[-1]/main[-1,:,None]
        for i in reversed(range(frames-1)):
            u[i]=(rhs[i]-off[i+1,:,None]*u[i+1])/main[i,:,None]
        return u
    uv=integrate(trust*3.82)
    # Preserve the asymmetry in individual eyes. Do not average the two apertures.
    uv=sm(uv,.627)
    iris=sm(np.asarray(irises),.739)
    for j in range(2):
        shift=iris[:,j,:2]-uv[:,468+5*j]
        uv[:,468+j*5:473+j*5]+=shift[:,None]
    scl=np.maximum(1,norm(uv[:,33]-uv[:,263]))
    print('cv',n,'measured',used.sum(),'flow good %.3f'%float((trust[1:]>.4).mean()),
          'median eye span %.2f'%np.median(scl),'iris confidence',np.round(iris[:,:,3].mean(0),2),'adjustment %.3f px'%np.median(norm(pts-uv)),flush=True)
    np.savez_compressed(OUT/f'lucas_{n:02d}.npz',uv=uv,raw=pts,depth=xyz[:,:,2],used=used,
                        trust=trust,flow=offset,iris=iris,sizes=sizes)
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):pass1(n)
