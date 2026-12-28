"""C26. Solve relative dolly and foreground depth from the static pipework,
helmet, fastenings and the barrel on the floor. Coordinate system 405 x 720.
"""
from mesh_track import OUT,curve,ease,F
from config import *
import numpy as np
import cv2 as cv
from scipy.ndimage import gaussian_filter1d as gf
from scipy.optimize import least_squares as ls
from scipy.interpolate import PchipInterpolator
from math import *

# Frame one and estimated distance above the floor. We estimate the depths of
# the fixtures more loosely. The stationary guard's hand gives a floor datum.
pins=np.array([
 [15,602,.042],[46,623,.049],[100,644,.068],[121,661,.063],[193,650,.065],
 [93,615,.022],[121,612,.021],[164,593,.058],[228,597,.054],[232,580,.064],
 [264,560,.105],[286,581,.106],[279,507,.171],[255,485,.224],[299,517,.191],
 [340,500,.258],[316,684,.057],[361,660,.073],
 [33,186,1.214],[88,179,1.212],[35,304,.689],[35,357,.493],
 [351,142,1.418],[351,337,.551],[349,71,1.768],[152,193,1.336],
 [128,251,.984],[289,210,1.215],[275,263,.807],[203,119,2.311],[208,1.,2.351]])
def track():
    dst=OUT/'passage.npz'
    if dst.exists():return np.load(dst)['xy']
    v=cv.VideoCapture(str(MASTER));v.set(1,limits(26)[0])
    a=np.float32(pins[:,:2]*8/3);pts=[]
    for i in range(120):
        ok,im=v.read();assert ok
        b=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
        if i:
            a,stat,error=cv.calcOpticalFlowPyrLK(last,b,a,None,winSize=(39,39),maxLevel=2,
                    criteria=(cv.TERM_CRITERIA_COUNT|cv.TERM_CRITERIA_EPS,41,.01))
        last=b
        pts.append(a*.375)
    v.release();xy=np.array(pts)
    np.savez_compressed(dst,xy=xy)
    return xy
def project(cam,p):
    x,y,z,pitch,fl,off=cam
    u,v,w=(np.array(p)-[x,y,z]).T
    d=v*cos(pitch)-w*sin(pitch)
    return [202.5+off,360]+fl*np.stack((u,-v*sin(pitch)-w*cos(pitch)),axis=-1)/d[...,None]
def lift(cam,uv,h=0):
    x,y,z,pitch,fl,off=cam
    u,v=(np.asarray(uv)-[202.5+off,360]).T/fl
    d=(z-h)/(sin(pitch)+v*cos(pitch))
    return [x,y,z]+np.stack((u*d,d*(cos(pitch)-v*sin(pitch)),np.broadcast_to(h,d.shape)-z),axis=-1)
def from_y(cam,uv,y0):
    x,y,z,pitch,fl,off=cam
    u,v=(np.asarray(uv)-[202.5+off,360]).T/fl
    d=(y0-y)/(cos(pitch)-v*sin(pitch))
    return np.array([x+u*d,y0,z-(sin(pitch)+v*cos(pitch))*d])
def sample():
    points=track()
    print('positions',np.c_[pins[:,:2].astype(int),np.rint(points[[30,59,90,119]].transpose(1,0,2).reshape(len(pins),8)).astype(int)])
if __name__=='__main__':sample()

def tracks():
    # Survey the centre pair of fluorescent luminaires and both main valves.
    # Use known distances along the floor to keep all measured motion metric.
    mark=gf(track(),.911,axis=0)
    ts=np.arange(120)/119
    fixed=np.r_[0:20,21:25,30]
    pp=np.array([0.,-3.667,1.034,radians(7.524),1116,0])
    origin_w=np.array([.02,.26,.081,radians(.624),56,3.4])
    near=np.array([-.003,-.504,.005,-.0514,0,-3.13])
    drift=np.array([.028,.054,.044,.021,35,5])
    ys=np.array([1.381,1.381,1.381,1.381,1.381,1.381,2.02])
    def unpack(t):
        first=pp+t[:6]*origin_w
        initial=lift(first,pins[:18,:2],pins[:18,2]+.015*t[12:30])
        sides=np.array([from_y(first,p,y) for p,y in zip(pins[fixed[18:],:2],ys+.48*t[30:])])
        return first,near+drift*t[6:12],np.concatenate([initial,sides])
    def residual(t):
        pose,pull,p=unpack(t)
        diff=[t,(project(pose+pull,p)-mark[-1,fixed]).ravel()/2.1]
        delta=np.array([.017,.13,.039,.009,32,3])
        # The static guard should read at plausible size against the valves.
        diff.append([(p[10,1]-p[12,1]+.142)/.052,(p[12,1]-p[13,1]-.013)/.049,
                     (p[16,0]-p[3,0]-.462)/.061,(p[15,1]-p[16,1]-.381)/.137,
                     (np.linalg.norm(p[10]-p[12])-.17)/.027,(p[15,0]-.445)/.097,
                     (p[18,0]+.711)/.084,(p[21,0]-.685)/.084,
                     (p[18,2]-1.251)/.171,(p[20,2]-.471)/.103])
        return np.concatenate(diff)
    result=ls(residual,np.zeros(37),max_nfev=120,loss='soft_l1')
    start,speed,points=unpack(result.x)
    cams=[]
    for t,obs in zip(ts,mark):
        prior=start+t*speed
        w=np.array([.007,.042,.021,.012,4.8,2.87])
        def res(x):
            return np.r_[x,(project(prior+x*w,points)-obs[fixed]).ravel()/2.032]
        fit=ls(res,np.zeros(6),loss='soft_l1')
        cams.append(prior+fit.x*w)
    cams=gf(cams,1.25,axis=0)
    return cams,points,fixed
def inspect():
    c,p,fix=tracks()
    diff=np.array([project(a,p) for a in c])-track()[:,fix]
    print('median, p95, max',np.percentile(np.linalg.norm(diff,axis=2),[50,95,100]).round(3))
    print('first',c[0].round(5),'last',c[-1].round(5))
    print('space',np.round(p,3))
    for f,uv in [(1,[[175,507],[226,476]]),(45,[[175,512],[222,478]]),(61,[[175,516],[236,536]]),
            (86,[[175,522],[238,543]]),(120,[[151,568],[235,553]])]:
        print(f,lift(c[f-1],uv).round(3).ravel())
    return c
if __name__=='__main__':inspect()
