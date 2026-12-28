"""Free arm before the weight transfer. Preserve the right hand and torso solve."""
from brace_relax import *
from sweep_block import Contact,load

def sweep(version,steps=119,rounds=11,hold=1.,fidelity=1.,ease=1.,warm=0,reach=0.,extend=0.):
    out=D/f'brace_fit_31_{version}.npz'
    if out.exists():raise FileExistsError(out)
    base=marked(31,'arc10')
    d=data(31,'lift2')
    N=64
    F=slice(0,N)
    f=np.arange(1,N+1)
    anchor=base['bones'][F,0]
    A=array(anchor[:,0,:3,3])*1e3
    E=array(base['elbow'][F,0])*1e3
    W=array(base['wrist'][F,0,:3,3])*1e3
    tf0=base['wrist'][F,0]@np.linalg.inv(d['wrist'][F,0])
    p=d['grip'][F,0]@tf0[:,:3,:3].transpose(0,2,1)+tf0[:,None,:3,3]
    fingers=np.load(D/'brace_shapes_31_stand6.npz')['tagsL']
    ends=array(np.stack([p[:,np.flatnonzero(fingers==j)[-12:]].mean(1) for j in [3,0,4,1]],1))*1e3-W[:,None]
    palm=array(p[:,fingers==5].mean(1))*1e3-W
    plane=array(d['lens'][F])
    def cam(x):
        q=x@plane[:,:,:3].transpose(1,2)+plane[:,None,:,3]*1000.
        return q[:,:,:2]/q[:,:,3:]*array([202.5,-360.])+array([202.5,360.])
    def guide(x):
        t=np.array(x)
        return PchipInterpolator(t[:,0],t[:,1:])(f)
    # Soft limits during the short occlusion. For the rest of the gesture,
    # use the visible elbow, wrist, small finger, index and thumb.
    hidden=guide([[1,291,378,286,469],[12,279,392,283,478],[21,256,401,271,471],
                  [28,247,409,265,467],[31,246,410,288,462],[35,258,405,319,455],[64,210,329,124,394]])
    pose=d['pose'][F][:,[13,15,17,19,21]]
    g=smooth(f,32.,37.)
    target=pose[:,:,:2].copy()
    target[:,:2]=target[:,:2]*g[:,None,None]+hidden.reshape(N,2,2)*(1.-g[:,None,None])
    weights=pose[:,:,3]*pose[:,:,4]*g[:,None]*np.array([1.49,2.78,.181,.224,.073])
    weights[:,:2]+=(1.-g[:,None])*np.array([.593,.209])
    if reach:
        # Give greater weight to the silhouette as the arm appears from
        # behind the folded knee. Avoid exposing the whole glove too soon.
        target[:,:2,0]-=(1.-g[:,None])*np.array([6.,24.])*reach
        weights[:,:2]+=(1.-g[:,None])*np.array([1.756,1.978])*reach
    if extend:
        # These landmarks mark the pad, not the end of the nail. Extend
        # them a little in the direction of travel during the reach.
        t=smooth(f,34.,41.)*(1.-smooth(f,48.,54.))
        target[:,2:,0]+=t[:,None]*np.array([12.,16.,7.])*extend
        target[:,2:,1]+=t[:,None]*np.array([5.,6.,4.])*extend
        weights[:,2:]+=t[:,None]*np.array([1.421,1.511,.465])*extend
    point=array(target)
    weight=array(weights)
    S=array([84.,84.,84.,.666,.364,.364,.364])
    dt=f[None,:]-f[:,None]
    K=np.exp(-.5*(dt/1.84)**2)
    K=array(.267*np.eye(N)+.733*K/K.sum(-1,keepdims=True))
    I=T.eye(3).expand(N,3,3)
    zero=T.zeros((N,3))
    ramp=1.-smooth(f,51.,60.)
    lock=array(ramp)[:,None]
    angle=array(1.-smooth(f,48.,56.))[:,None]
    before=array(1.-smooth(f,32.,38.))
    guard=Contact(load(),N)
    X=T.zeros((N,7),requires_grad=True)
    X.data[:,0:3]=array(guide([[1,-41,51,-35],[15,-46,71,-52],[29,-17,38,-21],
                [37,26,16,-19],[43,111,68,-12],[47,157,77,33],[51,184,68,54],[55,105,-6,34],[58,14,-17,3],[64,0,0,0]]))/84.
    if warm:
        X.data[:]=array(marked(31,'sweep'+str(int(warm)))['move'])
    def result():
        z=(K@X)*S
        wrist=W+z[:,:3]*lock
        dist=length(wrist-A)
        axis=unit(wrist-A)
        link=(dist**2+285.**2-255.**2)/(2.*dist)
        radius=T.sqrt(T.clamp(285.**2-link**2,min=141.))
        hinge0=hinge(axis,E-A,z[:,3]*lock[:,0])
        joint=A+link[:,None]*axis+radius[:,None]*hinge0
        top=rotate_to(E-A,joint-A)
        low=rotate_to(W-E,wrist-joint)
        hand=turn(z[:,None,4:]*angle[:,None],I).transpose(1,2)
        M=T.stack([I,top,low,hand],1)
        t=T.stack([zero,A-xyz(top,A),joint-xyz(low,E),wrist-xyz(hand,W)],1)
        finger=ends@hand.transpose(1,2)+wrist[:,None]
        seen=cam(T.cat([joint[:,None],wrist[:,None],finger[:,:3]],1))
        wrist_axis=unit(xyz(hand,palm))
        lean=(wrist_axis*unit(wrist-joint)).sum(-1)
        return M,t,dist,joint,wrist,finger,lean,seen
    move=lambda y:y[1:]-y[:-1]
    def stiffness(y,vel,acc):
        dy=move(y)
        return square(dy)*vel+square(move(dy))*acc
    timeline=[]
    start=time.monotonic()
    for i in range(rounds+1):
        with T.no_grad():
            M,t,dist,joint,wrist,finger,lean,seen=result()
            gap,bad,g0=guard.make(M,t,i)
            timeline.append(g0.min())
            print('PASS',i,round(time.monotonic()-start,1),'touched',(g0<0).sum(),bad,'span',round(float(dist.max()),2),flush=True)
            if i==rounds:break
        mult=hold*min(356.,[.621,1.63,4.,12.,23.,41.,76.,125.,223.,356.][min(i,9)])
        prev=X.detach().clone()
        opt=T.optim.LBFGS([X],lr=1.,max_iter=steps,max_eval=steps*2,tolerance_grad=1e-7,tolerance_change=1e-10,history_size=49,line_search_fn='strong_wolfe')
        def loss():
            opt.zero_grad()
            M,t,dist,joint,wrist,finger,lean,seen=result()
            L=(soft(seen-point,21.).sum(-1)*weight).sum()*1.73*fidelity
            L+=square(tf.relu(dist-535.))*31.+square(tf.relu(dist-538.))*475.
            L+=square(tf.relu(89.-dist))*12.
            L+=square(tf.relu(3.5-finger[:,:,2]))*(4.+mult)
            L+=square(tf.relu(23.-wrist[:,2]))*5.63
            L+=square(tf.relu(lean*(-1.)+.559)*angle[:,0])*4178.
            if reach:
                L+=reach*square(tf.relu(seen[:,2:,0]-point[:,1:2,0]-29.)*before[:,None])*.25
            L+=square(tf.relu(seen[:,0,0]-point[:,0,0]-16.)*before)*.86
            L+=square(X)*14.2+square(X-prev)*(.67+.19*mult)
            L+=square(wrist-W)*.00113+square(joint-E)*.0022
            L+=ease*(stiffness(joint,.131,2.89)+stiffness(wrist,.069,4.4))
            L+=ease*stiffness(finger[:,:,2:],.037,1.153)
            L+=ease*(stiffness(X,106.,535.)+stiffness(M[:,3],731.,5880.))
            g,bias,w=gap(M,t)
            L+=((tf.relu(bias-g)**2)*w).sum()*mult
            L/=N
            L.backward()
            return L
        opt.step(loss)
    with T.no_grad():
        def rv(q):return np.round(q.detach().numpy(),1)
        print('WRIST',rv(seen[[34,39,43,47,51,55,59],1]-point[[34,39,43,47,51,55,59],1]).tolist())
        print('FREE HAND',rv(length(move(wrist)).max()),rv(length(move(move(wrist))).max()),
          'fingers',rv(length(move(finger)).max()),'angle',rv(T.rad2deg(T.arccos(lean[:51].clip(-1,1))).max()))
        at=np.tile(np.eye(4),(N,4,1,1));at[:,:,:3,:3]=M.numpy();at[:,:,:3,3]=t.numpy()*.001
    base['bones'][F,0]=at[:,1:3]@base['bones'][F,0]
    base['wrist'][F,0]=at[:,3]@base['wrist'][F,0]
    base['elbow'][F,0]=joint.numpy()*.001
    base['body_after'][F,0]=seen[:,0].numpy();base['body_after'][F,2]=seen[:,1].numpy()
    base.update(move=X.detach().numpy(),seen=seen.numpy(),tracked=target,confidence=weights,
                sweep_distance=g0,advance=timeline,angle=lean.numpy(),sweep_names=guard.names,sweep_pairs=guard.pair)
    np.savez_compressed(out,**base)
    print('SAVED',out.name)
if __name__=='__main__':
    tag,*opts=sys.argv[1:]
    sweep(tag,*([int(opts[0]),int(opts[1]),*map(float,opts[2:])] if opts else []))
