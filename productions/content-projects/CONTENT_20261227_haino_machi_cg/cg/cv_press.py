"""C22. Measure grief cues in three phases on the same 3D face and clothing.

Construct fields of relative pigment and low-relief compression in millimetre
coordinates. Exclude the moving eyes, teeth, nose openings and hair. Keep the
moving beads independent of the crease relief. No screen plates in the shot.
"""
from reel import *
from finish import clip,verified_part
import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d
cv.setNumThreads(3)
D=CACHE/'cast'
DEST=STORE/'Source'/VERSION/'Performance'/'sculpt'
SZ=720
def ease(a,lo,hi):
    x=np.clip((a-lo)/(hi-lo),0.,1.)
    return x*x*(3.-2.*x)
def gauss(a,s):
    return cv.GaussianBlur(a,(0,0),s,borderType=cv.BORDER_REFLECT)
def norm(a):
    return np.linalg.norm(a,axis=-1)
def neutral():
    d=np.load(D/'wrap_22.npz')
    x,y,z=d['base'][:468].T.astype('f')*1000.
    x=x*(1.+.34*ease(-y,76.,29.))
    return np.stack([x/218.+.5,(z-11.)/218.+.5],axis=-1)
def raster():
    dst=neutral()*SZ-.5
    tri=np.array(jget(SOURCE/'faces.json')['faces'],int)
    ind=np.zeros((SZ,SZ,3),np.int32)
    bary=np.zeros((SZ,SZ,3),'f')
    for ids in tri:
        a,b,c=dst[ids]
        t=np.stack((b-a,c-a),axis=1)
        if abs(np.linalg.det(t))<.001:continue
        x1,y1=np.maximum(0,np.floor(np.minimum.reduce([a,b,c])).astype(int))
        x2,y2=np.minimum(SZ-1,np.ceil(np.maximum.reduce([a,b,c])).astype(int))
        u,v=np.meshgrid(np.arange(x1,x2+1),np.arange(y1,y2+1))
        flat=np.stack([u.ravel(),v.ravel()],axis=1)
        p=(flat-a)@np.linalg.inv(t).T
        inside=(p.min(1)>=-1e-5)&(p.sum(1)<=1.00001)
        if not inside.any():continue
        p=p[inside]
        xi,yi=flat[inside].T
        ind[yi,xi]=ids
        bary[yi,xi]=np.c_[1.-p.sum(1),p]
    present=(bary.sum(2)>.95).astype('uint8')
    inset=cv.distanceTransform(present,cv.DIST_L2,5)*(218./SZ)
    # More than a millimetre clear of eyelid and inner-lip boundaries.
    return ind,bary,inset

def paint(kept,lookup):
    idx,w,support=lookup
    def at(im,xy):
        uv=np.einsum('ijk,ijkl->ijl',w,xy.astype('f')[idx])
        result=cv.remap(im,uv,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        return np.log(16.+result.astype('f'))
    def gray(img):return .255*img[:,:,2]+.56*img[:,:,1]+.185*img[:,:,0]
    x=(np.arange(SZ,dtype='f')+.5)*218./SZ-109.
    z=x[:,None]+11.
    y=abs(x[None]-.3+.014*z)
    valid=ease(support,1.14,4.8)*ease(z,88.,74.)*ease(y,81.,56.)*ease(z,-69.,-55.)
    # The dark rim of an open mouth is an edge, not a valley in the cheeks.
    mouth=ease(abs(z+25.),6.,1.)*ease(y,25.,14.)
    rim=ease(abs(z-43.),9.5,4.)*ease(y,13.,22.)*ease(y,53.,45.)
    nostril=ease(abs(z+1.),6.,2.)*ease(y,4.,8.)*ease(y,19.,14.)
    # Suppress specular flow from the clear beads down the cheek.
    droplets=ease(abs(y-29.+.01*z),8.5,3.)*ease(z,41.,32.)*ease(z,-18.,-5.)
    safe=valid*(1.-.993*np.maximum.reduce([mouth,rim,nostril]))
    safe*=1.-.67*droplets
    lip=ease(y,27.,16.)*ease(abs(z+25.),16.,5.)
    crease=ease(y,3.,10.)*ease(y,24.,14.)*ease(z,39.,53.)*ease(z,82.,74.)
    chin=ease(z,-28.,-45.)*ease(z,-64.,-56.)*ease(y,44.,32.)
    cheeks=ease(y,19.,30.)*ease(y,55.,42.)*ease(z,15.,.0)*ease(z,-49.,-37.)
    lid=ease(z,36.,31.)*ease(z,19.,28.)*ease(y,10.,23.)*ease(y,60.,49.)
    conf=np.maximum.reduce([crease,chin,cheeks,lid])
    # Median in face coordinates suppresses single-frame blocking and glare.
    rms=[]
    for block in kept:
        rg=[];high=[];tiny=[]
        for original,goal,cg,guide in block:
            a=at(original,goal)
            b=at(cg,guide)
            diff=a-b
            col=gauss(diff,5.13)
            lum=gray(diff)
            detail=gauss(lum,2.28)-gauss(lum,8.48)
            rg.append(col);high.append(detail)
            t=gray(a)
            tiny.append(gauss(t,3.2)-gauss(t,12.4))
        m=np.median(np.stack(rg),axis=0)
        fine=np.median(np.stack(high),axis=0)
        relief=np.median(np.stack(tiny),axis=0)
        certainty=ease(np.std(np.stack(high),axis=0),.155,.011)
        hue=m-gray(m)[:,:,None]
        base=gray(m)
        # Outlier rejection for occluded temples, saturated whites and shadows.
        k=1.752*np.tanh(base*2.91)*.418
        k+=1.81*fine*(.73+.27*certainty)
        k-=.124*conf*ease(relief,.045,-.097)
        delta=(k[:,:,None]+2.31*hue+lip[:,:,None]*[.045,.001,.073])
        delta=delta*safe[:,:,None]
        tone=np.exp(np.clip(delta,-.914,.491))
        rms.append(np.float32(tone))
        if len(rms)==2:
            # As the chin contracts, the skin under the lip moves toward the
            # centre. Corrugators gather vertically on both sides of the nose.
            mask=conf*valid*(1.-droplets*.981)
            r=mask*np.tanh(6.844*relief)*(.542+.372*certainty)
            for sign in (-1.,1.):
                ridge=sign*(7.04+.159*(z-54.))+.767*np.sin(.19*z+sign)+.495
                dx=x[None]-ridge
                r+=crease*(.286*np.exp(-((dx-sign*2.86)/2.79)**2)-.72*np.exp(-(dx/1.339)**2))
                d=x[None]-(sign*(18.3-.284*(z+2.))-.742)
                r+=cheeks*(.164*np.exp(-((d-sign*4.)/3.31)**2)-.334*np.exp(-(d/1.7)**2))
            r-=.273*chin*np.exp(-((z+46.7-.23*y)/1.604)**2)
            emboss=np.clip(gauss(r,1.664),-1.,1.)
    return rms,emboss
def png(path,value):
    assert not path.exists() and np.isfinite(value).all()
    ok=cv.imwrite(str(path),np.uint16(np.rint(np.clip(value[::-1],0,1)*65535)),[cv.IMWRITE_PNG_COMPRESSION,4])
    assert ok and cv.imread(str(path),cv.IMREAD_UNCHANGED).dtype==np.uint16
    return sha(path)
def coat(u,v,positions):
    def band(img):
        z=cv.cvtColor(img,cv.COLOR_BGR2GRAY)
        a=np.log(13.+z.astype('f'))
        mid=gauss(a,4.611)
        return z,gauss(a,1.91)-mid,mid-gauss(a,11.612)
    za,ha,da=band(u)
    zb,hb,db=band(v)
    # A half-resolution depth and orientation test eliminates the underside of
    # the sleeve. Elbows can hide the upper part, especially at the end.
    p=positions.reshape(2,123,76,3)
    q=p[:,:,:,:2]*.5-[.25,358.25]
    z=p[:,:,:,2]
    a=np.gradient(q,axis=1)
    b=np.roll(q,-1,2)-np.roll(q,1,2)
    n=a[:,:,:,0]*b[:,:,:,1]-a[:,:,:,1]*b[:,:,:,0]
    sign=np.where(n<0.,-1.,1.)
    selected=(z<z.mean(2)[:,:,None]-.014)&(abs(n)>1.62)
    k=np.sign(np.sum(sign*selected,(1,2)))[:,None,None]
    x,y=np.rint(q.reshape(-1,2)).astype(int).T
    h,w=za.shape
    ok=((x>4)&(x<w-5)&(y>3)&(y<h-3)).reshape(z.shape)
    xi=x.clip(0,w-1);yi=y.clip(0,h-1)
    depth=np.full((h,w),9.,np.float32)
    np.minimum.at(depth,(yi,xi),z.ravel())
    limit=cv.erode(depth,np.ones((5,5),'uint8'))[yi,xi].reshape(z.shape)
    trust=ok*ease(z-limit,.034,.005)*ease(n*k,.12,4.38)
    qp=q.reshape(246,76,2).astype('f')
    def at(arr):return cv.remap(arr,qp,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE).reshape(z.shape).astype('f')
    src=at(za);cg=at(zb)
    trust*=ease(src,9.,21.)*ease(src,107.,52.)*ease(cg,13.,26.)*ease(cg,83.,57.)
    trust*=ease(abs(q[:,:,:,0]-270.),53.,88.)
    shade=.661*at(ha)+at(da)
    reference=.661*at(hb)+at(db)
    return np.stack([shade,reference,trust]).astype('f')

def combine_fields(samples):
    val=np.stack(samples)
    a,b,w=val.transpose(1,0,2,3,4)
    def relax(f,r1,r2):return gaussian_filter1d(gaussian_filter1d(f,r1,axis=1,mode='nearest'),r2,axis=2,mode='wrap')
    def L(x):return (x*w).sum(0)/np.maximum(.03,w.sum(0))
    field=L(np.tanh(7.1*(a-.674*b)))
    strength=np.clip(.186*L(abs(a))/np.maximum(.011,L(abs(b))),.1,1.)
    weight=ease(w.sum(0),1.61,12.47)
    t=np.arange(123)[None,:,None]
    blend=ease(t,16.,30.)*ease(t,103.,91.)
    sculpt=relax((field+.24*(field-relax(field,2.21,3.81)))*weight,.627,.984)*blend
    f=weight>.621
    return sculpt,strength,np.percentile(abs(L(a))[f],[25,50,95]),np.percentile(abs(L(b))[f],[25,50,95])
def decode(c,negative):
    if negative:
        cap=cv.VideoCapture(str(MASTER))
        cap.set(cv.CAP_PROP_POS_FRAMES,c.start)
    else:
        part=clip(c)[0];verified_part(c,part)
        cap=cv.VideoCapture(str(part))
    return cap

def study(tag):
    shot=Cut(22,'stay7',54)
    assert sha(MASTER)==SOURCE_SHA and shot.checked(True)
    pos=np.load(D/'hideout22_stay7.npz')
    assert pos['scene']==sha(shot.scene)
    orig=np.load(D/'wrap_22.npz')['uv']
    feature=pos['face'];arms=pos['cloth']
    neg=decode(shot,True)
    clip0=decode(shot,False)
    frames=[[6,13,21,27,33],[49,59,68,78,85,92,99],[111,114,116,118,120]]
    stills=[[] for _ in frames];cloth=[]
    for f in range(1,121):
        ok,a=neg.read();ok1,b=clip0.read();assert ok and ok1
        for j,seq in enumerate(frames):
            if f in seq:
                # Restrict working images to the face. Only relative material
                # response and relief are saved, never a moving background.
                stills[j].append((a[320:910,240:820].copy(),orig[f-1,:468]-[240,320],
                     b[320:910,240:820].copy(),feature[f-1,:,:2]-[240,320]))
        if f%2==0:
            def crop(img):return cv.resize(img[716:1576],(540,430),interpolation=cv.INTER_AREA)
            cloth.append(coat(crop(a),crop(b),arms[f-1]))
    neg.release();clip0.release()
    sculpt,gain,z1,z2=combine_fields(cloth)
    print('60 frames. Median absolute registered sleeve shading, from 25 to 95 percentile',z1,z2,flush=True)
    tone,height=paint(stills,raster())
    out=DEST/tag;out.mkdir(parents=True,exist_ok=False)
    uid={}
    for k,t in enumerate(tone):uid[f'pigment{k}.png']=png(out/f'pigment{k}.png',t*.5)
    uid['press.png']=png(out/'press.png',.5+.5*height)
    np.savez_compressed(out/'darts.npz',shape=sculpt,gain=gain,face=neutral())
    uid['darts.npz']=sha(out/'darts.npz')
    jput(out/'calibration.json',dict(negative=SOURCE_SHA,shot=sha(shot.scene),video=sha(clip(shot)[0]),
        observations=sha(D/'hideout22_stay7.npz'),solver=sha(D/'wrap_22.npz'),expression=frames,
        elbow=list(range(2,121,2)),values=[z1.tolist(),z2.tolist()],outputs=uid,opencv=cv.__version__))
    print('relief',np.percentile(height,[0,1,99,100]),'sleeve',np.percentile(sculpt,[0,1,99,100]))
    for i,v in enumerate(tone):print(i,np.percentile(v,[1,5,90,99]))
if __name__=='__main__':study(sys.argv[-1])
