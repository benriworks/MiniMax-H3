"""Re-project the slide onto the moving camera. Fixed lengths and a shared stance.

Extract actual shoe support with read_balance.py. All lengths are in mm here,
all targets are measured on a 405 x 720 proxy. The second take keeps the
same planted feet as the end of the first one; only the torso and camera move.
"""
from brace_relax import rotate_to,xyz,turn,square,soft,unit,length,hinge,array,T,tf
from brace_contacts import D
from balancing_guard import Guard
from config import *
import numpy as np
import time
from scipy.interpolate import PchipInterpolator
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
import sys

def read(n):
    d=dict(np.load(D/f'balance_{n}_joint6.npz'))
    m=dict(np.load(D/f'foot_marks_{n}_base1.npz'))
    assert m['source']==sha(MASTER)
    return d,m
def cat(d,k):
    return np.concatenate([a[k] for a in d])
def position(t):
    return t[...,:3,3]*1000.
def project(d,q):
    b=q@d[:,:,:3].transpose(1,2)+d[:,None,:,3]*1000.
    return b[:,:,:2]/b[:,:,3:]*array([202.5,-360.])+array([202.5,360.])
def diff(q):
    return q[1:]-q[:-1]
def pct(v):
    if not v.size:return 'hidden'
    return np.round(np.percentile(v,[50,90,100]),2)
def low(q):
    return q.amin(-1)
def solve(tag,iterations=210,protect=0,stiffness=1.,steps=73,roll=0.,reach=4):
    out=D/f'balance_fit_{tag}.npz'
    if out.exists():raise FileExistsError(out)
    start=time.monotonic()
    R,M=zip(read(31),read(32))
    f=np.arange(1,241)
    N=len(f)
    base=cat(R,'bones')
    shoes=cat(R,'foot')
    uids=np.array([r['uid'] for r in R])
    B=array(base);Y=array(shoes)
    H=position(B[:,:,0]);K=H+402.*B[:,:,0,:3,1]
    F=position(Y);A=Y[:,:,:3,:3]
    prior1=K-H
    prior2=F-K
    film=array(cat(R,'lens'))
    targets=array(cat(M,'target'))
    see=cat(M,'visible')
    confidence=cat(M,'confidence')
    w=see*(.46+.61*confidence)+.026
    w*=np.array([1.41,1.11,1.284,1.046,1.12,.881])
    w[120:]*=.572
    weight=array(w)[:,:,None]
    toe=array([.0,-.143*1e3,-53.])
    toe0=F+A[:,:,:,1]*toe[1]+A[:,:,:,2]*toe[2]
    prior=project(film,T.cat([K,F,toe0],1))
    hulls=[]
    for c in 'LR':
        pts=R[0]['shoe'+c]
        hulls.append(pts[ConvexHull(pts).vertices])
    L=max(map(len,hulls))
    floor=array(np.stack([a[np.arange(L)%len(a)] for a in hulls]))
    def base_z(G):
        return -T.einsum('fbi,bpi->fbp',G[:,:,2,:],floor).amin(-1)+.208
    clearance=tf.relu(F[:,:,2]-base_z(A))
    as_array=lambda x:x.cpu().numpy()
    print('BASE soles (mm)',np.min(as_array(F[:,:,2]-base_z(A)),0).round(3),flush=True)
    # Re-time the heel strike; a foot already sliding on the wet concrete
    # can roll around its support point, but the planted toe cannot skate.
    clearance[83:]=0.
    arc=np.interp(f,[1,20,57,66,72,76,80,83,240],[1.,1.,1.,.87,.669,.28,.04,.0,.0])
    clearance[:,0]*=array(arc)
    clearance[:,1]*=.69
    foot_rest=F.clone();foot_rest[83:]=F[119]
    rest=A.clone();rest[83:]=A[119]
    # Soft pose prior for the rolled-over shoe when its sole is facing
    # straight into the camera. Avoid twisting the knee as she stands.
    def curve(items):
        z=np.array(items)
        return PchipInterpolator(z[:,0],z[:,1:])(f)
    add=np.zeros((N,2,3))
    add[:,1,:]=curve([[1,0.,0.,0.],[21,0,0,0],[33,0,-9,-6],[44,-3,-22,0],
                [51,-2,-25,4],[59,1,-21,18],[69,4,-17,14],[81,0,-9,3],[84,0,-8,4],[240,0,-8,4]])
    add[:,0,:]=curve([[1,0,0,0],[32,0,0,0],[53,0,0,0],[62,8,-1,2],[73,9,1,-4],
                        [77,5,0,-7],[82,0,0,-3],[84,0,0,-3],[240,0,0,-3]])
    delta_rot=array(Rotation.from_euler('xyz',add.reshape(-1,3),degrees=True).as_matrix().reshape(N,2,3,3))
    planned=rest@delta_rot
    lock=array(np.interp(f,[1,36,44,47,240],[.0,.0,.356,1.,1.]))
    # Low pass the control points and allow fast changes near the plant.
    timer=np.arange(84)
    smooth=np.exp(-.5*((timer[:,None]-timer[None])/2.33)**2)
    smooth[-1]=0.;smooth[-1,-1]=1.
    fitter=array(.253*np.eye(84)+.747*smooth/smooth.sum(-1)[:,None])
    ix=T.as_tensor(np.minimum(f-1,83),dtype=T.long)
    X=T.zeros((N,2,6),requires_grad=True)
    eye=T.eye(3).expand(N,2,3,3)
    index_f=array(np.interp(f,[1,63,75,82,84,240],[1.,1.,1.,.37,.0,.0]))
    if roll:
        from stance_roll import Roll
        guide=Roll(H,planned,X,curve,f)
        rest[:,1]=guide.baseline[:,1]
        planned[:,1]=guide.baseline[:,1]
    def evaluate():
        z=T.einsum('ij,jkl->ikl',fitter,X[:84])[ix]
        xy=foot_rest[:,:,:2]+z[:,:,:2]*78.
        w=z[:,:,2:5]*array([.173,.146,.298])
        amplitude=T.stack([index_f,T.ones_like(index_f)],1)
        w=T.cat([w[:,:,:2]*amplitude[:,:,None],w[:,:,2:]],-1)
        Q=rest@turn(w[:,:,None,:],eye).transpose(2,3)
        Z=base_z(Q)+clearance
        ankle=T.cat([xy,Z[:,:,None]],-1)
        toes=ankle+Q[:,:,:,1]*toe[1]+Q[:,:,:,2]*toe[2]
        ray=ankle-H
        distance=length(ray)
        m=(distance**2+402.**2-405.**2)/(2.*distance)
        radius=T.sqrt(T.clamp(402.**2-m**2,min=128.))
        axis=unit(ray)
        knee=H+m[:,:,None]*axis+radius[:,:,None]*hinge(axis,prior1,X[:,:,5]*.454)
        screen=project(film,T.cat((knee,ankle,toes),1))
        return knee,ankle,Q,toes,distance,screen
    def arrays(knee,ankle):
        aa=rotate_to(prior1,knee-H)
        bb=rotate_to(prior2,ankle-knee)
        m=T.stack([aa,bb],2)
        r=T.stack([H-xyz(aa,H),knee-xyz(bb,K)],2)
        return m,r
    edges=None
    if protect:
        edges=Guard(R,[f'arc{int(reach)}','arc3'])
    for run in range(1+protect):
        with T.no_grad():
            k,p,q,toe1,dist,scr=evaluate()
            prev=X.clone()
            if edges is not None:
                mat,t=arrays(k,p)
                update,bad=edges.plan(mat,t,p,q,run)
                print('COLLISION',run,len(bad),bad,flush=True)
                if run==protect and run>0:break
        multiplier=min(186.,[1.,3.,6.4,13.,28.,53.,91.,137.,186.][min(run,8)])*stiffness
        optimizer=T.optim.LBFGS([X],max_iter=iterations if not run else steps,tolerance_grad=3e-7,
                     tolerance_change=1e-9,history_size=42,line_search_fn='strong_wolfe')
        def closure():
            optimizer.zero_grad()
            k,p,q,toe1,distance,scr=evaluate()
            loss=(soft(scr-targets,22.)*weight).sum()
            loss+=square((q-planned)*array([1.,1.374])[None,:,None,None])*142.32
            loss+=square(X[:84,:,:2])*14.8+square(X[:84,:,2:5])*9.51+square(X[:,:,5])*40.3
            loss+=square(k-K)*.00106+square(p-F)*.00244
            loss+=square(diff(k))* .197+square(diff(p))*.176+square(diff(toe1))*.061
            loss+=square(diff(diff(k)))*4.67+square(diff(diff(p)))*4.64+square(diff(diff(toe1)))*1.77
            loss+=square(diff(diff(X)))*99.6+square(diff(X))*18.4
            loss+=square(tf.relu(distance-799.))*37.43
            loss+=square(tf.relu(distance-804.))*964.3
            loss+=square(tf.relu(99.-distance))*17.1
            loss+=square(tf.relu(71.-k[:,:,2]))*175.7
            loss+=square(lock*(k[:,1,2]-71.632))*8.09
            loss+=square(tf.relu(64.5-k[:,:,2]))*1984.5
            loss+=square(tf.relu(109.-length(k[:,0]-k[:,1])))*10.7
            loss+=square(tf.relu(113.-length(p[:,0]-p[:,1])))*11.6
            loss+=square(tf.relu(116.-length(toe1[:,0]-toe1[:,1])))*11.6
            local=(unit(k-p)[:,:,None,:]@q)[:,:,0]
            if roll:
                loss+=roll*guide.loss(k,p,q,local)
            loss+=square(tf.relu(.45-local[:,:,2]))*2531.6
            loss+=square(tf.relu(.198-local[:,:,2]))*12835.0
            loss+=square(tf.relu(local[:,:,0].abs()-.432))*1332.2
            loss+=square(tf.relu(local[:,:,0].abs()-.61))*10634.
            loss+=square(diff(q))*259.7+square(diff(diff(q)))*2181.
            if edges is not None and run:
                m,r=arrays(k,p)
                gap,bias,w=update(m,r,p,q)
                loss+=(tf.relu(bias-gap)**2*w).sum()*multiplier
                if run:loss+=square(X-prev)*(.42+.13*multiplier)
            loss=loss/N
            loss.backward()
            return loss
        optimizer.step(closure)
        with T.no_grad():
            k,p,q,toe1,dist,scr=evaluate()
            print('PASS',run,round(time.monotonic()-start,1),'reach',round(float(dist.max()),3),
              'knee',np.round(k[:,:,2].amin(0).numpy(),2),'end',np.round(p[-1].numpy(),1).ravel(),flush=True)
    with T.no_grad():
        k,p,q,toe1,dist,scr=evaluate()
        m,r=arrays(k,p)
        change=np.tile(np.eye(4),(N,2,2,1,1))
        change[:,:,:,:3,:3]=m.numpy()
        change[:,:,:,:3,3]=r.numpy()*.001
        bones=change@base
        # The blocking file has small animated changes of scale. Preserve
        # its roll, then bind the Y axes to the constant solved link lengths.
        for j,u in enumerate([(k-H)/402.,(p-k)/405.]):
            x=array(bones[:,:,j,:3,0])
            z=unit(T.linalg.cross(x,u))
            x=unit(T.linalg.cross(u,z))
            bones[:,:,j,:3,:3]=T.stack([x,u,z],-1).numpy()
        bones[:,:,1,:3,3]=k.numpy()*.001-.402*bones[:,:,1,:3,1]
        change=bones@np.linalg.inv(base)
        shoe=np.tile(np.eye(4),(N,2,1,1))
        shoe[:,:,:3,:3]=q.numpy()
        shoe[:,:,:3,3]=p.numpy()*.001
        error=length(scr-targets).numpy()
        previous=length(prior-targets).numpy()
        ok=(see>.38)
        links=T.stack([length(k-H)-402.,length(k-p)-405.],-1).abs().amax(0)
        print('LENGTH',links.numpy().round(5).ravel(),flush=True)
        for a,b in [(0,120),(120,240)]:
            for part in range(0,6,2):
                idx=(slice(a,b),slice(part,part+2))
                print('OPTICAL',31+a//120,part,pct(previous[idx][ok[idx]]),pct(error[idx][ok[idx]]),flush=True)
        print('HOLD',np.max(np.abs(np.diff(shoe[83:],axis=0))),flush=True)
        np.savez_compressed(out,bones=bones,feet=shoe,change=change,knee=k.numpy(),prior=prior.numpy(),
                     screen=scr.numpy(),target=targets.numpy(),visible=see,error=error,previous=previous,
                     controls=X.detach().numpy(),baseline=uids,source=sha(MASTER),links=links.numpy(),torch=T.__version__,roll=roll,reach=reach)
if __name__=='__main__':
    opt=sys.argv[2:]
    solve(sys.argv[1],*([int(opt[0]),int(opt[1]),float(opt[2]),int(opt[3]),*map(float,opt[4:])] if opt else []))
