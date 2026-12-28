"""Fit the spread of the gloved fingers before the controller is picked up.

Points are measured in the frame. The animation is applied in the local space
of the rigid case. The contact and lift are retained from pad17 after closing.
"""
from rubber_grip import *

def align(p,q):
    unit_p,unit_q=unit(p),unit(q)
    n=np.cross(unit_p,unit_q)
    theta=np.arctan2(np.linalg.norm(n,axis=-1),(unit_p*unit_q).sum(-1))
    return unit(n)*theta[:,None]

def ray(a,xy):
    h=(xy-[540,960])/[540,-960]
    c=np.linalg.inv(a[:,[0,1,3],:3])
    return unit(np.einsum('fij,fj->fi',c,np.c_[h,np.ones(len(xy))]))
def offset(a,p,delta):
    xy=project(a,p[:,None,:]*.001)[:,0]
    a0=ray(a,xy)
    a1=ray(a,xy+delta)
    m=a[:,[0,1,3]]
    camera=np.linalg.solve(m[:,:,:3],-m[:,:,3:])[:,:,0]*1000.
    depth=np.linalg.norm(p-camera,axis=1,keepdims=True)
    return depth*(a1-a0)


def transfer(plate,x,weights):
    uv=project(plate,x*.001)
    fp=x[:,-12:].mean(1)
    ctr=uv[:,-12:].mean(1)
    tip=np.stack((ctr[:,0],uv[:,:,1].max(1)),axis=1)
    mask=np.isfinite(weights[:,0])
    observed=np.flatnonzero(mask)
    delta=(weights[mask,:2]-tip[observed])
    def filter_curve(d):
        z=np.column_stack([np.interp(np.arange(len(fp)),observed,w) for w in d.T])
        return gaussian_filter1d(z,1.82,axis=0)
    return fp,tip,filter_curve(delta)

def grip(seed,name,th,fore,bulge,pitch,flex,roll=.0,web=.0,draw=.0,spread_px=.0,brake=.0,loft=.0,outward=.0):
    base=CAST/f'glove_{seed}.npz'
    z=dict(np.load(base))
    out=CAST/f'glove_{name}.npz'
    if not name.isalnum() or out.exists():raise ValueError(name)
    original=np.load(CAST/'controller_chemE.npz')
    m=np.load(CAST/'controller_pose_lift2.npz')['matrix']
    ref=CAST/'splay_reference.npz'
    d=np.load(ref)
    assert str(d['source'])==SOURCE_SHA
    A=original['projection']@m
    frames=original['frames']
    rel=np.linalg.inv(frames[:,0])@frames[:,1]
    w=z['wrist_change'][:,None]
    q=(world(rel,z['hand'])+w)*1000.
    f=np.arange(1.,121.)
    zone=original['zone']
    # A localized shift of the radial part of the palm lets the base of the
    # thumb move into opposition without lengthening the distal phalanx.
    all_ids=np.where(zone==5)[0]
    row=(all_ids//36-7.)
    az=(all_ids%36-16.)
    R=np.hypot(row/2.51,az/2.38)
    fall=cyc(R,2.87,.82)*cyc(row,-6.,-3.21)
    zero=q.copy()
    for k,j,gain in [(4,0,th),(0,1,fore)]:
        scan=d['readings'][:,j]
        ids=np.flatnonzero(zone==k)
        dig=zero[:,ids]
        base0=dig[:,:12].mean(1)
        tip,p0,change=transfer(A,dig,scan)
        mv=np.zeros_like(tip)
        if k==4:
            dx=(bulge+cyc(f,29.,44.)*25.7)
            dy=pitch+np.clip(change[:,1]*.718,-3.,20.)-4.9*cyc(f,30.,43.)
            gate=cyc(f,55.,39.)
            mv=offset(A,base0,np.c_[dx,dy]*gate[:,None])
            q[:,all_ids]+=fall[None,:,None]*mv[:,None]
            change[:,0]+=cyc(f,30.,45.)*47.
            change[:,1]-=cyc(f,32.,45.)*4.
            active=cyc(f,55.,40.)
        else:
            active=cyc(f,52.,39.) if not web else cyc(f,55.,38.6)
            change[:,0]+=cyc(f,23.,37.)*spread_px
        # Pick a point on the sight line at the original reach. If the
        # projection misses the sphere, use its closest point and restore
        # length. The side of the sphere is chosen by the original pose.
        new_base=base0+mv
        reach=tip-base0
        L=np.linalg.norm(reach,axis=1,keepdims=True)
        xy=project(A,tip[:,None]*.001)[:,0]+change*active[:,None]
        a0=ray(A,xy)
        camera=np.linalg.solve(A[:,[0,1,3],:3],-A[:,[0,1,3],3:])[:,:,0]*1000.
        delta=camera-new_base
        near=delta-a0*(delta*a0).sum(1,keepdims=True)
        raw=L**2-(near**2).sum(1,keepdims=True)
        arc=np.sqrt(.5*(raw+np.sqrt(raw**2+148.**2)))
        if k==0:
            direction=-1.
            arc=np.minimum(arc,47.+draw)
        else:
            direction=-1.
            arc=np.minimum(arc,37.)
        target=unit(near+a0*arc*direction)*L
        rotation=align(reach,target)
        limit=.463 if k==4 else .764+.0185*draw
        rotation=unit(rotation)*np.minimum(limit,np.linalg.norm(rotation,axis=-1,keepdims=True))
        rotation=gaussian_filter1d(rotation,1.57,axis=0)*gain
        rotation*=cyc(f,55.,48.)[:,None]
        if k==0 and brake:
            # The thumb remains on the visible side while the index passes
            # over the front corner and closes down on the opposite side.
            rotation*=cyc(f,brake,37.9)[:,None]
        # Blend at each web, then use the full rotation on the free digits.
        ring=np.arange(len(ids))//12
        s=cyc(ring,-1.8,7.1) if k==4 else cyc(ring,-1.21,8.44)
        km=Rotation.from_rotvec(rotation).as_matrix()
        diff=dig-base0[:,None]
        delta=np.einsum('fij,fkj->fki',km,diff)-diff
        q[:,ids]=dig+delta*s[None,:,None]+mv[:,None]
        if k==4:
            # A second joint turns the tip toward the inside of the palm.
            amount=flex*active
            rc=q[:,ids].reshape(120,-1,12,3)
            mid=rc[:,17].mean(1)
            fold=Rotation.from_rotvec(a0*amount[:,None]).as_matrix()
            dd=q[:,ids]-mid[:,None]
            q[:,ids]+=(np.einsum('fij,fkj->fki',fold,dd)-dd)*cyc(ring,13.,21.)[None,:,None]
        elif roll:
            # Carry the central two digits by a few degrees as the hand opens.
            for n,weight in [(1,.57),(2,.238)]:
                part=np.flatnonzero(zone==n)
                move=Rotation.from_rotvec(rotation*roll*weight).as_matrix()
                dv=zero[:,part]-zero[:,part[:12]].mean(1,keepdims=True)
                q[:,part]+=(np.einsum('fij,fkj->fki',move,dv)-dv)*s[None,:,None]
        if k==0 and web:
            # Fan the other fingers on the outstretched hand. Reduce the
            # spread as they make room for the box during the grasp.
            reach_gate=(.177+.823*cyc(f,21.,38.))*cyc(f,53.,39.)
            for n,scale in [(1,1.),(2,1.114),(3,1.168)]:
                part=np.flatnonzero(zone==n)
                start=zero[:,part[:12]].mean(1)
                tip0=zero[:,part[-12:]].mean(1)
                direction=ray(A,project(A,tip0[:,None]*.001)[:,0])
                change_matrix=Rotation.from_rotvec(direction*(reach_gate*web*scale)[:,None]).as_matrix()
                v=q[:,part]-start[:,None]
                q[:,part]+=(np.einsum('fij,fkj->fki',change_matrix,v)-v)*s[None,:,None]
        if k==0 and brake:
            v=cyc(f,36.67,brake-4.27)*cyc(f,brake+2.47,brake-2.67)
            lift=v[:,None]*np.array([-outward,-.143*loft,loft])
            for n,weight in ((0,1.),(1,.63),(2,.41),(3,.26)):
                part=np.flatnonzero(zone==n)
                q[:,part]+=lift[:,None]*cyc(ring,.24,29.)[None,:,None]*weight
        fitted,px,err=transfer(A,q[:,ids],scan)
        good=np.flatnonzero(np.isfinite(scan[:,0]))
        print('digit',k,'observed',len(good),'pre/post median, p95 px',
              [np.percentile(np.linalg.norm(scan[good,:2]-r[good],axis=1),[50,95]).round(2).tolist() for r in [p0,px]])
        start=q[:,ids[:12]].mean(1)
        print('span change mm',np.max(np.abs(np.linalg.norm(fitted-start,axis=-1)-L[:,0])).round(1),
              'rot',np.rad2deg(np.linalg.norm(rotation[::10],axis=-1)).round(1))
    B=original['table']@m;I=np.linalg.inv(B)
    for _ in range(3):
        block(q,[-.17,0.,1.],[38.705,67.5,15.5],.812)
        block(q,[0.,0.,-14.],[36.,63.,3.],.739)
        block(q,[0.,-22.,17.],[33.5,36.,2.],.833)
        block(q,[0.,-27.,21.],[21.,21.,2.],.826)
        capsule(q)
        temp=world(B,q*.001)*1000.
        block(temp,[.0,.0,.0],original['size']*1000.,.685)
        q=world(I,temp*.001)*1000.
    new=world(np.linalg.inv(rel),q*.001-w)
    z['hand'][:54]=new[:54]
    assert np.isfinite(z['hand']).all()
    z.update(before_flex=sha(base),spreading=[th,fore,bulge,pitch,flex,roll,web,draw,spread_px,brake,loft,outward],markers=sha(ref),version=name)
    np.savez_compressed(out,**z)
if __name__=='__main__':grip(sys.argv[1],sys.argv[2],*map(float,sys.argv[3:]))
