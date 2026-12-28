"""Record the original performer's grip change without baking the movie into the CG.

Reference marks below are in a 336 x 291 working crop, origin at (0,984)
on the full-size film. Refine between manually identified extrema with OpenCV
bidirectional point tracks. A missing entry is not treated as an observation.
"""
from cv_gesture import *
from reel import SOURCE_SHA

# Near thumb, index, middle finger, first visible far fingertip and thumb.
# The edge of the phone is more reliable than the thumb as it passes behind.
SEED={
 'thumb':[(1,294,101),(18,294,111),(39,297,120),(47,285,138),(51,274,153),
          (54,254,176),(56,232,196),(58,209,203),(60,184,198),(62,157,188),(65,146,155)],
 'index':[(50,334,167),(51,332,170),(54,316,185),(56,292,192),(58,270,190),(60,249,183),
          (62,234,176),(65,207,164),(68,185,193),(71,172,203),(73,165,218),
          (75,181,233),(77,209,246),(80,245,273),(82,263,288)],
 'middle':[(54,349,216),(56,325,233),(58,296,223),(60,275,206),(62,251,202),(65,212,215),
           (68,183,243),(71,171,255),(73,163,267),(75,177,282),(77,193,298)],
 'far':[(54,330,195),(56,311,207),(58,290,210),(60,274,211),(62,255,224),(65,225,240),
        (68,206,266),(71,189,270),(73,182,297),(75,197,314)],
 'far_thumb':[(71,218,229),(73,217,237),(75,221,250),(77,233,269)],
 'rim':[(1,336,33),(18,333,54),(39,330,72),(47,304,78),(51,295,90),(54,266,116),
        (56,243,140),(58,209,167),(60,184,171),(62,157,175),(65,148,203)],
 'top':[(52,382,82),(54,358,98),(56,347,106),(58,309,117),(60,283,119),(62,248,121),
        (65,190,142),(68,155,178),(71,135,187),(73,131,204),(75,155,219),(77,168,214),(80,208,234),(82,243,255)],
 'cuff':[(1,187,246),(18,184,253),(39,180,266),(47,155,274),(51,141,281),(54,116,290),
         (56,90,303),(58,62,295),(60,40,287),(62,21,267),(65,-5,235),(68,-21,215),
         (71,-26,218),(73,-21,225),(75,-2,229),(77,13,226),(80,53,231),(82,87,245),(85,129,282),(88,160,315)]
}
IMPORTANCE=np.array([1.19,1.49,.82,1.05,.97,1.15,1.21,.56])
def measure(d):
    assert sha(MASTER)==SOURCE_SHA
    start,end=limits(35)
    stack=[]
    cap=cv.VideoCapture(str(MASTER),cv.CAP_FFMPEG)
    assert cap.set(cv.CAP_PROP_POS_FRAMES,start)
    assert int(cap.get(cv.CAP_PROP_POS_FRAMES))==start
    for k in range(89):
        ok,b=cap.read()
        assert ok and b.shape==(1920,1080,3)
        stack.append(cv.resize(cv.cvtColor(b,cv.COLOR_BGR2GRAY),(810,1440),interpolation=cv.INTER_AREA))
    cap.release()
    N=end-start
    frames=np.arange(1,N+1)
    goal=np.zeros((N,len(SEED),2));weights=np.zeros((N,len(SEED)))
    confidence=np.zeros_like(weights)
    for j,(id,marks) in enumerate(SEED.items()):
        knots=np.array(marks)
        xy=knots[:,1:]*(405./336.)+np.array([0.,369.])
        x=knots[:,0]
        q=PchipInterpolator(x,xy)(np.clip(frames,x[0],x[-1]))
        if id in ('thumb','cuff','rim'):
            i={'thumb':2,'cuff':1,'rim':3}[id]
            t=1.-smooth(frames,35.,43.)
            q+=t[:,None]*(d['measure'][:,i]-q)
        goal[:,j]=q
        weights[:,j]=IMPORTANCE[j]*smooth(frames,x[0]-3,x[0]+1)*smooth(frames,x[-1]+3,x[-1]-1)
        if id=='cuff':weights[:,j]*=1.-.57*smooth(frames,53.,58.)*smooth(frames,74.,70.)
        for lo,hi in zip(x[:-1]-1,x[1:]-1):
            p=np.zeros((hi-lo+1,2));w=np.zeros((hi-lo+1,1))
            for a,b,di in [(lo,hi,1),(hi,lo,-1)]:
                pos=q[a].copy()
                for k in range(a+di,b,di):
                    if min(q[k])<2 or q[k,0]>402 or q[k,1]>717:break
                    flow,rel=optflow(stack[k-di],stack[k],pos[None]*2,q[None,k]*2,318.)
                    pos=pos+.5*flow[0]
                    diff=pos-q[k]
                    wt=rel[0]*np.exp(-np.sum(diff**2)/143.)*abs(b-k)/(hi-lo)
                    p[k-lo]+=diff*wt;w[k-lo]+=wt
                    pos=q[k]+diff*rel[0]
            goal[lo:hi+1,j]+=p/(w+.212)
            confidence[lo:hi+1,j]+=w[:,0]
    print('Tracked interior points',int((confidence>.12).sum()),'of',int((confidence>0).sum()),flush=True)
    return goal,weights,confidence

def fit(name,slide=.0,roll=.0):
    d,poses=read(35)
    take=np.load(OUT/'handoff_35b.npz')
    assert str(take['sha'])==str(d['sha'])
    N=len(d['camera'])
    f=np.arange(1,N+1)
    path=OUT/'palm_track35.npz'
    if not path.is_file():
        goal,weight,conf=measure(d)
        np.savez_compressed(path,goal=goal,weight=weight,conf=conf,spec=sha(__file__),source=SOURCE_SHA)
    else:
        with np.load(path) as v:
            assert str(v['source'])==SOURCE_SHA
            goal=v['goal'];weight=v['weight'];conf=v['conf']
    weight[:,7]*=1.+1.35*smooth(f,53.,59.)*smooth(f,71.,65.)
    weight[:,2]*=1.312
    cam=d['camera']
    pivot=cam@take['phone']
    grip=np.linalg.inv(take['phone'])[:,None]@take['wrist']
    # Optional slip on plate only, retaining the distance to its back.
    grip[:,1,2,3]+=slide*smooth(f,53.,61.)*smooth(f,79.,74.)
    # The first joint stays put while the wrist travels around the metal rim.
    k=smooth(f,52.,61.)*smooth(f,71.,64.)
    pivot0=apply(grip[:,0],poses[:,0,0])[:,3]
    A=R.from_rotvec(roll*k[:,None]*[0.,1.,0.]).as_matrix()
    grip[:,0,:3,:3]=A@grip[:,0,:3,:3]
    grip[:,0,:3,3]=pivot0+(A@(grip[:,0,:3,3]-pivot0)[:,:,None])[:,:,0]
    tip=apply(grip.reshape(-1,4,4),poses.reshape(N*2,20,3)).reshape(N,2,5,4,3)
    group=np.stack([tip[:,0,4,3],tip[:,0,0,3],tip[:,0,1,3],tip[:,1,0,3],tip[:,1,4,3],
            np.tile([-.0365,-.004,.07485],(N,1)),np.tile([.0365,-.004,.07485],(N,1)),grip[:,0,:3,3]],1)
    lens=d['film']
    def move(k,x):
        base=pivot[k].copy()
        base[:3,:3]=R.from_rotvec(x[:3]).as_matrix()@base[:3,:3]
        base[:2,3]+=x[3:5]*100.*base[2,3]/lens[k,2]
        base[:3,3]*=1.+x[5]*.1
        return base
    def project(k,x):
        mat=move(k,x)
        v=group[k]@mat[:3,:3].T+mat[:3,3]
        return lens[k,:2]+lens[k,2:]*v[:,:2]/v[:,2:]
    def error(k,x):
        delta=project(k,x)-goal[k]
        # Downweight disappearing finger edges and wrists during occlusion.
        return delta*weight[k,:,None]/np.sqrt(1.+norm(delta[:,None,:])/64.)
    def loss(k,x,last):
        reg=np.array([40.,40.,27.,9.,8.,14.])
        side=move(k,x)[:3,1]
        turn=smooth(k,39.,59.)*smooth(k,84.,72.)
        lower=smooth(k,58.,70.)
        t=np.array([-.262,-.317,.911])*(1.-turn)+turn*np.array([-.379-.074*lower,-.241,.872])
        facing=(side-t)*[49.,51.,57.]
        strength=smooth(k,90.,77.)*(.67+turn*.49)
        return np.r_[error(k,x).ravel(),x*reg,(x-last)*reg*1.51,facing*strength]
    prev=np.zeros(6);est=[]
    lo=np.array([-.402,-.431,-.472,-1.15,-1.692,-.652]);hi=-lo
    for k in range(88):
        res=least_squares(lambda x:loss(k,x,prev),prev,bounds=(lo,hi),ftol=2.e-5,max_nfev=30)
        prev=res.x
        est.append(prev.copy())
    safe=np.zeros((N,6));safe[:88]=est
    safe[88:93]=safe[87]*smooth(f[88:93],94.,88.)[:,None]
    safe=sm(safe,1.178)
    # A smoothly returning wrist as the screen leaves the shot.
    prop=np.linalg.inv(cam)@np.array([move(k,x) for k,x in enumerate(safe)])
    # She brings her left wrist past the sweatshirt, then lets the case go.
    # Translate on the camera ray with a shared rigid transform for both hands.
    t=smooth(f,63.,73.7)*smooth(f,82.,77.)
    dt=-.061*t
    move3=(cam@prop)[:,:3,3]
    dt3=move3*(dt/move3[:,2])[:,None]
    prop[:,:3,3]+=(np.linalg.inv(cam)[:,:3,:3]@dt3[:,:,None])[:,:,0]
    wrist=prop[:,None]@grip
    def pose(k):
        v=cam[k]@prop[k]
        coords=group[k]@v[:3,:3].T+v[:3,3]
        return lens[k,:2]+lens[k,2:]*coords[:,:2]/coords[:,2:]
    errors=[]
    for xs in [safe*0.,safe]:
        z=np.array([pose(k) if xs is safe else project(k,x) for k,x in enumerate(xs)])
        q=norm(z-goal)
        show=(weight>.39)&(goal[:,:,0]>0)&(goal[:,:,0]<405)&(goal[:,:,1]<720)
        errors.append([np.round(np.percentile(q[show],[50,85,95]),2).tolist(),
                       [round(np.median(v[m]),2) for v,m in zip(q.T,show.T)]])
    print('Before/after at 405',int(show.sum()),errors,flush=True)
    for k in (0,38,46,50,53,55,57,59,61,64,67,70,72,74,76,79,81,84,87):
        print(k+1,safe[k].round(2),'keys',z[k].round().astype(int).ravel(),flush=True)
    path=OUT/f'transfer_{name}.npz'
    if path.exists():raise FileExistsError(path)
    np.savez_compressed(path,phone=prop,wrist=wrist,fit=safe,sha=d['sha'],
                screen=z,goal=goal,weight=weight,conf=conf,slide=slide,roll=roll,source=SOURCE_SHA)
if __name__=='__main__':fit(sys.argv[1],*[float(x) for x in sys.argv[2:]])
