"""Measure the glove as it reaches for the switch box in C30.

A sparse trace identifies the two visible fingers. The actual contour and
tip within each window come from the original image at full resolution.
Discontinue at overlap with the housing. Nothing beneath the case is inferred.
"""
from rubber_grip import *
PICKS=np.array([
 [1,288,1411,195,1407],[8,293,1403,198,1402],
 [16,273,1413,172,1409],[21,270,1420,168,1418],
 [25,268,1423,165,1421],[31,267,1437,148,1434],
 [33,265,1440,136,1439],[35,265,1445,126,1452],
 [38,267,1455,111,1466],[41,264,1467,93,1484]
],float)
def sample(dark,point):
    xref,yref=map(round,point)
    # Take the lower contour of one connected finger, up to the bright gap.
    x0=xref-29
    y0=yref-39
    part=dark[y0:yref+17,x0:x0+59]
    found=[]
    widths=[]
    for j,v in enumerate(part.T):
        if abs(j-29)>23:continue
        runs=np.where(np.diff(np.r_[0,v,0]))[0].reshape(-1,2)
        valid=[b for a,b in runs if a<24 and 19<b<55 and b-a>=11]
        if valid:
            end=valid[-1]
            found.append([x0+j,end+y0-1])
    if len(found)<11:return np.full(3,np.nan)
    u,v=np.array(found).T
    top=gaussian_filter1d(v.astype(float),1.98)
    tip=top.max()
    use=top>=tip-2.6
    x=u[use].mean()
    if abs(tip-yref)>10 or abs(x-xref)>13:return np.full(3,np.nan)
    for y in range(round(tip)-28,round(tip)-16):
        runs=np.where(np.diff(np.r_[0,dark[y],0]))[0].reshape(-1,2)
        for a,b in runs:
            if a<=x<=b and 20<=b-a<=53:widths.append(b-a)
    return np.array([x,tip,np.median(widths) if widths else np.nan])
def dataset():
    assert sha(MASTER)==SOURCE_SHA
    cap=cv.VideoCapture(str(MASTER))
    assert cap.set(cv.CAP_PROP_POS_FRAMES,CUTS[30].start)
    known=PchipInterpolator(PICKS[:,0],PICKS[:,1:])(np.arange(1,42)).reshape(-1,2,2)
    rows=[]
    for f,pair in enumerate(known,1):
        ok,img=cap.read()
        assert ok
        gray=cv.cvtColor(img[:,:390],cv.COLOR_BGR2GRAY)
        raw=np.uint8(gray<68)
        kernel=cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5))
        raw=cv.morphologyEx(cv.morphologyEx(raw,cv.MORPH_CLOSE,kernel),cv.MORPH_OPEN,kernel)
        r=np.array([sample(raw,p) for p in pair])
        if f>32:r[0]=np.nan
        rows.append(r)
    cap.release()
    data=np.stack(rows)
    print('Direct measurements',np.isfinite(data).sum(0).tolist(),'px',np.nanmedian(data[:,:,2],axis=0))
    print(data[::4].reshape(-1,6).round(1))
    target=CAST/'splay_reference.npz'
    if target.exists():assert np.allclose(np.load(target)['readings'],data,equal_nan=True)
    else:np.savez_compressed(target,source=SOURCE_SHA,readings=data,taps=PICKS,cv=cv.__version__)
def verify(name):
    path=CAST/f'controller_{name}.npz'
    q=np.load(path)
    data=np.load(CAST/'splay_reference.npz')
    assert str(data['source'])==SOURCE_SHA and str(q['scene'])==sha(BUILD/name/'30.blend')
    hand=q['hand']
    projection=q['projection']@q['frames'][:,1]
    xy=project(projection,hand)
    details={}
    for j,k in enumerate((4,0)):
        observed=data['readings'][:,j,:2]
        keep=np.nonzero(np.isfinite(observed[:,0]))[0]
        digit=xy[:,q['zone']==k]
        tip=np.c_[digit[:,-12:,0].mean(1),digit[:,:,1].max(1)]
        error=np.linalg.norm(tip[keep]-observed[keep],axis=1)
        g=hand[:,q['zone']==k].reshape(120,-1,12,3)
        section=g[:,3]
        radius=np.linalg.norm(section-section.mean(1,keepdims=True),axis=2).mean(1)*1000.
        info=dict(usable=len(keep),median=float(np.median(error)),p95=float(np.percentile(error,95)),
                  peak=float(np.max(error)),mean_radius_ring3_mm=float(np.median(radius)))
        details['thumb' if not j else 'index']=info
        print(name,k,len(keep),np.round([info['median'],info['p95'],info['peak'],info['mean_radius_ring3_mm']],3))
    jput(QC/'palm'/f'spread-{name}.json',dict(scene=str(q['scene']),source=SOURCE_SHA,
         method='Projected control vertices vs observed original contour. Full frame pixels. Hand in glove.',
         local_segment='C30',rows=details))
if __name__=='__main__':
    if len(sys.argv)==1:dataset()
    else:
        for v in sys.argv[1:]:verify(v)
