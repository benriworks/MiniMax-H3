"""C16. Match the fixed railing and stair edges, then estimate the upwards tilt.
Coordinates in the measurements refer to a 405 x 720 reduction of the master.
"""
from config import *
import numpy as np
import cv2 as cv
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation
P=ROOT/'qa'/'parapet'/'stair16.npy'
def R(q):return Rotation.from_euler('xyz',q,degrees=True).as_matrix()

def project(pts,cam):
    b=(np.asarray(pts)-cam[:3])@R(cam[3:6])
    return b[...,[0,2]]*np.array([1,-1])*cam[6]/b[...,1:2]+[202.5,360]

def match():
    q=np.float32([[235,365],[234,385],[235,422],[235,463],[234,508],[234,560],[224,580],
        [148,149],[155,226],[159,308],[105,253],[77,248],[66,216],[235,224],[224,183],
        [97,204],[102,154],[143,74],[86,90],[149,12],[51,283],[71,339],[151,405],[174,213]])
    if P.is_file():return np.load(P)
    cap=cv.VideoCapture(str(MASTER));cap.set(cv.CAP_PROP_POS_FRAMES,limits(16)[0])
    x=q*(8/3);good=np.ones(len(x),bool)
    rows=[]
    for f in range(1,121):
        ok,im=cap.read();assert ok
        g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
        if f>1:
            def lk(a,b,v):
                return cv.calcOpticalFlowPyrLK(a,b,v,None,winSize=(39,39),maxLevel=3,
                    criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,33,.003))
            y,st,err=lk(prev,g,x)
            back,st2,_=lk(g,prev,y)
            good&=((st.ravel()>0)&(st2.ravel()>0)&(np.linalg.norm(back-x,axis=1)<1.3)&(err.ravel()<26))
            x=y
        prev=g
        rows.append(np.where(good[:,None],x*.375,np.nan))
    cap.release()
    a=np.array(rows);np.save(P,a)
    return a

def initial():
    def anchors(p):
        x0=.573;w,t,h,top=p[7:11]
        z=14*h;u=x0-w*.5;v=x0+w*.5;d=13*t;edge=-.50*t
        plane=[];ref=[];wt=[]
        def add(x,y,z,a,b,k=1):
            plane.append([x,y,z]);ref.append([a,b]);wt.append(k)
        add(u,edge,.032,226,584,.88)
        add(u,edge,top+.5*h,235,365,1.36)
        add(u,d+.47*t,top+z,149,149,1.21)
        add(u,d+.48*t,z,155,225)
        add(v,d-.47*t,z,237,225)
        add(u-w-.021,d+.46*t,z-.145,74,258,.82)
        add(u,d+.46*t,z-.145,151,261,.68)
        add(u,d+.47*t,z-1.11,158,307,.42)
        add(u-w-.021,d-.59*t,z+h-.049,68,226,.55)
        add(u-w-.021,d-3.41*t,z+4*h-.049,67,156,.85)
        add(u,d-3.41*t,z+4*h-.049,147,161,.74)
        add(u-w-.021,d-6.231*t,z+6.836*h-.049,63,61,.65)
        add(u,d-6.231*t,z+6.836*h-.049,151,74,.63)
        add(u-w-.021,d-7.815*t,z+8.416*h-.049,61,15,.55)
        # Frame one foreground tread positions and planted shoes.
        for i,(a,b) in enumerate([(234,553),(230,501),(224,457),(214,420),(209,388),(203,358),(199,333),
                                    (193,312),(188,292),(183,277),(177,262),(171,249),(167,236),(160,224)]):
            add(u,(i-.47)*t,h*(i+1),a,b,(.86,1.32) if i<5 else (.41,.8))
        add(v,1.54*t,3*h,363,455,.719)
        add(v,2.54*t,4*h,345,420,.56)
        add(x0-.139,t-.037,2*h+.085,281,479,.74)
        add(x0+.087,-.029,h+.097,324,520,.74)
        add(x0-.161,.246,1.881,260,211,.64)
        return np.array(plane),np.array(ref),np.asarray([v if type(v)==tuple else (v,v) for v in wt])
    seed=np.array([-.57,-2.977,1.055,5.337,0,-8.17,637.,.932,.239,.196,.873])
    def fun(p):
        pl,ref,wt=anchors(p)
        return np.r_[((project(pl,p)-ref)*wt).ravel(),(p-seed)*[4,5,26,.71,3,1,.039,114,312,518,175]]
    sol=least_squares(fun,seed,loss='soft_l1',f_scale=6,bounds=([-.982,-4.238,.72,-6,-3,-15,507.,.839,.216,.17,.778],[-.158,-2.044,1.313,16,3.,-.2,767.,1.023,.291,.211,.927]))
    pl,ref,wt=anchors(sol.x)
    est=project(pl,sol.x)
    print('base',sol.x.round(6),'err',abs(est-ref).mean(axis=0))
    print('targets / prediction',np.c_[ref,est].round(1))
    return sol.x
def trajectory():
    p=initial()
    # Unproject the static measurements to the depth of each landmark.
    # The original changes perspective slightly during the tilt.
    c=p[:7];width,going,rise,rail=p[7:]
    D=13*going
    y=np.array([-.5*going]*7+[D,D,D,D,D,D-.5*going,D-.5*going,D+.173,
               D-1.37*going,D-3.41*going,D-5.96*going,D-5.939*going,D-7.4*going,2.321,7.14,6.89,D+.177])
    a=match()
    q=(a[0]-[202.5,360])*[1,-1]/c[6]
    rays=np.c_[q[:,0],np.ones(len(q)),q[:,1]]@R(c[3:6]).T
    cloud=c[:3]+rays*((y-c[1])/rays[:,1])[:,None]
    warm=c.copy();out=[];obs=[]
    for i,uv in enumerate(a):
        good=np.isfinite(uv[:,0]);n=good.sum()
        assert n>=10
        def fun(k):
            err=project(cloud[good],k)-uv[good]
            return np.r_[err.ravel(),(k-c)*[11,2.18,14,.031,3.,.42,.118],(k-warm)*[25,6.,25,2.,5.,2.,.21]]
        k=least_squares(fun,warm,loss='soft_l1',f_scale=2.335).x
        warm=k
        out.append(k.copy())
        obs.append(n)
    cam=gaussian_filter1d(np.asarray(out),1.673,axis=0,mode='nearest')
    err=np.linalg.norm(np.asarray([project(cloud,u) for u in cam])-a,axis=2)
    print('paths: n / xc yc zc tilt roll aim F / median absolute error')
    print(np.c_[obs,cam,np.nanmedian(err,axis=1)][[0,10,19,29,39,49,59,69,79,89,99,109,119]].round(3))
    print('global',np.nanpercentile(err,[25,50,85,95]))
    jput(SOURCE/'stairs.json',dict(width=width,going=going,rise=rise,rail=rail,
            keys=cam.tolist(),markers=int(np.isfinite(err).sum()),median=float(np.nanmedian(err))))
if __name__=='__main__':trajectory()
