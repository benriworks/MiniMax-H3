"""Visibility-limited widths across the upper part of the gloved hand in C30.

The projected motion of the metacarpals defines the scanline locations for
both source and take. Use the image to find each edge separately. Reject
low contrast, merged silhouettes and clipped thresholds.
"""
from cv_pendant import *
from finish import clip
cv.setNumThreads(2)
BASE='oil12'
def lanes():
    p=np.load(CAST/f'controller_{BASE}.npz')
    assert sha(BUILD/BASE/'30.blend')==str(p['scene'])
    P=p['projection']
    r=P@p['frames'][:,1]
    s=P@p['frames'][:,2]
    gauntlet=project(s,np.array([[0,0,v] for v in [.161,.108,.067,.031]]))
    joint=project(r,np.zeros((1,3)))
    palm=project(r,p['hand'][:,:504].reshape(120,14,36,3).mean(2)[:,[5,7,9,11,13]])
    line=np.concatenate([gauntlet,joint,palm],axis=1)
    diff=np.gradient(gaussian_filter1d(line,1.04,axis=1),axis=1)
    direction=diff/np.maximum(.01,np.linalg.norm(diff,axis=-1,keepdims=True))
    cross=direction[:,:,[1,0]]*[1.,-1.]
    x=np.arange(-154.,155.)
    y=np.arange(-4.,5.)
    return line[:,:,None,None]+direction[:,:,None,None]*y[:,None,None]+cross[:,:,None,None]*x[:,None]

def limits(gray,uv):
    rows=gray.reshape(-1,9,309).astype(float)
    result=[]
    for i,p in enumerate(rows):
        u=np.median(p,0);edge=gaussian_filter1d(u,2.67,order=1)
        u=gaussian_filter1d(u,1.55)
        v=np.uint8(u<70)
        v=cv.morphologyEx(v[None],cv.MORPH_CLOSE,np.ones((1,15),'uint8')).ravel()
        runs=np.where(np.diff(np.r_[0,v,0]))[0].reshape(-1,2)
        best=None;sel=None
        for a,b in runs:
            if a>164 or b<144 or b-a<62 or b-a>216 or a<=7 or b>=301:continue
            mid=(a+b)*.5
            score=abs(154.-mid)
            if score>61 or (best is not None and score>=best):continue
            if u[a:b].mean()>52 or u[a-5]<74 or u[b+5]<74:continue
            left=a-6+np.argmin(edge[a-6:a+6])
            right=b-6+np.argmax(edge[b-6:b+6])
            if edge[left]>-3.34 or edge[right]<3.34:continue
            best=score;sel=(left-154,right-154,right-left,(right+left)/2.-154,np.mean(u[left:right]),np.std(u[left:right]))
        result.append(sel if sel else (np.nan,)*6)
    return result
def cuts(name):
    path=MASTER if name=='source' else clip(Cut(30,name,54))[0]
    if name=='source':assert sha(path)==SOURCE_SHA
    cap=cv.VideoCapture(str(path))
    if name=='source':assert cap.set(1,CUTS[30].start)
    xyz=lanes()
    a=[]
    for i,uv in enumerate(xyz[:85]):
        ok,rgb=cap.read()
        assert ok
        gray=cv.cvtColor(rgb,cv.COLOR_BGR2GRAY)
        rem=cv.remap(gray,uv.astype('f').reshape(-1,309,2),None,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=0)
        a.append(limits(rem,uv))
    cap.release()
    a=np.array(a)
    target=QC/'palm'/f'latex30-{name}.npz'
    cfg=dict(data=a,video=sha(path),base=BASE,cv=cv.__version__)
    if target.exists():
        q=np.load(target)
        assert str(q['video'])==cfg['video'] and np.allclose(a,q['data'],equal_nan=True)
    else:np.savez_compressed(target,**cfg)
    return a
def report(name,r):
    x=cuts(name)
    for start,end in [(0,40),(40,55),(55,85)]:
        print(name,start+1,end)
        for slot,a,b in [('cuff',0,4),('wrist',4,6),('palm',6,10)]:
            raw=r[start:end,a:b].reshape(-1,6)
            now=x[start:end,a:b].reshape(-1,6)
            keep=np.isfinite(now[:,0]+raw[:,0])
            if not keep.sum():continue
            data=np.column_stack([raw[keep,2],now[keep,2],now[keep,2]-raw[keep,2],
                                  now[keep,3]-raw[keep,3],raw[keep,4],now[keep,4]])
            print(slot,len(data),'width ref/cg/delta, centre shift, gray ref/cg',np.median(data,axis=0).round(1))
if __name__=='__main__':
    ref=cuts('source')
    for name in sys.argv[1:]:report(name,ref)
