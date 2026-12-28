"""C20. Reconstruct the approach and halt from the source. Units of the fitting view are 870 by 660.56."""
from config import *
import numpy as np
import cv2 as cv
from scipy.ndimage import gaussian_filter1d as gf
from scipy.interpolate import PchipInterpolator as PC
from math import *
# Front wheels, bonnet, specular headlamps, several following vehicles, barrier, helmets, bridge.
marks=np.array([(150,263),(273,262),(215,280),(152,182),(267,200),(139,207),
         (654,284),(783,285),(733,302),(642,195),(788,193),(811,206),
         (399,262),(460,262),(429,275),(376,236),(467,236),(422,202),
         (386,176),(439,177),(425,163),(371,157),(542,242),(570,222),(535,193),
         (510,208),(505,165),(314,189),(303,150),(359,134),
         (165,389),(326,383),(534,380),(684,378),(846,376),(5,389),
         (22,342),(117,343),(252,345),(429,357),(609,344),(755,347),(453,323),
         (165,83),(288,104),(283,498),(163,416),(342,400),(601,478),(512,229),
         (35,412),(27,510),(118,554),(422,574),(586,577),(749,572)],float)
def read():
    path=ROOT/'qa'/'parapet'/'bridge.npz'
    if path.is_file():
        a=np.load(path)
        return a['tracks'],a['light']
    cap=cv.VideoCapture(str(MASTER));cap.set(1,limits(20)[0])
    rows=[];energy=[];factor=1080/870
    x=(marks*factor).astype(np.float32)
    for i in range(120):
        ok,im=cap.read(); assert ok
        b=im[546:1366]
        g=cv.cvtColor(b,cv.COLOR_BGR2GRAY)
        if i:
            x,st,err=cv.calcOpticalFlowPyrLK(prev,g,x,None,winSize=(37,37),maxLevel=3,
                    criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,38,.001))
        rows.append(x/factor)
        lamps=[]
        for u,v in np.round(marks[30:36]*factor).astype(int):
            patch=b[v-11:v+11,max(0,u-11):u+11]
            lamps.append([np.percentile(patch[...,c],q) for c,q in [(2,75),(2,96),(1,97),(0,90)]])
        energy.append(lamps)
        prev=g
    cap.release()
    rows=np.array(rows);energy=np.array(energy)
    np.savez(path,tracks=rows,light=energy)
    return rows,energy
def stats():
    pts,en=read()
    for i,(m,d) in enumerate(zip(marks,(pts-marks).transpose(1,0,2))):
        print(i,m.astype(int), d[[12,24,39,60,119]].round(1).flatten())
    print(en.min(axis=0).round(2),en.max(axis=0).round(2))
    print('lights',en[::5,:,0].astype(int))
F=1460.;H=3.32;CX=376;CY=(960-546)*870/1080
pitch=atan2(CY-88,F)
c=cos(pitch);s=sin(pitch)
def lift(uv,z):
    x,y=np.asarray(uv).T
    d=(H-z)*F/((y-88)*c)
    return np.stack([(x-CX)*d/F,(d-s*(H-z))/c],axis=-1)
def project(x,y,z):
    d=c*y+s*(H-z)
    return np.stack([CX+F*x/d,CY+F*(c*(H-z)-y*s)/d],axis=-1)
def sol():
    pts,en=read()
    flows=[];targets=[]
    # The anchor point for each path is the midpoint of the two headlamps.
    for a,b,z in [(0,1,.958),(6,7,.962),(12,13,.672),(22,23,.685),(18,19,1.43),(27,28,.657)]:
        uv=pts[:,[a,b]].mean(axis=1)
        if a==0:uv+=np.array([4,0])
        if a==6:uv+=np.array([8,0])
        if a==22:uv=pts[:,22]+np.c_[30.4+(pts[:,22,1]-242)*.184,np.zeros(120)]
        if a==27:uv=pts[:,27]+np.c_[np.full(120,-21.),np.zeros(120)]
        # Maintain the small front offset of a real car. Reconstruct a monotone
        # path so compression noise cannot move the vehicles backwards after braking.
        sm=gf(uv,1.72,axis=0,mode='nearest')
        xy=lift(sm,z)
        xy[:,1]=np.minimum.accumulate(xy[:,1])
        stop=next(i for i in range(120) if xy[i,1]-xy[-1,1]<.016)
        xy[:,0]=gf(xy[:,0],4)
        xy[stop:]=xy[stop:].mean(axis=0)
        flows.append(xy)
        targets.append(np.c_[uv,np.full(120,z)])
        print(a,'stop',stop+1,'x,y start/end',xy[[0,119]].round(3),'track',np.ptp(xy,axis=0).round(3))
    v=en[:,:,0];v[:41,5]=v[:41,0]
    lights=np.clip((v-v.min(axis=0))/np.ptp(v,axis=0),0,1)
    centers=np.array([[6,389],[164,389],[326,383],[534,380],[684,378],[846,376]])
    lamps=lift(centers,1.031)
    print('beacon points',lamps.round(3))
    feet=np.array([[22,556],[117,603],[252,602],[429,608],[609,592],[755,595],[907,592],[453,538]])
    helm=np.array([[22,342],[117,343],[252,345],[429,357],[609,344],[755,347],[907,344],[453,323]])
    atfoot=lift(feet,0)
    y=atfoot[:,1]-.09
    z=H-(helm[:,1]-88)*c*c*y/(F-(helm[:,1]-88)*c*s)
    x=(helm[:,0]-CX)*(y*c+s*(H-z))/F
    guards=np.c_[x,atfoot[:,1],z/1.533]
    print('guards',guards.round(3))
    data=dict(eye=[0,0,H],at=[0,10,H-10*tan(pitch)],shift=(435-CX)/(870*1920/1080),fov=degrees(2*atan2(870*960/1080,F)),
              traffic=np.array(flows).round(6).tolist(),anchors=np.array(targets).round(4).tolist(),
              soldiers=guards.round(5).tolist(),beacons=lamps.round(5).tolist(),brightness=lights.round(6).tolist())
    jput(SOURCE/'crossing.json',data)
if __name__=='__main__':sol()
