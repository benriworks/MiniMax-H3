"""C27. Match overhead moves to the catwalk, pipe flanges and cabinet.
Reference coordinate system 675 x 1200 at 24 frames/s, world units in metres."""
from mesh_track import OUT,F,curve,ease
from config import *
import numpy as np,cv2 as cv
from math import *
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d as gf
pins=np.array([
 [410,134,4.552],[410,210,3.76],[102,406,3.76],[369,240,3.76],[614,209,3.78],[196,312,3.76],[514,152,4.57],
 [294,396,2.246],[182,478,2.247],[103,539,2.247],[64,572,2.027],[191,482,2.027],[98,695,.663],[200,588,.663],
 [59,637,1.729],[26,668,1.74],[222,477,1.719],[265,447,1.724],[282,424,1.726],[221,549,.91],[307,474,.91],
 [333,364,2.314],[362,339,2.337],[498,252,3.633],[413,314,3.46],[518,325,3.46],[440,417,2.281],[487,420,2.281],
 [371,475,1.638],[444,475,1.638],[418,500,1.423],[460,505,1.441],[400,522,.673],[465,540,.674],
 [581,538,1.67],[538,675,1.083],[498,754,.471],[463,737,.471],[408,761,.471],[366,833,.471],[343,867,.471],
 [318,767,.428],[253,865,.428],[473,842,1.611],[512,874,1.623],[503,932,.104],[181,889,4.55],[521,1034,4.55],
 [207,1046,3.748],[579,1086,4.123],[400,604,1.17],[431,631,.533],[464,620,.545],
 [332,676,.231],[293,638,.171],[371,464,1.687],[460,668,.373],[314,421,2.04]],float)
def tracks():
    fp=OUT/'gantry-27.npz'
    if fp.exists():
        d=np.load(fp)
        if np.array_equal(d['pins'],pins):return d['marks'],d['valid']
    cap=cv.VideoCapture(str(MASTER));cap.set(1,limits(27)[0])
    p=np.float32(pins[:,:2]*1.6)
    marks=[];valid=[];keep=np.ones(len(p),bool)
    for i in range(120):
        ok,a=cap.read();assert ok
        b=cv.cvtColor(a,cv.COLOR_BGR2GRAY)
        if i:
            opts={'winSize':(37,37),'maxLevel':2,'criteria':(3,47,.011)}
            q,sta,err=cv.calcOpticalFlowPyrLK(prev,b,p,None,**opts)
            r,stb,err2=cv.calcOpticalFlowPyrLK(b,prev,q,None,**opts)
            keep&=(sta[:,0]>0)&(stb[:,0]>0)&(np.linalg.norm(r-p,axis=1)<2.91)&(err[:,0]<31.37)
            keep&=(q[:,0]>0)&(q[:,0]<1080)&(q[:,1]>0)&(q[:,1]<1920)
            p=q
        valid.append(keep.copy());marks.append(p*.625)
        prev=b
    cap.release()
    a=np.array(marks);b=np.array(valid)
    np.savez_compressed(fp,marks=a,valid=b,pins=pins)
    return a,b
def basis(c):
    a,b,r=np.radians(c[3:6])
    x=np.array([cos(a),sin(a),.0])
    w=np.array([-sin(a)*cos(b),cos(a)*cos(b),-sin(b)])
    y=np.cross(x,w)
    return np.array([cos(r)*x+sin(r)*y,sin(r)*x-cos(r)*y,w])
def project(c,q):
    a=(np.array(q)-c[:3])@basis(c).T
    return [337.5,600]+a[...,:2]*c[6]/a[...,2,None]
def xyz(c,uv,z):
    delta=(np.asarray(uv)-[337.5,600])/c[6];r=basis(c)
    d=delta@r[:2]+r[2]
    return c[:3]+d*((z-c[2])/d[...,2])[...,None]
def anchored(p):
    # Express initial camera in terms of the optical distance to the funnel plane.
    dist,yaw,pitch,roll,fl,u,v=p
    cam=np.array([0.,0.,0.,yaw,pitch,roll,fl])
    cam[:3]=[0,0,1.173]-dist*(np.array([(u-337.5)/fl,(v-600)/fl,1])@basis(cam))
    return cam
def dump():
    a,b=tracks()
    for j,q in enumerate(pins):
        print(j,*np.rint(q[:2]).astype(int),int(b[:,j].sum()),np.rint(a[[29,59,89,119],j]).astype(int).ravel())



def solve():
    data,visible=tracks()
    xy=gf(data.astype(float),.766,axis=0)
    initial=anchored([11.52,25.422,36.114,-.672,1514.24,399.4,595.7])
    z=pins[:,2].copy()
    z[:7]=[3.594,2.786,2.964,2.88,2.767,2.998,3.573]
    z[7:14]=[2.073,2.073,2.073,1.743,1.743,.673,.673]
    z[14:21]=[1.62]*5+[.821]*2
    z[21:36]=[1.53,1.648,2.806,2.657,2.657,1.803,1.803,1.217,1.217,.992,1.012,.336,.336,1.502,1.053]
    z[43:50]=[1.422,1.414,.09,3.834,3.834,3.067,3.45]
    z[50:]=[1.123,.553,.561,.241,.217,1.31,.468,1.381]
    # Reproject a spread of foreground and background marks and constrain lens drift.
    # Track the changing camera independently of the original's small non-rigid drift.
    pts=xyz(initial,pins[:,:2],z)
    pts[50]=xyz(initial,pins[50,:2],1.117)
    ids=np.r_[0:29,30:32,34:44,46:48,49:54,55:58]
    sigma=np.ones(len(pts))*3.51
    sigma[:7]=5.47
    sigma[46:50]=9.17
    sigma[28:32]=2.57
    sigma[50]=1.822
    sigma[38:43]=2.81
    width=np.array([.336,.533,.361,1.963,1.247,1.178,78.73])
    def prior(i):
        t=float(i)/119
        return initial+np.array([-.608,1.47,-.969,.427,.713,-.136,22.13])*(.841*t+.159*t*t)
    rows=[];errors=[]
    for j in range(120):
        use=ids[visible[j,ids]]
        p=prior(j)
        def score(q):
            d=(project(q,pts[use])-xy[j,use])/sigma[use,None]
            return np.r_[d.ravel(),(q-p)/width]
        x=least_squares(score,p,loss='soft_l1',f_scale=1.23).x
        rows.append(x)
    opt=gf(np.array(rows),2.917,axis=0,mode='nearest')
    # Refine uncertain landmark depths with regularisation toward the measured
    # wall, walkway, drum and vessel heights. Never compensate by moving the dolly marks.
    centres=initial[:3]
    qids=np.setdiff1d(ids,[50])
    for _ in range(3):
        for a in qids:
            k=np.nonzero(visible[::6,a])[0]*6
            if len(k)<4:continue
            d=(pts[a]-centres)/(pts[a,2]-initial[2])
            curr=pts[a].copy();pp=xyz(initial,pins[a,:2],z[a])
            mats=np.array([basis(opt[ii]) for ii in k])
            def dist(x):
                q=pp+d*x[0]
                v=(mats@(q-opt[k,:3])[...,None])[...,0]
                screen=[337.5,600]+opt[k,6,None]*v[:,:2]/v[:,2,None]
                return np.r_[((screen-xy[k,a])/sigma[a]).ravel(),x/.257]
            pts[a]=pp+d*least_squares(dist,[0.],loss='soft_l1',bounds=(-.45,min(.46,4.098-z[a]))).x[0]
            if pts[a,2]<.05:pts[a]=curr
        rows=[]
        for j in range(120):
            use=ids[visible[j,ids]];p=prior(j)
            def score(q):
                d=(project(q,pts[use])-xy[j,use])/sigma[use,None]
                return np.r_[d.ravel(),(q-p)/width]
            rows.append(least_squares(score,opt[j],loss='soft_l1',f_scale=1.53).x)
        opt=gf(np.array(rows),3.148,axis=0,mode='nearest')
    # A cubic motion with a slowly changing lens avoids following each noisy flow vector.
    opt=np.stack([np.polynomial.Polynomial.fit(F,v,6)(F) for v in opt.T],axis=1)
    for j in range(120):
        err=np.linalg.norm(project(opt[j],pts)-xy[j],axis=1)
        errors.append(np.where(visible[j],err,np.nan))
    return opt,pts,ids,xy,np.array(errors)
def inspect():
    c,p,i,v,err=solve()
    print('camera keys',c[::29].round(3))
    print('projection Median, 90, 95, 100',np.nanpercentile(err[:,i],[50,90,95,100]).round(2))
    print('errors',(np.nanmedian(err,axis=0)).round(1))
    print('depths',p[:,2].round(2))
    jput(SOURCE/'gantry.json',dict(camera=c.round(9).tolist(),world=p.round(7).tolist(),survey=v.round(4).tolist(),ids=i.tolist(),visible=np.isfinite(err).tolist()))
    np.savez_compressed(OUT/'overhead.npz',cam=c,points=p,xy=v,error=err,ids=i)
if __name__=='__main__':inspect()
