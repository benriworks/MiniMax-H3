"""C09 • the pack changes support from the curled fingers, to the shoulders
and then to a buckled chest strap. Solve in metres with glove-local axes."""
from cv_handle import *
from scipy.ndimage import gaussian_filter,maximum_filter,maximum_filter1d

def at(p,t):
    # Sample a per-frame strip on a moving domain.
    i=np.clip(t.astype(int),0,p.shape[1]-2)
    j=np.arange(120)[:,None]
    return lerp(p[j,i],p[j,i+1],(t-i)[:,:,None])
def coords(m,points):
    return apply(m,points.reshape(120,-1,3)).reshape(points.shape)
def translate(m,v):
    d=m.copy()
    d[:,:3,3]+=v
    return d

def clip_contact(z,side,w):
    # Clip boxes have bevels. Work with their individual occupied volumes
    # to avoid closing the gap above the latch with a single bounding box.
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    points=z['h'+side+'_v']
    tri=z['h'+side+'_v_ix']
    j=tri.ravel();k=tri[:,[1,2,0]].ravel()
    n,idx=connected_components(coo_matrix((np.ones(len(j)),(j,k)),shape=(len(points),)*2),directed=False)
    assert n in (6,7)
    clip=z['h'+side]
    v=apply(np.linalg.inv(clip)@w,z['p'+side])
    depth=np.full(len(w),-.1)
    for i in range(n):
        x=points[idx==i]
        lo=x.min(0);hi=x.max(0)
        # Dilate the support of each face by half the local edge spacing.
        t=np.maximum(lo-v,v-hi)
        outer=np.maximum(t[:,:,0],t[:,:,2])
        q=(v[:,:,1]-lo[1])+.00068
        gap=np.where(outer<.00163,q,q-6.*(outer-.00163))
        depth=np.maximum(depth,gap.max(1))
    d=np.clip(depth,-.00277,.0191)
    d=gaussian_filter1d(maximum_filter1d(d,2,origin=-1),.94)
    d=np.maximum(d,np.minimum(depth,.0189))
    d*=smooth(clock,71.,75.)*smooth(clock,104.,100.)
    print('Latch mm',side,np.round(d[73:103:2]*1e3,1))
    return translate(w,-clip[:,:3,1]*d[:,None])

def rig(z,side):
    a=np.load(OUT/'joints_09_r51f.npz')
    j=int(side=='L')
    h=2*j-1
    T=z['body'];inv=np.linalg.inv(T)
    w=inv@z['w'+side]
    v=z['p'+side]
    original=apply(inv,a['P'])
    assert norm(w[:,:3,3]-original[:,16-j]).max()<.0001
    # Draw the hands away from the latches as their fingers straighten.
    # Release the last of the webbing before reaching back behind the hip.
    a1=curve0([(1,0,0,0),(68,0,0,0),(73,1,-7,0),(75,1,-7,0),
          (78,0,-1,0),(84,0,-1,0),(92,0,-1,0),(97,0,-6,0),(101,3,-12,-1),
          (103,16,-21,-5),(106,37,-27,-4),(109,62,-22,0),
          (111,51,-9,3),(114,14,-3,0),(117,0,0,0),(120,0,0,0)])*.001*[h,1.,1.]
    if side=='L':
        # Slide over the rising left knee on the reach back, keeping the
        # wrist on the same arc as its fingertips.
        a1+=curve0([(103,0,0,0),(106,0,6,18),(108,1,19,82),(109,4,36,111),
                    (110,8,47,105),(111,8,49,68),(113,4,14,18),(115,0,0,0)])*.001
    w[:,:3,3]+=a1
    w=inv@clip_contact(z,side,T@w)
    shoulder=original[:,12-j]
    elbow=original[:,14-j]
    beta=swivel(shoulder,w[:,:3,3],elbow,elbow+.57*a1)
    elbow=lerp(elbow,beta,smooth(clock,68.,73.)[:,None]*smooth(clock,118.,115.)[:,None])
    print('Reach',side,np.round(norm(w[:,:3,3]-shoulder).max(),3))
    return T@w,apply(T,elbow[:,None])[:,0]

def fingers(sign):
    # The little finger is tensioned first. As the thumb opens, the leading
    # edge of the fabric falls around its pad and away from the hand.
    u=np.arange(64.,-64.1,-4.)
    p=grip_centre(u)[None,:,:].repeat(120,axis=0)
    p[:,:,2]+=.00133*np.exp(-((u[None,:]+8.)/14.)**2)
    g=smooth(u,11.,43.)[None,:]
    rail=curve0([(1,0,0,0,0),(62,0,0,0,0),(63,0,4.1,1.76,1.01),
          (64,0,11.3,5,2),(65,0,18.9,14,7),(66,1,31,26,25),
          (67,3,15,45,43),(68,3,5,61,60),(69,0,0,77,77),(72,0,0,92,91)])
    y1,y2,z1,z2=[v[:,None] for v in rail.T]
    p[:,:,1]-=.001*lerp(y1,y2,g)
    p[:,:,2]-=.001*lerp(z1,z2,g)
    p[:,:,0]*=sign
    return p

def first_pass(z,side,w):
    sign=1 if side=='R' else -1
    grip=fingers(sign)
    strip=z['b'+side]
    old=strip.mean(2)
    high=smooth(clock,35.,47.)
    x0=4.+6.*high
    x1=21.+4.*high
    body=apply(np.linalg.inv(w),old)
    a=at(body,x0[:,None]*np.linspace(.0,1.,21))
    b=at(body,lerp(x1[:,None],40.,np.linspace(.0,1.,41)))
    a0=grip[:,0]
    b0=grip[:,-1]
    # Lower and upper strap edges run around different sides of the palm.
    swing=smooth(clock,22.,33.)*smooth(clock,46.,37.)
    under=lerp(np.array([.033,-.052,-.052]),[.045,-.018,-.021],high[:,None])
    under=lerp(under,[.059,.009,.004],swing[:,None])
    start=connection([a[:,-1],
        a0+under*[sign,1,1],
        a0+lerp(np.array([.019,-.011,-.002]),[.021,-.002,.002],swing[:,None])*[sign,1,1],a0],6)
    end=connection([b0,b0+[-.014*sign,.001,-.002],
        b0+lerp(np.array([-.027,-.004,-.049]),[-.018,.013,-.046],high[:,None])*[sign,1,1],
        b[:,0]],6)
    shape=np.concatenate([a[:,:-1],start[:,:-1],grip,end[:,1:],b[:,1:]],axis=1)
    off=np.arange(shape.shape[1])-54
    strength=smooth(abs(off),10.,24.)
    q=lerp(gauss_strip(shape,3),gauss_strip(shape,19),strength[None,:,None])
    # These end rows are sewn directly into the pack.
    q=lerp(shape,q,smooth(np.minimum(np.arange(len(off)),np.arange(len(off))[::-1]),0.,8.)[None,:,None])
    slide=smooth(clock,67.,72.)
    rest=np.interp(off,[off.min(),-34.,-19.,.0,18.,34.,off.max()],[.0,10.,13.,16.,20.,25.,40.])
    t=np.broadcast_to(rest,(120,len(off)))
    path=lerp(apply(w,q),at(old,t),slide[:,None,None])
    # The folded section spreads to its true width only outside the fist.
    width=norm(at(strip[:,:,0],t)-at(old,t))
    guide=unit(at(strip[:,:,0],t)-at(old,t))
    narrow=.00817+.0028*smooth((-off+19.),11.,24.)
    tight=smooth(abs(off),10.,35.)[None]+0.*path[:,:,0]
    blend=lerp(tight,1.,slide[:,None])
    width=lerp(narrow[None,:],width,blend)
    depth=lerp(np.broadcast_to(.00579,width.shape),np.minimum(.00761,.381*width),blend)
    # Orient the flat face to the weave. Eliminate roll inversions on either
    # side of the shortened cuff using a contiguous transport frame.
    return path,width,depth,guide,off

def skin_strip(path,width,depth,guide,off,w):
    tangent=unit(np.gradient(path,axis=1))
    def perp(p,t):return unit(p-t*dot(t,p)[...,None])
    palm_hint=w[:,None,:3,1]
    target=perp(guide,tangent)
    def rotate(v,fr,to):
        # Apply the minimal rotation taking fr to to.
        c=np.cross(fr,to)
        u=np.cross(c,v)
        k=np.maximum(.00001,1.+dot(fr,to))
        return perp(v+u+np.cross(c,u)/k[...,None],to)
    pivot=np.flatnonzero(off==0)[0]
    h=perp(palm_hint[:,0],tangent[:,pivot])
    axis=np.empty_like(target)
    axis[:67,pivot]=h[:67]
    for i in range(67,120):
        a=rotate(axis[i-1,pivot],tangent[i-1,pivot],tangent[i,pivot])
        b=target[i,pivot]
        axis[i,pivot]=unit(lerp(a,b*np.sign(dot(a,b)),min(1.,(i-66.)/8.)))
    for direction in (-1,1):
        for j in range(pivot+direction,len(off) if direction==1 else -1,direction):
            k=j-direction
            a=rotate(axis[:,k],tangent[:,k],tangent[:,j])
            b=target[:,j]
            lift=smooth(abs(off[j]),10.,36.)
            blend=(.003+.086*lift)+.26*smooth(clock,67.,72.)
            axis[:,j]=unit(lerp(a,b*np.sign(dot(a,b))[:,None],blend[:,None]))
    # Smooth the continuous width basis in space and time; the channel through
    # the four curled fingers is held fixed. Orthogonalise after each pass.
    unlocked=lerp(smooth(abs(off),11.,27.)[None,:],1.,smooth(clock,67.,72.)[:,None])
    for _ in range(5):
        mean=gaussian_filter(axis,(1.11,1.62,0.),mode='nearest')
        axis=perp(lerp(axis,mean,unlocked[...,None]*.724),tangent)
    return flat_tube(path,width,depth,axis,.723)

def puff(displacement,sd=(1.08,1.72),w=1.081):
    g=gaussian_filter(displacement,(*sd,0.),mode='nearest')
    return .411*displacement+(w-.411)*g

def deflect(path,point,radius,factor,sd=None):
    vec=path-point[:,None]
    d=norm(vec)
    push=np.maximum(.0,radius-d)*factor
    jump=unit(vec)*push[:,:,None]
    return puff(jump,sd or (1.08,1.72)) if push.max()>.00003 else jump

def settle(z,wrists,side,x,width,off):
    # Keep the two moving straps clear of the temples and the *other* hand,
    # including the short interval when a wrist crosses the centre line.
    left=wrists['R' if side=='L' else 'L']
    palm=wrists[side]
    def pivot(m,p):return apply(m,np.broadcast_to([p],(120,1,3)))[:,0]
    f=pivot(z['head'],[.0,-.005,.041])
    c=[pivot(a,[.0,-.066,-.023]) for a in [palm,left]]
    wb=[pivot(a,[.0,-.009,-.014]) for a in [palm,left]]
    outer=smooth(abs(off),17.,25.)[None,:]
    active=smooth(clock,77.,68.)[:,None]
    tip=width+.002
    # Preserve the take-up over the open hand and both fixed attachment tabs.
    stop=smooth(np.minimum(off-off.min(),off.max()-off),.0,5.)[None]
    safe=stop*active
    for _ in range(7):
        x+=deflect(x,c[1],.0667+tip,safe)*safe[:,:,None]
        x+=deflect(x,wb[1],.051+tip,safe)*safe[:,:,None]
        x+=deflect(x,c[0],.0668+tip,safe*outer)*(safe*outer)[:,:,None]
        x+=deflect(x,wb[0],.049+tip,safe*outer)*(safe*outer)[:,:,None]
        x+=deflect(x,f,.123+tip,safe)*safe[:,:,None]
        x=lerp(x,gauss_strip(x,1),.379*(safe*outer)[:,:,None])
    return x

def rigid(path,guide,t,anchor):
    # Place the D-ring on the wide uncompressed section on the crown side.
    # Blend back into the seated transform when the last of the slack is gone.
    i=np.arange(len(path))
    tangent=unit(path[i,t-1]-path[i,t+1])
    across=guide[i,t]
    y=unit(np.cross(tangent,across))
    x=np.cross(y,tangent)
    mount=np.stack([x,y,tangent],axis=2)
    b=.84+.16*smooth(clock,31.,47.)
    out=anchor.copy()
    u=smooth(clock,67.,74.)
    # A non-circular fitting follows the tangent in compression, then rotates
    # to the flat position as it settles on the padded shoulder.
    # The web is symmetric. Preserve the screen-facing side of the buckle
    # and smooth sub-frame travel around the top of the arc.
    if dot(mount[65,:,0],anchor[65,:3,0])<0.:mount[:,:,:2]*=-1.
    q=R.from_matrix(mount).as_quat()
    for k in range(1,len(q)):
        if dot(q[k-1],q[k])<0:q[k]*=-1.
    early=R.from_quat(gaussian_filter1d(q,2.469,axis=0,mode='nearest'))
    seat=path[i,t]-.009*early.as_matrix()[:,:,1]
    out[:,:3,3]=lerp(seat,anchor[:,:3,3],u[:,None])
    target=R.from_matrix(anchor[:,:3,:3])
    delta=(early.inv()*target).as_rotvec()
    out[:,:3,:3]=(early*R.from_rotvec(delta*u[:,None])).as_matrix()*b[:,None,None]
    return out

def stitch_loops(z,side,path,ring,t):
    # D-rings bear on the shoulders, on the OUTSIDE of the bunched hood.
    # Apply a smooth displacement of the whole strip about the pivot rather
    # than translating the metal independently from its webbing.
    j=1. if side=='L' else -1.
    d=np.linalg.inv(z['body'])@ring
    phase=smooth(clock,38.,45.)*smooth(clock,73.,68.)
    r=d[:,0,3]*j
    dr=np.clip(.146-r,0.,.061)*phase
    dr=np.maximum(dr,.986*gaussian_filter1d(dr,1.42))
    t0=np.arange(path.shape[1])[None]
    weight=smooth(abs(t0-t[:,None]),17.,2.)
    w=z['body'][:,:3,0]*j*dr[:,None]
    return path+weight[:,:,None]*w[:,None]

def swing_through(z,path):
    # The bottom of the far shoulder loop must pass *in front* of the
    # shoulder, then under the raised arm. Keep the first and last stitches
    # and the folded section within the fist in place.
    B=z['body']
    q=apply(np.linalg.inv(B),path)
    axes=[70,75,80,86,91,96,101,106,114]
    rails=np.array([
        [154,-159,541],[137,-195,494],[125,-212,453],
        [131,-203,397],[173,-171,326],[217,-113,257],
        [236,-50,203],[223,8,177],[195,101,148]],float)
    lift=curve0([(36,1,0,190),(38,8,0,136),(40,11,0,53),(41,9,0,12),(43,0,0,-26),(46,-8,0,-58)])
    rails=(rails[None]+lift[:,None])*.001
    i=np.arange(q.shape[1])
    ref=PchipInterpolator(axes,rails,axis=1)(np.clip(i,axes[0],axes[-1]))
    r=smooth(i,68.,80.)*smooth(i,111.,101.)
    phase=smooth(clock,36.2,38.57)*smooth(clock,46.,43.)
    blend=phase[:,None]*r[None,:]
    m=lerp(q,ref,blend[:,:,None])
    # Curve the take-up around the protruding end of the upper arm.
    # Spread the change over the slack on both sides of frame 38.
    prior=curve0([(34,0,0,0),(36,5,-31,-18),(37,5,-43,-58),(38,-9,-8,2),
                  (39,-8,6,26),(41,0,0,0)])*.001
    w=smooth(i,73.,87.)*smooth(i,104.,96.)
    m+=prior[:,None]*w[None,:,None]
    for _ in range(3):
        q=gaussian_filter1d(m,2.24,axis=1,mode='nearest')
        m=lerp(m,q,(smooth(i,64.,72.)*smooth(i,99.,81.)*phase[:,None])[:,:,None])
    return apply(B,m)

def tape(z,side,path):
    # A sewn-in branch and a moving free end. Reflect the momentum of
    # the original strip up to the instant that the clasp goes taut.
    j=1. if side=='L' else -1.
    B=z['body'];inv=np.linalg.inv(B)
    def sample(t):return at(path,t[:,None])[:,0]
    m=z['h'+side].astype(float).copy()
    u=np.linspace(0.,1.,17)[None,:]
    tail=z['t'+side].astype(float)
    tx=sample(111.-6.*smooth(clock,36.,46.))
    tail+=(tx-tail[:,0].mean(1))[:,None,None]*smooth(u,.974,.0)[:,:,None,None]
    old=z['k'+side].astype(float)
    center=old.mean(2)
    # Follow the new attachment point with a separate retaining tape. The
    # sliding tab is constrained on one side by the front of the chest.
    i=86.-4.*smooth(clock,39.,48.)-9.*smooth(clock,63.,73.)
    pt=sample(i)
    origin=pt-center[:,0]
    target=inv@m
    v=target[:,:3,3].copy()
    if side=='R':
        new=curve0([(24,-105,-433,348),(27,-207,-248,462),(30,-228,-158,474),
                    (34,-222,-113,459),(37,-218,-127,411),(41,-212,-165,345),
                    (44,-255,-189,278),(47,-159,-219,251)])*.001
        weight=smooth(clock,24.,28.)*smooth(clock,47.,42.)
    else:
        # Move around the crown along a continuous arc rather than swapping
        # directly to the far side when the tangent changes sign.
        new=curve0([(26,-77,-206,553),(28,-147,-154,651),(30,-131,-92,775),
                    (32,-26,0,845),(34,104,88,801),(36,147,113,717),
                    (38,145,-29,668),(39,137,-132,601),(40,99,-192,527),
                    (41,81,-206,469),(42,85,-219,416),(44,126,-189,336)])
        new*=.001
        weight=smooth(clock,26.,29.)*smooth(clock,45.,42.)
    target[:,:3,3]=lerp(v,new,weight[:,None])
    m=B@target
    target=m[:,:3,3]+.020*j*m[:,:3,0]
    slack=smooth(clock,62.,76.)[:,None,None]
    end=target-center[:,-1]
    du=u[:,:,None]
    p=center+origin[:,None]*(1.-du)+end[:,None]*du
    p=lerp(p,lerp(pt[:,None],target[:,None],du)-m[:,None,:3,1]*.0106*np.sin(np.pi*du),.787*(1.-slack))
    guide=old[:,:,0]-center
    r=norm(guide)
    a=unit(guide)
    tap=flat_tube(p,r,np.full_like(r,.00285),a)
    return m,tap,tail

def compute():
    z=np.load(OUT/'trail_09_cinch1.npz')
    solved={k:rig(z,k) for k in 'RL'}
    wrists={k:v[0] for k,v in solved.items()}
    result={}
    for j,side in enumerate('RL'):
        w,e=solved[side]
        p,width,depth,guide,off=first_pass(z,side,w)
        path=settle(z,wrists,side,p,width,off)
        tube=skin_strip(path,width,depth,guide,off,w)
        t=np.int32(np.interp(clock,[1,34,48,67],[19,19,22,22]))
        ring=rigid(path,unit(tube[:,:,0]-path),t,z['m'+side])
        path=stitch_loops(z,side,path,ring,t)
        if side=='L':path=swing_through(z,path)
        tube=skin_strip(path,width,depth,guide,off,w)
        ring=rigid(path,unit(tube[:,:,0]-path),t,z['m'+side])
        clip,tap,loose=tape(z,side,path)
        result.update({'clip'+side:clip,'tap'+side:tap.astype('f'),'tail'+side:loose.astype('f')})
        edge=apply(np.linalg.inv(z['root']),e[:,None])[:,0]
        result.update({'path'+side:tube.astype('f'),'ring'+side:ring,'hand'+side:np.linalg.inv(z['root'])@w,'elbow'+side:edge})
        print('Lengths',side,np.round(norm(np.diff(path,axis=1)).sum(1)[::10],2))
    result['uid']=np.load(OUT/'joints_09_r51f.npz')['uid']
    return result

def estimates(result):
    z=np.load(OUT/'trail_09_cinch1.npz')
    for side in 'RL':
        H=np.linalg.inv(z['root']@result['hand'+side])
        hand=z['p'+side]
        for obj in ('pathR','pathL','ringR','ringL','clipR','clipL','tail'+side):
            k=obj[-1]
            if obj.startswith('path'):pt=coords(H,result[obj][:,:,::2]).reshape(120,-1,3)
            elif obj.startswith('ring'):pt=apply(H@result[obj],np.broadcast_to(z['m'+k+'_v'][::4],(120,len(z['m'+k+'_v'][::4]),3)))
            elif obj.startswith('clip'):pt=apply(H@result['clip'+k],np.broadcast_to(z['h'+k+'_v'],(120,len(z['h'+k+'_v']),3)))
            else:pt=coords(H,result['tail'+side]).reshape(120,-1,3)
            ds=[]
            core=cKDTree(hand[0])
            for i in range(120):
                tree=core if i<61 else cKDTree(hand[i])
                ds.append(tree.query(pt[i],distance_upper_bound=.0091)[0].min()*1e3)
            ds=np.minimum(np.array(ds),10.)
            if ds.min()<9.1:print(side,obj,round(ds.min(),2),'closest',ds.argmin()+1,'<2 mm',np.where(ds<2.)[0]+1,flush=True)

if __name__=='__main__':
    file=OUT/('cinch09_'+sys.argv[1]+'.npz')
    assert not file.exists()
    data=compute()
    np.savez_compressed(file,**data)
    estimates(data)
