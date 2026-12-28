"""C17. Track each of ten heads, measure the visible lanterns and keep the camera locked."""
from config import *
import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator as PC
from math import tan,atan,degrees,radians
eye=np.array([4.312,-13.686,13.397]);at=np.array([.007,.052,.465])
FOV=41.633
F=360/tan(radians(FOV/2))
def norm(p):return p/np.linalg.norm(p)
Y=norm(at-eye);X=norm(np.cross(Y,[0,0,1]));Z=np.cross(X,Y)
C=np.stack([X,Y,Z])
def proj(p):
    a=(np.asarray(p)-eye)@C.T
    return a[...,[0,2]]*[F,-F]/a[...,1:2]+[202.5,360.]
def lift(uv,h):
    a=np.asarray(uv)-[202.5,360]
    ray=Y+a[...,0:1]/F*X-a[...,1:2]/F*Z
    return eye+ray*((np.asarray(h)-eye[2])/ray[...,2])[...,None]
init=np.array([[220,427],[117,388],[193,362],[266,353],[158,315],[309,291],[234,278],[200,261],[287,245],[217,234]],float)
mid=np.array([[210,438],[113,398],[187,371],[264,362],[159,322],[308,297],[230,285],[193,268],[281,251],[217,240]],float)
stop=np.array([[199,461],[105,414],[185,386],[262,376],[154,332],[305,305],[238,297],[180,276],[282,260],[214,246]],float)
dist=np.array([1.062,1.027,1.089,.987,1.093,1.054,1.049,.975,1.085,.999])
def read():
    path=ROOT/'qa'/'parapet'/'watchers.npz'
    if path.is_file():
        a=np.load(path)
        return a['xy'],a['light']
    v=cv.VideoCapture(str(MASTER));v.set(1,limits(17)[0])
    rows=[];energy=[]
    x=init.astype(np.float32)*8/3
    for i in range(120):
        ok,im=v.read();assert ok
        g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
        if i:
            x,st,err=cv.calcOpticalFlowPyrLK(prev,g,x,None,winSize=(29,29),maxLevel=3,
                    criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,33,.003))
            assert st.min()
        rows.append(x*.375)
        energy.append([np.percentile(g[max(0,int((y-6)*8/3)):int((y+6)*8/3),int((u-5)*8/3):int((u+5)*8/3)],80)
                for u,y in ((131,226),(363,103),(200,194),(344,2))])
        prev=g
    v.release()
    rows=np.array(rows);energy=np.array(energy)
    np.savez(path,xy=rows,light=energy)
    return rows,energy
def tracks():
    xy,v=read()
    # Bound drift accumulated during the rapid flicker with three hand measurements.
    field=np.stack([init,mid,stop])
    measured=np.array([0,60,119])
    err=xy[measured]-field
    p=gaussian_filter1d(xy-PC(measured,err)(np.arange(120)),1.147,axis=0)
    lo=v.min(axis=0);hi=v.max(axis=0)
    intensity=(v-lo)/(hi-lo)
    intensity[:,2]=.956
    intensity=np.clip((intensity**2.18-.013)/.982,0,1)
    print('optic vs manual',np.round(err[2],1))
    # Lifesize head centres at the measured height, with independently shuffled steps.
    w=lift(p,dist*1.527)
    xx=w[-1]-w[0];velocity=np.linalg.norm(xx,axis=-1)
    angle=np.rad2deg(np.arctan2(xx[:,0],-xx[:,1]))
    print('crowd start x y z / end x y / travel and heading')
    print(np.c_[w[0],w[-1,:,:2],velocity,angle].round(3))
    print('pools',lift(np.array([[131,226],[364,103],[200,194],[344,2]]),[4.127,4.127,2.61,4.127]).round(2))
    for pts,z in [([[0,542],[224,601],[239,602],[400,119]],6.471),([[0,401],[170,228],[273,78]],2.741)]:
        print('eaves',lift(pts,z).round(2))
    q=np.linalg.norm(w[:,None]-w[:,:,None],axis=-1)
    q+=np.eye(10)[None]*100.
    print('gaps',q.min(axis=(0,1)).round(3))
    jput(SOURCE/'watchers.json',dict(eye=eye.tolist(),at=at.tolist(),fov=FOV,
        sizes=dist.tolist(),heads=p.round(5).tolist(),lighting=intensity.round(6).tolist()))
if __name__=='__main__':tracks()
