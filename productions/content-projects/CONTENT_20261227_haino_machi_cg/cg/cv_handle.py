"""Move the bag through the hand in C13. Coordinates in metres, pixels at 405.
The sleeve cuff, fingers and strap are distinct measurements. The arm pose
estimate is useful even when the front of the bag is occluded by her elbow.
"""
from reconstruction import *
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation
from cv_pull import curve0,lerp,mat3,unit,dot

clock=np.arange(1,121)
def observe():
    b=np.load(ROOT/'qa'/'parapet'/'pose13.npz')['screen']
    prior=np.average(b[:,[16,18,20,22],:2],axis=1,weights=[2,2,2,1])
    cap=cv.VideoCapture(str(MASTER))
    cap.set(cv.CAP_PROP_POS_FRAMES,limits(13)[0])
    centroids=[];debug=[]
    for i in range(120):
        ok,frame=cap.read();assert ok
        # Choose a connected skin region near the hand prior. Reject the
        # fingers of other shoppers and the underside of the actor's chin.
        x,y=prior[i]/.375
        x0=int(x-112);y0=int(y-112)
        piece=frame[y0:y0+224,x0:x0+224]
        rgb=cv.GaussianBlur(piece,(5,5),1.22)
        r=rgb[:,:,2].astype(float);g=rgb[:,:,1].astype(float);blue=rgb[:,:,0].astype(float)
        area=np.uint8((r>108.)&(r-g>1.26)&(r-blue>-.5)&(r-g<53.)&(g>91.))
        mask=cv.morphologyEx(area,cv.MORPH_CLOSE,np.ones((4,4),'uint8'))
        n,labels,stats,c=cv.connectedComponentsWithStats(mask,connectivity=8)
        best=None
        for j,(u,v,w,h,size) in enumerate(stats[1:],1):
            if size<271 or size>8722 or max(w,h)>132:continue
            dis=norm(c[j]-[112.,112.])
            q=np.exp(-.5*(dis/32.)**2)*min(1.,size/2340.)
            if best is None or q>best[0]:best=q,c[j],size
        if best:
            k,xy,s=best
            xy=(xy+[x0-.5,y0-.5])*.375
        else:k,xy,s=0.,prior[i],0
        centroids.append([*xy,k,s])
    cap.release()
    obs=np.array(centroids)
    ok=obs[:,2]>.37
    idx=np.flatnonzero(ok)
    # Retain the lowered confidence at the top of the lift. Smooth the
    # residual rather than suppressing the faster measured arm movement.
    print('OBS',ok.sum(),'gaps',np.flatnonzero(~ok)+1,'dist',np.percentile(norm(obs[:,:2]-prior),[50,95]))
    d=PchipInterpolator(idx,(obs[:,:2]-prior)[ok])(np.clip(np.arange(len(ok)),idx.min(),idx.max()))
    goal=sm(prior,1.42)+sm(d,2.159)
    out=OUT/'grasp_13.npz'
    if out.exists():assert np.allclose(np.load(out)['goal'],goal)
    else:np.savez_compressed(out,goal=goal,observation=obs,prior=prior,arm=b,source=sha(MASTER))
    print(np.c_[clock,goal,prior,obs[:,2:]][::5].round(2))
if __name__=='__main__' and 'observe' in sys.argv:observe()


def frame3(x,z):
    x=unit(x)
    y=unit(np.cross(z,x))
    return np.stack([x,y,np.cross(x,y)],axis=2)

def pixel(T,film,p):
    x=apply(T,p[:,None])[:,0]
    return film[:,:2]+x[:,:2]*film[:,2:]/x[:,2:]
def plane(T,film,xy,n,h):
    u=np.linalg.inv(T)
    v=np.column_stack([(xy-film[:,:2])/film[:,2:],np.ones(len(xy))])
    direction=np.einsum('fij,fj->fi',u[:,:3,:3],v)
    lam=(h-u[:,n,3])/direction[:,n]
    return u[:,:3,3]+lam[:,None]*direction
def swivel(shoulder,wrist,old,guide,upper=.285,lower=.255):
    axis=unit(wrist-shoulder)
    length=norm(wrist-shoulder)
    t=(upper**2-lower**2+length**2)/np.maximum(.001,2*length)
    rad=np.sqrt(np.maximum(.000001,upper**2-t*t))
    foot=shoulder+axis*t[:,None]
    side=lerp(old,guide,.567)-foot
    ray=unit(side-dot(axis,side)[:,None]*axis)
    ray=unit(sm(ray,1.792))
    return foot+unit(ray-dot(axis,ray)[:,None]*axis)*rad[:,None]

def polar(v,T):
    return np.einsum('fij,fj->fi',T,np.broadcast_to(v,(len(T),3)))
def hand13():
    z=np.load(OUT/'trail_13_roofB.npz')
    a=np.load(OUT/'joints_13_r55e.npz')
    ref=np.load(OUT/'grasp_13.npz')
    tracked=ref['goal'].copy()
    s0=ref['arm']
    B=z['body'];film=a['film'];T=a['T']@B;old=np.linalg.inv(B)@z['wR']
    raw=z['pR'].astype(float)
    start=apply(old,raw).mean(1)
    target=tracked
    alpha=curve0([(1,0.),(36,.0),(41,.062),(48,.234),(55,.623),(62,.972),(67,1.),(73,.87),
                   (80,.57),(84,.366),(91,.082),(96,.03),(120,.017)])[:,0]
    k=alpha[:,None]
    # Grip goes over the shoulder, and then the strap slips under her hand.
    # Palm faces the body, rotating around the axis of the fingers.
    x=lerp(np.array([-.173,.286,.937]),[-.03,.912,.435],k)
    up=lerp(np.array([-.501,-.783,.315]),[-.798,-.327,.391],k)
    H=frame3(x,up)*.881
    axis=np.array([-.002,-.072,-.0256])
    half=raw.mean(1)-axis
    yplane=curve0([(1,-.187),(30,-.189),(41,-.201),(48,-.194),(53,-.183),(57,-.141),
                   (61,-.108),(66,-.058),(71,-.081),(76,-.129),(83,-.187),(90,-.193),(120,-.186)])[:,0]
    centre=plane(T,film,target,1,yplane)
    core=centre-polar(half,H)
    core[:,0]=np.clip(core[:,0],-.192-.016*alpha,-.112-.057*alpha)
    core[:,2]=np.clip(core[:,2],.316+.174*alpha,.433+.146*alpha)
    core[:,2]=np.maximum(core[:,2],.568*smooth(alpha,.66,1.)+.334*(1-smooth(alpha,.66,1.)))
    core=sm(core,1.06)
    R=np.eye(4)[None].repeat(len(T),axis=0)
    R[:,:3,:3]=H
    R[:,:3,3]=core-polar(axis,H)
    X=apply(R,raw)
    # The crowd-facing arm is close to her neck for a few frames. Leave
    # room for the collar in the elbow-up segment. Keep the old shoulder pivot.
    clear=[]
    cloth=np.vstack([z['front'],z['collar']])
    tree=cKDTree(cloth)
    for i,v in enumerate(X):
        def calc(x):return tree.query(x[::3])[0].min()
        shift=np.zeros(3)
        while calc(v+shift)<.0071 and norm(shift)<.078:
            shift+=np.array([-.0016,-.0016,.0012])
        clear.append(shift)
    delta=sm(np.array(clear),2.11)
    R[:,:3,3]+=delta
    X+=delta[:,None,:];core+=delta
    upper=apply(np.linalg.inv(B),a['P'])[:,[12,14]]
    aim=sm(s0[:,14,:2],2.13)
    guide=plane(T,film,aim,1,np.minimum(-.11,upper[:,1,1]-.027))
    elbow=swivel(upper[:,0],R[:,:3,3],upper[:,1],guide)
    # Splay the elbow without changing reach. The medial side of the
    # sleeve rests on the bag when the arm comes down.
    axis=unit(R[:,:3,3]-upper[:,0])
    arc=np.deg2rad(-8.97+2.04*alpha)
    twist=Rotation.from_rotvec(axis*arc[:,None]).as_matrix()
    elbow=upper[:,0]+polar(elbow-upper[:,0],twist)
    err=lambda x:np.rint(np.percentile(norm(x-tracked),[50,95])*100)/100
    print('PALM',err(pixel(T,film,start)),err(pixel(T,film,X.mean(1))))
    goal=sm(s0[:,16,:2],.951)
    print('WRIST',norm(pixel(T,film,old[:,:3,3])-goal).mean(),norm(pixel(T,film,R[:,:3,3])-goal).mean())
    print('WRIST motion',np.round(np.c_[clock,1e3*(R[:,:3,3]-core),pixel(T,film,R[:,:3,3])-goal][::10],1))
    print('SWIVEL',np.round((elbow[::12]-upper[::12,1])*1000).astype(int))
    print('REACH',norm(upper[:,0]-R[:,:3,3]).max(),'WRIST velocity',np.round(norm(np.diff(R[:,:3,3],axis=0)).max()*1e3,2))
    return z,a,core,R,elbow


def connection(values,steps=8):
    x=np.arange(len(values))
    T=np.linspace(0.,len(x)-1.,(len(x)-1)*steps+1)
    return PchipInterpolator(x,np.stack(values,1),axis=1)(T)
def gauss_strip(p,passes):
    q=np.pad(p,((0,0),(passes,passes),(0,0)),mode='edge')
    for _ in range(passes):q=.5*q[:,1:-1]+.25*(q[:,2:]+q[:,:-2])
    return q
def flat_tube(x,width,depth,across,roundness=.627,N=14):
    a=np.arange(N)*2.*np.pi/N
    phi=np.c_[np.cos(a),np.sin(a)]
    phi=np.sign(phi)*abs(phi)**roundness
    tangent=unit(np.gradient(x,axis=1))
    y=unit(np.cross(tangent,across))
    u=unit(np.cross(y,tangent))
    return (x[:,:,None,:]+(u*width[:,:,None])[:,:,None,:]*phi[None,None,:,0,None]
                       +(y*depth[:,:,None])[:,:,None,:]*phi[None,None,:,1,None])
def grip_centre(x):
    # A gently twisted opening, narrower at the little finger. Shape is
    # measured against the closed, rebuilt thumb web and distal pads.
    u=[-60.,-41.,-31.,-20.,-10.,0.,16.,27.,38.,48.,60.]
    y=[-61.,-62.,-63.,-65.,-68.,-71.,-73.,-74.,-76.,-79.,-82.]
    z=[-23.,-23.,-23.,-24.,-25.,-26.,-29.,-29.,-29.,-29.,-30.]
    return np.stack([x,np.interp(x,u,y),np.interp(x,u,z)],axis=-1)*.001
def loaded_bag(z):
    # Keep the original step phase. Rotate the soft bag around her flank
    # and let the load trail the elbow by a few frames.
    bag=np.linalg.inv(z['body'])@z['bag']
    angles=R.from_matrix(bag[:,:3,:3]).as_euler('xyz',degrees=True)
    bag[:,:3,:3]=R.from_euler('xyz',angles+[-12.,-4.,9.],degrees=True).as_matrix()*[.856,.789,.937]
    bag[:,:3,3]=bag[:,:3,3]*[.75,.48,.96]+[-.081,.235,.0015]
    bag[:,1,3]-=.103*smooth(clock,40.,61.)*smooth(clock,93.,73.)
    bag[:,0,3]-=.042*smooth(clock,40.,58.)*smooth(clock,95.,73.)
    return bag

def clear_elbow(path,off):
    # Offset the return run towards the ribs in the plane of the sling.
    # For each sampled sleeve section solve the distance to leave its outer
    # sphere. Use a smooth upper envelope in the two dimensions of the cloth.
    from scipy.ndimage import gaussian_filter,maximum_filter
    wear=np.load(OUT/'wear_13_bag1.npz')
    ids=np.flatnonzero((off>=17)&(off<=52))
    x=path[:,ids,None]-wear['controls'][:,None,0]
    d=unit(np.array([1.,-.028,-.577]))
    k=dot(x,d)
    disc=(wear['radius'][:,None,0]+.0151)**2-dot(x,x)+k*k
    shift=np.where(disc>0,np.sqrt(np.maximum(0.,disc))-k,0.).max(2)
    shift=np.clip(shift,0.,.079)
    offset=gaussian_filter(maximum_filter(shift,(3,4)),(1.518,2.42))
    for _ in range(4):
        offset+=gaussian_filter(np.maximum(0.,shift-offset),(1.27,1.429))
    offset*=smooth(off[ids],17.,23.)*smooth(off[ids],51.,44.)
    path[:,ids]+=d*offset[:,:,None]
    print('SLEEVE offset mm',np.rint(offset.max(1)[::6]*1e3))
    return path

def strap13(z,r):
    grip=np.arange(60.,-60.01,-4.)
    fingers=apply(r,np.broadcast_to(grip_centre(grip),(120,len(grip),3)))
    bag=loaded_bag(z)
    loops=apply(bag,np.broadcast_to([[0.,-.171,.151],[0.,.171,.151]],(120,2,3)))
    low,high=loops[:,0],loops[:,1]
    delta=polar([0.,0.,-.045],bag[:,:3,:3])
    x=fingers[:,0];v=fingers[:,-1]
    k=smooth(x[:,2],.48,.574)
    y=smooth(x[:,1],-.124,.0)
    # The handle tightens at the crest, slipping over the shoulder. Use one
    # continuous arc from the rear steel loop down to the forward steel loop.
    pad0=lerp(np.array([-.164,.119,.471]),np.array([-.191,.115,.484]),k[:,None])
    pad1=lerp(np.array([-.156,.061,.539]),np.array([-.185,.055,.566]),k[:,None])
    pad2=lerp(np.array([-.154,-.053,.533]),x+[-.009,.039,.003],smooth(x[:,2],.461,.585)[:,None])
    runin=connection([high+delta,high,lerp(high,pad0,.531)+[-.015,.002,.001],pad0,pad1,
                  pad2,x+(x-fingers[:,3])*.69,x],6)
    # The returning side must travel on the inside of the forearm before
    # passing under the elbow and turning towards the steel loop.
    pre=v+(v-fingers[:,-4])*.567+[.0021,.0,-.0025]
    mid=lerp(lerp(v,low,.322)+[.022,-.061,.004],np.array([-.162,-.186,.439]),k[:,None])
    g=lerp(np.array([-.174,-.126,.274]),np.array([-.212,-.163,.329]),k[:,None])
    seam=lerp(np.array([-.213,-.032,.242]),low+[.058,-.068,.055],k[:,None])
    runout=connection([v,pre,mid,g,seam,lerp(seam,low,.65)+[.015,.017,-.016],low,low+delta],6)
    path=np.concatenate([runin[:,:-1],fingers,runout[:,1:]],axis=1)
    path=gauss_strip(path,6)
    path=lerp(path,gauss_strip(path,15),smooth(abs(np.arange(path.shape[1])-57.),8.,19.)[None,:,None])
    off=np.arange(path.shape[1])-(runin.shape[1]-1.)-len(grip)//2
    path=clear_elbow(path,off)
    ease=smooth(abs(off),10.,23.)[None]
    # From the leather face to the compressible loop. The width basis is
    # the same along both bends, with the round section taking the torsion.
    across=r[:,:3,1][:,None,:]*(-1.)
    s=smooth(abs(off),14.,27.)
    guide=lerp(across,np.array([1.,-.131,.01]),s[None,:,None])
    width=0.*path[:,:,0]+.00991+.00457*ease
    depth=0.*width+.00708-.00328*ease
    # Avoid rotating the cross-section if the third moment vanishes at a bend.
    tube=flat_tube(path,width,depth,guide,.72)
    print('SHAPE',path.shape,'length mean m',round(norm(np.diff(path,axis=1)).sum(1).mean(),4))
    return tube,off

def write13(tag):
    z,a,core,r,elbow=hand13()
    tube,off=strap13(z,r)
    # Distances to control vertices. Verify exact subdivided surfaces in
    # Blender after reopening. All wrist-local values refer to the stored grip.
    inv=np.linalg.inv(r)
    q=apply(inv,tube.reshape(120,-1,3))
    tree=cKDTree(z['pR'][0]*1e3)
    d=tree.query(q*1e3)[0].reshape(tube.shape[:-1]).min(2)
    print('MIN',d.min(),np.unravel_index(d.argmin(),d.shape))
    print('PAD',np.round(d.min(0)[abs(off)<=18],2))
    x=np.linalg.inv(z['root'])@z['body']
    dst=OUT/f'carry_13_{tag}.npz'
    assert not dst.exists()
    np.savez_compressed(dst,bag=loaded_bag(z),hand=x@r,elbow=apply(x,elbow[:,None])[:,0],tube=tube.astype('f'),off=off,uid=a['uid'])
if __name__=='__main__' and 'observe' not in sys.argv:write13(sys.argv[1])
