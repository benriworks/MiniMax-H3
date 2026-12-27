"""Local flow and an anchored profile solve for the runner and the overhead pour.

A far head is 75-95 pixels high. Use the measured motion and borrow the
detailed modelling and expression rig from an adjacent close shot of the
same actor. Distances are measured at 1080x1920 in the original, not at
the 2x display size of the annotated regions. Keep the original neck pivot.
"""
from config import *
import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
cv.setNumThreads(2)
DATA=CACHE/'cast'
KEY={10:'r52e',27:'r68h'}
RIG={10:'11_safe',27:'30'}
CLOCK={10:([1,24,46,78,99,120],[34,37,44,53,57,66]),27:([1,40,68,98,120],[3,16,22,34,41])}
def profile(n):
    # Relative guide coordinates read in a crop around the old nose projection.
    # Order: eye, tip of the nose, upper lip, chin, tragus, top of the hair.
    if n==10:
        return (160,132),{
          1: [(73,52),(85,66),(79,73),(68,87),(43,59),(49,4)],
          16:[(76,45),(88,60),(82,66),(73,81),(46,54),(52,-1)],
          28:[(77,51),(90,66),(84,73),(75,88),(49,58),(53,4)],
          47:[(81,50),(91,65),(84,73),(74,88),(48,58),(53,5)],
          65:[(82,44),(91,59),(84,66),(70,80),(48,54),(55,-2)],
          84:[(75,51),(83,65),(78,71),(66,88),(40,55),(56,4)],
          98:[(80,55),(87,70),(81,76),(69,90),(44,58),(59,5)],
          118:[(78,47),(82,63),(76,70),(65,84),(43,51),(57,-3)]}
    return (171,150),{
          1:[(77,58),(87,70),(81,74),(72,84),(47,58),(59,9)],
          24:[(80,57),(89,69),(85,74),(76,84),(50,56),(64,9)],
          46:[(82,57),(94,69),(89,75),(78,86),(52,55),(67,9)],
          72:[(85,58),(94,72),(88,79),(74,90),(49,55),(65,5)],
          99:[(83,61),(92,74),(87,81),(76,92),(47,58),(67,6)],
          120:[(84,63),(94,78),(87,84),(74,93),(46,61),(64,7)]}
def closeup(x,v):
    trans=v['trans']
    p=x@trans[:,:3,:3].transpose(0,2,1)+trans[:,None,:3,3]
    return v['center'][:,None]+p[:,:,:2]*v['lens'][:,None,None]/p[:,:,2:]
def tracking(n,v):
    (width,height),knots=profile(n)
    init=closeup(v['mesh'][:,:468],v)[:,1]
    origin=np.floor(init-[width*.5,height*.5]).astype(int)
    source=cv.VideoCapture(str(MASTER))
    source.set(1,limits(n)[0])
    im=[]
    x,y=np.min(origin,axis=0)-44
    right,bottom=np.max(origin,axis=0)+[width+44,height+44]
    clahe=cv.createCLAHE(clipLimit=1.88,tileGridSize=(7,7))
    for k in range(len(init)):
        ok,bgr=source.read();assert ok
        im.append(clahe.apply(cv.cvtColor(bgr[y:bottom,x:right],cv.COLOR_BGR2GRAY)))
    source.release()
    ids=np.array(list(knots))-1
    uv=np.array(list(knots.values()))+origin[ids,None,:]-[x,y]
    records=np.zeros((len(init),6,2))
    check=np.zeros((len(init),6))
    params=dict(winSize=(17,17),maxLevel=2,criteria=(cv.TERM_CRITERIA_COUNT|cv.TERM_CRITERIA_EPS,25,.007))
    def one(first,last,fix,step):
        p=np.float32(fix)
        q=[p.copy()];c=[np.ones(len(p))]
        for k in range(first,last,step):
            u,w=im[k],im[k+step]
            h,ok,e=cv.calcOpticalFlowPyrLK(u,w,p,None,**params)
            back,ok2,_=cv.calcOpticalFlowPyrLK(w,u,h,None,**params)
            err=np.linalg.norm(back-p,axis=1)
            dv=init[k+step]-init[k]
            valid=(ok.ravel()>0)&(ok2.ravel()>0)&(err<1.32)&(np.linalg.norm(h-p-dv,axis=1)<5.2)
            p=np.float32(np.where(valid[:,None],h,p+dv))
            q.append(p.copy());c.append(valid)
        return np.stack(q),np.stack(c)
    for j,l in enumerate(ids):
        right=ids[j+1] if j<len(ids)-1 else len(init)-1
        a,w=one(l,right,uv[j],1)
        if j==len(ids)-1:
            records[l:]=a;check[l:]=w;break
        b,z=one(right,l,uv[j+1],-1)
        t=np.linspace(.0,1.,len(a))[:,None,None]
        guide=(1.-t)*uv[j]+t*uv[j+1]+(origin[l:right+1,None]-(1.-t)*origin[l]-t*origin[right])
        # Anchor the tracked residuals at both supervised frames.
        u=a*(1.-t)+b[::-1]*t
        records[l:right+1]=guide+np.clip(u-guide,-6.2,6.2)*.881
        check[l:right+1]=w*(1.-t[:,:,0])+z[::-1]*t[:,:,0]
    return gaussian_filter1d(records+[x,y],.87,axis=0),check,ids
def guide(n,X):
    p=X[:,[159,1,13,152,234,10]].copy()
    p[:,0,2]-=.0023
    p[:,4]=[-.077,.002,.024]
    p[:,5]=[.0,.011,.157 if n==10 else .17]
    return p
def solve(n,ver):
    v=np.load(DATA/f'view_{n:02d}_{KEY[n]}.npz')
    rig=np.load(DATA/f'wrap_{RIG[n]}.npz')
    f,g=CLOCK[n]
    clock=np.interp(np.arange(1,121),f,g)-1
    j=np.int32(clock)
    x=rig['xyz']
    nodes=guide(n,x[j]+(x[j+1]-x[j])*(clock-j)[:,None,None])
    uv,q,frames=tracking(n,v)
    original=closeup(guide(n,v['mesh']),v)
    weight=np.asarray([.915,1.,.616,.856,.575,.652] if n==10 else [.47,1.,.613,.692,1,.481])
    tr=v['trans'];view=v['center'];F=v['lens']
    def shape(p):
        t=np.eye(4)
        t[:3,:3]=cv.Rodrigues(np.asarray(p[:3],np.float64))[0]*np.exp(p[5])
        return t
    def proj(m,p,i,n):
        x=(m[:3,:3]@p.T).T+m[:3,3]
        return x[:,:2]/x[:,2:]*F[i]+view[i]
    def full(i,p):
        T=shape(p)
        t0=tr[i]
        px=p[3:5]*t0[2,3]/F[i]
        T[:3,3]=np.linalg.solve(t0[:3,:3],[*px,.0])
        return T
    guess=np.zeros(6)
    stages=[]
    for i,P in enumerate(nodes):
        def loss(p):
            diff=proj(tr[i]@full(i,p),P,i,n)-uv[i]
            penalty=np.array([.121,.108,.121,6.5,6.5,.095])
            return np.r_[(diff*weight[:,None]).ravel(),p/penalty,(p-guess)/penalty*.476]
        estimate=least_squares(loss,guess,loss='soft_l1',f_scale=1.83,
          bounds=([-0.315,-.21,-.268,-9.81,-9.26,-.089],[.285,.21,.298,10.78,9.86,.131]))
        guess=estimate.x.copy()
        stages.append(guess)
    values=np.array(stages)
    values[:,:3]=gaussian_filter1d(values[:,:3],2.3,axis=0)
    values[:,3:5]=gaussian_filter1d(values[:,3:5],1.55,axis=0)
    values[:,5]=np.median(values[:,5])
    trans=np.asarray([full(i,p) for i,p in enumerate(values)])
    est=np.array([proj(tr[i]@m,nodes[i],i,n) for i,m in enumerate(trans)])
    print('SHOT',n,'reference marks',len(frames),'LK usable',round(q.mean(),4))
    for title,a in [('old',original),('new',est)]:
        gap=np.linalg.norm(a-uv,axis=2)
        print(title,'median',np.median(gap,axis=0).round(2),'p95',np.percentile(gap,95,axis=0).round(2))
    print('range',np.round(np.percentile(values,[0,50,100],axis=0),3),flush=True)
    save=DATA/f'profile_{n:02d}_{ver}.npz'
    if save.exists():raise FileExistsError(save)
    np.savez_compressed(save,uid=v['uid'],rig=digest(n),transform=trans,source=np.array(g),target=np.array(f),markers=uv,checks=q,old=original,new=est)
def digest(n):return sha(DATA/f'wrap_{RIG[n]}.npz')
if __name__=='__main__':
    import sys
    for n in (10,27):solve(n,sys.argv[1])
