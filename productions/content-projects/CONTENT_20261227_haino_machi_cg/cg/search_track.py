"""C23 | survey of the parapet, road and the moving pool of light. Width 540."""
from config import *
import numpy as np
import cv2 as cv
from math import *
from scipy.optimize import least_squares as ls
from scipy.ndimage import gaussian_filter1d as gf
from scipy.interpolate import PchipInterpolator as PC
def unit(v):return np.array(v)/np.linalg.norm(v)
class Cam:
    def __init__(self,pos,at,angle=31.662):
        self.p=np.array(pos);self.at=np.array(at)
        f=unit(self.at-self.p)
        r=unit(np.cross(f,[0,0,1]));d=np.cross(f,r)
        self.R=np.array([r,d,f]);self.angle=angle
        self.F=480/tan(radians(.5*angle))
    def ray(self,uv):
        c=(np.asarray(uv)-[270,480])/self.F
        return np.concatenate((c,np.ones_like(c[...,0:1])),axis=-1)@self.R
    def lift(self,uv,z=0):
        ray=self.ray(uv)
        return self.p+((z-self.p[2])/ray[...,2])[...,None]*ray
    def side(self,uv,y):
        ray=self.ray(uv)
        return self.p+((y-self.p[1])/ray[...,1])[...,None]*ray
    def project(self,pts):
        p=(np.array(pts)-self.p)@self.R.T
        return [270,480]+self.F*p[...,:2]/p[...,2,None]
    def elevate(self,xy,v):
        p=np.r_[xy,0]-self.p
        plane=self.R[1]-self.R[2]*(v-480)/self.F
        return -(p@plane)/plane[2]
def report(c,z=-7.241):
    np.set_printoptions(precision=3,suppress=True)
    print('cam',c.p,c.at, c.angle,c.F)
    print('kerb upper rim',c.lift([(25,915),(294,460)],.338),'width inner',c.lift([(88,915),(342,460)],.338))
    print('cistern',c.project([(.155,.856,1.405),(.701,.856,1.537),(.701,.332,0)]))
    print('boots',c.lift([(355,838),(489,807)]),'hip',c.lift([(454,718)],.317))
    print('hood',c.lift([(346,509)],.973))
    print('road',c.lift([(45,728),(313,314),(180,331),(0,541)],z))
    for u,v,h in [(111,545,450),(150,560,469),(196,547,445),(65,523,421),(240,548,445),(122,457,381)]:
        pt=c.lift((u,v),z);H=c.elevate(pt[:2],h)-z;print('street',pt,round(H,3))
    print('gas',c.lift([(64,246),(181,246),(324,246)],z+2))
    print('beam',c.side([(514,80)],14.073),'spot',c.lift([(137,676)],z))


cam=Cam((1.043,-4.264,2.76),(.098,0.,1.039),31.211)
Z=-7.545
# Parapet, joint lines and the drum. Last two points are on the planted foot.
roof=[(483,238),(464,296),(420,306),(397,328),(407,415),(490,537),(409,532),(426,428),
      (109,801),(226,616),(159,773),(287,558),(441,292),(438,392),(485,516),(193,751),
      (378,836),(307,821)]
road=[(63,76),(116,88),(193,329),(140,351),(120,337),(142,568),(44,724),(91,654),(367,134),
      (198,8),(243,57),(67,80),(473,28),(35,245)]
people=[(115,455),(151,468),(177,456),(124,432),(169,438),(192,429),(135,413),
        (63,431),(231,455),(122,387),(232,400)]
actor=[(324,486),(342,508),(335,558),(414,666),(334,682),(493,747)]
pts=roof+road+people+actor
def track():
    dest=ROOT/'qa/parapet'/'rain23.npz'
    if dest.exists():return np.load(dest)['mark'],np.load(dest)['small']
    u=(np.array(pts)*2).astype(np.float32)
    source=cv.VideoCapture(str(MASTER));source.set(1,limits(23)[0])
    tr=[];small=[]
    for f in range(120):
        ok,im=source.read();assert ok
        g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
        small.append(cv.resize(g,(540,960),interpolation=cv.INTER_AREA))
        if f:
            u,status,error=cv.calcOpticalFlowPyrLK(prev,g,u,None,winSize=(35,35),maxLevel=3,
                         criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,32,.001))
        tr.append(u*.5);prev=g
    source.release()
    a=np.array(tr);b=np.array(small)
    np.savez_compressed(dest,mark=a,small=b)
    return a,b
def inspect():
    marks,t=track()
    for i in range(len(pts)):
        print(i,marks[[0,39,59,79,94,107,119],i].round().astype(int).flatten())
    for f in (1,15,30,45,60,72,81,90,99,106,112,120):
        im=t[f-1].astype(float)
        print(f,end=' ')
        for y in [110,167,210,322,448,540,660,730,815]:
            row=im[y-6:y+6].mean(axis=0)
            right=(530 if y<210 else 368 if y>264 else 521)
            sel=np.where(row[:right]>(200 if y<=322 else (112 if y<=540 else 88)))[0]
            if len(sel):print(y,tuple(int(x) for x in [sel[0],sel[-1],row[:right].max()]),end=' ')
        print()


def fit():
    t,g=track()
    ids=np.r_[0:6,7:11,12:16,18:20,22,24:27,29]
    p=t[0,ids]-[270,480]
    q=t[:,ids]-[270,480]
    o=np.array([ls(lambda z:(j-(p*z[0]+z[1:3])).ravel(),[1.,0,0],loss='soft_l1').x for j in q])
    o=gf(o,2.7,axis=0);o+=np.array([1,0,0])-o[0]
    residual=q-p[None]*o[:,None,:1]-o[:,None,1:]
    print('Lens and principal point offsets',o[-1],'survey loss',np.mean(np.linalg.norm(residual,axis=2)))
    marks=t[:,32:43].copy()
    # Last few frames of the right rear escort are completely blown out.
    marks[-12:,10]=marks[-13,10]+(marks[-13,10]-marks[-29,10])*np.arange(1,13)[:,None]/16.
    ground=(marks-[270,480]-o[:,None,1:])/o[:,None,:1]+[270,480]
    scales=np.array([.977,.965,1.008,1.025,.974,1.023,.984,1.067,1.057,1.073,1.068])
    h=scales*np.array([1.502,1.473,1.49,1.492,1.493,1.517,1.473,1.531,1.523,1.524,1.526])
    base=cam.lift(ground,Z+h)[:,:,:2]+[0,.139]
    keys=np.array([0,34,74,119])
    # Use a small-band robust fit. The original horizontal sway is then replaced
    # by the sway of the hip and chest taken from the recorded gait.
    base=gf(base,7.9,axis=0,mode='nearest')
    p0=base[keys]
    x=keys/119.
    def resid(flat):
        u=flat.reshape(p0.shape)
        d=np.linalg.norm(u[:,:,None]-u[:,None],axis=3)+np.eye(11)[None]
        sep=np.c_[np.full(7,.368).tolist()+[.473]*4].ravel()
        ellip=np.linalg.norm((u[:,:,None]-u[:,None])*[1.,1.13],axis=3)+np.eye(11)[None]
        vel=np.diff(u,axis=0)/np.diff(x)[:,None,None]
        return np.r_[((u-p0)*[2.5,1]).ravel(),np.maximum(sep[:,None]+sep[None]-ellip,0.).ravel()*6,
                     np.maximum(.627-d,0).ravel()*5.,np.diff(vel,axis=0).ravel()*.427,
                     (vel[:,:,:1]*1.47).ravel(),((vel[:,:,1]+1.39)*.392).ravel()]
    u=ls(resid,p0.ravel(),ftol=1e-7).x.reshape(p0.shape)
    d=np.linalg.norm(u[:,:,None]-u[:,None],axis=-1)+np.eye(11)[None]
    print('Minimum distance',d.min(),'first and last',np.c_[u[0],u[-1]].round(3))
    U=PC(keys,u)(np.arange(120))
    hood_ref=[(1,345,510),(27,345,510),(39,344,508),(46,342,510),(51,341,522),
              (59,339,552),(66,340,562),(74,346,571),(80,350,573),(90,349,572),(105,354,577),(120,355,584)]
    top=PC(*[a.squeeze() for a in np.split(np.array(hood_ref),[1],axis=1)])(np.arange(1,121))
    # Aiming points at the end of the light shaft, after removing the measured zoom.
    # The axis approaches the parapet and skims the roof before it swings back left.
    axes=np.array([(1,128,684,14.10,.791),(9,125,700,13.686,.811),(21,111,758,12.22,.85),
        (33,92,849,10.25,.913),(44,93,896,9.648,.993),(63,105,936,8.928,1.045),
        (76,106,934,8.21,1.052),(85,132,878,5.968,.844),(92,141,835,3.922,.726),
        (97,122,778,2.82,.677),(103,87,715,1.833,.68),(108,51,648,1.335,.742),
        (113,10,614,1.336,.821),(120,-43,607,1.381,.881)])
    k=PC(axes[:,0],axes[:,1:])(np.arange(1,121))
    q=cam.side(k[:,:2],k[:,2])
    aperture=[degrees(2*atan2(480,cam.F*zoom)) for zoom in o[:,0]]
    rec=dict(origin=cam.p.tolist(),target=cam.at.tolist(),fov=aperture,shift=(o[:,1:]/960).round(7).tolist(),
        marks=marks.round(4).tolist(),hood=top.round(3).tolist(),survey_count=len(ids),
        actors=[dict(scale=v,marks=np.c_[keys+1,u[:,i]].round(5).tolist()) for i,v in enumerate(scales)],
        street=Z,search=cam.side((514,80),14.16).tolist(),aim=np.c_[q,k[:,3]].round(5).tolist())
    jput(SOURCE/'search.json',rec)
if __name__=='__main__':fit()
