"""Shot 24. Trace the edge against the sky, the nape and the shoulder during the turn."""
from finish import *
import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d
cv.setNumThreads(2)
PRIOR=Cut(24,'sideI',44)
SPOT=CACHE/'cast'/'look_back02'
PROFILE=CACHE/'cast'/'profile_24.npz'

def signature(img,f,hair):
    # Anchor bands to the original view. Avoid the sleeve on the far side
    # of the head, the horizon, and the two antennae at image left.
    l,c,r,top,_,_=np.int32(hair)
    a=img[287:1215,500:1078]
    bgr=cv.GaussianBlur(a,(5,5),.87)
    y=cv.cvtColor(bgr,cv.COLOR_BGR2GRAY)
    top=int(top)-287
    c=int(c)-500
    s=(615-top-287)/145.
    outline=y[:332]<105
    ret,lab,st,cc=cv.connectedComponentsWithStats(np.uint8(outline),connectivity=8)
    mask=lab==lab[int(top+81*s),c]
    assert mask.sum()>10000,(f,st[1:])
    ys,xs=np.nonzero(mask)
    def edges(k,t,lo=.02):
        xx=xs[(ys>=int(top+k*s))&(ys<int(top+t*s))]
        assert len(xx)>0,(f,k)
        return (np.percentile(xx,[lo*100,100-lo*100])+500.).tolist()
    def boundaries(k,t,lo=.05):
        yy=ys[(xs>=int(c+k*s))&(xs<int(c+t*s))]
        return (np.percentile(yy,lo*100)+287. if len(yy)>0 else np.nan)
    # Dark hair at the bottom of the haircut. The clothing starts below the
    # sampled window. Censor columns that never meet the hair / sky edge.
    yy=np.arange(563,705)
    neck=[]
    for frac in (0.,.16,.32):
        u=c+int(s*100*frac)
        q=(y[yy-287,u-6:u+7]<41)
        first=np.argmax(~q,axis=0)
        first[q[-1] & (first==0) & q[0]]=len(q)
        neck.append(float(np.median(first)+568))
    # The near sleeve is the first dark component after the parapet.
    # Use a minimum run so a pole or isolated deep shadow is left out.
    ax=[]
    for t in (743,782,851,943,1043,1130):
        z=np.mean(y[t-292:t-281],axis=0)
        z=cv.GaussianBlur(z[None,:],(7,1),1.47)[0]
        # Work back from the body centre. Suppress isolated bright creases.
        width=10 if t<=782 else 18
        band=np.convolve((z>=(78 if t<=851 else 59)).astype(float),np.ones(width),'valid')
        x=np.flatnonzero(band[:c-26]>width-.5)
        ax.append(500+int(x[-1]+width) if len(x)>0 else np.nan)
    tex=np.median(bgr[830-287:983-287,718-500:936-500],(0,1))[::-1]
    pix=np.median(bgr[top+int(44*s):top+int(91*s),c-30:c+40],(0,1))[::-1]
    core=edges(61,110)
    high=edges(8,45,.004)
    return np.r_[min(ys)+287,boundaries(-40,39,.02),high,core,neck,ax,tex,pix]

def scan(path,start):
    assert path.exists()
    hair=np.load(PROFILE)['hair']
    assert hair.shape==(120,6)
    movie=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
    rows=[]
    try:
        movie.set(cv.CAP_PROP_POS_FRAMES,start)
        for k,h in enumerate(hair):
            ok,img=movie.read()
            assert ok and int(movie.get(1))==start+k+1 and img.shape==(1920,1080,3)
            rows.append(signature(img,k+1,h))
    finally:movie.release()
    return np.array(rows)

def code():
    import hashlib
    return hashlib.sha256(Path(__file__).read_text(encoding='utf-8-sig').rstrip().encode('utf8')).hexdigest()

def measure():
    SPOT.mkdir(parents=True,exist_ok=True)
    path=SPOT/'profile.npz'
    old=clip(PRIOR)[0]
    if path.exists():
        m=np.load(path)
        assert m['video']==sha(old) and m['profile']==sha(PROFILE) and m['source']==SOURCE_SHA
        assert m['script']==code()
        return m['master'],m['prior']
    assert sha(MASTER)==SOURCE_SHA
    a=scan(MASTER,PRIOR.start);b=scan(old,0)
    if not np.all(np.isfinite(a+b)):raise ValueError('missing silhouettes')
    np.savez_compressed(path,master=a,prior=b,profile=sha(PROFILE),video=sha(old),
            script=code(),source=SOURCE_SHA)
    return a,b

def report(x,y):
    # Width of the loose hair above the temples relative to the mid-head.
    def gust(z):return (z[:,3]-z[:,2])/np.maximum(z[:,5]-z[:,4],80.)
    diff=np.abs(x-y)
    return dict(count=len(x),crown=float(np.abs(x[:,1]-y[:,1]).mean().round(2)),
        upper_edges=float(diff[:,2:4].mean().round(2)),mid_edges=float(diff[:,4:6].mean().round(2)),
        nape=float(diff[:,6:9].mean().round(2)),shoulder=float(diff[:,9:12].mean().round(2)),arm=float(diff[:,12:15].mean().round(2)),
        cotton_rgb=np.median(y[:,15:18],0).tolist(),hair_rgb=np.median(y[:,18:21],0).tolist(),
        upper_width_ratio_in_gust=float(np.mean(gust(y)[104:]).round(4)))

def inspect():
    a,b=measure()
    for f in [1,33,60,78,96,101,105,108,111,114,117,120]:
        print(f,*[np.rint(u[f-1]).astype(int).tolist() for u in (a,b)])
    print('ref',report(a,a))
    print('prior',report(a,b))

def drive():
    a,_=measure()
    # Near the end a gust broadens the crown. Transfer its strength to
    # moving locks only. Maintain individual oscillation around the apex.
    ratio=(a[:,3]-a[:,2])/(a[:,5]-a[:,4])
    k=np.arange(1,121)
    steady=np.median(ratio[79:94])
    strong=np.percentile(ratio[103:],92)
    span=np.clip((ratio-steady)/max(.08,strong-steady),0.,1.1)
    speed=gaussian_filter1d(span,.94,mode='nearest')*np.interp(k,[1,91,100,106],[0.,0.,.35,1.])
    print('gust',steady,strong,speed[90:].round(2))
    target=SPOT/'gust.npz'
    source=sha(SPOT/'profile.npz')
    if target.exists():
        info=np.load(target)
        assert info['source']==source and np.allclose(info['strength'],speed)
    else:np.savez_compressed(target,source=source,strength=speed,original=SOURCE_SHA,prior=sha(PRIOR.scene))

def check():
    a,b=measure()
    m=clip(CUTS[24])[0]
    new=scan(m,0)
    assert np.isfinite(new).all()
    info={key:report(a,x) for key,x in [('reference',a),(PRIOR.tag,b),(CUTS[24].tag,new)]}
    for k,v in info.items():print(k,v)
    jput(QC/'look-back.json',dict(cut=24,source=SOURCE_SHA,output=sha(m),
         unit='screen pixels at 1080, tracking bands from the reference, not unseen validation',
         observations=info))
if __name__=='__main__':{'show':inspect,'drive':drive,'check':check}[sys.argv[1]]()
