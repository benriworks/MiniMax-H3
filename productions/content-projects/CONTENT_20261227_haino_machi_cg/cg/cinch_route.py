"""Carry the released halves on separate tapes. Fit the wide shoulder pad to the grip."""
from cinch_pose import *
def swing(d,b,w,c,h):
    # Retain sewn lengths at both ends. Allow lateral travel where the two
    # hands pull apart. Everything after the fall rejoins the original take.
    source=d['wrist']
    raw=d['pad'].reshape(54,2,49,14,3)
    main=raw.copy()
    belt=d['belt'].reshape(54,2,21,14,3).copy()
    q=np.arange(49)
    contact=curve([[1,32],[16,31],[19,29],[22,26],[25,22],[28,17],[31,16],[36,16.7],[39,17]])[:,0]
    amount=blend(F,10,16)*blend(F,41,38)
    ramp=blend(q,4,15)*blend(q,44,33)
    weight=amount[:,None]*ramp*blend(abs(q-contact[:,None]),15,4)
    move=w[...,:3,3]-source[...,:3,3]
    off=vector(tr(b[:,None,:3,:3]),move)
    # Pull the far riser outward more slowly to preserve the clearance at
    # the inside of the elbow. Allow sliding towards the near upper keeper.
    off[:,:,1]=np.minimum(off[:,:,1]*.36,6.)
    off[:,:,2]*=.754
    off[:,0,0]*=.484
    off[:,1,0]*=.91
    shift=vector(b[:,None,:3,:3],off)
    main+=shift[:,:,None,None,:]*weight[:,None,:,None,None]
    # Shoulder adjustment tape has knots at 0,4,8,12,16. Follow the
    # load-bearing pad and its upper D-ring without moving the lower rings.
    hook=(16+2.448*blend(F,27,20))
    def follow(u):return np.array([np.interp(v,q,r) for v,r in zip(u,weight)])
    hw=follow(hook)
    pins=np.column_stack([weight[:,16],hw,weight[:,20],weight[:,22],weight[:,24]])
    adjust=shift[:,:,None,None,:]*np.stack([np.interp(np.arange(17),np.arange(5)*4,t) for t in pins])[:,None,:,None,None]
    guide=d['guide'].copy()
    guide[:,::2,:3,3]+=hw[:,None,None]*shift
    u=np.linspace(0,1,21)
    for j,sgn in enumerate((-1,1)):
        # Project the leading end onto the back of the retainer. A short
        # horizontal tab remains behind the first two fingertips.
        a=main[:,j,32].mean(1)
        tip=c[:,j,:3,3]
        end=c[:,j,:3,0]*sgn
        axis=unit(c[:,j,:3,2])
        face=unit(c[:,j,:3,1])
        lever=np.linalg.norm(a-tip,axis=-1)[:,None]
        start=a[:,None,:]
        last=tip[:,None,:]+end[:,None,:]*18.
        span=last-start
        # Use a Hermite endpoint to prevent the band's cut edge appearing
        # above the folded web loop when the clasp opens.
        ctrl=np.minimum(75.,.74*lever)
        midpoint=last+end[:,None,:]*ctrl[:,None,:]
        t=u[None,:,None]
        back=(start-last)*(.886-t*.18)*.37
        v=(1.-t)**3*start+3.*(1.-t)**2*t*(start-back)+3.*(1.-t)*t*t*midpoint+t**3*last
        v-=face[:,None,:]*(15.*np.sin(np.pi*u)**2)[None,:,None]
        tangent=unit(np.gradient(v,axis=1))
        normal=unit(np.cross(axis[:,None,:],tangent))
        vertical=unit(np.cross(tangent,normal))
        theta=np.arange(14)*np.pi/7
        circ=lambda y:np.sign(y)*np.abs(y)**.572
        tight=(vertical[:,:,None,:]*circ(np.cos(theta))[:,None]*13.41+
               normal[:,:,None,:]*circ(np.sin(theta))[:,None]*3.46)
        corners=v[:,:,None,:]+tight
        # Preserve the fall and the knot on the opposite side of the pack.
        old=belt[:,j]
        drift=weight[:,32,None,None,None]*shift[:,j,None,None,:]
        swing=(c[:,j,:3,3]-d['clip'][:,j,:3,3])[:,None,None,:]
        alt=old+(1.-u)[None,:,None,None]*drift+swing*u[None,:,None,None]
        belt[:,j]=mix(corners,alt,blend(F,14,20))
    return dict(pad=main.reshape(d['pad'].shape),belt=belt.reshape(d['belt'].shape),guide=guide,adjust=adjust.reshape(54,2,-1,3))
def fit(tag,config=CONFIG):
    d,b,p=init()
    w,c,h=launch(d,b,p,config)
    fields=swing(d,b,w,c,h)
    print_pose(d,w,p)
    meter(w,h,d)
    fields.update(root=d['source'],hand=h,wrist=w,clip=c,arm=limbs(p,w[...,:3,3]),
                  measured=sha(CAST/'unclip_cv.npz'),tune=json.dumps(config,sort_keys=True))
    out=CAST/f'cinch_{tag}.npz'
    if out.exists():raise FileExistsError(out)
    np.savez_compressed(out,**fields)
    print(out.name,out.stat().st_size)
if __name__=='__main__':fit(sys.argv[1])
