"""Refit knitwear and wrist transforms in 3-D using measured screen-space anchors."""
from cvplayer import *
from anatomy import Skeleton
def adjust(s,d,world,rot,at,goal):
    # Camera-space rotation about a point at object depth keeps a closed grip
    # intact when the actor turns the phone. The same rigid transform is
    # applied to the device, all fingertips, and both palms.
    c=d['camera'];l=d['film']
    center=transform(c,at[:,None])[:,0]
    m=np.repeat(np.eye(4)[None],len(rot),0)
    co=np.cos(rot);si=np.sin(rot)
    m[:,0,0]=co;m[:,0,1]=-si;m[:,1,0]=si;m[:,1,1]=co
    tgt=center.copy()
    tgt[:,:2]=(goal-l[:,:2])*center[:,2:]/l[:,2:]
    m[:,:3,3]=tgt-(m[:,:3,:3]@center[:,:,None])[:,:,0]
    return np.linalg.inv(c)@m@c

def screen(d,x):
    v=transform(d['camera'],x[:,None])[:,0]
    return d['film'][:,:2]+v[:,:2]*d['film'][:,2:]/v[:,2:]
def mobile(a,d):
    targets=np.load(DATA/f'wardrobe_{a.n:02d}.npz')['measured']
    N=a.N
    wrists=d['hands']
    f=a.age
    original=wrists[:,0]
    if a.n==35:
        edition=getattr(a,'edition','')
        fit={'griefH':'move5','griefI':'polish1','griefJ':'polish2','griefK':'polish3'}.get(edition,'polish4')
        change=np.load(DATA/f'transfer_{fit}.npz')
        assert str(change['sha'])==str(d['sha'])
        d['posed']=change['wrist']
        M=change['phone']@np.linalg.inv(d['phone'])
    elif a.n==22:
        take=np.load(DATA/'cradle_pivot2.npz')
        assert str(take['sha'])==str(d['sha'])
        d['case_grip']=take['pose']
        d['sculpted']={side:take[side] for side in 'RL'}
        d['origin_controls']=str(take['mesh'])
        M=d['case_grip'][:,0]@np.linalg.inv(d['phone'])
    else:return None
    M[:,3,:]=[0.,0.,0.,1.]
    return M

def arms(a,d):
    root=a.head.parent.parent
    rooti=np.linalg.inv(d['root'])
    f=a.age
    M=mobile(a,d)
    if M is not None:
        phone=next(o for o in root.children if o.name.startswith('Phone |'))
        keypose(phone,rooti@M@d['phone'])
    wrists=d['hands']
    rig=next(o for o in root.children if o.type=='ARMATURE')
    sk=Skeleton.__new__(Skeleton)
    sk.rig=rig;sk.dims={'arm':(.285,.255)};sk.prev={}
    sk.q={k.name:k.bone.matrix_local.to_quaternion() for k in rig.pose.bones}
    # Elbow poles are recovered from the skinning transforms, including hand
    # poses where one arm disappears below the camera gate.
    def recover(s):
        A=rig.pose.bones[sk.name('arm',s,0)]
        B=rig.pose.bones[sk.name('arm',s,1)]
        aa=np.array(A.head[:]);bb=np.array(B.head[:])
        L=.285
        elbow=bb+(np.array(B.tail[:])-bb)*L/.255
        return aa,elbow
    poses=[]
    for frame in range(a.N):
        a.s.frame_set(frame+1)
        poses.append([recover(s) for s in (-1,1)])
    poses=np.array(poses)
    a.s.frame_set(1)
    fit=[]
    for j,s in enumerate((-1,1)):
        name=('R' if s<0 else 'L')
        wrist=next(q for q in root.children if q.name.startswith(name+' • wrist'))
        g=wrists[:,j].copy()
        if a.n==7:
            gesture=np.load(DATA/'clench_c3.npz')
            assert str(gesture['sha'])==str(d['sha'])
            g=gesture['hands'][:,j].copy()
        elif a.n==35:g=d['posed'][:,j]
        elif a.n==22:g=d['case_grip'][:,1+j].copy()
        elif M is not None:g=M@g
        b=rooti@g
        keypose(wrist,b)
        collar=sorted([ch for ch in root.children if ch.name.startswith('Cuff follows forearm')],key=lambda o:o.name)
        extension=[]
        for k in range(a.N):
            p,el=poses[k,j]
            pos=V(b[k,:3,3])
            pole=V(el-p)
            if a.n==22:
                from closet_fleece import elbow
                p,pin=elbow(d,p,el,pos,s,k)
                e,stretch=sk.pose(k+1,'arm',s,p,pos,pole,pin)
                q=(e-V(p)).rotation_difference(pos-e)@sk.prev['arm',s]
                forward=Matrix(b[k]).to_quaternion()@V((0.,-1.,0.))
                if 'cuff' not in d:d['cuff']={-1:[],1:[]}
                d['cuff'][s].append((np.array(pos),np.array(q.to_matrix()),np.array(forward),(pos-e).length/.255))
            else:e,stretch=sk.pose(k+1,'arm',s,p,pos,pole)
            extension.append(stretch)
            if len(collar)==2:
                v=unit(pos-e)
                quat=Matrix(b[k]).to_quaternion()
                q=(quat@V((0,-1,0))).rotation_difference(v)@quat
                put(collar[j],k+1,pos-v*.00066,q)
        print('arm fit',a.n,name,'stretch',round(max(extension),4),flush=True)
        fit.append(g)
    d['now']=np.stack(fit,1)
    if 'phone' in d:d['device']=M@d['phone']
    a.s.frame_set(1)

def fit_costume(a):
    if a.n not in (7,22,35):return
    records=DATA/f'cloth_{a.n:02d}_{a.input}.npz'
    with np.load(records,allow_pickle=False) as f:d={k:f[k] for k in f.files}
    assert str(d['sha'])==str(a.data['sha'])
    arms(a,d)
    from dexterity import tailor
    tailor(a,d)
    from heather import dress
    dress(a,d)
