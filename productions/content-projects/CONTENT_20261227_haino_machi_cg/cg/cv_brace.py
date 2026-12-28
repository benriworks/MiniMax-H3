"""Follow a rigid stage prop as the actor goes to one knee and lifts her arms.

The opening goes out of frame during the fast pan. A manual position for
occluded and offscreen anchors is a prior with reduced confidence only.
"""
from cv_features import *
import sys
# 405 x 720. End, upper rear edge, bottom of the magazine, front, support.
BEATS={
31:[
 [48,154,616,64,340,24,481,116,511,88,463],
 [54,138,578,66,339,59,482,107,472,87,421],
 [60,112,531,82,308,75,435,93,454,88,403],
 [63,99,528,88,297,82,421,94,440,89,397],
 [66,95,524,87,281,93,407,93,425,91,392],
 [69,77,502,98,274,101,386,82,412,92,382],
 [71,58,494,107,269,110,377,76,402,86,375],
 [73,47,475,112,256,108,374,70,382,82,362],
 [75,35,438,116,242,101,375,64,353,83,340],
 [77,4,402,123,219,104,371,67,320,79,316],
 [79,-14,373,125,210,108,357,57,295,79,296],
 [81,-18,329,133,203,113,358,53,266,83,274],
 [83,-21,286,136,201,117,354,48,240,85,265],
 [85,-19,267,141,216,117,355,50,228,90,258],
 [90,0,258,144,227,127,362,61,225,95,254],
 [100,19,297,157,246,136,383,71,255,113,283],
 [110,39,311,171,257,146,388,86,264,123,294],
 [120,53,311,176,255,151,387,90,264,127,294]],
32:[
 [1,29,253,151,198,117,361,69,209,102,246],
 [5,52,234,156,190,126,355,86,205,112,233],
 [9,28,245,147,188,112,350,65,205,98,234],
 [20,22,257,144,193,105,364,58,211,96,247],
 [40,28,257,150,194,113,376,66,213,100,249],
 [67,2,266,140,197,93,405,34,211,76,256],
 [93,-55,290,127,207,73,451,0,238,46,278],
 [120,-135,323,118,217,54,481,-49,249,19,303]]}
def walk(r,t,frames):
    p=t[r[0]].copy()
    tr=[p];weights=[]
    theta=np.arange(6)*np.pi/3.
    ring=np.c_[np.cos(theta),np.sin(theta)]*3.4
    a=r[0]
    for b in r[1:]:
        delta=t[b]-t[a]
        p0=p[:,None]+ring[None]
        p1=p0+delta[:,None]
        flow,w=optflow(frames[a],frames[b],p0.reshape(-1,2),p1.reshape(-1,2),96.)
        flow=flow.reshape(-1,len(ring),2)
        w=w.reshape(-1,len(ring))
        w*=np.exp(-np.square(norm(flow-np.median(flow,axis=1)[:,None])/2.97))
        w[(p[:,0]<3)|(p[:,0]>401)]=0.
        v=(flow*w[:,:,None]).sum(1)
        p=p+(v+delta*1.48)/(w.sum(1)[:,None]+1.48)
        p+=.295*(t[b]-p)
        tr.append(p.copy());weights.append(w.mean(1));a=b
    return np.array(tr),np.array(weights)
def capture(n,take):
    out=OUT/f'brace_marks_{n}_{take}.npz'
    if out.exists():raise FileExistsError(out)
    d=np.array(BEATS[n],float)
    keys=np.int32(d[:,0])-1
    t=PchipInterpolator(keys,d[:,1:].reshape(-1,5,2))(np.clip(np.arange(120),keys.min(),keys.max()))
    cap=cv.VideoCapture(str(MASTER));cap.set(cv.CAP_PROP_POS_FRAMES,limits(n)[0])
    clahe=cv.createCLAHE(1.594,(12,16));frames=[]
    for j in range(120):
        ok,f=cap.read();assert ok
        gray=cv.cvtColor(cv.resize(f,(405,720),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
        frames.append(clahe.apply(gray))
    cap.release()
    targets=t.copy();trust=np.full((len(t),5),.508)
    for a,b in zip(keys,keys[1:]):
        p,w=walk(range(a,b+1),t,frames)
        q,v=walk(range(b,a-1,-1),t,frames)
        h=np.linspace(.0,1.,len(p))[:,None,None]
        targets[a:b+1]=p*(1-h)+q[::-1]*h
        trust[a+1:b]=.5*w[:-1]+.5*v[::-1][1:]
    targets=sm(targets,.694)
    trust*=smooth(targets[:,:,0],-7.,12.)
    trust[:keys.min()]=0.
    print('TRACK',n,len(targets),trust.mean(0).round(2),'departures',np.percentile(norm(targets-t),[50,95,100]).round(3))
    np.savez_compressed(out,data=d,target=targets,prior=t,weights=trust,opencv=cv.__version__,source=sha(MASTER))
if __name__=='__main__':
    for n in (31,32):capture(n,sys.argv[1])
