"""C09 | Track the condenser bank on the edge of the frame.
Lens fit ignores the moving backpack and the character. World coordinates in m.
"""
from config import *
import cv2 as cv, numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator
cv.setNumThreads(3)
D=ROOT/'qa/parapet'
F=240./np.tan(np.radians(47./2))
def R(a):return Rotation.from_euler('xyz',a,degrees=True).as_matrix()
def curve(k):return PchipInterpolator(np.array(k)[:,0],np.array(k)[:,1:])(np.arange(1,121))
def read():
    cap=cv.VideoCapture(str(MASTER));cap.set(cv.CAP_PROP_POS_FRAMES,limits(9)[0])
    frames=[]
    for j in range(120):
        ok,im=cap.read();assert ok
        frames.append(cv.cvtColor(cv.resize(im,(810,1440),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY))
    cap.release()
    return frames
# world elevation estimates and trust. Upper corners are deliberately contrasted
# with the footings. Zero weight points are only used in composition review.
p0=np.array([[195,85,1.52,.49],[227,76,1.59,.3],[186,157,.85,.73],[176,158,.85,.6],[196,163,.85,.92],[215,171,.85,1.],
            [227,214,.671,.45],[223,315,.443,.29],[214,422,0,.98],[192,313,0,0],
            [52,349,.166,.64],[122,381,.057,.63],[135,359,.047,.72],[22,220,.21,.23],[80,166,-.3,0],
            [172,242,.202,0],[168,182,0,0],[194,127,1.11,0],[212,185,.8,.41],[201,207,.71,.32],[192,181,.796,.57]])
def track():
    if (D/'sling.npy').exists():return np.load(D/'sling.npy')
    g=read()
    result=[np.float32(p0[:,:2]*3)]
    for j in range(1,120):
        p=result[-1]
        q,ok,err=cv.calcOpticalFlowPyrLK(g[j-1],g[j],p,None,winSize=(25,25),maxLevel=3,
                    criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,35,.005))
        q[p[:,0]>809]=p[p[:,0]>809]
        result.append(q)
    a=np.array(result,dtype=float)/3
    np.save(D/'sling.npy',a)
    return a
def fit():
    a=track()
    for i in range(len(p0)):
        print(i,np.round(a[[0,36,60,82,100,119],i]).astype(int).ravel())
if __name__=='__main__':fit()


def camera2world(u,v,depth,cp):
    x,y,z,pitch,pan=cp
    return np.array([x,y,z])+R([-pitch,0,pan])@np.array([(u-135)*depth/F,depth,(240-v)*depth/F])
def pin(u,v,h,cp):
    x,y,z,t,az=cp
    d=(z-h)/(np.sin(np.radians(t))-(240-v)/F*np.cos(np.radians(t)))
    return camera2world(u,v,d,cp)
def project(p,c):
    x,y,z,t,az=c
    q=(np.asarray(p)-np.array([x,y,z]))@R([-t,0,az])
    return q[...,[0,2]]*[F,-F]/q[...,1:2]+[135,240]
def optic():
    tracks=track()
    k=[0,1,2,3,4,5,6,7,8,10,17,18,19,20]
    tick=np.array([0,13,21,29,40,57,68,79,89,101,112,119])
    ref=tracks[tick][:,k]
    weight=np.array([.48,.26,.732,.663,1,1,.686,.617,.79,.637,.282,.355,.245,.55])[None,:,None]*np.ones((len(tick),1,1))
    weight[(ref[:,:,0]>263)|(ref[:,:,1]>471)]=0.
    y=-2.291
    height=1.126
    pitch=11.481
    origin=np.array([0,y,height,pitch,0])
    # Depth in the camera basis. Common estimates for nearby points on each unit.
    prior=np.array([5.594,5.62,4.095,4.119,2.971,1.944,1.646,2.043,2.122,2.436,5.597,1.94,2.967,2.996])
    width=np.array([.586,.561,.222,.27,.176,.143,.246,.165,.061,.216,.455,.243,.276,.361])
    v=np.array([0,.0,.006,.04,.096,.191,.243,.343,.441,.567,.644,.702])
    h=np.array([0,0,.001,.007,.013,.022,.022,.006,.008,.002,.011,.017])
    start=np.column_stack([.017*tick/119,v,h,-np.array([0,.001,.009,.08,.16,.26,.19,.13,.12,.06,.04,.018]),np.zeros(len(tick))])
    def expand(p):
        cp=p[-2:];org=origin.copy();org[2:4]=cp
        cams=np.vstack([np.zeros(5),p[len(k):-2].reshape(len(tick)-1,5)])+org
        pos=np.array([camera2world(*r,d,org) for r,d in zip(ref[0],p[:len(k)])])
        return cams,pos
    def err(p,full=False):
        cams,world=expand(p)
        pred=np.array([project(world,c) for c in cams])
        if full:
            print('Cameras',cams.round(4));print('3D',world.round(4))
            print('fit RMS',np.round(np.sqrt(np.mean(((pred-ref)*weight)**2,axis=(0,2))),2))
        shift=(cams-cams[0]-start)*[63.,23.,54.,2.8,1.83]
        spd=np.diff(cams,axis=0)/np.diff(tick)[:,None]
        reg=np.diff(spd,axis=0)*[2324,649,2117,85.,76.]
        fixed=np.r_[world[8,2]*148,(world[9,2]-.182)*79,(world[10,2]-1.125)*18,
                (world[3:6,2].mean()-.953)*73,(world[3:6,2]-world[3:6,2].mean())*103,
                (world[3:6,0]-world[3:6,0].mean())*48,(world[5,1]-world[8,1])*.41,
                (world[0,1]-world[10,1])*23,(world[9,1]-.029)*22,
                (world[0,1]-world[1,1])*5]
        return np.r_[((pred-ref)*weight).ravel(),(p[:len(k)]-prior)/width*3.331,
                     shift.ravel(),reg.ravel(),fixed,(p[-2:]-[height,pitch])*[123,5.713]]
    sol=least_squares(err,np.r_[prior,start[1:].ravel(),height,pitch],max_nfev=130,loss='soft_l1',f_scale=2.31)
    err(sol.x,True)
    cams,world=expand(sol.x)
    ci=PchipInterpolator(tick,cams)(np.arange(120))
    print('start end raw depths')
    for f in (1,16,26,35,47,64,80,95,106,120):
        c=ci[f-1]
        h=jget(SOURCE/'acting-9.json')['keys'][f-1]
        print(f,(c[:3]+R([-c[3],0,c[4]])@h[3:6]).round(3))
    jput(D/'dolly.json',dict(cp=ci.round(7).tolist(),ids=k,points=world.round(5).tolist()))
if __name__=='__main__':optic()
