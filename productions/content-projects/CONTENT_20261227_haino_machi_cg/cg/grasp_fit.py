"""Joint camera-space fit of two wrists and a rigid device, shot 35.

Run on the CPU. The phone can move in camera space while a hand slides
in its plane. Keep the pad separation along the glass normal and penalize
interpenetration between the two grasps. The final geometry is checked
in Blender separately, after the compliant pad and subdivision modifiers.
"""
from cv_transfer import *
import torch as th
from torch.nn import functional as F
from reel import QC
th.set_num_threads(3)
th.set_default_dtype(th.float64)
t=lambda a:th.as_tensor(a,dtype=th.float64,device='cpu')
def mat(v):
    x,y,z=v.unbind(-1)
    d=x*0.
    m=th.stack([d,-z,y,z,d,-x,-y,x,d],-1).reshape(*x.shape,3,3)
    theta=th.sqrt(th.sum(v*v,-1)+1.e-14)[...,None,None]
    return th.eye(3)+m*(th.sin(theta)/theta)+(m@m)*((1.-th.cos(theta))/theta**2)
def rotate(q,x):return x@q.transpose(-1,-2)
def warp(g,x):return rotate(g[...,:3,:3],x)+g[...,None,:3,3]
def relu2(x):return F.relu(x).square()
def mean2(x):return th.sum(x*x)/x.shape[0]
def length(x):return th.sqrt(th.sum(x*x,-1)+1.e-10)
def box(x):
    z=x.abs()-t([36.5,6.52,74.85])
    return length(F.relu(z))-F.relu(-z.amax(-1))
def pack(q,x):
    return th.cat([th.cat([q,x.unsqueeze(-1)*.001],-1),t([0.,0.,0.,1.]).expand(*x.shape[:-1],1,4)],-2)
def measure(diff,sel):
    a=diff.detach().numpy()
    return np.round(np.percentile(np.linalg.norm(a[sel],axis=1),[50,85,95]),2)
def refine(label,fit_scale=1.,friction=1.):
    path=OUT/f'transfer_{label}.npz'
    if path.exists():raise FileExistsError(path)
    d,poses=read(35)
    take=np.load(OUT/'transfer_move5.npz')
    proxy=np.load(OUT/'transfer_proxy2.npz')
    assert str(proxy['sha'])==str(take['sha'])==str(d['sha'])
    assert str(take['source'])==SOURCE_SHA
    key='transfer_read_griefH.npz'
    capture=np.load(OUT/key)
    assert str(capture['project'])==sha(BUILD/'griefH'/'35.blend')
    # A small, measured correction from the terminal joint to the fingertip.
    # The two phone corners and the wrist pivot have no such correction.
    residual=np.clip(capture['screen']-take['screen'],-7.6,7.6)
    residual[:,5:]=0.
    stop=94
    n=120;f=np.arange(1,n+1)
    cam=t(d['camera'][:stop]);film=t(d['film'][:stop])
    room=th.linalg.inv(cam@t(d['body'][:stop]))
    approach=t(smooth(f[:stop],70.,76.5)*smooth(f[:stop],87.,79.))
    H=t((d['camera']@take['phone'])[:stop])
    G=t((np.linalg.inv(take['phone'])[:,None]@take['wrist'])[:stop])
    Q0=H[:,:3,:3];p0=H[:,:3,3]*1000
    R0=G[:,:,:3,:3];c0=G[:,:,:3,3]*1000
    raw=t(poses[:stop].reshape(stop,2,20,3))*1000
    joints=rotate(R0,raw)+c0[:,:,None,:]
    last=joints[:,:,3::4]
    center=(last[:,:,[0,1,4]]).mean(2)
    wrist=G[:,:,:3,3]*1000
    surface=t(proxy['points'][:stop,:,:,:3].astype(float)*1000)
    gradient=t(proxy['points'][:stop,:,:,3].astype(float))
    points=rotate(R0,surface)+c0[:,:,None,:]
    points[:,0]+=gradient[:,0,:,None]*t([5.14,.18,1.92])*t(1.-smooth(f[:stop],43.,54.))[:,None,None]
    points[:,1,:,1]+=gradient[:,1]*t(np.exp(-((f[:stop]-77.)/1.65)**2))[:,None]*1.64
    core=t(proxy['centers'][:stop])*1000
    radius=t(proxy['radius'][:stop])
    cores=rotate(R0,core)+c0[:,:,None,:]
    min_distance=1000*(radius[:,0,:,None]+radius[:,1,None,:])
    # Enforce separation between opposing hands with swept finger spheres.
    initial=th.cdist(cores[:,0],cores[:,1])-min_distance
    gap=th.clamp(initial-.12,min=.29,max=3.05)
    # Close enough to be valid constraints even at the maximum translation.
    close=(initial<94.).nonzero()
    fi,ai,bi=close.T
    separation=(min_distance+gap)[fi,ai,bi]
    # Test all possible pressure points on the palm, finger bases and webbing
    # around the glass edge. The pressure cushion is verified again in Blender.
    active=(points[...,1].abs()<8.76)&(points[...,0].abs()<73.)&(points[...,2].abs()<107.)
    choose=active.nonzero()
    fa,ja,ia=choose.T
    near=points[fa,ja,ia]-center[fa,ja]
    # The area between control knots rounds off after Catmull-Clark.
    # Keep a little more room for the inside of the webbing where it can
    # straddle an edge even when all the control vertices are clear.
    limit=th.clamp(points[fa,ja,ia,1].abs()-6.524,min=.096,max=.792)
    web=th.clamp((7.4-points[fa,ja,ia,1].abs())*.5,min=0.,max=1.)
    clearance=limit+web*1.832
    clearance[fa<38]=th.clamp(box(points[fa,ja,ia])-.017,min=.071,max=.354)[fa<38]
    marker=t(np.array([[-36.5,-4.,74.85],[36.5,-4.,74.85]]))
    desired=t(take['goal'][:stop])
    weight=take['weight'][:stop].copy()
    valid=((weight>.39)&np.all((take['goal'][:stop]>0)&(take['goal'][:stop]<[405.,720.]),axis=2))
    gate=np.where(valid,1.,.348)
    weight*=gate*np.array([1.227,1.32,1.17,1.23,1.22,1.452,1.631,1.43])
    w=t(weight)
    window=t(smooth(f[:stop],96.,84.))
    pdrop=t(smooth(f[:stop],32.,46.)*smooth(f[:stop],92.,82.))
    thumb=t(smooth(f[:stop],42.,55.)*smooth(f[:stop],79.,73.))
    occlusion=t(smooth(f[:stop],45.,56.)*smooth(f[:stop],81.,73.))
    near_edge=t(1.-smooth(f[:stop],44.,52.))
    fit_delta=t(residual[:stop])
    # Hand spans can relax after losing contact, never bind both wrists
    # together outside the interval observed in the reference.
    slider=th.stack([window*.319+.681*pdrop,occlusion],1)
    # A smooth displacement field in frame space. Slightly tighter temporal
    # support on the fast change of grip, longer as she pauses to read.
    df=t(f[:stop,None]-f[None,:stop])
    r=2.69-1.69*t(smooth(f[:stop],38.,51.)*smooth(f[:stop],88.,76.))
    kernel=th.softmax(-.5*(df/r[:,None])**2,1)
    X=th.zeros((stop,12),requires_grad=True)
    optimizer=th.optim.LBFGS([X],lr=.89,max_iter=23,max_eval=45,history_size=39,line_search_fn='strong_wolfe',
                                 tolerance_grad=.00018,tolerance_change=1.e-7)
    def form():
        u=kernel@X*window[:,None]
        rot=mat(u[:,:3]*t([.178,.184,.158]))
        off=u[:,3:5]*29.
        p=p0*(1.+.0234*u[:,5:6])
        shift=th.cat([p[:,2:3]*off/film[:,2:],off[:,:1]*.0],1)
        Q=rot@Q0;pos=p+shift
        x=u[:,6:].reshape(-1,2,3)*slider[:,:,None]
        shift=th.stack([x[:,:,0]*12.,.0*x[:,:,1],x[:,:,1]*14.],2)
        axis=th.stack([x[:,:,0]*0.,x[:,:,2]*.274,.0*x[:,:,0]],2)
        turn=mat(axis)
        T=center+shift
        c=rotate(turn,(c0-center).unsqueeze(2)).squeeze(2)+T
        tip=rotate(turn,last-center[:,:,None])+T[:,:,None]
        anchors=th.cat([tip[:,0,[4,0,1]],tip[:,1,[0,4]],marker[None].expand(stop,-1,-1),c[:,0:1]],1)
        coords=rotate(Q,anchors)+pos[:,None]
        proj=film[:,None,:2]+film[:,None,2:]*coords[:,:,:2]/coords[:,:,2:]
        delta=proj-desired+fit_delta
        # Short movements should not create discontinuities in the wrists
        # or an abrupt change in perspective when fingers are not observed.
        path=rotate(Q,c)+pos[:,None]
        err=((length(delta)/38.)**2+1.).sqrt()-1.
        image=th.sum(w*err)*2888./stop
        r0=t([6.731,7.891,7.18,4.07,4.01,9.4,5.26,5.26,6.,4.8,4.8,5.])
        bias=mean2(u*r0)+mean2(X*1.23)
        velocity=mean2((u[1:]-u[:-1])*t([19.,22.,20.,12.,12.,10.,12.,11.,13.,10.,11.,14.]))
        stability=mean2(th.diff(u,n=2,dim=0)*23.)+mean2(th.diff(path,n=2,dim=0)*1.13)
        hand=mean2(th.diff(c,n=2,dim=0)*.94)
        # Facing away from the camera or losing contact with both fingers
        # is much more objectionable than a few pixels of optical error.
        facing=relu2(.481-Q[:,2,1]).sum()*6801./stop
        touch=box(tip)
        far=relu2(touch[:,:,0]-9.2)+relu2(touch[:,:,4]-10.3)
        active_grip=th.stack([th.ones_like(window),t(smooth(f[:stop],76.,72.))],1)
        pad=(far*active_grip).sum()/stop*4.9
        # A fingertip remains on the camera-facing side while the thumb is behind.
        lip=relu2(tip[:,:,0,1]+8.)+relu2(8.-tip[:,:,4,1])
        pad+=(lip*active_grip).sum()/stop*21.
        tests=rotate(turn,cores-center[:,:,None])+T[:,:,None]
        dif=tests[fi,0,ai]-tests[fi,1,bi]
        near2=th.bmm(turn[fa,ja],near.unsqueeze(2)).squeeze(2)+T[fa,ja]
        crossing=relu2(separation-length(dif)).sum()/stop
        device=relu2(clearance-box(near2)).sum()/stop
        # The right thumb must close around the visible edge before its
        # roll. Merely matching the fingertip's position can leave a tiny
        # line of the shirt visible in projection through the grip.
        side=t([[-36.37,5.67,-74.6],[-36.37,5.67,74.6]])
        edge=rotate(Q,side)+pos[:,None]
        uv=film[:,None,:2]+film[:,None,2:]*edge[:,:,:2]/edge[:,:,2:]
        y=proj[:,0,1]+fit_delta[:,0,1]
        frac=(y-uv[:,0,1])/th.clamp(uv[:,1,1]-uv[:,0,1],max=-.1)
        sx=uv[:,0,0]+frac*(uv[:,1,0]-uv[:,0,0])
        touch_edge=th.mean(relu2(sx+2.19-proj[:,0,0]-fit_delta[:,0,0])*near_edge)
        chest=rotate(room[:,:3,:3],path)+room[:,None,:3,3]*1000
        avoid=th.mean(relu2(chest[:,1,1]+195.)*approach)
        loss=14.1*touch_edge+fit_scale*image+bias+friction*(stability+velocity+hand)+facing+pad+184.*crossing+34.7*device+12.*avoid
        return loss,delta,proj,Q,pos,turn,c,th.stack([image,bias,velocity,stability,hand,pad,crossing,device])
    def closure():
        optimizer.zero_grad()
        loss=form()[0]
        loss.backward()
        return loss
    print('CONTACT PAIRS',len(choose),len(close),'frames',stop,flush=True)
    for j in range(6):
        optimizer.step(closure)
        with th.no_grad():
            loss,delta,proj,Q,pos,turn,c,terms=form()
            print('stage',j,round(float(loss),2),terms.numpy().round(2),'residual',measure(delta,valid),
                    'turn',measure(delta,valid&((f[:stop,None]>=58)&(f[:stop,None]<=77))),flush=True)
    phone=take['phone'].copy()
    wrists=take['wrist'].copy()
    phone[:stop]=(th.linalg.inv(cam)@pack(Q,pos)).numpy()
    wrists[:stop]=phone[:stop,None]@pack(turn@R0,c).numpy()
    screen=take['screen'].copy()
    screen[:stop]=proj.numpy()
    np.savez_compressed(path,phone=phone,wrist=wrists,screen=screen,sha=d['sha'],source=SOURCE_SHA,
        goal=take['goal'],weight=take['weight'],conf=take['conf'],params=X.detach().numpy(),settings=[fit_scale,friction],
        basis=sha(OUT/'transfer_move5.npz'),geometry=sha(OUT/key),method=sha(__file__))
if __name__=='__main__':refine(sys.argv[1],*[float(a) for a in sys.argv[2:]])
