"""Transfer the phone tilt and overlapping fingers from the storage room take.

The first guess uses key observations in a 405 x 720 gate. Flow runs in both
directions. A shared transform preserves the reading pose. Let both wrists
slide on the glass as the phone drops between her knees.
"""
from config import *
from metacarpal import carve
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
import cv2 as cv
import numpy as np
import sys,hashlib

OUT=CACHE/'cast'
# Phone corners upper-left upper-right lower-right lower-left,
# wrist + tip of digits 1..4 for subject's right, then left. 405 wide.
target=np.array([
 [1,176,290,225,291,223,383,178,383, 137,373,192,334,193,342,191,353,188,365, 252,373,194,318,175,333,175,351,182,366],
 [76,172,308,231,309,229,416,171,415, 124,394,189,345,197,357,191,371,183,389, 265,398,191,335,170,356,174,379,181,400],
 [94,176,309,233,312,226,418,170,412, 116,398,182,351,194,357,198,373,185,392, 271,395,190,334,170,352,168,375,175,402],
 [102,186,307,243,311,225,414,168,410, 104,414,176,349,192,373,192,397,180,410, 281,400,184,335,166,353,166,385,176,407],
 [105,190,313,246,322,227,422,170,410, 96,423,185,350,195,379,192,405,184,420, 286,399,183,344,165,365,164,392,183,418],
 [108,197,340,248,357,216,459,158,440, 88,423,185,373,195,407,192,434,185,457, 292,399,199,367,165,388,165,407,185,441],
 [111,203,365,241,386,205,465,165,439, 83,421,184,393,195,422,196,443,183,464, 302,397,185,389,164,399,165,421,200,458],
 [114,190,391,239,416,198,477,152,448, 78,421,187,418,206,439,203,458,182,475, 303,404,196,407,169,433,183,455,210,470],
 [120,190,394,243,417,200,482,152,451, 72,428,190,421,209,440,206,461,182,480, 310,419,197,416,173,438,188,461,214,470],
],float)

def ease(x,a,b):
    p=np.clip((x-a)/(b-a),0,1)
    return p*p*(3-2*p)

def reference():
    first,last=limits(22)
    points=target[:,1:].reshape(len(target),14,2)
    ref=PchipInterpolator(target[:,0]-1,points)(np.arange(120))
    frames=[]
    cap=cv.VideoCapture(str(MASTER));cap.set(cv.CAP_PROP_POS_FRAMES,first)
    for j in range(last-first):
        ok,img=cap.read()
        if not ok:raise OSError('source frame '+str(first+j))
        frames.append(cv.cvtColor(cv.resize(img,(405,720),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY))
    cap.release()
    def measure(s):
        curve=ref.copy()
        w=np.zeros(ref.shape[:2])
        kw=dict(winSize=(23,23),maxLevel=3,flags=cv.OPTFLOW_USE_INITIAL_FLOW,
                criteria=(cv.TERM_CRITERIA_COUNT|cv.TERM_CRITERIA_EPS,26,.031))
        for j in range(1,120) if s>0 else range(118,-1,-1):
            if j+1 in target[:,0]:continue
            p=np.float32(curve[j-s]).reshape(-1,1,2)
            g=np.float32(ref[j]).reshape(-1,1,2)
            prev,now=frames[j-s],frames[j]
            q,valid,err=cv.calcOpticalFlowPyrLK(prev,now,p,g.copy(),**kw)
            back,v,_=cv.calcOpticalFlowPyrLK(now,prev,q,p.copy(),**kw)
            delta=q-g
            score=ease(np.linalg.norm(back-p,axis=2),2.31,.117)*valid*v
            score*=ease(err,14.,4.)*ease(np.linalg.norm(delta,axis=2),15.,4.)
            w[j]=np.nan_to_num(score[:,0])
            curve[j]+=.91*w[j,:,None]*np.nan_to_num(delta[:,0])
        return curve-ref,w
    f,g=measure(1);b,h=measure(-1)
    conf=np.maximum(g,h)
    dev=(f*g[:,:,None]+b*h[:,:,None])/np.maximum(.1,(g+h)[:,:,None])
    dev=gaussian_filter1d(dev*conf[:,:,None],.903,axis=0)
    print('Track forward-back support',np.round(conf.mean(0),2),flush=True)
    save=OUT/'cradle_track.npz'
    if save.exists():raise FileExistsError(save)
    np.savez_compressed(save,ref=ref,measured=ref+dev,confidence=conf,algorithm=cv.__version__)
    return ref+dev

def tv(v,M):return v@M[:3,:3].T+M[:3,3]
def project(x,lens):
    return x[...,:2]/x[...,2:]*lens[2]+lens[:2]

def camera(d,f):
    src=[d['phone'][f],*d['hands'][f]]
    m=d['camera'][f]@np.asarray(src)
    m[:,:3,3]*=1000.
    return m

corners=np.array([[-36.5,0,74.85],[36.5,0,74.85],[36.5,0,-74.85],[-36.5,0,-74.85]])
def models(q,v2=True,moves=None):
    hands=[]
    for c in 'RL':
        v=np.asarray(q[c+'verts'],float)*1e3
        tags=q[c+'tags']
        if v2:v=carve(v*.001,tags,-1 if c=='R' else 1,q[c+'faces'])*1000.
        if moves is not None:
            from metacarpal import interlace
            side=-1 if c=='R' else 1
            rel=np.linalg.inv(moves['phone'])@moves['hands'][:,int(side>0)]
            v=interlace(v*.001,tags,side,rel)*1000.
        finger=[np.flatnonzero(tags==j) for j in range(5)]
        tips=np.stack([np.zeros((120,3)),*[v[:,group[-12:]].mean(1) for group in finger[:4]]],1)
        faces=q[c+'faces']
        patches=faces[(tags[faces]==5).all(1)]
        controls=[v]
        if v2:
            mid=v[:,patches].mean(2)
            controls.append(mid)
            edges=np.unique(np.sort(np.vstack([patches[:,[0,1]],patches[:,[1,2]],patches[:,[2,3]],patches[:,[3,0]]]),axis=1),axis=0)
            controls.append(v[:,edges].mean(2))
        v=np.concatenate(controls,axis=1)
        tags=np.r_[tags,np.full(v.shape[1]-len(tags),5,dtype=int)]
        hands.append((v,tips,tags))
    return hands

def apply_fit(poses,change):
    result=poses.copy()
    a=R.from_rotvec(change[:3]).as_matrix()
    result[:,:3,:3]=a@poses[:,:3,:3]
    result[:,:3,3]=(poses[:,:3,3]-poses[0,:3,3])@a.T+poses[0,:3,3]+change[3:]*100.
    return result

def marks(poses,hands,f):
    return np.vstack([tv(corners,poses[0])]+[tv(h[1][f],poses[j+1]) for j,h in enumerate(hands)])

def rigid(ref,d,hands):
    proposals=[]
    for f in range(120):
        poses=camera(d,f)
        cloud=marks(poses,hands,f)
        p=cloud[0:4].mean(0)
        def residual(x):
            v=(cloud-p)@cv.Rodrigues(x[:3])[0].T+p+100*x[3:]
            q=project(v,d['film'][f])
            weight=np.array([1.64,1.32,.592,.311,.734,.322,.172,.219,.397,.811,.778,.597,.538,.479])
            return np.r_[((q-ref[f])*weight[:,None]).ravel(),x*[22.,23.,27.,8.,8.,54.]]
        best=least_squares(residual,np.zeros(6),method='lm',max_nfev=48,ftol=1.e-6)
        proposals.append(best.x)
    return gaussian_filter1d(np.array(proposals),1.044,axis=0)

def evaluate(d,poses,hands,goal):
    errors=[]
    for f,ms in enumerate(poses):
        z=marks(ms,hands,f)
        errors.append(np.linalg.norm(project(z,d['film'][f])-goal[f],axis=1))
    e=np.array(errors)
    for name,select in [('reading',e[:99]),('transition',e[99:113]),('final',e[113:])]:
        print(name,'median pixels',np.round([np.median(select[:,ii]) for ii in [[0,1,2],[4,9],[5,6,7,8,10,11,12,13]]],3),flush=True)
    return e

box=np.array([[0,0,0,36.50,6.52,74.85],[-17.6,-8.2,61,14.5,3.45,7.36],
              [-1.3,-6.76,61,2.31,.56,2.31],[-36.61,0,21,.95,1.95,7.5],[36.61,0,27,.95,1.95,11.5]])

def proximity(points,M):
    # Coordinates in the handset basis and the signed distance to the actual
    # box at the nearest raised control. Return gradients in camera space.
    c=(points-M[:3,3])@M[:3,:3]
    dist=np.full(len(c),np.inf)
    normal=np.zeros_like(c)
    for x,y,z,w,h,b in box:
        center=np.array([x,y,z])
        r=c-center
        margin=np.abs(r)-np.array([w,h,b])
        mx=margin.max(1)
        test=mx<dist
        if not test.any():continue
        ids=np.flatnonzero(test)
        delta=margin[ids]
        high=np.maximum(0.,delta)
        scale=np.linalg.norm(high,axis=1)
        result=scale+np.minimum(0.,mx[ids])
        near=dist[ids]>result
        valid=ids[near]
        dist[valid]=result[near]
        inside=scale<1.e-8
        high[~inside]/=scale[~inside,None]
        if inside.any():high[inside]=np.eye(3)[delta[inside].argmax(1)]
        normal[valid]=high[near]*np.sign(r[valid])
    return dist,normal@M[:3,:3].T


def move(m,x):
    new=m.copy()
    vec=x.reshape(3,6)
    turn=R.from_rotvec(vec[:,:3]*.01).as_matrix()
    new[:,:3,:3]=turn@m[:,:3,:3]
    new[:,:3,3]+=vec[:,3:]
    return new

def jac(points,n,i,center):
    # Linearized displacement along the contact normal. Angles in 0.01 rad.
    w=np.zeros((len(points),18))
    w[:,6*i:6*i+3]=np.cross((points-center)*.01,n)
    w[:,6*i+3:6*i+6]=n
    return w

def jac_image(c,m,lens,goal,obj,wt):
    p=project(c,lens)
    unit=(p-lens[:2])/lens[2]
    basis=np.repeat(np.eye(3)[None,:2,:],len(c),axis=0)
    basis[:,:,2]=-unit
    basis*=lens[2]/c[:,2:,None]
    a=jac(np.repeat(c,2,axis=0),basis.reshape(-1,3),obj,m[:3,3])
    return (p-goal).ravel(),a,np.repeat(wt,2)

def fit(m,h,f,lens,goal,previous,cycles=21,track=None):
    mode=float(ease(f,96.,111.))
    x=previous.copy()
    loss0=1.e18
    rest=np.array([.377,.427,.39,.719,.776,.889,.437,.365,.433,.469,.479,.719,.463,.361,.383,.474,.526,.732])
    continuity=np.array([.714,.613,.867,.838,.739,1.,.653,.646,.769,.916,.826,.929,.641,.677,.798,.787,.794,.947])
    if track is not None:
        continuity*=1.477
    base=previous if track is None else track
    weight0=np.array([1.84,1.25,1.36,.763])
    weight1=np.array([1.04,.526,.418,.479,.878])
    weight2=np.array([1.083,.864,.847,.892,.926])
    # Dampen the effect of the corner hidden behind the index finger.
    wp=weight0*np.array([1.,1.-.09*mode,.641+.391*mode,.471+.417*mode])
    # As the handset slips, two corners clear the fingers. Let the rigid edge
    # drive its angle and let the hand close around that edge instead.
    visible=ease(f,105.,114.)
    wp+=visible*np.array([1.86,1.81,1.641,2.634])
    rest[:6]*=1.-.695*visible
    continuity[:6]*=1.-.536*visible
    mesh0=[v[f] for v,t,g in h]
    index=[np.vstack([[0.,0.,0.],t[f,1:]]) for v,t,g in h]
    best=x
    for step in range(cycles):
        ms=move(m,x)
        errors=[];rows=[];weights=[]
        def add(err,j,w):
            errors.append(np.atleast_1d(err));rows.append(np.atleast_2d(j))
            weights.append(np.broadcast_to(w,(len(errors[-1]),)))
        add(x,np.eye(18),rest)
        add(x-base,np.eye(18),continuity)
        ph=ms[0]
        add(*jac_image(tv(corners,ph),ph,lens,goal[:4],0,wp))
        bodies=[]
        for j,(_,tips,tags) in enumerate(h):
            w=ms[j+1]
            c=w[:3,3]
            points=tv(mesh0[j],w)
            bodies.append(points)
            add(*jac_image(tv(index[j],w),w,lens,goal[4+j*5:9+j*5],j+1,weight1 if j==0 else weight2))
            dist,normal=proximity(points,ph)
            # Keep positive stand-off at the camera island and along the rim.
            safety=.717+1.171*float(ease(f,104,108)*ease(f,113,110))*(tags==5)
            ids=np.flatnonzero(dist<safety)
            eta=5.+11.*ease(step,1,9)
            if len(ids):
                hit=points[ids];q=normal[ids]
                a=jac(hit,q,j+1,c)-jac(hit,q,0,ph[:3,3])
                add(dist[ids]-safety[ids]-.063,a,eta)
            ids=[]
            # The distal tip is supported by the phone or by the opposite
            # finger. Thumbs are free to slide as the case rolls away.
            force=[]
            for finger in range(6):
                valid=np.flatnonzero(tags==finger)
                k=valid[np.argmin(dist[valid])]
                if j==0:values=[3.18,1.31,.62,.383,2.31-2.14*mode,.174]
                else:values=[2.72,.377,.271,.291,2.114-.617*mode,.337]
                force.append(values[finger])
                ids.append(k)
            hit=points[ids];q=normal[ids]
            a=jac(hit,q,j+1,c)-jac(hit,q,0,ph[:3,3])
            bias=np.array([1.01,1.79,3.,4.,1.068,5.414])
            add(np.maximum(0.,dist[ids]-bias),a,np.array(force))
        # Neighbour pairs drawn from opposing halves of the two cages.
        # Incremental steps keep the originally interlaced fingers in order.
        right,left=(v[:2748] for v in bodies)
        kd=cKDTree(left)
        dist,nearest=kd.query(right,distance_upper_bound=18.)
        k=dist.argmin()
        a0=np.flatnonzero(dist<2.41)
        if len(a0) or np.isfinite(dist[k]):
            sel=np.unique(np.r_[a0,k])
            u=right[sel];v=left[nearest[sel]]
            normal=(u-v)/np.maximum(dist[sel,None],.0001)
            a=jac(u,normal,1,ms[1,:3,3])-jac(v,normal,2,ms[2,:3,3])
            add(np.minimum(0.,dist[sel]-2.18),a,10.71)
            add(np.maximum(0.,dist[k]-2.97),a[np.argmin(dist[sel])],1.93)
        e,A,w=np.concatenate(errors),np.vstack(rows),np.concatenate(weights)
        e*=w;A*=w[:,None]
        cost=np.linalg.norm(e)
        if cost<loss0 or step==0:loss0=cost;best=x.copy()
        damping=.51+.117*step
        direction=-np.linalg.solve(A.T@A+damping*np.eye(18),A.T@e)
        max_inc=max(1.,np.linalg.norm(direction.reshape(3,-1),axis=1).max()/(3.5 if step<8 else .951))
        x+=direction/max_inc
        if np.max(np.abs(direction))<.013:break
    return best

def summary(f,h,p):
    contacts=[]
    pts=[]
    for i,(v,t,tags) in enumerate(h):
        x=tv(v[f],p[i+1]);pts.append(x)
        dist,normal=proximity(x,p[0])
        contacts.extend([dist.min(),dist[tags==0].min(),dist[tags==4].min()])
    gap=cKDTree(pts[1]).query(pts[0],distance_upper_bound=100.)[0].min()
    return [*contacts,gap]

def build(label):
    output=OUT/f'cradle_{label}.npz'
    if output.is_file():raise FileExistsError(output)
    ref=np.load(OUT/'cradle_track.npz')['measured']
    d=dict(np.load(OUT/'cloth_22_r44j.npz'))
    q=dict(np.load(OUT/'controls_22_vfx14.npz'))
    hands=models(q,label!='p1',d if label not in ('p1','p2','p3') else None)
    steps=rigid(ref,d,hands)
    raw=np.stack([camera(d,f) for f in range(120)])
    first=np.stack([apply_fit(raw[f],change) for f,change in enumerate(steps)])
    print('Source controls');e0=evaluate(d,raw,hands,ref)
    print('Shared adjustment');e1=evaluate(d,first,hands,ref)
    delta=np.zeros((120,18))
    # First pressure solve starts from the settled grip. Before she lets
    # the phone drop the pose is common, so we can preserve her tremor.
    knots=[0,26,55,76,92,*range(96,120)]
    for k,f in enumerate(knots):
        prev=delta[knots[k-1]] if k else np.zeros(18)
        delta[f]=fit(first[f],hands,f,d['film'][f],ref[f],prev)
        if f in [0,55,96,99,102,105,108,111,114,119]:
            print('Pressure F',f+1,np.round(summary(f,hands,move(first[f],delta[f])),2),'shift',round(float(abs(delta[f]).max()),2),flush=True)
    smooth=PchipInterpolator(knots,delta[knots])(np.arange(120))
    y=gaussian_filter1d(smooth,.824,axis=0)
    fill=y.copy()
    for f in range(96,120):
        fill[f]=fit(first[f],hands,f,d['film'][f],ref[f],delta[f],cycles=12,track=y[f])
    p=np.stack([move(m,x) for m,x in zip(first,fill)])
    print('With contacts');err=evaluate(d,p,hands,ref)
    diagnostic=np.stack([summary(f,hands,ps) for f,ps in enumerate(p)])
    print('Contact minima (mm)',np.round(diagnostic.min(0),3))
    p[:,:,:3,3]*=.001
    world=np.linalg.inv(d['camera'])[:,None]@p
    np.savez_compressed(output,sha=d['sha'],mesh=q['source'],pose=world,goal=ref,
                        R=hands[0][0][:,:2748]*.001,L=hands[1][0][:,:2748]*.001,
                        e0=e0,e1=e1,error=err,delta=fill,shared=steps,diagnostic=diagnostic)

if __name__=='__main__':
    cv.setNumThreads(2)
    if sys.argv[1]=='track':reference()
    else:build(sys.argv[1])
