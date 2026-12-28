"""C10. Track tufts against the sky from the original and the graded take.

Use separate high and low bands relative to the tracked eye. Below the eye
the hood and roof also enter the threshold; do not use those as hair tips.
The location in the same shot drives the velocity of three groups of locks.
"""
from finish import *
import numpy as np,cv2 as cv
from scipy.ndimage import gaussian_filter1d,median_filter
cv.setNumThreads(2)
DATA=CACHE/'cast'
EARLY=Cut(10,'view5',49)
MEASURE=DATA/'runner-wind.npz'
def silhouette(a,x,y):
    u,w=map(int,np.rint([x,y]))
    gray=cv.cvtColor(a[w-75:w+9,u-132:u+36],cv.COLOR_BGR2GRAY)
    count,mask,box,loc=cv.connectedComponentsWithStats((gray<96).astype('uint8'))
    label=mask[52,106]
    assert label and box[label,cv.CC_STAT_AREA]>600
    yy,xx=np.where(mask==label)
    yy-=75;xx-=132
    def length(a,b):
        v=xx[(yy>=a)&(yy<b)]
        return -np.percentile(v,1.5) if len(v)>=6 else np.nan
    return [length(-52,-30),length(-32,-12),length(-50,-13),
        np.max(xx[(yy<-9)&(yy>=-30)]),-np.min(yy)]

def analyse(path,offset,eyes):
    cap=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
    if offset:cap.set(1,offset)
    metrics=[];city=[];light=[]
    for i in range(120):
        ok,b=cap.read()
        assert ok and int(cap.get(1))==offset+i+1
        u,w=eyes[i]
        metrics.append(silhouette(b,u,w))
        if i%5:continue
        # Restrict the urban samples to the skyline beside the actor.
        x=780 if u<570 else 69
        a=b[833:956,x:x+223]
        y=cv.cvtColor(a,cv.COLOR_BGR2GRAY).astype(float)
        grad=np.hypot(cv.Sobel(y,-1,1,0),cv.Sobel(y,-1,0,1))*.125
        city.append([y.mean(),y.std(),*np.percentile(grad,[50,92]),*a.mean((0,1))[::-1]])
        light.append([*np.median(b[411:499,208:867,::-1],(0,1)),*np.median(b[669:715,x:x+215,::-1],(0,1))])
    cap.release()
    m=np.array(metrics)
    assert np.isfinite(m).all()
    return m,np.array(city),np.array(light)
def summary(tag,a,c,l):
    print(tag,'city mean sd detail 50,92 and RGB',np.round(np.median(c,axis=0),1))
    print(tag,'sky upper and lower',np.round(np.median(l,axis=0),1))
    print(tag,'hair high, middle, both, fringe, crown')
    print(np.round([np.median(a[q:r],axis=0) for q,r in [(0,15),(24,42),(53,69),(81,95),(100,120)]],1))
def measure():
    ref=np.load(DATA/'profile_10_x1.npz')['markers'][:,0]
    proj=np.load(DATA/'runner-view5.npz')
    assert sha(MASTER)==SOURCE_SHA and proj['scene']==sha(EARLY.scene)
    old=clip(EARLY)[0]
    a,c,l=analyse(MASTER,EARLY.start,ref)
    b,d,m=analyse(old,0,ref)
    baseline=np.array([52.5,61.5])
    extent=np.array([31.,25.])
    target=(a[:,:2]-baseline)/extent
    target=median_filter(target,size=(3,1))
    wind=np.clip(gaussian_filter1d(target,1.49,axis=0),0.,1.22)
    # Hysteresis between the anchored roots and the free ends.
    trace=np.gradient(wind,axis=0)
    bend=np.clip(wind-.85*trace,.0,1.207)
    state=dict(ref=ref,obs=a,old=b,sky=l,city=c,wind=wind,bend=bend,source=SOURCE_SHA,scene=sha(EARLY.scene),clip=sha(old))
    if not MEASURE.exists():np.savez_compressed(MEASURE,**state)
    else:
        before=np.load(MEASURE)
        assert all(np.array_equal(before[k],v) for k,v in state.items())
    summary('Original',a,c,l);summary('view5',b,d,m)
def check():
    q=np.load(MEASURE)
    assert q['source']==SOURCE_SHA and q['scene']==sha(EARLY.scene)
    film=clip(CUTS[10])[0]
    a,c,l=analyse(film,0,q['ref'])
    summary(CUTS[10].ident,a,c,l)
    errors={}
    for tag,series in [(EARLY.tag,q['old']),(CUTS[10].tag,a)]:
        gap=np.abs(series-q['obs'])
        errors[tag]=dict(median=np.median(gap,axis=0).round(3).tolist(),
                         mean=gap.mean(axis=0).round(3).tolist(),
                         p90=np.percentile(gap,90,axis=0).round(3).tolist())
        print(tag,errors[tag])
    dst=QC/'rooftop'
    dst.mkdir(exist_ok=True,parents=True)
    jput(dst/f'{CUTS[10].ident}-hair.json',dict(source=SOURCE_SHA,comparison=sha(film),samples=len(a),errors=errors))
if __name__=='__main__':
    {'measure':measure,'check':check}[sys.argv[1]]()
