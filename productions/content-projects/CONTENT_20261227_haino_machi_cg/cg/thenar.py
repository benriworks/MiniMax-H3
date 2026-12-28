"""C30. Fit a padded thenar eminence and flexible thumb to the stored grip.

Preserve the trajectory of the controller, the wrist, and the inner pad.
Use the same 120 instantaneous poses and the 12-sided annuli of the glove.
This is a sculpt in controller space, in mm, before subdivision.
"""
from rubber_grip import *

def glove(seed,version,gain,web,wrinkle,rounding=.0,fill=.0):
    source=CAST/f'glove_{seed}.npz'
    target=CAST/f'glove_{version}.npz'
    assert version.isalnum() and not target.exists()
    data=dict(np.load(source))
    original=np.load(CAST/'controller_chemE.npz')
    topology=np.load(CAST/'glove_topology.npz')
    rel=np.linalg.inv(original['frames'][:,0])@original['frames'][:,1]
    wrist=data['wrist_change'][:,None]
    q=(world(rel,data['hand'])+wrist)*1000.
    numbers=topology['zone']
    pick=np.flatnonzero(numbers==4)
    t=q[:,pick].reshape(120,35,12,3)
    mid=t.mean(2,keepdims=True)
    prev=t-mid
    # Reconstruct the radial side of the palm, including the first web space.
    # The open edge is shared by palm rings 5-9, around azimuth 16 of 36.
    row=np.arange(35)[None,:,None]
    theta=np.arange(12)[None,None,:]*2.*np.pi/12.
    measure=np.linalg.norm(prev,axis=-1)
    target_r=np.interp(row,[0,1,3,6,8,10,12,14,16,18,20,23,26,28,30,32,34],
                       [16.42,15.73,14.79,13.93,13.75,13.88,14.04,13.47,13.11,12.85,13.12,13.1,12.4,12.2,11.8,8.67,2.71])
    # A gently faceted pad and a broader, less compressed dorsal surface.
    r0=target_r*(measure/measure.mean(2,keepdims=True))**.37
    sigma=np.sin(row*1.412+.671*np.cos(theta+.128*row))*.44
    r0+=wrinkle*sigma*(cyc(row,2.,9.)*cyc(row,22.,17.))
    delta=(r0-measure)*gain*cyc(row,17.,8.)
    off=unit(prev)*delta[:,:,:,None]
    t+=off
    # A wider opening gives the cuff a continuous tangent into the thumb.
    palm=np.arange(504)
    assert np.all(numbers[palm]==5)
    rim=np.array([302,267,232,196,197,198,233,268,303,339,338,337])
    u=np.arange(14)[:,None]-7.
    v=np.arange(36)[None,:]-16.
    rad=np.hypot(u/2.33,v/1.93)
    radius=np.exp(-.67*np.maximum(.0,rad-1.23)**2).reshape(-1)
    loc=np.stack([palm//36,palm%36],-1)
    dist=np.sum(((loc[:,None]-loc[rim])/[1.16,1.])**2,axis=-1)
    href=np.exp(-dist*.946)
    href/=np.maximum(href.sum(1,keepdims=True),1.e-7)
    disp=np.einsum('nk,fkd->fnd',href,off[:,0])
    q[:,palm]+=radius[None,:,None]*disp*web
    # Slight shift of the outer thenar pad at closing to retain the arch.
    if fill:
        d=unit(mid[:,0]-q[:,7*36:8*36].mean(1,keepdims=True))
        lift=d*fill
        q[:,palm]+=radius[None,:,None]*lift
        t+=cyc(row,9.,.0)[:,:,:,None]*lift[:,None]
    if rounding:
        # Smooth ring spacing only where the metacarpal turns into the thumb.
        a=np.concatenate([q[:,rim][:,None],t],axis=1)
        u=cyc(row,16.,11.)[:,:,:,None]
        for _ in range(5):
            sm=(a[:,:-2]+a[:,2:])*.5-a[:,1:-1]
            a[:,1:-1]+=sm*rounding*u[:,:-1]
        t[:]=a[:,1:]
    q[:,pick]=t.reshape(120,-1,3)
    # Avoid changing the grip by replacing pressure on the inner surfaces.
    # Only vertices in the edited part can need the conservative collision limit.
    idx=np.r_[palm,pick]
    temp=q[:,idx].copy()
    for _ in range(2):
        block(temp,[-.17,0.,1.],[38.705,67.5,15.5],.785)
        block(temp,[0.,-22.,17.],[33.5,36.,2.],.821)
        block(temp,[0.,-27.,21.],[21.,21.,2.],.813)
        capsule(temp)
    q[:,idx]=temp
    new=world(np.linalg.inv(rel),q*.001-wrist)
    # Reuse unchanged positions bit for bit.
    r=np.linalg.norm(t-t.mean(2,keepdims=True),axis=-1).mean(2)
    r0=np.median(measure.mean(2),axis=0)
    print('radii mm',np.round(r0[:16],1),np.median(r,axis=0)[:16].round(1))
    print('peak shift',round(float(np.linalg.norm((new-data['hand'])*1000.,axis=-1).max()),3))
    assert np.isfinite(new).all()
    data['hand'][:,idx]=new[:,idx]
    data.update(version=version,before_web=sha(source),web=[gain,web,wrinkle,rounding,fill])
    np.savez_compressed(target,**data)
if __name__=='__main__':glove(sys.argv[1],sys.argv[2],*map(float,sys.argv[3:]))
