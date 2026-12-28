"""C21. Lens, dolly, measurements for the six people nearest the bus."""
from config import *
import cv2 as cv
import numpy as np
from scipy.interpolate import PchipInterpolator as PC
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d as gf
from math import *
F=1710.;H=3.596;CX=399.5;CY=(960-234)*799/1080;VAN=85.
pitch=atan2(CY-VAN,F)
c=cos(pitch);s=sin(pitch)
eye=np.array([0.,0.,H]);at=np.array([0,12,H-12*tan(pitch)])
def lift(p,z=0,off=0):
    x,y=np.moveaxis(np.asarray(p),-1,0)
    d=(H-z)*F/((y-VAN)*c)
    return np.stack([(x-CX)*d/F,(d-s*(H-z))/c],axis=-1)+np.asarray(off)
def project(p,z,off=0):
    x,y=np.moveaxis(np.asarray(p)-np.asarray(off),-1,0)
    d=c*y+s*(H-z)
    return np.stack([CX+F*x/d,CY+F*(c*(H-z)-y*s)/d],axis=-1)
def height(footY,v):return H-(v-VAN)*c*c*footY/(F-(v-VAN)*c*s)
fixed=np.array([
    (76,475,1.67),(207,542,.24),(223,355,1.68),(353,252,1.72),(560,380,1.708),
    (61,856,.04),(226,577,.028),(584,624,.061),(751,841,.321),(717,393,2.184),
    (522,307,1.756),(610,379,1.71),(626,470,.81),(640,304,2.21),
    (170,263,2.12),(96,417,.176),(388,154,2.931),(219,170,2.716),
    (92,56,3.827),(392,88,3.536),(515,99,3.358),(621,104,3.276),
    (767,199,2.125),(350,184,1.521),(586,363,1.923),(550,237,2.57),
    (318,495,.919),(61,634,1.035),(235,459,.941),(557,461,1.141),
    (697,706,.298),(708,329,2.322),(741,269,2.635),(610,512,.383)],float)
# Cyclops + second visible landmarks on the queue, in the native source crop.
moving=np.array([(664,473),(550,478),(457,559),(365,421),(318,398),(315,367),(330,317),(395,294),(406,291),
        (501,308),(435,266),(367,516),(542,550),(455,614),(328,456),(323,613),(391,615),(506,609),
        (438,529),(303,667),(410,451),(500,449),(624,751),(457,748),(547,736),(400,410)],float)
def track():
    file=ROOT/'qa'/'parapet'/'evac.npz'
    if file.exists():return np.load(file)['tr']
    v=cv.VideoCapture(str(MASTER));v.set(1,limits(21)[0])
    a=np.concatenate([fixed[:,:2],moving],axis=0)
    u=(a*1080/799).astype(np.float32)
    rows=[]
    for k in range(120):
        ok,im=v.read();assert ok
        im=cv.cvtColor(im[234:1684],cv.COLOR_BGR2GRAY)
        if k:
            u,st,e=cv.calcOpticalFlowPyrLK(prev,im,u,None,winSize=(41,41),maxLevel=3,
                criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,28,.0031))
        rows.append(u*799/1080);prev=im
    v.release()
    tr=np.array(rows)
    np.savez(file,tr=tr)
    return tr
def dolly(tr):
    m=tr[:,:len(fixed)]
    z=fixed[:,2]
    xy=lift(fixed[:,:2],z)
    offsets=[]
    for k in range(120):
        off=least_squares(lambda v:(project(xy,z,v)-m[k]).ravel(),[.002*k,0],loss='soft_l1',f_scale=1.5).x
        offsets.append(off)
    off=gf(np.array(offsets),2.367,axis=0)
    off-=off[0]
    return off
def inspect():
    tr=track();off=dolly(tr)
    print('C21',off[::24].round(4),off[-1].round(4))
    a=np.c_[fixed[:,:2],tr[-1,:len(fixed)],project(lift(fixed[:,:2],fixed[:,2]),fixed[:,2],off[-1])]
    print('measured 1,120 and fit 120',a.round(0).astype(int))
    xy=tr[:,len(fixed):]
    print('paths')
    for i in range(len(moving)):print(i,xy[[0,19,39,59,79,99,119],i].round().astype(int).flatten())
    for i,v,u,x,y in [('guard',449,77,84,856),('guard2',338,220,223,580),('woman',448,551,548,741),
              ('child',521,455,448,745),('2bags',397,368,363,681),('gray',377,318,313,631),
              ('leading',415,674,624,753),('door',260,711,695,755),('bus2',193,604,587,514),
              ('guard3',361,556,564,625),('lamp',53,95,94,429)]:
        a,b=lift((x,y));h=height(b,v)
        print(i,'xy/h',np.round([a,b,h],3),'top',np.round(project([a,b],h),1))
def fit():
    tr=track();offset=dolly(tr)
    p=gf(tr[:,len(fixed):],2.084,axis=0)
    # Constrain lift points to observed still moments. Stop following points once
    # they disappear behind the jamb or the person in front of them.
    anchors=np.array([[0,18],[1,67],[2,91],[3,120],[4,120],[5,120],[6,120],[7,120],[9,120]])
    heights=[1.55,1.53,1.092,1.64,1.586,1.533,1.59,1.582,1.595,1.588,1.5]
    paths={str(i):lift(p[:n,i],heights[i],offset[:n]).round(5).tolist() for i,n in anchors}
    ids=[0,1,2,3,4,5,6,8,9,10,11,13,14,15,16,17,18,19,20,21,22,23,24,25,27,28,30,31,32]
    z=fixed[ids,2]
    actual=project(lift(fixed[ids,:2],z),z,offset[:,None])
    err=np.linalg.norm((actual-tr[:,ids])*405/799,axis=-1)
    print('camera transport metres',offset[-1].round(4),'landmark error 405',err.mean(),np.percentile(err,[50,95,100]))
    data=dict(eye=eye.tolist(),at=at.tolist(),fov=degrees(2*atan2(799*960/1080,F)),cam=offset.round(6).tolist(),
              heads=p.round(4).tolist(),ground=paths,anchor_count=len(ids))
    jput(SOURCE/'evac.json',data)
if __name__=='__main__':fit()
