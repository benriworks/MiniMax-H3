"""Solve the arc and timing of Nagi's reach with the prop and both hand poses locked.

The visual measurements are in a 405 x 720 proxy. Position and collision
terms are in millimetres. Rotations are in radians. The upper-arm and
forearm control bones have the same *rest* origin in this particular rig.
"""
from cv_brace import *
import torch as T
import torch.nn.functional as tf
from scipy.spatial.transform import Rotation
T.set_default_dtype(T.float64)
T.set_num_threads(2)
def array(x):
    return T.as_tensor(x,dtype=T.float64,device='cpu')
def length(x):
    return T.sqrt((x*x).sum(-1)+1.e-13)
def unit(x):
    return x/length(x)[...,None]
def square(x):
    return (x*x).sum()
def soft(dx,sigma):
    return (T.sqrt(1.+(dx/sigma)**2)-1.)*sigma**2
def turn(v,x):
    a=length(v)[...,None]
    a1=v/a
    s=T.linalg.cross(a1,x)
    return x+s*a.sin()+T.linalg.cross(a1,s)*(1.-a.cos())
def hinge(axis,elbow,twist):
    q=elbow-axis*(axis*elbow).sum(-1,keepdim=True)
    return turn(axis*twist[...,None],unit(q))
def matrix(x,y):
    a=x/np.linalg.norm(x,axis=-1)[...,None]
    b=y/np.linalg.norm(y,axis=-1)[...,None]
    c=np.cross(a,b)
    return Rotation.from_rotvec((c*(np.arctan2(norm(c),np.sum(a*b,-1))/np.maximum(norm(c),1e-9))[...,None]).reshape(-1,3)).as_matrix().reshape(*c.shape[:-1],3,3)
def data(n,marks='lift1'):
    d=dict(np.load(OUT/f'brace_{n}_joint6.npz'))
    j=dict(np.load(OUT/f'joints_{n}_joint6.npz'))
    k=dict(np.load(OUT/f'brace_marks_{n}_{marks}.npz'))
    q=np.load(ROOT/f'qa/parapet/pose{n}.npz')['screen']
    assert j['uid']==d['scene'] and k['source']==sha(MASTER)
    d['joints']=j['P'];d['pose']=q;d['target']=k['target'];d['lk']=k['weights']
    return d
def act(n,tag,mix=1.,spacing=1.,iterations=299):
    path=OUT/f'brace_fit_{n}_{tag}.npz'
    if path.exists():raise FileExistsError(path)
    d=data(n)
    nfrm=len(d['prop'])
    assert nfrm==120
    A=d['joints'][:,11:13]*1000.
    E=d['joints'][:,13:15]*1000.
    W=d['joints'][:,15:17]*1000.
    P=d['prop'][:,:3,3]*1000.
    Q=d['prop'][:,:3,:3]
    assert abs(norm(E-A)-285.).max()<.002 and abs(norm(W-E)-255.).max()<.002
    # Sample a local safety envelope. The final Blender checks use the meshes.
    support=np.array([[0,-653,53,19.1],[0,-521,53,14],[0,-420,132,9],[0,-312,54,39],
        [0,-211,49,39],[0,-122,32,43],[0,-84,134,16],[0,57,136,12],[0,0,43,41],
        [0,-132,-155,20],[0,-113,-71,34],[0,-78,-32,32],[0,22,-63,26],
        [0,128,42,27],[0,202,42,26],[0,268,42,29],[0,317,-32,22],[0,317,70,22]])
    prop=support[:,:3]@Q.transpose(0,2,1)+P[:,None]
    local=np.concatenate([d['items'][:,:5]*1000.,W,prop],1)-P[:,None]
    # Only articulated joints and this rigid transform change. Include the
    # left wrist in the rigid motion even before it takes the load.
    local=array(local);origin=array(P)
    shoulders=array(A);middle=array(E);old_end=array(W)
    pose=d['pose'][:,[13,14,15,16]]
    target=array(d['target'])
    valid=smooth(d['target'][:,:,0],-32,8)
    weight=(.458+.542*d['lk'])*np.sqrt(.043+.957*valid)
    weight=weight*np.array([2.49,1.12,.816,1.08,.832])
    weight=array(weight)
    lens=array(d['lens'])
    def project(x):
        u=x@lens[:,:,:3].transpose(1,2)+lens[:,None,:,3]*1000.
        return u[:,:,:2]/u[:,:,3:]*array([202.5,-360.])+array([202.5,360.])
    ground=array(np.maximum(0.,np.minimum(prop[:,:,2]-support[:,3],1.6)))
    face=array(d['head'][:,:3,3]*1000.)
    knees=array(d['joints'][:,25:27])*1000.
    chest=array((d['joints'][:,11:13].mean(1)*.758+d['joints'][:,23:25].mean(1)*.242))*1000.
    radius=array(support[:,3])
    old_k=length(array(prop)[:,:,None]-knees[:,None])-radius[None,:,None]
    old_h=length(array(prop)-face[:,None])-radius[None,:]
    old_c=length(array(prop)-chest[:,None])-radius[None,:]
    old_a=length(array(prop)[:,-4:]-shoulders[:,1:2])-radius[None,-4:]
    initial=array(d['target'])*.0+project(local[:,:5]+origin[:,None])
    pose_uv=project(T.cat((middle,old_end),1))
    ground0=array(prop)[:,:,2]-radius[None]
    f=np.arange(1,121)
    if n==31:
        gate=smooth(f,49.,66.)
        lock=smooth(f,57.,69.)*(1.-smooth(f,76.,88.))
        stiff=1.-.637*lock
        velocity=1.-.512*lock
    else:
        gate=np.ones_like(f,dtype=float)
        stiff=np.ones_like(gate)
        velocity=.363+.637*smooth(f,3,16)
    gain=array(gate)
    b=array(stiff)
    v=array(velocity)
    p_goal=array(pose[:,:,:2])
    pw=array(pose[:,:,3]*pose[:,:,4]*np.array([1.,.424,.881,.333]))
    # A common time-domain preconditioner keeps solutions smooth without
    # filtering out the single frame of light or the subsequent recoil.
    kernel=np.exp(-.5*((f[:,None]-f[None,:])/2.653)**2)
    kernel=array(.146*np.eye(120)+.854*kernel/kernel.sum(1,keepdims=True))
    X=T.zeros((120,8),requires_grad=True)
    def motion():
        u=(kernel@X)*gain[:,None]
        phi=u[:,:3]*.095
        delta=u[:,3:6]*42.
        twist=u[:,6:]*.316
        p=turn(phi[:,None],local)+origin[:,None]+delta[:,None]
        wrist=p[:,5:7]
        axis=unit(wrist-shoulders)
        distance=length(wrist-shoulders)
        plane=hinge(axis,middle-shoulders,twist)
        joint=(distance**2+285.**2-255.**2)/(2.*distance)
        rad=T.sqrt(T.clamp(285.**2-joint**2,min=1.))
        elbow=shoulders+axis*joint[...,None]+plane*rad[...,None]
        return p,elbow,distance,u,phi,delta
    def score():
        p,elbow,distance,u,phi,delta=motion()
        wrist=p[:,5:7]
        flight=project(p[:,:5])
        uv=project(T.cat((elbow,wrist),1))
        track=soft(flight-target,22.).sum(-1)
        L=(weight*track*gain[:,None]).sum()*mix
        L+=(pw*soft(uv-p_goal,16.).sum(-1)*gain[:,None]).sum()*(1.163 if n==31 else 3.824)
        L+=square(u[:,:3]*b[:,None])*25.+square(u[:,3:6]*b[:,None])*31.+square(u[:,6:])*6.97
        L+=square((elbow-middle)*b[:,None,None])*.00467+square((wrist-old_end)*b[:,None,None])*.00454
        L+=square((elbow[:-2]+elbow[2:]-2.*elbow[1:-1])*gain[1:-1,None,None])*.832
        L+=square((u[1:]-u[:-1])*v[1:,None])*179.
        L+=square((u[2:]+u[:-2]-2.*u[1:-1])*v[1:-1,None])*734.
        L+=square((flight[2:]+flight[:-2]-2.*flight[1:-1])*gain[1:-1,None,None]*v[1:-1,None,None])*.468
        L+=square(tf.relu(distance-536.387))*5.67+square(tf.relu(distance-538.12))*258.
        a=p[:,7:]
        surface=a[:,:,2]-radius[None]
        L+=square(tf.relu(T.minimum(ground0-.25,ground)-surface))*2.344
        L+=square(tf.relu(T.minimum(ground0-.47,array(-1.1))-surface))*17.6
        knee=length(a[:,:,None]-knees[:,None])-radius[None,:,None]
        skull=length(a-face[:,None])-radius[None]
        coat=length(a-chest[:,None])-radius[None]
        sling=length(a[:,-4:]-shoulders[:,1:2])-radius[None,-4:]
        L+=spacing*(square(tf.relu(T.minimum(old_k-.68,array(81.3))-knee))*1.57+
            square(tf.relu(T.minimum(old_h-.221,array(113.))-skull))*3.46+
            square(tf.relu(T.minimum(old_c-.311,array(121.))-coat))*.683+
            square(tf.relu(T.minimum(old_a-.01,array(72.))-sling))*1.266)
        L+=.0114*square((a[:,-2:].mean(1)-array(prop[:,-2:].mean(1)))*b[:,None])
        return L/120.
    opt=T.optim.LBFGS([X],lr=1.,max_iter=iterations,max_eval=iterations*2,tolerance_grad=2e-7,
             tolerance_change=1.e-11,history_size=68,line_search_fn='strong_wolfe')
    count=0
    def closure():
        nonlocal count
        opt.zero_grad()
        loss=score()
        loss.backward()
        if count%75==0:print('STEP',count,round(float(loss.detach()),4),flush=True)
        count+=1
        return loss
    opt.step(closure)
    with T.no_grad():
        p,elbow,distance,u,phi,delta=motion()
        uv=project(p[:,:5])
        end=p[:,5:7]
        pose_after=project(T.cat((elbow,end),1))
        error=length(uv-target)
        initial_error=length(initial-target)
        used=(gain[:,None]>.61)&(target[:,:,0]>0)
        for name,vv in [('before',initial_error),('after',error)]:
            print('FIT',n,name,int(used.sum()),np.round(np.percentile(vv[used].numpy(),[50,90,100]),2),
                    'end',np.percentile(vv[:,0][used[:,0]].numpy(),[50,90,100]).round(2))
        for name,vv in [('prior',pose_uv),('fit',pose_after)]:
            print('FOLLOW',n,name,[(int(sel.sum()),np.round(np.percentile(length(vv[:,j]-p_goal[:,j]).numpy()[sel],[50,90]),2))
                         for j in (0,2) for sel in [(pose[:,j,3]*pose[:,j,4]>.57)&(gate>.616)]])
        print('RANGE',n,'arm span',distance.max().item(),'rotation',np.max(np.rad2deg(norm(phi.numpy()))),
            'travel',np.max(norm(delta.numpy())),'accel',np.max(norm(np.diff(elbow.numpy(),2,axis=0)),axis=0))
        for f0 in ([62,66,70,72,76,80,85,90,120] if n==31 else [1,5,9,43,96,120]):
            i=f0-1
            print(f0,'screen',uv[i].numpy().round().astype(int).ravel()[:6],
                  'rot',np.round(np.rad2deg(phi[i].numpy()),2),'move',delta[i].numpy().round(1))
        elbow=elbow.numpy();end=end.numpy()
        assert np.max(norm(end-elbow)-255.)<.004
        rot=Rotation.from_rotvec(phi.numpy()).as_matrix()
        M=np.tile(np.eye(4),(120,1,1))
        M[:,:3,:3]=rot
        M[:,:3,3]=(P+delta.numpy()-np.einsum('fij,fj->fi',rot,P))*.001
        transforms=np.tile(np.eye(4),(120,2,2,1,1))
        for k,(old0,old1,new0,new1) in enumerate([(A,E,A,elbow),(E,W,elbow,end)]):
            R=matrix(old1-old0,new1-new0)
            transforms[:,:,k,:3,:3]=R
            transforms[:,:,k,:3,3]=(new0-np.einsum('frij,frj->fri',R,old0))*.001
        prop0=M@d['prop'];wrists=M[:,None]@d['wrist']
        bones=transforms@d['arms']
        for k,x in [(0,elbow),(1,end)]:
            match=bones[:,:,k,:3,3]+bones[:,:,k,:3,1]*[.285,.54][k]
            assert np.max(norm(x-1000.*match))<.002
        np.savez_compressed(path,prop=prop0,wrist=wrists,bones=bones,elbow=elbow*.001,transfer=M,prior=initial.numpy(),
            uv=uv.numpy(),target=d['target'],lk=d['lk'],body_prior=pose_uv.numpy(),body_after=pose_after.numpy(),
            prior_error=initial_error.numpy(),error=error.numpy(),visible=used.numpy(),scene=d['scene'],
            original=sha(MASTER),raw=np.array(d['pose']),backend=T.__version__)
        print('SAVED',path.name,flush=True)
if __name__=='__main__':
    label,*args=sys.argv[1:]
    for n in [31,32]:act(n,label,*map(float,args))
