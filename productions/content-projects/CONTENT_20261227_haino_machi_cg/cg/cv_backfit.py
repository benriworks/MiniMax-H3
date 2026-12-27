"""Fit back-facing shoulder, hood and wrist motion in root coordinates.

Here a 'left edge' is always image left. The articulated Nagi rig uses local
+x on that side when seen from behind. Transfer measured deltas in the image
plane to a small chest lean and scapula displacement, preserving both soles.
"""
from config import *
import numpy as np
import sys
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d,median_filter
DATA=CACHE/'cast'
def ramp(x,a,b):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def move(T,P):
    return np.einsum('fij,fkj->fki',T[:,:3,:3],P)+T[:,None,:3,3]
def smooth(d,stop,extent=120,sigma=2.11):
    t=np.arange(extent)
    det=d[:stop]
    j=np.isfinite(det)
    v=gaussian_filter1d(median_filter(np.interp(t,t[:stop][j],det[j]),3),sigma)
    return v
def fit(n,base,version):
    k=np.load(DATA/f'joints_{n:02d}_{base}.npz')
    d=np.load(DATA/f'cloth_{n:02d}_{base}.npz')
    r=np.load(DATA/f'back_r2_{n:02d}_{base}.npz')
    assert k['uid']==r['uid']==d['sha']
    C=np.linalg.inv(k['root'])
    B=C@d['body']
    P=move(C,k['P'])
    cam=k['T']@k['root']
    film=k['film']*(8/3)
    age=np.arange(len(P),dtype=float)+1
    def project(pt):
        x=move(cam,pt[:,None])[:,0]
        return x[:,:2]*film[:,2:]/x[:,2:]+film[:,:2]
    def relative(p):
        return move(np.linalg.inv(B),p[:,None])[:,0]
    def depth(p):return move(cam,p[:,None])[:,0,2]/film[:,2]
    def lateral(pt,dx,dy):
        return np.einsum('fji,fj->fi',cam[:,:3,:3],np.stack([dx,dy,np.zeros(len(P))],axis=1))*depth(pt)[:,None]
    hand=C[:,None]@d['hands']
    localhead=np.linalg.inv(d['body'])@d['head']
    h=(B@localhead)[:,:3,3]
    q=B.copy()
    if n==36:
        diff=r['delta'][:,2:].reshape(-1,len(r['y']),2)
        # In the last few steps the doors obscure the contour. Continue the
        # hip rhythm from the projected track while releasing the correction.
        w=ramp(age,79,58)
        hdx=smooth(np.mean(diff[:,0:4,:],axis=(1,2)),56)*w
        hdy=smooth(r['delta'][:,0],56,120,3.62)*w
        turn=np.clip(-hdx*depth(h)/.634,-.052,.052)
        q[:,:3,:3]=Rotation.from_rotvec(np.stack([.00819*ramp(age,20,51),turn,np.zeros(len(P))],1)).as_matrix()@B[:,:3,:3]
        q[:,2,3]-=np.clip(hdy*depth(h),-.006,.018)*.647
        localhead[:,2,3]-=np.clip(hdy*depth(h),-.006,.029)*.358
        localhead[:,:3,:3]=localhead[:,:3,:3]@Rotation.from_euler('x',.065*ramp(age,13,45)*w).as_matrix()
    else:
        diff=r['delta'][:,2:]
        hdx=smooth(np.nanmedian(diff[:,1:7],axis=1),120)
        hdy=smooth(r['delta'][:,0],120)
        q[:,2,3]-=np.clip(hdy*depth(h),-.021,.009)*.731
        localhead[:,2,3]-=np.clip(hdy*depth(h),-.021,.009)*.269
        localhead[:,0,3]-=np.clip(hdx*depth(h),-.004,.005)
    result={}
    for j,side in enumerate('RL'):
        s=(-1,1)[j]
        a,e,b=P[:,12-j],P[:,14-j],P[:,16-j]
        u=move(q,relative(a)[:,None])[:,0]
        if n==36:
            u[:,0]-=s*.0066
            elbowdx=smooth(np.nanmedian(diff[:55,10:14,1-j],axis=1),55)*w
            fdx=smooth(np.nanmedian(diff[:54,17:21,1-j],axis=1),54,120,3.5)*w
            # Keep motion along the travel axis. Only close the horizontal
            # error. The elbow is constrained to a plausible flexion circle.
            wx=np.clip(fdx*.614,-9.,9.)-s*3.
            nudge=lateral(b,wx,np.zeros(len(P)))
            dst=b+nudge
            clear=s*P[:,24-j,0]+.155+.0047*ramp(dst[:,1],-.046,.018)
            need=np.maximum(clear,.231)
            floor=gaussian_filter1d(need,.983)
            dst[:,0]=s*np.maximum(s*dst[:,0],floor)
            dst[:,0]+=s*.0031
            dst[:,2]+=.0187-.0033*ramp(age,31,51)
            elbow=e+lateral(e,np.clip(elbowdx*.69,-13.,13.),np.zeros(len(P)))
            elbow[:,0]=s*np.clip(s*elbow[:,0],.186,.218)
            elbow[:,2]-=.004*age/120
            # Rotate the hand only partly into the swing. Relax the metacarpals.
            hand[:,j,:3,:3]=hand[:,j,:3,:3]@np.diag([1.075/1.084,.882/.917,1.118/1.111])
        else:
            dst=b.copy();elbow=e.copy()
            if s<0:
                dk=smooth(np.nanmedian(diff[:,14:17],axis=1),120)
                shift=np.clip(dk*depth(a),-.034,.0)
                u[:,0]+=.683*(-shift)
                u[:,2]-=.016
                # Move into the near plane while the head turns. Let the
                # elbow drop so its gesture reads along the frame edge.
                pull=ramp(age,70.,82.)*ramp(age,115.,89.)
                elbow[:,0]-=.0261-.011*pull
                elbow[:,1]+=.013+.021*pull
                elbow[:,2]-=.021
                dst[:,0]-=.017-.014*pull
                dst[:,1]+=.047+.087*pull
                dst[:,2]-=.0218+.017*pull
        # Project onto the elbow circle with the original segment lengths,
        # preserving elbow screen placement as closely as possible.
        arm=dst-u
        dist=np.linalg.norm(arm,axis=1)
        axis=arm/dist[:,None]
        l1=.285;l2=.255
        along=(dist*dist+l1*l1-l2*l2)/(2*dist)
        radius=np.sqrt(np.maximum(.0,l1*l1-along**2))
        pole=elbow-u
        pole-=axis*(pole*axis).sum(1)[:,None]
        pole/=np.maximum(np.linalg.norm(pole,axis=1)[:,None],1e-6)
        center=u+axis*along[:,None]
        v=center+radius[:,None]*pole
        hand[:,j,:3,3]=dst
        result[side]=np.stack((u,v,dst),axis=1)
        print(n,side,'reach',dist.min().round(4),dist.max().round(4),'elbow change',np.median(project(v)-project(e),axis=0).round(1),'maxstep',np.linalg.norm(np.diff(v,axis=0),axis=1).max().round(5))
    delta=project((q@localhead)[:,:3,3])-project(h)
    print(n,'head correction (source / remainder)',np.median(np.abs(np.stack([hdx,hdy],1)),0).round(2),np.median(abs(np.stack([hdx,hdy],1)-delta),axis=0).round(2))
    path=DATA/f'back_fit_{n:02d}_{version}.npz'
    if path.exists():raise FileExistsError(path)
    np.savez_compressed(path,uid=d['sha'],head=localhead,chest=q,wrist=hand,**result)
if __name__=='__main__':
    for n,base in [(36,'r43h'),(5,'r49g')]:
        fit(n,base,sys.argv[1])
