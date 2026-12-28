"""C11. Reconstruct wind direction from the silhouette, then solve curved locks.

The control points have fixed rest lengths. For the crown the outermost tip
is steered by the measured direction. The frontal locks lift later. After
the background ceases to be sky the locks follow the body's fall instead.
"""
from cv_dive import *
from scipy.ndimage import median_filter

def unit(x):
    return x/np.maximum(1.e-8,np.linalg.norm(x,axis=-1,keepdims=True))

def ramp(t,a,b):
    q=np.clip((t-a)/(b-a),0.,1.)
    return q*q*(3.-2.*q)

C=np.array([.0,.0,.059])
RAD=np.array([.088,.110,.105])
AGE=np.arange(1,121)

def profile(capture):
    field=capture['reference']/capture['radius'][:40,None]
    # Exclude the straps which enter left as the image rolls.
    arc=np.array([(-80.+57.*max(0.,(i-17.))/23.) for i in range(40)])
    valid=(DEG>arc[:,None])&(DEG<12.)&(field<2.39)
    idx=np.nanargmax(np.where(valid,field,np.nan),axis=1)
    strength=field[np.arange(40),idx]
    direction=DEG[idx].astype(float)
    return np.stack([gaussian_filter1d(median_filter(s,3),1.21) for s in [direction,strength]],axis=1)

def lift(d,capture,rng,group,band):
    q=profile(capture)
    k=AGE-1
    direction=np.interp(k,np.arange(40),q[:,0])
    distance=np.interp(k,np.arange(40),q[:,1])*.101
    flip=ramp(AGE,12,39)
    lower=ramp(AGE,1,10)
    if group=='fringe':
        side=1.-abs(band)
        direction=22.+band*21.+6.51*np.sin(AGE*.149+band*3.71)
        distance=.099+(.089+side*.019)*ramp(AGE,15.+7.*band,39.+2.*side)
        offset=.0397
    else:
        spread=18.+9.*flip
        direction=direction+band*spread+5.03*np.sin(.324*k+3.711*band)*lower
        distance*=1.05-.197*abs(band)+rng.uniform(-.079,.076)
        offset=rng.uniform(-.0321,.0391)
    theta=np.radians(direction)
    vec=np.stack([distance*np.sin(theta),distance*np.cos(theta),np.full(120,offset)],1)
    local=np.linalg.inv(d['head'])@d['camera']
    tip=C+np.einsum('fij,fj->fi',local[:,:3,:3],vec)
    # The launch velocity is mostly horizontal. Once we are above her, the
    # fastest streamlines point towards the rear of the head.
    up=np.linalg.inv(d['head'])[:,:3,2]
    axis=unit(up+[0.,.139,.165])
    out=np.array([1.,0.,0.])
    tail=C+axis*(.184 if group=='fringe' else .218)
    tail+=out*(.074*band+(.033 if group=='fringe' else -.016))
    tail+=np.c_[.024*np.cos(k*.451+3.*band),.012*np.sin(k*.37),.039*np.sin(k*.39+6.43*band)]
    w=ramp(k,38,54)[:,None]
    if group=='fringe':
        # The tips are brushed back before the lift, past both temples.
        side=C+np.array([-.135+.109*band,.142-.077*abs(band),.010+.047*band])
        b=ramp(AGE,10.+6.*band,39.+2.*band)[:,None]
        tip=tip*b+side*(1.-b)
    if group=='nape':
        # Shorter locks emerge below the upswept mass. They do not cross
        # the face when the frontal curl rolls up.
        side=C+np.array([-.108+.014*band,.118+.023*band,-.025+.032*band])
        side=side+np.c_[.014*np.sin(.331*k+band*5),.021*np.cos(.193*k+band*2),
                                 .016*np.cos(.393*k+band*4)]
        side[:,2]+=.059*flip
        tip=tip*.187+side*.813
    return tip*(1.-w)+tail*w

def solve(rng,start,target,length,freq,phase,soft=1.):
    # A restrained strand with a moving rest curvature. Multiple substeps
    # resolve length and short-distance contacts at the crown and undercut.
    count=14
    t=np.linspace(0.,1.,count+1)[:,None]
    loosen=ramp(t,.08,1.)
    root=unit((start-C)/RAD)
    amp=rng.uniform(.006,.015)*soft
    bow=(.0189+.0032*soft)*root+.017*np.array([.0,.0,1.])
    s=AGE[:,None,None]
    guide=start+(target[:,None]-start)*t+np.sin(np.pi*t)*bow
    pulse=phase+freq*s/24.-8.37*t
    guide+=amp*(.03+loosen)*np.concatenate([np.sin(pulse),
          .758*np.cos(phase*.421+pulse*1.1),1.27*np.sin(pulse*.912+1.026)],axis=2)
    guide+=.0082*soft*t**1.71*np.concatenate([np.cos(pulse*1.442+3.*t),
                            np.sin(pulse*1.573),np.cos(1.54*pulse+2.441)],axis=2)
    # The shape near the scalp follows the tangent as the tip changes direction.
    guide[:,0]=start
    step=length/count
    track=[]
    p=guide[0].copy()
    rate=p*0.
    for i in range(-2,len(guide)):
        for sub in range(4):
            g0=guide[max(0,i-1)];g1=guide[max(0,i)]
            rest=g0+(sub+1)*.25*(g1-g0)
            speed=rate*.691
            p0=p
            p=p+speed+(.513-.207*t)*(rest-p)
            for _ in range(3):
                # Suppress kinks without interpolating the root along the head.
                p[1:-1]+=.197*(p[:-2]+p[2:]-2.*p[1:-1])
                vec=p[1:]-p[:-1]
                err=vec-step*unit(vec)
                p[1:]-=.488*err
                p[:-1]+=.488*err
                p[0]=start
                v=(p-C)/RAD
                clearance=1.+.057*ramp(t,.013,.452)
                p=C+RAD*unit(v)*np.maximum(np.linalg.norm(v,axis=1,keepdims=True),
                                            clearance*ramp(t,.0,.27))
            p[0]=start
            for j in range(1,count+1):p[j]=p[j-1]+step*unit(p[j]-p[j-1])
            rate=p-p0
        if i>=0:track.append(p)
    output=np.asarray(track)
    # Redistribute the strongest local kinks along arc length. Match the
    # measured end of the lock by preserving length and local turn direction.
    slopes=np.diff(output,axis=1)
    slopes=gaussian_filter1d(gaussian_filter1d(slopes,.78,axis=0),1.14,axis=1)
    u=unit(slopes)
    def soft(h):return unit(.29*unit(np.roll(h,1,axis=1)+np.roll(h,-1,axis=1))+.71*h)
    for _ in range(6):
        cond=(u[:,:-1]*u[:,1:]).sum(-1)<.669
        hit=np.zeros(u.shape[:2],bool)
        hit[:,1:]|=cond;hit[:,:-1]|=cond
        v=soft(u)
        v[:,0]=unit(.61*u[:,0]+.39*u[:,1]);v[:,-1]=unit(.61*u[:,-1]+.39*u[:,-2])
        u=np.where(hit[...,None],v,u)
    output[:,1:]=output[:,:1]+np.cumsum(u,axis=1)*step
    assert np.max(abs(np.linalg.norm(np.diff(output,axis=1),axis=2)-step))<.000001
    return output

def solve_cast(d,capture):
    guide=[];kind=[];cnt=[];sizes=[]
    rng=np.random.default_rng(3157321)
    for group,n in [('sweep',19),('fringe',11),('nape',12)]:
        for index,band in enumerate(np.linspace(-1,1,n)):
            ray=lift(d,capture,rng,group,band)
            if group=='sweep':
                k=unit(np.array([-.673+.317*band,band*.647,.741])+rng.normal(.0,.194,3))
                length=rng.uniform(.151,.181)-.018*abs(band)
                count=68
            elif group=='nape':
                k=unit(np.array([-.787,.203+.427*band,.259+.437*band])+rng.normal(.0,.147,3))
                length=rng.uniform(.083,.131)
                count=43
            else:
                k=unit(np.array([band*.69+.17,-.719,.766])+rng.normal(.0,.161,3))
                length=rng.uniform(.106,.142)
                count=52
            q=C+RAD*k*.978
            g=solve(rng,q,ray,length,rng.uniform(6.,10.61),rng.uniform(-np.pi,np.pi))
            guide.append(g)
            kind.append(group)
            cnt.append(count)
            sizes.append(length)
    return np.array(guide),np.array(kind),np.array(cnt),np.array(sizes)

def main(suffix):
    base=DATA/'wind11_roofA.npz'
    capture=np.load(base)
    file=DATA/'flight_roofA.npz'
    assert capture['projection']==sha(file) and capture['source']==SOURCE_SHA
    d=np.load(file)
    out=DATA/f'windguides11_{suffix}.npz'
    if out.exists():raise FileExistsError(out)
    print(np.round(profile(capture)[::4],2),flush=True)
    guide,kind,cnt,sizes=solve_cast(d,capture)
    delta=abs(np.linalg.norm(np.diff(guide,axis=2),axis=-1).sum(2)-sizes[:,None])
    print(guide.shape,'strands',cnt.sum(),'span mm',np.round(1000.*np.array([sizes.min(),sizes.max()]),3),
          'largest arc length discrepancy',delta.max())
    np.savez_compressed(out,guide=guide,kind=kind,cnt=cnt,sizes=sizes,source=sha(base),scene=d['scene'])
if __name__=='__main__':main(sys.argv[-1])
