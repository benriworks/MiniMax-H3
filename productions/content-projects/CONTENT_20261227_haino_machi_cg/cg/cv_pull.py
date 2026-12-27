"""C04. Seat the opening hand on a measured, animated rim and refit its elbow.

Solve in the fixed camera frame. The hood is a bent sheet with an open front.
An oriented local distance uses the edge tangent and the direction of the fold
to keep fingertips on the outside without treating the opening as a solid.
"""
from reconstruction import *
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates

N=120
frames0=np.arange(1,N+1)
def curve0(rows):
    p=np.array(rows,float)
    return PchipInterpolator(p[:,0],p[:,1:],axis=0)(np.clip(frames0,p[0,0],p[-1,0]))
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-9)
def lerp(a,b,u):return (1-u)*a+u*b
def slerp(a,b,u):
    return a@R.from_rotvec(R.from_matrix(a.T@b).as_rotvec()*np.clip(u,0.,1.)).as_matrix()
def smoothrot(q,s):
    return R.from_matrix(gaussian_filter1d(q,s,axis=0,mode='nearest')).as_matrix()
def dot(u,v):return np.sum(u*v,axis=-1)
def skew(r):
    return R.from_rotvec(r).as_matrix()
def mat3(x):return R.from_matrix(x).as_matrix()
def base():
    joint=np.load(OUT/'joints_04_r48f.npz')
    cloth=np.load(OUT/'cloth_04_r48f.npz')
    hood=np.load(OUT/'hood_04_r48f.npz')
    mesh=np.load(OUT/'grasps_04_r48f.npz')
    screen=np.load(OUT/'hood_04_screen.npz')
    wrap=np.load(OUT/'wrap_04.npz')
    assert mesh['sha']==hood['sha']==cloth['sha']==joint['uid']==screen['rig']
    return joint,cloth,hood,mesh,screen,wrap
def reshape_hood(hood,screen,M,film):
    x=hood['shell'].astype(float).copy()
    # Match the changing height of the crown before the hand catches the edge.
    actual=project(M,x,film[:,2],film[:,:2])
    top=actual[:,:,1].min(1)
    offset=screen['crown']*.375-top
    shift=gaussian_filter1d(np.clip(offset,-8.74,12.51),1.674)*smooth(frames0,68.,52.)
    power=smooth(actual[:,:,1]-top[:,None],63.,5.2)
    change=power*shift[:,None]*apply(M,x)[:,:,2]/film[:,None,2]
    x+=np.linalg.inv(M)[:,None,:3,1]*change[:,:,None]
    # Narrow the stiff front hem, press down its central cord and hide the
    # end behind the neckline once the hood has fallen.
    p=x[:,84*28:84*28+84*8].reshape(N,84,8,3)
    p[:]=.743*p+.257*p.mean(2,keepdims=True)
    x[:,:,0]*=1.025
    v=smooth(frames0,80,100)[:,None]
    x[:,:,2]-=.0214*v*smooth(x[:,:,1],.04,-.121)
    x[:,:,1]+=.0131*v*smooth(x[:,:,2],.492,.541)*smooth(x[:,:,1],-.018,-.118)
    # The wind fills the far panel, but the near side collapses under her
    # wrist and folds between her back and the raised sleeve. Keep the welt
    # on exactly the same bend as the rest of the fabric.
    k=smooth(frames0,76.45,80.4)[:,None]*smooth(frames0,91.,81.5)[:,None]
    a=smooth(x[:,:,0],-.033,-.110)
    eligible=smooth(x[:,:,2],.483,.664)
    x[:,:,2]-=.0465*k*eligible*a
    x[:,:,2]-=.0178*k*eligible*smooth(x[:,:,0],.054,.124)
    y=x[:,:,1]
    t=smooth(frames0,79.,90.)[:,None]*smooth(x[:,:,2],.622,.555)*a
    seat=t*smooth(y,.12,-.053)
    x[:,:,0]+=.0568*seat
    x[:,:,1]+=.0668*seat
    x[:,:,2]-=.0148*seat
    return x

class Edge:
    def __init__(self,hood):
        base=hood[:84*28].reshape(28,84,3)
        rr=base[:20,np.arange(-26,11)]
        u,v=np.meshgrid(np.linspace(0.,36.,147),np.linspace(0.,19.,86))
        edge=np.stack([map_coordinates(r,[v,u],order=3,mode='nearest') for r in rr.transpose(2,0,1)],-1)
        ex=unit(np.gradient(edge,axis=1))
        n=unit(np.cross(ex,np.gradient(edge,axis=0)))
        n=unit(gaussian_filter1d(gaussian_filter1d(n,1.778,axis=1),1.276,axis=0))
        self.surf=edge.reshape(-1,3)
        self.tan=ex.reshape(-1,3)
        self.n=n.reshape(-1,3)
        self.into=np.cross(self.n,self.tan)
        self.boundary=v.ravel()<.01
        self.tree=cKDTree(self.surf)
        self.v,self.u=v,u
    def near(self,p):
        d,i=self.tree.query(p)
        delta=p-self.surf[i]
        z=dot(delta,self.n[i])
        side=dot(delta,self.into[i])
        edge=(self.boundary[i])&(side<0.)
        thin=np.where(z>0.,np.hypot(z,side),-side)
        h=np.where(edge,thin-.00379,z-.00261)
        return np.where(d<.086,h,np.maximum(h,.014))
    def point(self,j):
        seg=(j-58)/36.*146.
        i=int(seg);r=seg-i
        return lerp(self.surf[i],self.surf[i+1],r),self.n[i]
def pressure_samples(v,ids):
    env=[];vpad=[]
    for j in range(6):
        q=v[ids==j]
        if j<5:
            ring=q.reshape(-1,12,3)
            env.append(ring[::4,::2].reshape(-1,3))
            env.append(ring[-4:,::2].reshape(-1,3))
            # Distal pad and proximal joint.
            vpad.append(ring[-8:,:].mean((0,1)))
        else:env.append(q[::4])
    # The narrow wristband also has to clear the swept hood.
    phi=np.arange(12)*np.pi/6
    for y in [.012,.041]:
        env.append(np.stack([.036*np.cos(phi),.0*phi+y,.034*np.sin(phi)],axis=1))
    return np.concatenate(env),np.array(vpad)
def pose(v,ids,f,T,skull,coords,film,prior,angle,where,knot):
    env,pads=pressure_samples(v,ids)
    tx=T
    Teye=np.linalg.inv(skull)
    goal,normal=tx.point(where)
    # The hand is led by the second knuckle. The outward normal is just a
    # prior, so she can roll the thumb under the lip after the first contact.
    at=pads[:2].mean(0)
    center=goal+normal*.0113-prior@at
    def score(a):
        A=skew(a[:3])@prior
        w=center+a[3:]*.05
        points=env@A.T+w
        seam=tx.near(points)
        # Stay off the face and the cranium as they move beneath the cloth.
        h=points@Teye[:3,:3].T+Teye[:3,3]-[0.,.002,.041]
        head=(norm(h/[.09,.112,.123])-1.)*.1
        contact=pads@A.T+w
        disp=contact[:2].mean(0)-goal-normal*.011
        wrist=film[:2]+w[:2]*film[2]/w[2]
        tips=film[:2]+contact[:4,:2]*film[2]/contact[:4,2:]
        tip=np.average(tips,0,weights=[3,3,2,1])
        forearm=norm(w-knot)
        return np.r_[a[:3]*[1.75,1.73,1.34],a[3:]*.478,disp/.011,
             (wrist-coords[0])/[13.3,13.3],(tip-coords[1])/[14.5,14.5],
             np.maximum(forearm-.561,.0)/.006,
             np.minimum(.0,seam-.00253)/.0022,np.minimum(.0,head-.0061)/.0022]
    result=least_squares(score,angle,max_nfev=31,diff_step=.0001,ftol=.000054,xtol=.000071)
    a=result.x
    A=skew(a[:3])@prior
    w=center+a[3:]*.05
    return A,w,a,float(result.cost)

def seat(hand,edge,skull):
    # One last small translation along the outward surface normal. Preserve the
    # shape and length of the fingers. Test every control point, including nails.
    p=hand.copy();shift=np.zeros(3)
    for i in range(13):
        d=edge.near(p)
        k=np.argmin(d)
        hit=edge.tree.query(p[k])[1]
        n=edge.n[hit]
        if edge.boundary[hit] and dot(p[k]-edge.surf[hit],edge.into[hit])<.0:
            n=unit(p[k]-edge.surf[hit])
        s=.00038-d[k]
        if abs(s)<.000048:break
        s=min(.0051,max(-.0031,s))
        if i>0 and s<0:break
        p+=s*n;shift+=s*n
    return shift

def solve():
    joint,d,hood,g,target,p=base()
    film=d['film'];M=d['camera'];C=M@d['body'];root=M@d['root']
    skull=M@d['head']@p['trans']
    shell=reshape_hood(hood,target,C,film)
    filmhood=apply(C,shell)
    old=M@d['hands'][:,0]
    scale=norm(old[:,:3,:3].transpose(0,2,1))
    shoulder=apply(M,joint['P'])[:,12]
    hand=g['v'][0].astype(float)*scale[:,None,:];ids=g['region'][0]
    obs=target['tracked']
    before=joint['screen'][:,16]
    angle=np.zeros(6)
    where=curve0([(48,76),(54,76.8),(61,77.5),(69,78.1),(73,77.4),(79,74.5),(85,69)])[:,0]
    wrist=old[:,:3,3].copy()
    rot=mat3(old[:,:3,:3])
    targets=wrist.copy();q=rot.copy()
    edge={}
    for f in range(48,86):
        i=f-1
        edge[i]=E=Edge(filmhood[i])
        A,w,angle,cost=pose(hand[i],ids,f,E,skull[i],obs[i],film[i],rot[i],angle*.72,where[i],shoulder[i])
        targets[i]=w;q[i]=A
        if f%3==0:print('CATCH',f,'fit',round(cost,2),'rot',np.round(angle[:3],2),'wrist',np.round(w,3),flush=True)
    def ray(xy):
        return np.c_[(xy-film[:,:2])/film[:,2:],np.ones(N)]
    # Transition the right hand from her knee to the binding in an arc.
    aim=ray(obs[:,0])*wrist[:,2:]
    m=smooth(frames0,37.5,45.)*smooth(frames0,52.,48.)
    aim[:,2]-=.063*m
    aim[:,:2]=ray(obs[:,0])[:,:2]*aim[:,2:]
    wrist=lerp(wrist,aim,(m*.784)[:,None])
    amount=smooth(frames0,47.3,51.)*smooth(frames0,85.7,76.)
    # After the hood drops, leave the hand just behind the ear, then relax it.
    ear=curve0([(73,-.128,-.009,.123),(79,-.132,.027,.078),(85,-.144,.054,.05),
                (94,-.159,.073,.016),(102,-.161,.069,-.001),(120,-.182,.049,-.023)])
    back=apply(skull,ear[:,None])[:,0]
    near=ray(obs[:,0])*back[:,2:]
    back=lerp(back,near,.447)
    last=smooth(frames0,73.,80.3)
    wrist=lerp(wrist,back,last[:,None])
    wrist=lerp(wrist,targets,amount[:,None])
    wrist=lerp(wrist,gaussian_filter1d(wrist,1.,axis=0),smooth(frames0,37,44)[:,None])
    for k in range(N):rot[k]=slerp(rot[k],q[k],amount[k])
    early=rot.copy()
    for k in range(38,50):
        rot[k]=slerp(rot[k],early[k+2],.656*smooth(k,38.,44.)*smooth(k,49.,45.))
    rot=smoothrot(rot,.974)
    Rl=np.linalg.inv(root)
    corrections=np.zeros_like(wrist)
    for j,e in edge.items():
        if j<48 or j>76:continue
        corrections[j]=seat(hand[j]@rot[j].T+wrist[j],e,skull[j])
    corrections=gaussian_filter1d(corrections,.57,axis=0)
    wrist+=corrections*(smooth(frames0,48.,51.)*smooth(frames0,80.,76.))[:,None]
    lift=smooth(frames0,76.05,79.5)*smooth(frames0,87.7,81.3)
    wrist+=(.0269*C[:,:3,2]-.0145*C[:,:3,0])*lift[:,None]
    release=smooth(frames0,98.,114.)
    wrist+=(.0205*C[:,:3,2]-.0058*C[:,:3,0])*release[:,None]
    elbow0=apply(M,joint['P'])[:,14]
    intended=obs[:,2]
    trace=ray(intended)
    # Set the swivel with the elbow observation. Intersect the upper arm and
    # forearm spheres to retain length. Leave a little slack at full extension.
    upper,lower=.287,.258
    direc=unit(wrist-shoulder)
    distance=norm(wrist-shoulder)
    center=(distance**2+upper**2-lower**2)/np.maximum(.01,2.*distance)
    radius=np.sqrt(np.maximum(0.,upper**2-center**2))
    mid=shoulder+direc*center[:,None]
    guess=trace*elbow0[:,2:]
    lateral=guess-mid
    lateral-=dot(lateral,direc)[:,None]*direc
    tangent=unit(gaussian_filter1d(unit(lateral),1.273,axis=0))
    elbow=mid+tangent*radius[:,None]
    amt=smooth(frames0,38.,48.)*smooth(frames0,126,111)
    elbow=lerp(elbow0,elbow,amt[:,None])
    anchors=np.eye(4)[None].repeat(N,axis=0)
    anchors[:,:3,3]=wrist
    anchors[:,:3,:3]=rot*scale[:,None,:]
    result=Rl@anchors
    elbow=apply(Rl,elbow[:,None])[:,0]
    elbow0=apply(Rl,elbow0[:,None])[:,0]
    uv=film[:,:2]+wrist[:,:2]*film[:,2:]/wrist[:,2:]
    sel=(frames0>43)&(frames0<102)
    print('TRACK',np.mean(norm(before[sel]-obs[sel,0])),np.mean(norm(uv[sel]-obs[sel,0])),flush=True)
    print('REACH',round(distance.max(),4),frames0[distance.argmax()],'clear',np.round(norm(corrections)[48:82]*1000,1),flush=True)
    print('WRIST',np.round(uv[49:111:4]).astype(int).ravel(),flush=True)
    np.savez_compressed(OUT/'pull_04.npz',hand=result,elbow=elbow,shell=shell,obs=obs,stage=film,sha=joint['uid'])
if __name__=='__main__':solve()
