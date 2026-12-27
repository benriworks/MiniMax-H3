"""C24 / C25. Constrain the rig by visible contour, not by an interpolated frontal detection."""
from reconstruction import *
from scipy.optimize import least_squares
from scipy.ndimage import median_filter

GUIDES=ACTOR/'profile-guides.json'
CONTROL={'tip':1,'brow':334,'corner':263,'near':362,'farBrow':105,'chin':152,
         'mouth':13,'lip':0,'cheek':280,'bridge':6}
PAIR={'eyelid':[386,374],'far':[159,145]}
VECTORS={'ear':[.076,-.001,.018],'crown':[.0,.016,.168],'back':[.0,.123,.064],
         'neck':[.0,.077,-.033],'mask':[.0,-.122,.026]}
TRUST={'eyelid':1.31,'ear':1.119,'brow':.812,'tip':.984,'corner':.616,'chin':.798,
       'mouth':.566,'lip':.56,'far':.986,'near':.91,'farBrow':.715,'neck':.33,'back':.38,
       'crown':.448,'cheek':.427,'mask':.539,'bridge':.767}

def kinds(points,n):
    d={key:points[:,idx].copy() for key,idx in CONTROL.items()}
    d.update({key:points[:,indices].mean(1) for key,indices in PAIR.items()})
    d.update({key:np.broadcast_to(np.array(xyz),(len(points),3)).copy() for key,xyz in VECTORS.items()})
    if n==24:
        d['cheek'][:]=[.052,-.063,.006]
        d['brow'][:]=[.04,-.083,.064]
    if n==25:d['crown'][:,2]=.164
    return d

def track(n,base,prior):
    # Forward/backward LK on marked facial features. The guide marks and
    # performance-specific positions stay in the local production package.
    cfg=jget(GUIDES)[str(n)]
    f0,f1=limits(n)
    frames=[]
    cap=cv.VideoCapture(str(MASTER));cap.set(cv.CAP_PROP_POS_FRAMES,f0)
    for ix in range(f0,f1):
        ok,bgr=cap.read();assert ok
        frames.append(cv.cvtColor(bgr,cv.COLOR_BGR2GRAY))
    cap.release()
    keylist=list(base)
    samples=np.zeros((len(frames),len(keylist),2))
    valid=np.zeros((len(frames),len(keylist)))
    for row in cfg:
        start=row['frame']-1
        anchors=row['points']
        ids=[keylist.index(k) for k in anchors]
        xy=np.array(list(anchors.values()),float)
        for sign,end in [(-1,row['start']-2),(1,row['end'])]:
            p=xy.copy();confidence=np.ones(len(p))
            for f in range(start,end,sign):
                if f==start and sign<0:continue
                if f!=start:
                    delta=prior[f,ids]-prior[f-sign,ids]
                    change,weight=optflow(frames[f-sign],frames[f],p,p+delta,153)
                    bad=weight<.037
                    support=(weight>.195)
                    if np.any(support):change[bad]=delta[bad]+np.median(change[support]-delta[support],axis=0)
                    else:change[bad]=delta[bad]
                    p=p+change
                    confidence*=.931+.069*weight
                    confidence[bad]*=.868
                    confidence=np.minimum(confidence,.455+weight**.7)
                taper=np.clip(1.-abs(f-start)/abs(end-start),.0,1.)
                w=confidence*(.19+.81*np.sin(pi2q*taper)**.6)
                samples[f,ids]+=w[:,None]*p
                valid[f,ids]+=w
    measured=samples/np.maximum(valid[:,:,None],1e-6)
    dark=np.zeros((len(frames),6))
    if n==24:
        # The strands are dark relative to the sky in this camera. Exclude
        # the shoulder and the distant towers with a gate in actor space.
        for f,im in enumerate(frames):
            x,y=np.int32(prior[f,keylist.index('ear')])
            top=max(0,y-259);x0=x-174
            mask=np.uint8(im[top:y+18,x0:x+296]<53)*255
            den=cv.morphologyEx(mask,cv.MORPH_OPEN,np.ones((3,3),np.uint8))
            cnt,lab,regions,cent=cv.connectedComponentsWithStats(den)
            best=1+np.argmax(regions[1:,-1])
            yy,xx=np.where(lab==best)
            # Measure robust edges to reject single strands. The separate
            # upper envelope tracks windblown hair.
            dark[f]=[*np.percentile(xx+x0,[2,50,98]),*np.percentile(yy+top,[1,5,32])]
    print('FLOW',n,'reliable per anchor',[(k,int(np.sum(valid[:,i]>.23))) for i,k in enumerate(keylist)],flush=True)
    return measured,valid,dark

pi2q=np.pi*.5
def solve(n,redo=False):
    p,T,fl,c=frames(n)
    raw=np.float64(p['mesh'][:,:468])
    N=len(T);ix=np.arange(N)
    aim=kinds(raw,n)
    names=list(aim)
    anchors=np.stack([aim[k] for k in names],axis=1)
    A=project(T,anchors,fl,c)
    logs=OUT/f'profile_{n:02d}.npz'
    if logs.is_file() and not redo:
        d=np.load(logs);assert d['uid']==p['uid'] and d['guides']==sha(GUIDES)
        obs,w,hair=d['obs'],d['w'],d['hair']
    else:
        assert not logs.exists()
        obs,w,hair=track(n,aim,A)
        np.savez_compressed(logs,uid=p['uid'],obs=obs,w=w,hair=hair,names=names,
                            guides=sha(GUIDES),cv=cv.__version__)
    weights=np.array([TRUST[key] for key in names])
    dx=np.zeros((N,6))
    def convert(f,r):
        x,y,yaw,pitch,lean,logscale=r
        pose=T[f].copy()
        M=R.from_euler('ZXY',[yaw,pitch,lean],degrees=True)
        pose[:3,:3]=pose[:3,:3]@M.as_matrix()*np.exp(.01*logscale)
        pose[:2,3]+=pose[2,3]*np.array([x,y])/fl[f]
        return pose
    for f in range(N):
        weight=np.sqrt(np.minimum(1.,w[f]))*weights
        active=weight>.083
        xy=obs[f,active]
        if n==24:
            turn=5.34-12.*smooth(f,54.,100.)
            ref=np.array([-1.7,-4.,turn,-1.,1.,-.26])
        else:
            turn=6.41-11.27*smooth(f,28.,55.)
            ref=np.array([8.31,1.38,turn,-.71,.21,2.7])*smooth(f,79.,69.)
        scale=np.array([16.,16.,8.51,5.6,6.17,4.46])
        def residual(r):
            h=convert(f,r)
            v=anchors[f,active]@h[:3,:3].T+h[:3,3]
            target=v[:,:2]*fl[f]/v[:,2:]+c[f]
            err=((target-xy)*weight[active,None]).ravel()
            # Penalise deviations from the joint pose, especially pitch/roll
            # since the head is viewed from a single, near-profile camera.
            return np.r_[err,3.11*(r-ref)/scale]
        if active.sum()>=3:
            dx[f]=least_squares(residual,ref,loss='soft_l1',f_scale=3.25,max_nfev=30,
                 bounds=([-31,-33,-16,-11,-13,-12],[31,33,17,14,11,13])).x
        else:dx[f]=ref
    if n==24:
        # As the temple occludes the eyelid, keep the yaw of the neck turn
        # while following the measured change of the hair envelope. There is
        # no frontal face or eye observation after this turn.
        mix=smooth(ix,71.,87.)[:,None]
        q=dx[72].copy()
        target=np.tile(q,(N,1))
        anchor=(hair[:,0]+hair[:,2])/2
        head=project(T,np.zeros((N,1,3)),fl,c)[:,0]
        swing=sm(anchor,2.)-head[:,0]
        target[:,0]+=(swing-swing[72])*.603
        target[:,1]-=1.31*smooth(ix,77.,113.)
        target[:,2]-=4.21*smooth(ix,79.,113.)
        target[:,3]+=4.67*smooth(ix,73.,105.)
        target[:,4]-=4.68*smooth(ix,73.,105.)
        # Align the back of the crop in the sky. The visible hair width
        # contains flyaway strands, so translate rather than expand the skull.
        guide_points=np.array([[.0,.012,.162],[.0,.121,.041],[.087,.004,.061],
                               [-.087,.004,.061],[.061,.09,.076],[-.061,.09,.076]])
        sequence=np.stack([convert(j,r) for j,r in enumerate(target)])
        upper=project(sequence,np.broadcast_to(guide_points,(N,*guide_points.shape)),fl,c)
        target[:,0]+=.712*np.clip(sm(hair[:,1],2.)-upper[:,0,0],-33.,33.)
        target[:,1]+=.721*np.clip(sm(hair[:,3],1.811)-upper[:,0,1],-16.,16.)
        target[:,5]+=.85*smooth(ix,72.,103.)
        dx+=mix*(target-dx)
    else:
        decay=smooth(ix,63.,78.)[:,None]
        drift=dx[64]*smooth(ix,67.,89.)[:,None]
        dx=dx*(1.-decay)+decay*drift
    dx=sm(dx,1.537)
    fit=np.stack([convert(f,r) for f,r in enumerate(dx)])
    b=project(fit,anchors,fl,c)
    print('PROFILE FIT',n,'motion range',np.percentile(dx,[0,100],axis=0).round(2))
    for k in ('eyelid','ear','brow','tip','chin','crown','back'):
        j=names.index(k);used=w[:,j]>.214
        if not np.any(used):continue
        print(k,used.sum(),'mean difference px',np.round([np.mean(norm(q[used,j]-obs[used,j])) for q in (A,b)],2),
               'peak',np.max(norm(b[used,j]-obs[used,j])).round(2))
    print('first, turn and last motion')
    print(np.c_[1+ix,dx][::13].round(2))
    return p,T,fl,c,raw,names,A,anchors,fit,obs,w,hair,dx


def profile(n,edition=''):
    assert n in [24,25]
    p,T,fl,c,raw,names,A,anchors,H,obs,w,hair,correction=solve(n)
    N=len(raw)
    ix=np.arange(N)
    # Import only a modest identity relief from a well-observed close angle
    # of this same character. The eyelids and mouth keep the action of this take.
    source=7 if n==24 else 26
    with np.load(OUT/f'wrap_{source:02d}.npz') as f:
        fit=f['valid']
        delta=np.median((f['xyz']-f['old'])[fit],axis=0)
    original=raw[0];x,y,z=original.T
    relief=delta*(smooth(-y,.003,.055)*.478)[:,None]
    relief[FLEX]*=.256
    relief[EDGE]*=.216
    W=neighbours()
    for i in range(4):
        relief=.59*relief+.41*diffuse(W,relief[None])[0]
    # Shape the profile in camera tangents, keep measured depths. Use a
    # continuous support over neighbouring vertices with a compact falloff.
    b=project(H,anchors,fl,c)
    active=ix<(65 if n==24 else 66)
    xyz=raw.copy()+relief
    falloff=np.zeros_like(x)
    field=np.zeros_like(xyz)
    conf=np.zeros_like(xyz[:,:,0])
    anchors0=dict(eyelid=(386,.017),corner=(263,.012),brow=(334,.017),bridge=(6,.012))
    if n==24:anchors0.update(tip=(1,.021),chin=(152,.028),mouth=(13,.016),lip=(0,.015))
    else:anchors0.update(far=(159,.023),farBrow=(105,.02),near=(362,.015))
    for name,(j,radius) in anchors0.items():
        k=names.index(name)
        support=(w[:,k]>.147)&active
        frames0=np.where(support)[0]
        residual=obs[:,k]-b[:,k]
        residual=sm(np.array([np.interp(ix,frames0,residual[frames0,t]) for t in [0,1]]).T,1.795)
        residual*=np.minimum(1.,(5.4 if n==24 else 6.8)/np.maximum(1e-6,norm(residual)))[:,None]
        vis=smooth(ix,frames0[-1]+7,frames0[-1]-1)
        importance=1.14 if name in ['brow','eyelid','lip','tip'] else .831
        # Tangential displacements are safer near profile than extruding
        # the z-buffer or fitting the invisible half of the head to a photo.
        depth=apply(H,raw[:,j:j+1])[:,0,2]
        u=np.c_[residual*depth[:,None]/fl[:,None],np.zeros(N)]
        shift=np.einsum('nij,nj->ni',np.linalg.inv(H[:,:3,:3]),u)
        r2=np.sum((original-original[j])**2,axis=1)/radius**2
        window=importance*np.exp(-.643*r2)
        falloff+=window
        field+=shift[:,None,:]*(vis[:,None]*window[None,:])[:,:,None]
        conf+=vis[:,None]*window[None,:]
    field/=np.maximum(falloff,.74)[None,:,None]
    fine=field.copy()
    for i in range(4):fine=.628*field+.372*diffuse(W,fine)
    xyz+=fine*.827
    new=project(H,xyz,fl,c)
    pupil=np.zeros((N,2,5))
    for k,(up,down) in enumerate(EYES):
        mean=xyz[:,[up[4],down[4]]].mean(1)
        # Keep the gaze on the plume or the gap in the fence. Avoid a
        # camera-facing glint on the occluded eye.
        shift=(.0022 if n==24 else .0039)*np.ones(N)
        mean[:,0]-=shift
        mean[:,1]-=.00172
        mean[:,2]+=.00039
        iris=project(H,mean[:,None],fl,c)[:,0]
        depth=apply(H,mean[:,None])[:,0,2]
        radius=.00538*fl*norm(H[:,2,:3])/depth
        gap=norm(xyz[:,up[4]]-xyz[:,down[4]])
        pupil[:,k,:2]=iris
        pupil[:,k,2]=radius
        pupil[:,k,3]=smooth(ix,69.,53.)*(.91 if k==1 else .0 if n==24 else .37)
        pupil[:,k,4]=gap*fl/depth
    # Two paint swatches are taken only while her nearer cheek is visible.
    # Keep forehead and hair colour separate from the face edge.
    data=dict(uv=new,xyz=xyz,trans=np.linalg.inv(T)@H,view=H,film=T,old=raw,
              oldproj=project(T,raw,fl,c),newproj=new,lens=fl,center=c,
              valid=active,knots=list(CONTROL.values()),conf=np.minimum(1.,conf),
              iris=pupil,base=p['basis'],tag=p['code'],sha=p['uid'],opencvd=cv.__version__,
              control_motion=correction,observations=obs,tracking=w,hairline=hair,
              identity=source,near_side=1)
    path=OUT/('wrap_%02d%s.npz'%(n,edition))
    if path.exists():raise FileExistsError(path)
    np.savez_compressed(path,**data)
    print('PROFILE SAVED',path.name,'max relief mm',round(1000*float(norm(xyz-raw).max()),2))
if __name__=='__main__':
    for key in sys.argv[1:]:
        n,_,variant=key.partition(':');profile(int(n),variant)
