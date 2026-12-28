"""C02-03. Optical camera match. Only numeric tracks are used by Blender."""
from config import *
import numpy as np
import cv2 as cv
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator
cv.setNumThreads(3)

DOSSIER=ROOT/'qa/landing'
REFS=np.array([(86,314,7.616),(277.1,314.0,7.616),(305.4,257.5,7.055),
 (326,306,6.85),(361,326,5.60),(225,293,13.587),(166,283,13.628),
 (113,273,14.649),(177,222,28.47),(96,235,27.633),(305,147,62.8),(79,138,151.)],float)
def movie(p):
    cap=cv.VideoCapture(str(p));cap.set(cv.CAP_PROP_POS_FRAMES,120)
    g=[]
    for f in range(240):
        ok,im=cap.read();assert ok
        gray=cv.cvtColor(cv.resize(im,(540,960),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
        g.append(gray)
    cap.release()
    return g
def track(g,idx=108,start=None,debug=True):
    start=REFS[:,:2] if start is None else start
    k=np.float32(start)*4/3
    tr=np.zeros((len(g),len(k),2));tr[idx]=k
    for d in [-1,1]:
        for target in range(idx+d,-1 if d==-1 else len(g),d):
            p=np.float32(tr[target-d]); u=np.float32(2*p-tr[target-d*2]) if abs(target-idx)>1 else p.copy()
            q,ok,err=cv.calcOpticalFlowPyrLK(g[target-d],g[target],p,u,winSize=(31,31),maxLevel=3,
                 flags=cv.OPTFLOW_USE_INITIAL_FLOW,criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,29,.049))
            tr[target]=q
    tr*=.75
    if debug:
        for i in (0,14,25,32,37,43,46,49,52,57,65,71,80,104,121,139,152,178,194,213,239):
            print(i+1,np.rint(tr[i,[0,2,6,8,10]]).astype(int).ravel())
    return tr

F=360/np.tan(np.deg2rad(32.4))
X0=3.016;Z0=2.46;P0=22.15
def unproject():
    x,y,d=REFS.T
    a=np.deg2rad(P0)
    z=(360.-y)/F
    h=d*(np.sin(a)-z*np.cos(a))/(np.cos(a)+z*np.sin(a))
    return np.column_stack([X0-d,(x-202.5)/F*(d*np.cos(a)+h*np.sin(a)),Z0-h])
def project(p,pts):
    x,y,z,pitch,yaw,focal,roll=p
    a,b,r=np.deg2rad([pitch,yaw,roll])
    d=x-pts[:,0];h=z-pts[:,2];u=pts[:,1]-y
    d,u=d*np.cos(b)+u*np.sin(b),u*np.cos(b)-d*np.sin(b)
    v=h*np.cos(a)-d*np.sin(a)
    u,v=u*np.cos(r)-v*np.sin(r),u*np.sin(r)+v*np.cos(r)
    return [202.5,360]+np.column_stack([u,v])*focal/(d*np.cos(a)+h*np.sin(a))[:,None]
def solve(obs):
    pts=unproject()
    out=[]
    # Translation, pitch and focal length are softly constrained to keep a single believable arc.
    points=np.array([
      [1,3.937,2.894,22.1,567],[17,3.899,2.85,22.4,572],[27,3.672,2.774,26.2,583],
      [35,3.408,2.56,29.1,593],[43,3.152,2.21,32.7,604],[47,2.871,2.136,32.2,607],
      [51,2.758,2.194,30.5,607],[54,2.759,2.213,29.1,599],[62,2.811,2.384,27.8,585],
      [76,2.986,2.481,23.8,577],[91,3.016,2.46,22.15,567],[121,3.016,2.46,22.15,567],
      [154,2.997,2.593,25.,574],[176,2.849,2.683,26.1,581],[188,2.751,2.76,26.3,584],
      [201,2.697,2.844,25.8,586],[220,2.63,2.949,23.45,578],[240,2.611,3.05,23.7,575]])
    arc=PchipInterpolator(points[:,0],points[:,1:])
    for i in range(len(obs)):
        x,z,a,b=arc(i+1)
        p=np.array([x,0.,z,a,0.,b,0.])
        def residual(u):
            w=np.array([1.16,.49,1.09,.46,.126,.911,.964,.779,.553,.497,.699,.71])
            w*=np.clip((obs[i,:,1]-21.)/45.,0.,1)
            delta=np.nan_to_num((project(u,pts)-obs[i])*w[:,None])
            bias=(u-p)/[.17,.038,.081,1.173,.299,17.,.684]
            return np.r_[delta.ravel(),bias*1.33]
        result=least_squares(residual,p,loss='soft_l1',f_scale=4,max_nfev=58)
        out.append(result.x)
    out=np.array(out)
    sm=gaussian_filter1d(out,1.21,axis=0,mode='nearest')
    err=np.stack([project(row,pts)-target for row,target in zip(sm,obs)])
    print('mean abs',np.round(np.nanmean(np.abs(err),axis=0),1),'max',np.round(np.nanmax(np.abs(err),axis=0),1))
    print('camera samples',sm[[0,20,31,44,50,66,89,120,162,178,213,239]].round(3))
    return sm
if __name__=='__main__':
    DOSSIER.mkdir(parents=True,exist_ok=True)
    if 'reuse' in sys.argv:obs=np.load(DOSSIER/'flow.npy')
    else:
        g=movie(MASTER)
        obs=track(g,debug=False)
        start=obs[0].copy()
        start[[0,3,4,10,11]]=[[89.,327.],[328.,320.],[362.,339.],[306.3,143.1],[81.2,134.]]
        forward=track(g[:52],idx=0,start=start,debug=False)
        obs[:39,[0,3,4,10,11]]=forward[:39,[0,3,4,10,11]]
        obs[34:56,10:]=np.nan
        obs[37:44,[0,3,4]]=np.nan
        np.save(DOSSIER/'flow.npy',obs)
        np.savetxt(DOSSIER/'measurements.csv',obs.reshape(240,-1),fmt='%.4f',delimiter=',')
    poses=solve(obs)
    jput(SOURCE/'pov.json',poses.round(7).tolist())
