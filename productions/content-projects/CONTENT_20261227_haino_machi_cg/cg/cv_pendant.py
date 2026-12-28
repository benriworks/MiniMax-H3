"""Follow the indicator on the desk and the small fastening on the case.

Normalise to full frame pixels. The fastening is hidden at the start. Never
extrapolate that observation to the period when the box is on the desk.
"""
from reel import *
import numpy as np
import cv2 as cv
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
cv.setNumThreads(2)
CAST=CACHE/'cast'

# First click in the local original master and a few re-seeding positions
# where the screw changes from dark metal to a bright reflection.
CLICKS=np.array([
 [89,203,1618],[90,208,1611],[92,214,1595],[93,216,1588],[95,222,1572],
 [96,225,1561],[98,229,1529],[99,231,1506],[100,231,1485],[101,230,1450],
 [102,229,1422],[103,226,1393],[104,224,1368],[105,223,1340],[106,222,1315],
 [107,223,1293],[108,222,1275],[109,221,1258],[110,224,1241],[112,221,1216],
 [113,220,1206],[116,211,1190],[119,201,1182],[120,197,1182]],dtype=np.float32)
PLATE=np.array([[0,-.0692,0],[-.034,-.0684,-.012],[.034,-.0684,-.012],
    [.034,-.0684,.012],[-.034,-.0684,.012],[0,.067,.001],[0,-.027,.0329]])

def project(matrix,point):
    q=np.einsum('fij,...kj->fki',matrix[:,:,:3],point) if point.ndim==2 else np.einsum('fij,fkj->fki',matrix[:,:,:3],point)
    q+=matrix[:,None,:,3]
    return [540,960]+q[:,:,:2]/q[:,:,3:]*[540,-960]

def positions(tag):
    a=np.load(CAST/f'controller_{tag}.npz')
    assert sha(BUILD/tag/'30.blend')==str(a['scene'])
    return project(a['projection']@a['frames'][:,0],PLATE)
def future(s):return CAST/f'fastener_{s}.npz'
def follow(label):
    out=future(label)
    if out.exists():raise FileExistsError(out)
    v=cv.VideoCapture(str(MASTER));assert v.isOpened()
    assert v.set(cv.CAP_PROP_POS_FRAMES,CUTS[30].start)
    x0,y0=0,1040
    ref=positions('chemE')
    red=np.zeros((120,3))
    ims=[]
    for i in range(120):
        ok,im=v.read();assert ok
        p=im[y0:1724,:443]
        b,g,r=p.astype('f').transpose(2,0,1)
        chroma=r-np.maximum(b,g)
        mask=cv.morphologyEx(np.uint8((chroma>28.)&(r>77.)),cv.MORPH_CLOSE,np.ones((3,3),'u1'))
        k,cls,stats,centres=cv.connectedComponentsWithStats(mask,8)
        candidates=[]
        for j in range(1,k):
            x,y,w,h,c=stats[j]
            if c<235 or w>89 or h>59 or w<15 or h<9:continue
            coords=centres[j]+[x0,y0]
            if np.linalg.norm(coords-ref[i,-1])>138.:continue
            candidates.append((c,*coords))
        if candidates:
            c,u,z=max(candidates)
            red[i]=[u,z,c]
        if i>=88:ims.append(cv.cvtColor(p,cv.COLOR_BGR2GRAY))
    v.release()
    fs=np.arange(89,121)
    prior=PchipInterpolator(CLICKS[:,0],CLICKS[:,1:])(fs)-[x0,y0]
    # Match a bright centre against a darker hole in a small neighbourhood.
    fits=[];strength=[]
    for j,(f,base,im) in enumerate(zip(fs,prior,ims)):
        val=im.astype('f')
        d=cv.GaussianBlur(val,(0,0),3.)-cv.GaussianBlur(val,(0,0),10.)
        x,y=np.int32(np.rint(base))
        roi=d[y-15:y+16,x-11:x+12]
        v,u=np.mgrid[-15:16,-11:12]
        p=roi-.118*u*u-.074*v*v
        i,k=np.unravel_index(p.argmax(),p.shape)
        peak=roi[i,k]
        wt=np.exp((p-p[i,k])/4.3)
        move=np.array([(wt*u).sum(),(wt*v).sum()])/wt.sum()
        fits.append(np.array([x,y])+.82*move)
        strength.append(float(peak))
    strength=np.maximum(.0,strength)
    raw=np.float32(fits)
    # Use flow both ways only when there is a reliable return match.
    lk=[]
    for i,o in enumerate(ims):
        points=[];weights=[]
        for j in range(max(i-2,0),min(i+3,len(fs))):
            if j==i:continue
            a=raw[j:j+1]
            loc=raw[i:i+1].copy()
            bb,t,_=cv.calcOpticalFlowPyrLK(ims[j],o,a,loc,winSize=(31,31),maxLevel=1,flags=cv.OPTFLOW_USE_INITIAL_FLOW)
            aa,s,_=cv.calcOpticalFlowPyrLK(o,ims[j],bb,a.copy(),winSize=(31,31),maxLevel=1,flags=cv.OPTFLOW_USE_INITIAL_FLOW)
            if t[0,0] and s[0,0] and np.linalg.norm(a-aa)<1.487 and np.linalg.norm(prior[i]-bb[0])<16.:
                points.append(bb[0]);weights.append(1.)
        points.extend([raw[i],prior[i]]);weights.extend([1.84,.641])
        lk.append(np.average(points,axis=0,weights=weights))
    track=gaussian_filter1d(np.array(lk),.593,axis=0,mode='nearest')+[x0,y0]
    fix=track-(prior+[x0,y0])
    print('TRACK',len(track),'motion from controls',np.round(np.percentile(np.linalg.norm(fix,axis=1),[50,95]),2))
    print('FASTENER',np.int32(np.c_[fs,track,strength]).tolist())
    print('RED',np.sum(red[:,2]>0),'first/last',1+np.nonzero(red[:,2])[0][[0,-1]])
    np.savez_compressed(out,source=sha(MASTER),seeds=CLICKS,frames=fs,centres=track,weight=strength,red=red)
    print(sha(out))

def check(tag,label):
    data=np.load(future(label))
    assert sha(MASTER)==str(data['source'])
    p=positions(tag)
    g=p[data['frames']-1]
    angle=g[:,3]-g[:,4]
    r=np.linalg.norm(g[:,0]-data['centres'],axis=1)
    a=np.degrees(np.arctan2(angle[:,1],angle[:,0]))
    red=data['red']
    keep=(red[:,2]>0)&(np.arange(120)<99)
    d=np.linalg.norm(p[keep,-1]-red[keep,:2],axis=1)
    print(tag,'screw',len(r),np.percentile(r,[50,95,100]).round(2),'inclination',a[-6:].round(2),
          'visible red',len(d),np.percentile(d,[50,95,100]).round(2))
    np.savetxt(QC/f'controller-{tag}-{label}.csv',np.c_[data['frames'],r,a],delimiter=',',header='frame,fastener_px,top_angle_deg',fmt='%.5f')

if __name__=='__main__':
    x,y=sys.argv[1:]
    if x=='original':follow(y)
    else:check(x,y)
