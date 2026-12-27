"""OpenCV face reconstruction for the CGI negative.

1. Solve a constrained 6-DoF metric camera from the observed feature tracks.
2. Estimate relief from multiple frames and preserve skull thickness in profile.
3. Solve the nonrigid part in head coordinates. Keep the inner lip, lid and jaw
   margins independent so a blink is a deformation, not a colour change.
"""
from cv_features import *
from scipy.spatial.transform import Rotation as R
from scipy.sparse import csr_matrix
from scipy.ndimage import gaussian_filter1d

LOOPS=[k for up,dn in EYES for k in up+dn]
FLEX=LOOPS+TOP+BOTTOM+BROWS[0]+BROWS[1]
KNOTS=[6,1,98,327,33,133,263,362,152,13,14,61,291,105,334,70,300,107,336,168]
SKIN={
 4:[10,37,90],7:[9,63,111],8:[44],9:[19,50,109],11:[9],13:[24,62,110],16:[3],18:[9,29],
 19:[7,81],22:[6,68,92,118],24:[6,52],25:[8,45],26:[23,98],28:[2,84],29:[6,119],30:[6,64,111],31:[7,51,109],
 32:[6,108],33:[17,78],34:[9,59,117],35:[8,75,116]}
def frames(n,tag=None):
    fn=OUT/f'view_{n:02d}_{tag}.npz' if tag else next(OUT.glob(f'view_{n:02d}_*.npz'))
    p=np.load(fn)
    h=p['trans']
    center=p['center'] if 'center' in p else np.tile([540,960],(len(h),1))
    return p,h,p['lens'],center
def apply(H,v):
    return np.einsum('nij,nkj->nki',H[:,:3,:3],v)+H[:,None,:3,3]
def project(H,v,lens,c):
    x=apply(H,v)
    return x[:,:,:2]*lens[:,None,None]/x[:,:,2:]+c[:,None]
def rays(uv,z,lens,c):
    return np.concatenate([(uv-c[:,None])*z[:,:,None]/lens[:,None,None],z[:,:,None]],-1)
def film_pose(raw,T,uv,lens,c,basis,used,shot):
    # Lens, camera tilt and the actor's metric rig establish scale. PnP works in
    # metres in camera coordinates, starting at the principal ray of her face.
    Y=apply(T,raw)
    focus=[6,168,197,195,5,1,98,327,33,133,263,362,117,346,50,280,152,199,134,363,103,332,127,356,105,334,21,251,70,300,454,234,64,294]
    if shot in MASKED:
        focus=[6,168,33,133,263,362,117,346,50,280,134,363,103,332,127,356,105,334,21,251,70,300,454,234,107,336,104,333]
    if shot==28:focus=[6,168,1,98,327,50,280,152,199,127,356,454,234,64,294,13,14,61,291,10]
    values=[]
    for j,(xy,ctr,fl) in enumerate(zip(uv,c,lens)):
        k=np.array([[fl,0.,ctr[0]],[0.,fl,ctr[1]],[0.,0.,1.]])
        xyz=Y[j,focus].copy()
        anchor=Y[j,[33,263,168,1]].mean(0)
        m=np.ascontiguousarray(xy[focus,:2])
        if not used[j] or np.min(xyz[:,2])<.01:
            values.append(np.zeros(6));continue
        xyz-=anchor
        vec=np.zeros(3)
        center=anchor.copy()
        ok,r,t=cv.solvePnP(xyz,m,k,None,vec.copy(),center.copy(),True,flags=cv.SOLVEPNP_ITERATIVE)
        # The optical-axis shift is regularised most. Unreliable foreshortening
        # must not lengthen the neck or move the head through its collar.
        span=norm(xy[33]-xy[263])
        size=anchor[2]/fl
        weight=np.array([.136,.15,.054,.011,.012,.061])
        x=np.r_[r.ravel(),t.ravel()-center] if ok else np.zeros(6)
        x=np.clip(x,-weight*1.44,weight*1.44)
        for i in range(7):
            q,J=cv.projectPoints(xyz,x[:3],x[3:]+center,k,None)
            err=(m-q[:,0]).reshape(-1)
            B=J[:,:6].copy()
            a=(1.+(err/(.050*span+1.1))**2)**-.73
            D=(.069*span/weight)**2
            step=np.linalg.solve((B.T*a)@B+np.diag(D),(B.T*a)@err-D*x)
            x+=step
            x=np.clip(x,-weight*1.84,weight*1.84)
            if norm(step)<1e-6:break
        values.append(x)
    A=sm(np.array(values),1.16)
    gain={22:.94,7:.813,28:.43,19:.72,35:.9,30:.861,34:.948,29:.82}.get(shot,.821)
    A[:,:3]*=gain
    A[:,3:5]*=.92 if shot not in (28,29) else .325 if shot==28 else .657
    A[:,5]*=.723
    pivot=Y[:,[33,263,168,1]].mean(1)
    d=np.tile(np.eye(4),(len(T),1,1))
    d[:,:3,:3]=R.from_rotvec(A[:,:3]).as_matrix()
    d[:,:3,3]=pivot+A[:,3:]-np.einsum('nij,nj->ni',d[:,:3,:3],pivot)
    return d@T,A

def neighbours():
    triangles=np.array(jget(SOURCE/'faces.json')['faces'])
    src,dst=np.vstack([triangles[:,[0,1]],triangles[:,[1,2]],triangles[:,[2,0]]]).T
    w=csr_matrix((np.ones(len(src)),(src,dst)),shape=(468,468))
    w=w+w.T
    return (w.multiply(1./w.sum(1))).tocsr()
def diffuse(W,dx):
    a=dx.transpose(1,0,2)
    return (W@a.reshape(len(a),-1)).reshape(a.shape).transpose(1,0,2)
def constrain_mouth(uv,n):
    p=uv.copy()
    for slots,k in [((TOP,BOTTOM),0),*[(e,i+1) for i,e in enumerate(EYES)]]:
        top,bot=slots
        side=1 if k!=2 else -1
        u=side*(p[:,top[-1]]-p[:,top[0]])
        w=norm(u)
        v=np.stack([-u[:,1],u[:,0]],axis=1)/np.maximum(.0001,w[:,None])
        gap=np.sum((p[:,bot]-p[:,top])*v[:,None],axis=2)
        t=np.linspace(0.,np.pi,len(top))
        main=gap[:,len(t)//2]/np.maximum(w,.01)
        # At the canthi and commissures the two loops remain welded.
        if k:
            fac=1.012 if n in MASKED else 1.057
            minimum=.0031
            if n==22:
                fac=1.005-.892*smooth(np.arange(len(p)),99,107)
        else:
            fac=1.
            minimum=.008
            if n==22:
                fac=np.where(main>.061,.938,.523)
            if n in (7,4,9):minimum=.01
        delta=np.maximum(minimum*w[:,None]*np.sin(t),gap*np.asarray(fac).reshape(-1,1))-gap
        co=delta[:,:,None]*v[:,None]
        p[:,top]-=.547*co;p[:,bot]+=.453*co
    return p

def sculpt(n,info,src,uv,depth):
    p,T,lens,c=info
    used=src['used'].copy()
    basis=p['basis'][:468].astype(float)
    raw=p['mesh'][:,:468].astype(float)
    H,A=film_pose(raw,T,uv,lens,c,basis,used,n)
    xyz=apply(H,raw)
    back=project(T,raw,lens,c)
    width=norm(uv[:,33]-uv[:,263])
    target=constrain_mouth(uv,n)
    # Infer a common surface depth from the track after removing camera motion.
    sc=xyz[:,[33,263,6],2].mean(1)/lens
    dep=depth[:,:468]-depth[:,[33,263,6]].mean(1)[:,None]
    dep=dep*sc[:,None]
    own=xyz[:,:,2]-xyz[:,[33,263,6],2].mean(1)[:,None]
    nominal=norm(raw[:,33]-raw[:,263])
    d=np.clip(dep-own,-.015,.015)
    keep=np.ones(len(basis));keep[EDGE]=.16
    # Construct the convex slope of the nose, cheek bone and eye sockets from
    # the measured identity, then retain only slowly varying depth corrections.
    fine=keep[None]*sm(d,3.181)*.338
    fine[:,LOOPS]*=.73
    if n in MASKED:fine*=.437
    rec=apply(np.linalg.inv(H),rays(target[:,:468],xyz[:,:,2]+fine,lens,c))
    disp=rec-raw
    x,y,z=basis.T
    # Taper side-on and occluded vertices into the cranium. Negative facial Y
    # is the front in model space. Camera Z grows away from the lens.
    q=H[:,:3,:3]
    normal=np.column_stack([x/.063,-np.ones_like(x),.663*(z-.037)/.077])
    normal[:,1]*=smooth(-y,-.007,.072)
    vis=-np.einsum('ni,ki->nk',q[:,2,:],normal)
    vis/=np.maximum(.1,norm(q[:,2,:])[:,None])
    conf=(.218+.78*smooth(vis,-.08,.504))
    w=np.ones(468)
    w[EDGE]=.622;w*=1-.332*smooth(z,.066,.096)
    if n in MASKED:
        w*=smooth(z,.014,.045)
        w[EDGE]*=.31
    if n==28:
        w*=1-.696*smooth(z,.012,.039)
    if n in (7,9,11,18):w[EDGE]*=.822
    conf*=w
    conf[:,FLEX]=.988
    if n in MASKED:conf[:,TOP+BOTTOM]=.014
    if n==28:conf[:,LOOPS+BROWS[0]+BROWS[1]]=.213
    attenuation=np.minimum(1.,.0197/np.maximum(norm(disp),1e-7))
    if n in (30,34,35,31,32,33):attenuation=np.minimum(1.,.0235/np.maximum(norm(disp),1e-7))
    lim=disp*(conf*attenuation)[:,:,None]
    field=lim.copy()
    W=neighbours()
    lam=np.ones((1,468,1))*.333
    lam[:,FLEX]=.114
    lam[:,EDGE]=.717
    lam[:,[1,4,5,6,98,327,152,61,291]]= .14
    for i in range(4):
        field=lim*(1.-lam)+lam*diffuse(W,field)
    field=sm(field,.712)
    # Blend the identity displacement across frames while retaining eyelid
    # velocity. Only observed frames contribute to a learned facial identity.
    gain=np.maximum(.224,np.minimum(1.,sm(used.astype(float),1.732)))
    if not used.all():
        t=np.flatnonzero(used)
        gain*=smooth(np.arange(len(gain)),min(0,t.min()-3),t.min()+2) if t.min()>2 else 1.
        gain*=smooth(np.arange(len(gain)),min(len(gain),t.max()+4),t.max()) if t.max()+1<len(gain) else 1.
    gain*=.91 if n in (8,11,16,18,31,32) else 1.
    new=raw+field*gain[:,None,None]
    h=np.linalg.inv(T)@H
    corrected=project(H,new,lens,c)
    err0=norm(back[:,:468]-uv[:,:468])
    err1=norm(corrected[:,:468]-uv[:,:468])
    crop=KNOTS if n not in MASKED else [33,133,263,362,105,334,70,300,107,336,168]
    a=err0[used][:,crop];b=err1[used][:,crop]
    print('ALIGN',n,used.sum(),'initial',np.percentile(a,[50,95]).round(2),'new',np.percentile(b,[50,95]).round(2),'p95 motion/mm',np.round(np.percentile(norm(field)*1000,95),2),'angle',np.round(np.percentile(abs(np.degrees(A[:,:3])),95,axis=0),1),flush=True)
    return dict(uv=uv,xyz=new,trans=h,view=H,film=T,old=raw,oldproj=back,newproj=corrected,lens=lens,center=c,
             valid=used,knots=crop,conf=conf,iris=src['iris'],base=p['basis'],tag=p['code'],sha=p['uid'],opencvd=cv.__version__)
def main(n,tag=None):
    src=np.load(OUT/f'lucas_{n:02d}.npz')
    data=sculpt(n,frames(n,tag),src,src['uv'],src['depth'])
    variant=('_'+tag) if tag else ''
    np.savez_compressed(OUT/f'wrap_{n:02d}{variant}.npz',**data)
if __name__=='__main__':
    for spec in sys.argv[1:]:
        shot,_,edition=spec.partition(':')
        main(int(shot),edition or None)
