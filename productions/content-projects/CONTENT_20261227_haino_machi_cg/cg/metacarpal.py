"""Storage-room close-up. The palm is wider over the knuckles than at the wrist."""
import numpy as np

def sweep(x,a,b):
    v=np.clip((x-a)/(b-a),0.,1.)
    return v*v*(3.-2.*v)
def lift(v,c,w):
    return np.exp(-((v-c)/w)**2)

def carve(points,tags,side,faces=None):
    # offsets are in millimetres in each wrist's moving coordinate frame
    v=points.astype(float)*1000.
    palm=np.flatnonzero(tags==5)
    x,y,z=v[:,palm].transpose(2,0,1).copy()
    d=-y
    up=sweep(z,-2.,11.)
    reveal=sweep(d,4.,57.)
    out=sweep(x*side,7.,40.)
    contour=np.abs(x)/(26.+13.*sweep(d,1.,60.))
    wx=.941+.135*reveal-.061*sweep(d,55.,73.)
    v[:,palm,0]=x*wx
    v[:,palm,1]+=2.17*lift(x*side,38.,11.)*sweep(d,29.,63.)
    v[:,palm,2]+=1.667*reveal*lift(d,53,19)*up*(1.-.514*contour)
    v[:,palm,2]-=1.138*out*lift(d,31,19)
    # The skin between the index metacarpal and thumb is pliable. Keep the
    # hollow behind the thumb without cutting a round hole through its base.
    web=sweep(-x*side,16.,39.)*lift(d,44.,16.)
    v[:,palm,0]-=side*3.72*web
    v[:,palm,1]-=6.94*web
    v[:,palm,2]-=1.671*web
    for j,offset in enumerate([-28.7,-9.66,9.9,29.4]):
        ridge=offset*side*(.366+.615*sweep(d,-22.,68.))+.7*np.sin(d*.098+j)
        t=x-ridge
        joint=lift(t,0,5.7)*lift(d,65.-1.21*j,9.49)
        fan=lift(t,0,3.387)*lift(d,38.,23.52)
        groove=lift(t,-5.39,2.8)*lift(d,49.,26.)
        v[:,palm,2]+=(2.423*joint+2.327*fan-1.016*groove)*up
    for j in range(5):
        thumb=j==4
        ids=np.flatnonzero(tags==j).reshape(-1,12)
        s=np.arange(len(ids))[None,:,None,None]
        ring=v[:,ids]
        center=ring.mean(2,keepdims=True)
        ray=ring-center
        # Gentle flattening at the nail. The bony joints and their tendons
        # follow the flexion of the actual phalanges instead of a skin texture.
        u=s+(3 if thumb else 0)
        gain=.091+.038*lift(u,11.,3.)+.044*lift(u,22.5,2.8)
        gain+=.083*lift(u,4.3,3.4)
        gain*=sweep(u,0.,4.3)*sweep(u,37.,31.)
        ring+=ray*gain*(.34 if thumb or j==3 else 1.058)
        if thumb:
            ring[:,:10,:,1]-=5.08*sweep(s[:,:10,0,0],10.,1.)[:,:,None]
            ring[:,:10,:,0]+=side*.943*sweep(s[:,:10,0,0],10.,3.)[:,:,None]
        else:
            # Dorsal hoods and the webs soften the cylinder/palm transition.
            hd=lift(u,2.45,3.41)
            ring[:,:,:,2]+=((1.831*hd+1.641*lift(u,9.32,2.17)+.92*lift(u,20.414,2.11))[:,:,:,0]
                          *sweep(ray[:,:,:,2],-.061,5.01))
            ring[:,:,:,1]-=2.037*sweep(u[:,:,:,0],8.,0.)
            ring[:,:,:,0]+=side*.721*(j-1.5)*sweep(u[:,:,:,0],7.,.517)
            # Extend the lumbrical web in the spaces between adjacent digits.
            if j<3:
                ring[:,:,:,1]-=2.32*lift(u[:,:,:,0],1.,2.14)*sweep(side*ray[:,:,:,0],4.,7.)
        v[:,ids]=ring
    if faces is not None:
        # Relax the thumb web across the cutout with the exact quad adjacency.
        # This also keeps folded web faces off the saddle at high abduction.
        near=sweep(-x*side,14.,34.)*sweep(d,3.45,23.)*sweep(d,77.,57.)
        gain=np.zeros(len(tags));gain[palm]=near.mean(0)
        thumb=np.flatnonzero(tags==4).reshape(-1,12)
        gain[thumb]=sweep(np.arange(len(thumb))[:,None],12.,3.)
        ns=[set() for _ in range(len(tags))]
        for u,w in zip(faces.ravel(),np.roll(faces,1,axis=1).ravel()):
            ns[u].add(w);ns[w].add(u)
        key=np.flatnonzero(gain>.001)
        cols=max(len(ns[j]) for j in key)
        neighbours=np.array([sorted(ns[j])+[j]*(cols-len(ns[j])) for j in key])
        for _ in range(15):
            v[:,key]+=.682*gain[key,None]*(v[:,neighbours].mean(2)-v[:,key])
    return v*.001


def interlace(points,tags,side,relative):
    """Tune the spread between the load-bearing fingers during the read.

    The correction is expressed on the back of the phone. Do not carry the
    fan angle through the turn as the phone falls out of the palms.
    """
    v=points.copy()
    f=np.arange(len(v))
    hold=sweep(f,111.,98.)[:,None,None]
    # Fingertip targets are partly hidden by the opposite hand. The distal
    # arcs stay close to the glass on the right hand. The three middle fingers
    # on the left drape over them, towards the lens.
    if side==1:
        tips=[(.681,-.61,9.2),(-6.96,-3.04,4.47),(-6.09,-1.93,-3.32),(-5.11,-.94,-9.71),(4.0,-1.21,6.74)]
        joints=[(-1.15,.31,-2.3),(-2.88,-.3,-3.3),(-2.1,-.78,-4.37),(-.81,1.6,-4.51),(-5.1,-4.67,4.69)]
    else:
        tips=[(-3.21,-.31,4.21),(-1.94,-.86,7.3),(-.41,.41,8.73),(-3.1,-1.31,6.12),(2.61,3.67,13.26)]
        joints=[(4.887,2.11,1.1),(3.21,2.49,1.49),(3.11,1.51,2.11),(4.01,.14,1.55),(4.17,1.03,1.84)]
    # Distribute a measured displacement over a curved knuckle and a pair
    # of hinge joints. Rotate each nail and pad with the end phalanx.
    for j in range(5):
        ids=np.flatnonzero(tags==j).reshape(-1,12)
        seg=v[:,ids]
        center=seg.mean(2)
        rel=relative[:,:3,:3]
        vel=np.diff(center,axis=1)
        ll=np.linalg.norm(vel,axis=-1)
        u=np.concatenate([np.zeros((len(v),1)),ll.cumsum(1)],1)
        t=u/np.maximum(u[:,-1:],1.e-6)
        t=sweep(t,.0,.987)
        t=t[:,:,None]
        J=np.array(joints[j])*.001
        arc=np.sin(np.pi*t)
        disp=(np.array(tips[j])*.001*t+arc*J)*hold
        shift=disp@rel
        correction=np.linalg.norm(np.diff(shift+center,axis=1),axis=-1).sum(1)
        original=ll.sum(1)
        scale=np.clip((1.131*original)/np.maximum(correction,1.e-6),.77,1.)
        shift+=(center-center[:,0:1]+shift)*(scale-1.)[:,None,None]
        def unit(x):
            return x/np.maximum(1.e-8,np.linalg.norm(x,axis=-1,keepdims=True))
        def line(p):
            return unit(np.gradient(p,axis=1))
        a=line(center)
        b=line(center+shift)
        k=np.cross(a,b)[:,:,None]
        r=seg-center[:,:,None,:]
        omega=np.cross(k,r)
        angle=(1.+(a*b).sum(2))[:,:,None,None]
        seg+=shift[:,:,None,:]+omega+np.cross(k,omega)/np.maximum(.11,angle)
        if j==4:
            # Preserve volume across the saddle joint after Laplacian
            # relaxation. A shrinking first phalanx would float in silhouette.
            bridge=seg[:,[0,11]]
            base=bridge.mean(2,keepdims=True)
            ring=bridge-base
            u=np.linspace(0.,1.,12)[None,:,None,None]
            cross=ring[:,0:1]*(1.-u)+ring[:,1:2]*u
            vol=1.+.179*np.sin(np.pi*u)
            smooth=base[:,0:1]*(1.-u)+base[:,1:2]*u+vol*cross
            angle=(base[:,1,0,0]-base[:,0,0,0])*(-side)*1000.
            # At full adduction the eminence folds into the palm.
            full=.631 if side==-1 else .366
            amount=full+(1.-full)*sweep(angle,6.9,11.8)
            seg[:,:12]+=amount[:,None,None,None]*(smooth-seg[:,:12])
        v[:,ids]=seg
    return v
