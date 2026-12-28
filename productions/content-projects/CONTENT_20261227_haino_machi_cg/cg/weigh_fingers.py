"""Follow the overlap of the fingers as she reads and lowers the handset.

In the 405-wide proxy many right fingertips are hidden. Follow the bases,
middle joints and silhouette as well as the original OpenCV endpoint tracks.
Solve one palm translation and three hinge displacements per digit in
camera millimetres. The wrist, thumb pad, phone and camera stay locked.
"""
from cv_cradle import *
import torch as th
from torch.nn import functional as F
th.set_num_threads(3)
th.set_default_dtype(th.float64)

# Screen estimates on the user's film. Each pair is the knuckle of the index
# finger then the pinky, right followed by left. The other two knuckles lie
# on an arc, not a straight line. The hidden tips have much weaker weights.
bases=np.array([
 [1,163,338,168,370,229,339,224,370],
 [59,161,352,165,390,229,355,223,393],
 [76,159,355,161,395,230,358,222,397],
 [94,156,359,162,400,234,364,227,401],
 [102,151,358,158,408,236,367,227,406],
 [105,151,368,154,421,236,366,236,415],
 [108,146,389,145,442,235,378,242,429],
 [111,143,395,141,449,230,384,241,432],
 [114,141,400,132,451,237,400,250,445],
 [120,142,402,133,456,240,403,253,448],
],float)

def array(x):return th.as_tensor(x,dtype=th.float64,device='cpu')
def size(x):return th.sqrt((x*x).sum(-1)+1.e-10)
def magnitude(x):return (x*x).sum()/120.
def norm(x):return np.sqrt(np.sum(x*x,-1))
def normalize(x):return x/np.maximum(1.e-9,norm(x)[...,None])
def rms(x):
    p=x.detach().numpy()
    return np.percentile(norm(p),[50,90,99]).round(3)
def components():
    d=dict(np.load(OUT/'cloth_22_r44j.npz'))
    q=dict(np.load(OUT/'controls_22_vfx14.npz'))
    h=dict(np.load(OUT/'cradle_pivot2.npz'))
    pose=d['camera'][:,None]@h['pose']
    pose[:,:,:3,3]*=1e3
    skin=np.stack([h[s] for s in 'RL'],1)*1000.
    tags=np.stack([q[s+'tags'] for s in 'RL'])
    return d,q,h,pose,skin,tags

def make_basis(pose,skin,tags):
    world=skin@pose[:,1:,:3,:3].transpose(0,1,3,2)+pose[:,1:,None,:3,3]
    # Map each ring centre to a fractional length along one of three
    # phalanges. Skin on the palm fades back to the unchanged forearm.
    basis=np.zeros((2,skin.shape[-2],13))
    ring=np.empty((2,4,38,12),int)
    for j in range(2):
        i=np.where(tags[j]==5)[0]
        basis[j,i,0]=ease(-skin[0,j,i,1],-7.,71.)**1.07
        thumb=np.where(tags[j]==4)[0].reshape(-1,12)
        basis[j,thumb,0]=.411*ease(np.arange(35)[:,None],18.,1.)
        for k in range(4):
            link=np.where(tags[j]==k)[0].reshape(38,12)
            ring[j,k]=link
            co=world[:,j,link].mean(2)
            lengths=norm(np.diff(co,axis=1)).mean(0)
            u=np.r_[0.,np.cumsum(lengths)]
            axis=u[[0,11,22,37]]
            for p,slot in enumerate([0,1+3*k,2+3*k,3+3*k]):
                factor=np.interp(u,axis,np.eye(4)[p])
                # Blend 1 mm either side of the crease to protect the nails.
                factor[1:-1]=.187*factor[:-2]+.626*factor[1:-1]+.187*factor[2:]
                basis[j,link,slot]=factor[:,None]
    return world,basis,ring

def measure(P,d):
    z=P[...,:2]/P[...,2:]
    return d['film'][:,None,None,None,:2]+z*d['film'][:,None,None,None,2:]

def desired(h):
    f=np.arange(1,121)
    goal=h['goal'][:,[5,6,7,8,10,11,12,13]].reshape(120,2,4,2)
    targets=PchipInterpolator(bases[:,0],bases[:,1:])(f).reshape(120,2,2,2)
    r=np.linspace(0.,1.,4)[None,None,:,None]
    root=targets[:,:,0:1]+(targets[:,:,1:2]-targets[:,:,0:1])*r
    root+=np.sin(np.pi*r)*np.array([[[[2.37,-.73]],[[-2.54,-1.18]]]])
    hold=ease(f,111.,97.)[:,None,None]
    up=np.array([[.0,-3.1],[.1,-2.1],[.1,-.2],[.2,.8]])
    # The screen-left index finger hooks around the edge of the device,
    # then slides below the opposite middle finger. The knuckles give a
    # reliable silhouette even when there is no optical flow on the pad.
    bend=np.array([[[-3.1,-5.86],[-4.58,-3.36],[-4.21,-2.37],[-2.64,-.83]],
                   [[.67,-3.29],[.72,-1.17],[1.31,-1.16],[1.21,.71]]])
    release=np.array([[[-.53,-1.44],[-1.31,-1.17],[.06,.23],[.61,.34]],
                      [[1.,-.43],[1.58,1.31],[-1.03,-.32],[-.54,.66]]])
    # Keep bidirectional flow in the observed fingers. Do not chase the
    # disappearing tip through the phone as it rotates towards the ground.
    confidence=np.zeros((120,2,4))
    confidence[:,0]=.58+.36*ease(f,110,115)[:,None]
    confidence[:,1]=1.0
    goal[:,0,:,:]+=up*hold
    m=hold[:,None]
    pip=.508*root+.492*goal+bend*m+release*(1.-m)
    dip=pip*.495+goal*.505+(.24*bend)*m
    target=np.stack((root,pip,dip,goal),3)
    weight=np.stack([np.ones_like(confidence)*.89,.646*confidence+.38,.397*confidence,.989*confidence+.177],3)
    weight[102:109,0,0,1:]*=.246
    return target,weight

def optimize(label,amount=1.,physical=1.,loops=5):
    files=OUT/f'strain_{label}.npz'
    if files.exists():raise FileExistsError(files)
    d,q,h,pose,skin,tags=components()
    N=120
    world,basis,ring=make_basis(pose,skin,tags)
    def onring(x):
        return np.stack([x[:,j,ring[j]] for j in (0,1)],1)
    co=onring(world).mean(-2)
    bb=np.stack([basis[j,ring[j,:,:,0]] for j in range(2)])
    controls=[0,11,22,37]
    center=array(co[:,:,:,controls])
    weights=array(bb[:,:,controls].reshape(2,-1,13))
    film=array(d['film'][:,None,None,None,:])
    ref=measure(center.numpy(),d)
    goal,w=desired(h)
    target=array(goal)
    scale=array(w[...,None])
    # Bounding balls for nearby fingers. Use the measured diameter in this
    # pose instead of assuming a constant radius all the way to the tip.
    k=np.array([0,2,3,5,7,10,13,16,19,22,25,28,30,32,34,35,36,37])
    ball=co[:,:,:,k].reshape(N,-1,3)
    rr=norm(onring(world)-co[:,:,:,:,None]).max(-1)[:,:,:,k].reshape(N,-1)
    slots=len(k)*4
    regions=np.arange(slots*2)//len(k)
    a,b=np.triu_indices(slots*2,k=1)
    different=regions[a]!=regions[b]
    a=a[different];b=b[different]
    sep=norm(ball[:,a]-ball[:,b])
    boundary=rr[:,a]+rr[:,b]
    opposite=(a<slots)&(b>=slots)
    allowed=np.minimum(boundary+np.where(opposite,1.03,.31),sep-.018)
    fi,idx=np.where(sep<allowed+np.where(opposite,29.,14.))
    ii,jj=a[idx],b[idx]
    fixed=array(ball[fi,ii]-ball[fi,jj])
    clear=array(allowed[fi,idx])
    spheres=array(bb[:,:,k].reshape(2,slots,13))
    print('Rings',ball.shape,'active contact pairs',len(fi),flush=True)
    # Gather the near side of the handset into an active set. A point that
    # already grazes an edge may not penetrate any deeper. Offset_surface
    # performs the final compliant skin correction over all five boxes.
    H=pose[:,0]
    local=(world-H[:,None,None,:3,3])@H[:,None,:3,:3]
    D=np.abs(local)-[36.5,6.52,74.85]
    z=norm(D.clip(min=0.))+np.minimum(0.,D.max(-1))
    active=(z<15.)&((np.arange(z.shape[-1])[None,None,:]%2)==0)
    fa,ja,ia=np.where(active)
    current=array(local[fa,ja,ia])
    clamp=array(np.clip(z[fa,ja,ia]-.134,.126,1.134))
    bank=array(basis)
    orient=array(H[:,:3,:3])
    print('Phone',len(fa),'tracking RMS proxy px',rms(array(ref-goal)),flush=True)
    # Smooth the correction over the slow intake of breath. Let it follow
    # the five frames in which she turns the phone and drops it in her lap.
    f=np.arange(N)
    spread=2.51-1.86*ease(f,90.,103.)
    kernel=th.softmax(-.5*array((f[:,None]-f[None,:])/spread[:,None])**2,1)
    lift=array(ease(f,108.,100.))[:,None,None]
    X=th.zeros((N,2*13*3),requires_grad=True)
    opt=th.optim.LBFGS([X],lr=.88,max_iter=23,max_eval=43,line_search_fn='strong_wolfe',
             history_size=43,tolerance_grad=.000157,tolerance_change=.0000001)
    phalanges=th.diff(center,dim=3)
    L=size(phalanges)
    camera_guide=array([[[[1.56,-1.2,-2.],[1.46,-1.2,-2.44],[1.29,-1.12,-2.],[1.36,-.81,-1.54]],
                        [[.59,-1.26,-1.73],[-.796,.38,-1.89],[-.917,.79,-1.68],[-.79,1.19,-1.41]]]])
    def build():
        V=(kernel@X).reshape(N,2,13,3)
        move=(weights@V).reshape(N,2,4,4,3)
        positions=center+move
        uv=positions[...,:2]/positions[...,2:]*film[...,2:]+film[...,:2]
        error=uv-target
        tracking=(scale*(th.sqrt(1.+(error/10.)**2)-1.)).sum()*193./N
        # Maintain the bony segment lengths and prefer a convex curl. The
        # nail and fingertip translate together at the final hinge.
        bone=th.diff(positions,dim=3)
        match=magnitude((size(bone)-L)*array([1.214,1.249,1.231]))
        turn=magnitude((bone-phalanges)*array([.143,.178,.183]))
        arc=magnitude((th.diff(bone-phalanges,dim=3))*.18)
        bias=magnitude(V*array([.124,.145,.182]))+magnitude(X*.067)
        keep=magnitude((move[:,:,:,1]-camera_guide*lift[:,None])*.08)
        ease_off=magnitude(th.diff(V,dim=0)*.513)+magnitude(th.diff(V,n=2,dim=0)*.961)
        balls=(spheres@V).reshape(N,slots*2,3)
        gap=fixed+balls[fi,ii]-balls[fi,jj]
        hit=magnitude(F.relu(clear-size(gap)))
        near=current+((bank@V)@orient[:,None])[fa,ja,ia]
        signed=near.abs()-array([36.5,6.52,74.85])
        actual=size(F.relu(signed))-F.relu(-signed.amax(1))
        phone=magnitude(F.relu(clamp-actual))
        loss=amount*tracking+physical*(match+turn+arc+bias+keep+ease_off)+36.*hit+6.*phone
        return loss,V,uv,error,th.stack([tracking,match,turn,arc,bias,keep,ease_off,hit,phone])
    def closure():
        opt.zero_grad()
        loss=build()[0];loss.backward()
        return loss
    for j in range(int(loops)):
        opt.step(closure)
        with th.no_grad():
            loss,V,uv,error,terms=build()
            print('ITER',j,round(float(loss),3),terms.numpy().round(3),'errors',rms(error),'palm',V[58,:,0].numpy().round(2),flush=True)
    pos=(bank@V).numpy()
    # Rotate ring normals partway into their new tangent. Keep the first
    # ring continuous with the common palm mesh. No finger is detached.
    offset=onring(pos).mean(-2)
    tangent=normalize(np.gradient(co,axis=3))
    new=normalize(np.gradient(co+offset,axis=3))
    vector=np.cross(tangent,new)[...,None,:]
    ray=onring(world)-co[...,None,:]
    a=np.cross(vector,ray)
    b=np.cross(vector,a)/np.maximum(.11,1.+(new*tangent).sum(-1)[...,None,None])
    blend=ease(np.arange(38),1.,9.)[:,None,None]*.79
    for j in (0,1):pos[:,j,ring[j]]+=(a[:,j]+b[:,j])*blend
    skin1=skin+pos@pose[:,1:,:3,:3]
    print('delta mm',np.percentile(norm(pos),[50,90,99,100]),flush=True)
    np.savez_compressed(files,skin=skin1*.001,goal=goal,track=uv.numpy(),previous=ref,anchors=bases,
            source=sha(OUT/'cradle_pivot2.npz'),prior=sha(BUILD/'stay7'/'22.blend'),
            method=sha(__file__),settings=[amount,physical,int(loops)],params=V.numpy())

if __name__=='__main__':optimize(sys.argv[1],*[float(x) for x in sys.argv[2:]])
