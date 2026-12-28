"""Measure the evening light over the rooftops of 'Hai no Machi'.

A small two-dimensional set of colour stops drives a world shader. Distant
architecture, antennae and outlines are rejected. Neither the source frames
nor a background matte are included in Blender.
"""
from rooftop_view import *
from finish import TONE,clip
import cv2 as cv
from scipy.interpolate import PchipInterpolator
from functools import lru_cache
cv.setNumThreads(2)
U=np.array([0.,.265,.461,.635,.81,1.])
Z=np.array([0.,.013,.029,.052,.083,.123,.175,.222,.28])
Z_DASH=np.array([0.,.021,.047,.073,.101,.145,.193,.238,.287,.337,.401])
def basis(n):
    if n==10:
        return (np.cos(.11),np.sin(.11),0.),.293
    if n==1:
        a=np.radians(115.87)
        return (np.sin(a),-np.cos(a),0.),.405
    return (0.,1.,0.),.294

def points(n,f):
    # Normalised world-space directions from the actual scene and focal length.
    k=rays(n)[f-1]
    x,y=np.meshgrid(np.arange(13,1080,23),np.arange(7,790 if n==10 else 395,10))
    a=k[0]+k[1]*(x[...,None]+.5)/1080.+k[2]*(y[...,None]+.5)/1920.
    a/=np.linalg.norm(a,axis=-1,keepdims=True)
    axis,spread=basis(n)
    u=(a@axis+spread)/(spread*2.)
    z=a[...,2]
    return x,y,u,z

@lru_cache(None)
def rays(n):
    t='view5' if n==10 else EARLY[n]
    a=np.load(DIR/f'camera-{n}-{t}.npz')
    assert a['source']==sha(BUILD/t/f'{n:02d}.blend') and a['look']=='AgX - Medium High Contrast'
    return a['rays']

def samples(path,frame_numbers,scene,offset=0):
    v=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
    assert v.isOpened()
    out=[]
    try:
        for f in sorted(set(frame_numbers)):
            ok=v.set(1,f+offset-1)
            ok,bgr=v.read()
            assert ok and int(v.get(1))==f+offset
            a=cv.cvtColor(bgr[:803 if scene==10 else 402],cv.COLOR_BGR2RGB)
            x,y,u,z=points(scene,f)
            mean=cv.blur(a.astype(np.float32),(13,11))[y,x]
            sigma=np.sqrt(np.clip(cv.blur(a.astype(np.float32)**2,(13,11))[y,x]-mean**2,0,None))
            valid=(sigma.max(-1)<6.5)&(z>.004)&(mean[:,:,1]>97)&(mean[:,:,2]>105)
            if scene==10:
                # The top of the late blue sky is darker than the glow in
                # 01-03. Stop at the first opaque edge (hair or roofs).
                valid=(sigma.max(-1)<6.2)&(z>.004)&(mean[:,:,2]>90)
                valid &= np.cumsum((mean[:,:,1]<69)|(mean[:,:,2]<90),axis=0)<1
                out.append(dict(frame=f,x=x,y=y,u=u,z=z,rgb=mean,valid=valid))
                continue
            # Discard a second type of false positive: bright flat roofs very
            # near the horizon which do not form a continuous path to the sky.
            valid &= ((mean[:,:,1]>106)&(mean[:,:,2]>122)) | (z>.035)
            valid &= np.cumsum((mean[:,:,1]<85)|(mean[:,:,2]<90),axis=0)<1
            out.append(dict(frame=f,x=x,y=y,u=u,z=z,rgb=mean,valid=valid))
    finally:v.release()
    return out

def cells(a,grid):
    v=np.interp(a,grid,np.arange(len(grid)))
    return np.maximum(1.-np.abs(np.arange(len(grid))[None,:]-v[:,None]),0.)

def field(rows,Z=Z):
    u,z,c=[np.concatenate([q[k][q['valid']] for q in rows]) for k in ('u','z','rgb')]
    H,W=len(U),len(Z)
    M=(cells(u,U)[:,:,None]*cells(z,Z)[:,None,:]).reshape(len(z),-1)
    e=np.eye(H*W).reshape(H,W,-1)
    Dx=np.diff(e,n=2,axis=0).reshape(-1,H*W)
    Dy=np.diff(e,n=2,axis=1).reshape(-1,H*W)
    # Smooth between elevation and azimuth stops without averaging away
    # the warmer, narrow line of light above the horizon.
    P=np.vstack([Dx*.654,Dy*.344,np.diff(e,axis=1).reshape(-1,H*W)*.168])
    Wt=np.ones(len(c))
    for _ in range(9):
        r=M.T*Wt
        estimate=np.linalg.solve(r@M+(P.T@P)*len(c)*.0007,r@c)
        delta=np.linalg.norm(M@estimate-c,axis=1)
        Wt=np.minimum(1.,12./np.maximum(.01,delta))
    print('patches',len(c),'angular model deviation',np.percentile(delta,[50,90]).round(2),flush=True)
    sky=estimate.reshape(H,W,3)
    # Never extrapolate high values above the last visible ray.
    used=Z<np.max(z)+.027
    sky[:,~used]=sky[:,used][:,[-1]]
    return np.clip(sky,15.,246.)

@lru_cache(None)
def ocio():
    sys.path.insert(0,str(CACHE/'tools/ocio'))
    import PyOpenColorIO as oc
    cfg=oc.Config.CreateFromFile(str(Path(BLENDER).parent/'5.1/datafiles/colormanagement/config.ocio'))
    lin=cfg.getColorSpace('scene_linear').getName()
    group=oc.GroupTransform([oc.LookTransform(lin,lin,'AgX - Medium High Contrast'),
                             oc.DisplayViewTransform(lin,'sRGB','AgX')])
    return cfg.getProcessor(group,oc.TRANSFORM_DIR_INVERSE).getDefaultCPUProcessor()

def linear(g,n):
    y,trim,sat,bloom=TONE[n]
    luma=g@np.array([.2126,.7152,.0722])
    target=luma[...,None]+(g-luma[...,None])/sat
    px=np.arange(256)
    raw=[]
    for j,o in enumerate(trim):
        anchors=[0,16,48,96,156,211,255]
        lut=PchipInterpolator(anchors,np.array(y)+o*np.array([0,.26,.71,1.,1.,.5,0.]))(px)
        output=lut+bloom*(1.-lut/255)*np.clip((lut-149.)*2.34,0.,255.)
        raw.append(np.interp(target[:,:,j]+.7,output,px))
    rgb=np.ascontiguousarray(np.clip(np.stack(raw,axis=-1),2.,248.)/255.,dtype=np.float32)
    ocio().applyRGB(rgb)
    # Small variation in the shader from noise and atmospheric scattering.
    return np.clip(rgb*1.019,.0015,24.)

FIT={1:[2,31,67,115],2:[1,16,21,63,72,83,90,99,108,116],3:[3,19,36,58,77,93,111,120]}
HOLD={1:[12,60,106],2:[7,28,36,57,68,74,86,120],3:[1,11,42,64,95,105,117]}
FIT[10]=[1,27,43,68,84,103,120]
HOLD[10]=[6,29,49,61,78,86,95,110,119]
def fit(label,dash=False):
    assert label.isalnum() and sha(MASTER)==SOURCE_SHA
    obs={n:samples(MASTER,FIT[n],n,CUTS[n].start) for n in ([10] if dash else EARLY)}
    groups=[(10,obs[10])] if dash else [(1,obs[1]),(2,obs[2]+obs[3])]
    heights=Z_DASH if dash else Z
    for n,rows in groups:
        col=field(rows,heights)
        result=linear(col,n)/(.938 if n==10 else 1.)
        path=DIR/f'{label}-world-{n}.npz'
        if path.exists():
            a=np.load(path)
            assert np.allclose(a['rgb'],result) and np.allclose(a['display'],col)
        else:
            axis,spread=basis(n)
            np.savez_compressed(path,source=SOURCE_SHA,rgb=result,display=col,heights=heights,bands=U,axis=axis,spread=spread)
        print(n,'range',result.min(),result.max(),'left & right RGB',np.round(col[[0,-1]][:,[1,4,6]]).astype(int).tolist())

def compare(field_name,shots):
    assert field_name.isalnum() and sha(MASTER)==SOURCE_SHA
    (QC/'rooftop').mkdir(exist_ok=True,parents=True)
    for n in shots:
        # Held out before fitting. Use exactly the same window and pixel
        # coordinates for all three decoded shots, omitting mixed edges.
        c=CUTS[n]
        tag='view5' if n==10 else EARLY[n]
        assert c.tag!=tag and not set(HOLD[n])&set(FIT[n])
        initial=Cut(n,tag,c.spp)
        src=MASTER
        old,new=(clip(q)[0] for q in [initial,c])
        d=np.load(DIR/f'camera-{n}-{c.tag}.npz')
        assert d['source']==sha(c.scene) and np.allclose(rays(n),d['rays'],rtol=1e-6,atol=1e-7)
        mats=[samples(p,HOLD[n],n,offset) for p,offset in [(src,c.start),(old,0),(new,0)]]
        measured=[]
        counts=[]
        for a,b,e in zip(*mats,strict=True):
            assert a['frame']==b['frame']==e['frame']
            valid=a['valid']&b['valid']&e['valid']
            counts.append(int(valid.sum()))
            if valid.any():measured.append(np.stack([q['rgb'][valid] for q in (a,b,e)],axis=1))
        rgb=np.concatenate(measured,axis=0)
        def score(i):
            delta=rgb[:,i]-rgb[:,0]
            norms=np.linalg.norm(delta,axis=1)
            return dict(rgb_mae=round(float(np.abs(delta).mean()),3),
                median_rgb_distance=round(float(np.median(norms)),3),
                p90_rgb_distance=round(float(np.quantile(norms,.9)),3),
                bias_rgb=np.round(delta.mean(0),2).astype(float).tolist())
        info=dict(shot=c.ident,source=SOURCE_SHA,sky=sha(DIR/f'{field_name}-world-{2 if n==3 else n}.npz'),
                  hold=HOLD[n],per_frame=counts,common_patches=len(rgb),
                  old=dict(id=initial.ident,mp4=sha(old),**score(1)),
                  new=dict(id=c.ident,mp4=sha(new),**score(2)))
        print(c.ident,counts,len(rgb),'mean abs RGB',info['old']['rgb_mae'],'to',info['new']['rgb_mae'],flush=True)
        jput(QC/'rooftop'/f'{c.ident}-sky.json',info)
if __name__=='__main__':
    op,label=sys.argv[1:3]
    if op in ('fit','dash'):fit(label,op=='dash')
    elif op=='compare':compare(label,list(map(int,sys.argv[3:])) or list(EARLY))
    else:raise ValueError(op)
