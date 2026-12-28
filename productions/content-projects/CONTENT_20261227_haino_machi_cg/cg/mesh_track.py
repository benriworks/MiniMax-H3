"""C25. Calibrate near and far motion from the chain links, stair and tower."""
from config import *
import numpy as np
from scipy.optimize import least_squares
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
import cv2 as cv
from math import *
OUT=ROOT/'qa'/'parapet'
F=np.arange(1,121)
def ease(t,a,b):
    t=np.clip((t-a)/(b-a),0,1);return t*t*(3-2*t)
def track():
    p=OUT/'mesh-track25.npz'
    if p.exists():return np.load(p)['marks']
    # landmarks in pixels at 405 x 720; the first four posts are coplanar
    points=[[59,67],[61,209],[61,439],[62,590],[134,113],[133,235],[132,300],[133,566],
            [267,183],[267,274],[267,498],[349,226],[350,464],[59,90],[112,116],[65,320],[115,332],
            [67,416],[110,423],[351,159],[386,169],[277,172],[57,203],[98,308],[277,280],[386,247],[398,220]]
    a=(np.array(points)*8/3).astype(np.float32)
    src=cv.VideoCapture(str(MASTER));src.set(1,limits(25)[0])
    marks=[]
    for j in range(120):
        ok,z=src.read();assert ok
        now=cv.cvtColor(z,cv.COLOR_BGR2GRAY)
        if j:
            a,st,e=cv.calcOpticalFlowPyrLK(last,now,a,None,winSize=(39,39),maxLevel=3,
                criteria=(cv.TERM_CRITERIA_COUNT|cv.TERM_CRITERIA_EPS,30,.007))
        last=now
        marks.append(.375*a)
    src.release();result=np.array(marks)
    np.savez_compressed(p,marks=result)
    return result
def project(cp,xyz):
    x,y,h,theta,v,F=cp
    a,b,z=(np.asarray(xyz)-[x,y,0]).T
    d=(b*cos(theta)-a*sin(theta))
    k=F/np.maximum(.018,d)
    return np.array([202.5+k*(a*cos(theta)+b*sin(theta)),v+(h-z)*k]).T
def back(cp,uv,h=0,depth=None):
    x,y,z,theta,v,F=cp
    u,w=np.asarray(uv).T
    k=(w-v)/(z-h) if depth is None else F/depth
    d=F/k;a=(u-202.5)/k
    return np.array([x-d*sin(theta)+a*cos(theta),y+d*cos(theta)+a*sin(theta),z-(w-v)/k]).T
def curve(anchors,frames=F):
    a=np.array(anchors,dtype=float)
    return PchipInterpolator(a[:,0],a[:,1:])(np.clip(frames,a[0,0],a[-1,0]))
def posts(gap=0.664,d1=1.864,d2=1.964,H=2.002):
    return np.array([[0,0,H],[0,0,.733*H],[0,0,.291*H],[0,0,.031],
        [0,gap,H],[0,gap,.734*H],[0,gap,.593*H],[0,gap,0],
        [0,gap+d1,H],[0,gap+d1,.73*H],[0,gap+d1,0],[0,gap+d1+d2,H],[0,gap+d1+d2,0]])
def init():
    a=track()[0,:13]
    prior=[1.97,-3.68,.99,.356,356,1107,.68,1.84,1.896,2.015]
    w=[.41,.7,.13,.09,31,120,.056,.214,.219,.044]
    def res(k):
        p=posts(*k[6:])
        u=project(k[:6],p)
        wt=np.ones((13,2))*3.6
        wt[[1,2,5,6,9],1]=10
        wt[[3,7,10,12],1]=6
        return np.r_[((u-a)/wt).ravel(),(k-prior)/w]
    k=least_squares(res,prior,ftol=1.e-10).x
    p=posts(*k[6:]);u=project(k[:6],p)
    print('F1 fit',k,'vanish',202.5+k[5]*tan(k[3]))
    print(np.c_[a,u,u-a].round(1))
    print('actor',back(k[:6],[[186,619],[248,638],[216,633],[148,624],[231,644]]).round(3))
    print('building',back(k[:6],[[66,421],[112,427],[229,415],[0,520],[405,416]]).round(3))
    return k
if __name__=='__main__':
    ini=init()
    a=track()
    for i in [0,1,2,3,4,5,7,8,9,10,11,13,14,15,16,18,19,22,23,24,25]:
        print(i,*[str(int(round(x)))+','+str(int(round(y))) for x,y in a[[0,39,59,69,79,84,90,97,103,108,113,119],i]])


GAP=.673
HEIGHT=2.201
D1,D2=2.026,2.402
Z0,Z1=1.654,.719
def plan():
    a=track().astype(float)
    # Track two wire ties, top and bottom rails. The high-contrast fence can
    # capture LK points from the building. Keep the building on a separate solve.
    near=curve([(1,60.31,209,439),(37,60.83,209,439),(54,66.8,206,439),
             (61,77.1,202,440),(70,100.5,193,443),(80,132.3,170,446),(85,152.8,150,449),
             (91,181,120,454),(98,227,76,464),(104,283.5,34,477),(109,330.6,2,497),
             (113,372.6,-31,515),(117,414,-68.5,521),(120,451.7,-96,527)])
    # Reject tracks that move from the clamp to a sleeve.
    for j,v in [(0,a[:,1,0]),(1,a[:,1,1]),(2,a[:,2,1])]:
        weight=1-ease(F,94 if j==2 else 105,98 if j==2 else 111)
        q=near[:,j]
        outlier=np.clip((np.abs(q-v)-4.5)/5,0,1)
        near[:,j]=(q+.847*weight*(1-outlier)*(v-q))
    near=gaussian_filter1d(near,1.13,axis=0)
    lens=curve([(1,943.07,352.46,.38172),(44,943.07,352.46,.38172),(61,944,353,.3823),
        (70,942,354,.3783),(80,933.4,354.3,.37217),(90,912.4,354.9,.36021),
        (100,885.2,359.38,.33766),(108,868.07,362.7,.32012),(115,855,363.1,.29374),
        (120,846.2,363.11,.2741)])
    views=[]
    for i,((u,yt,yb),(fl,v,angle)) in enumerate(zip(near,lens)):
        k=(yb-yt)/(Z0-Z1)
        z=(yt-v)/k+Z0
        d=fl/k;x0=(u-202.5)/k
        # The last foreground tie changes apparent height as the tear swings
        # back. Relax the distance constraint as the camera clears the mesh.
        t=ease(i,104,119)
        z+=t*(1.182-z)
        x=d*sin(angle)-x0*cos(angle)
        y=-d*cos(angle)-x0*sin(angle)
        views.append([x,y,z,angle,v,fl])
    views=np.array(views)
    views[:,[0,1,2]]=gaussian_filter1d(views[:,[0,1,2]],1.25,axis=0)
    return views,near
def tests():
    views,near=plan()
    geo=posts(GAP,D1,D2,HEIGHT)
    geo[[1,2],2]=[Z0,Z1]
    a=track()
    focal=[[-4.181,8.289,1.492],[-5.677,23.56,7.157],[-4.919,7.22,3.774]]
    for f in [1,48,58,64,70,77,86,93,100,104,109,114,118,120]:
        c=views[f-1]
        u=project(c,geo)
        print(f,c[:4].round(3),'post',np.rint(u[[1,2,4]]).astype(int).ravel(),
              'street',np.rint(project(c,focal)).astype(int).ravel())
    for j in (1,2,4,8):
        d=np.array([project(cp,geo[j]) for cp in views])-a[:,j]
        stop={1:109,2:97,4:91,8:93}[j]
        print('near',j,np.percentile(np.linalg.norm(d[:stop],axis=1),[50,95,100]).round(2))
if __name__=='__main__':tests()
