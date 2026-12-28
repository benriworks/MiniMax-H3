"""Measure the colour of used cotton and the course of the creases.

Only a few numbers per vertex are retained. The continuous geometry and
its procedural weave remain in Blender. Use the same sleeve pattern in
the reverse angle. Never use a moving image as a screen-facing texture.
"""
from cv_smock import *
from scipy.ndimage import gaussian_filter as smooth
from scipy.interpolate import RBFInterpolator
import warnings

PATTERN=[
# In the 540x960 C34 proxy. Pairs of points on the 3D sample and the
# original at f60. They locate the seams, hem, buttons and elbow.
[36,466,48,470],[57,423,74,423],[82,400,105,398],[118,426,125,441],[123,487,130,492],
[41,524,42,526],[89,544,87,546],[132,546,130,548],
[59,609,51,607],[70,631,63,626],[121,620,117,624],[133,598,132,600],
[67,666,64,663],[99,660,102,665],[135,669,135,666],
[83,701,77,708],[145,704,142,705],[86,738,98,757],[154,726,149,734],
[151,486,150,485],[220,532,236,562],[227,575,248,621],[229,680,253,705],
[207,749,242,760],[247,831,264,821],[145,581,150,585],[162,698,165,701],
[196,512,206,533],[236,490,242,486],[215,421,212,426],
[284,453,257,436],[301,522,305,525],[305,558,322,571],[341,600,355,615],
[326,503,312,506],[374,567,379,601],[264,409,270,423],[317,638,339,670]]
FIELDS=('COTTON_L','COTTON_R','LEFT_SKIRT','RIGHT_SKIRT','WOOL')
def luma(im):return cv.cvtColor(im,cv.COLOR_BGR2GRAY)
def sample_at(g,uv):
    return cv.remap(g,np.float32(uv-.5)[:,None],None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)[:,0]
def track(index,orig):
    q=np.float32(PATTERN)
    u=q[:,2:].copy()
    x=luma(orig[list(index).index(60)])
    warps=[]
    for f,im in zip(index,orig):
        y=luma(im)
        v,s,e=cv.calcOpticalFlowPyrLK(x,y,u,None,winSize=(25,25),maxLevel=3)
        w,t,_=cv.calcOpticalFlowPyrLK(y,x,v,None,winSize=(25,25),maxLevel=3)
        ok=(s*t).ravel().astype(bool)&(np.linalg.norm(w-u,axis=-1)<1.62)&(np.linalg.norm(v-u,axis=-1)<35.)
        shift=v-u
        shift[~ok]=np.median(shift[ok],0)
        warps.append(RBFInterpolator(q[:,:2],(u+shift)-q[:,:2],smoothing=370.))
        if f in (1,60,120):print('Matched',f,int(ok.sum()),'of',len(ok),'median motion',np.round(np.median(shift,0),2))
    return warps
def extracted(n,tag,name):
    out=CAST/f'cloth_{n}_{name}.npz'
    if not name.isalnum() or out.exists():raise ValueError(out)
    c,data,ix,orig,cg=sample(n,tag)
    seated=n==34
    assert n in (30,34)
    base=list(ix).index(60)
    wb=track(ix,orig) if seated else None
    keys=['Cotton • bent sleeve L','Cotton • bent sleeve R','Coat • forepart.001',
          'Coat • resting front' if seated else 'Coat • forepart','Wool front']
    output=dict(source=sha(MASTER),scene=sha(c.scene),movie=sha(clip(c)[0]),take=tag,
                poses=ix,anchors=sha(Path(__file__)))
    # Block out reflected edges and moving contaminants such as a glove.
    fields=[]
    for im,render in zip(orig,cg):
        ref=cv.GaussianBlur(im.astype('f'),(0,0),2.32)
        old=cv.GaussianBlur(render.astype('f'),(0,0),4.74)
        g=luma(im).astype('f')
        crease=cv.GaussianBlur(g,(0,0),1.382)-cv.GaussianBlur(g,(0,0),5.362)
        fields.append((ref,old,crease))
    masks=data['masks'];zbuf=data['depth']
    for i,(key,j) in enumerate(zip(keys,[6,5,9,9,10])):
        width=[48,48,26,26,37][i]
        wrap=('nearest','wrap') if i<=1 else ('nearest','nearest')
        p=data[key]
        samples=[]
        for k,(a,b,d) in enumerate(fields):
            q=p[k,:,:2];z=p[k,:,2]
            if seated:
                u=p[base,:,:2]
                uv=u+wb[k](u)
            else:
                # The wrist turns in the moving shot. Keep this estimate
                # local to the corresponding side of the sleeve.
                uv=q+np.asarray([(-14.,6.),(-1.,-6.),(1.,5.),(-6.,5.),(2.,3.)][i])
            mask=cv.erode(np.uint8(masks[k]==j),np.ones((5,5),'u1'))
            inside=(sample_at(mask,q)>0)&(np.abs(sample_at(zbuf[k],q)-z)<.015*z**2)
            values=sample_at(a,uv)[:,::-1];old=sample_at(b,q)[:,::-1]
            detail=sample_at(d,uv)
            yr=values@[.299,.587,.114];yg=old@[.299,.587,.114]
            inside&=(yr>32.)&(yr<228.)&(yg>15.)&(yg<224.)&(q[:,0]<536.)&(q[:,0]>=4.)
            inside&=(uv[:,0]<536.)&(uv[:,0]>=4.)&(uv[:,1]>3.)&(uv[:,1]<957.)
            # Absolute channel gains approximate a diffuse linear-light
            # correction from the two graded, tone-mapped measurements.
            rgb=np.clip(np.log((values+25.)/(old+25.)),-.823,.697)
            r=np.clip(np.log((yr+22.)/(yg+22.)),-.79,.647)
            stain=(values[:,0]-values[:,2])/(yr+36.)
            matrix=np.c_[r,rgb-r[:,None],np.clip(detail/48.,-.85,.98),stain]
            matrix[~inside]=np.nan
            samples.append(matrix)
        m=np.asarray(samples)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',RuntimeWarning)
            means=np.nanmedian(m,0)
        count=np.sum(np.isfinite(m[:,:,0]),0)
        shape=(-1,width)
        support=np.clip(count/6.,0.,1.).reshape(shape)
        q=np.nan_to_num(means).reshape(-1,width,6)
        # Most of the back and the underside of each sleeve is hidden.
        # Fade to neutral instead of stretching an unreliable estimate.
        for h in range(6):
            size=((.493,.573) if h==4 else (1.38,1.21) if h in (0,5) else (2.59,2.14))
            amount=smooth(support,size,mode=wrap)
            g=smooth(q[:,:,h]*support,size,mode=wrap)
            q[:,:,h]=g/(amount+.064)*np.clip(amount*3.4,0.,1.)
        q=np.dstack([q,smooth(support,(1.07,1.06),mode=wrap)])
        assert np.isfinite(q).all()
        valid=count>2
        print(n,key,len(count),valid.sum(),'luma & gradient',np.percentile(means[valid][:,[0,4]],[10,50,90],axis=0).round(3).T.tolist() if valid.any() else [])
        output[FIELDS[i]]=np.float32(q)
    np.savez_compressed(out,**output)
    print('Saved',out.name,sha(out),flush=True)
if __name__=='__main__':
    for spec in sys.argv[1:]:
        n,t,label=spec.split(':')
        extracted(int(n),t,label)
