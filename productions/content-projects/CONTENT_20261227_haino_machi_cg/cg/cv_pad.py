"""Support-hand silhouette at C32, measured on the original and the graded CG.

Use the warm fingertip surrounded by the dark glove. The white-hot exposure
at the start and weak components with insufficient support are not used as
reference landmarks. The glove is a moving subject, not a flat screen effect.
"""
from finish import *
import numpy as np, cv2 as cv
from scipy.ndimage import gaussian_filter1d
cv.setNumThreads(1)
FOLDER=QC/'palm'
ANCHOR=np.array([[4,335,662],[17,321,642],[24,323,670],[43,329,661],
                 [60,283,686],[78,232,715],[90,211,740],[106,165,783],[120,162,789]],float)
def approx(frame):
    return np.array([np.interp(frame,ANCHOR[:,0],x) for x in ANCHOR[:,1:].T])
def shape(p):
    box=cv.minAreaRect(np.float32(p))
    points=cv.boxPoints(box)
    stroke=points-np.roll(points,1,axis=0)
    d=np.linalg.norm(stroke,axis=1)
    v=stroke[np.argmax(d)]
    angle=np.rad2deg(np.arctan2(v[1],v[0]))%180
    return np.r_[np.asarray(p).mean(0),angle,d.max(),d.min(),cv.contourArea(cv.convexHull(np.float32(p)))]
def find(im,i):
    if i<3:return
    u,v=approx(i)
    x0,y0=max(0,round(u-135)),round(v-133)
    b,g,r=np.float32(im[y0:y0+266,x0:x0+270]).transpose(2,0,1)
    mask=np.uint8((r>g*1.061)&(r>b*1.082)&(r>69)&(g>35))
    mask=cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((3,3),'uint8'))
    _,labels,stats,ctr=cv.connectedComponentsWithStats(mask)
    best=None
    for k,(x,y,w,h,a) in enumerate(stats[1:],1):
        if a<248 or h<19 or w<21 or max(w,h)>122:continue
        dist=np.linalg.norm(ctr[k]+[x0-u,y0-v])
        if dist>87.:continue
        if best and dist>best[0]:continue
        p=np.argwhere(labels==k)[:,::-1]+[x0,y0]
        result=shape(p)
        if result[3]<result[4]*1.23 or a/result[-1]<.53:continue
        if 5<result[2]<105:best=dist,result
    return None if best is None else best[1]
def take(p,offset):
    table=np.full((120,6),np.nan)
    src=cv.VideoCapture(str(p))
    assert src.isOpened()
    src.set(1,offset)
    for i in range(1,121):
        ok,im=src.read();assert ok
        result=find(im,i)
        if result is not None:table[i-1]=result
    src.release()
    return table
def report(label,raw):
    FOLDER.mkdir(exist_ok=True,parents=True)
    ok=np.flatnonzero(np.isfinite(raw[:,0]))
    print(label,len(ok),'usable')
    assert len(ok)>=65
    for lo,hi in [(2,35),(35,61),(61,88),(88,120)]:
        print(lo+1,hi,np.round(np.nanmedian(raw[lo:hi],axis=0),1))
    path=FOLDER/(label+'.csv')
    if path.exists():assert np.allclose(np.loadtxt(path,delimiter=','),raw,atol=.001,equal_nan=True)
    else:np.savetxt(path,raw,fmt='%.4f',header='x,y,angle_major,length,breadth,hull_area',delimiter=',')
def measure(label):
    if label=='source':
        assert sha(MASTER)==SOURCE_SHA
        report(label,take(MASTER,CUTS[32].start))
    else:
        c=Cut(32,label,54)
        assert c.checked(True)
        y=take(clip(c)[0],0)
        report(label,y)
        x=np.loadtxt(FOLDER/'source.csv',delimiter=',')
        k=np.isfinite(x[:,0]+y[:,0]);a=x[k];b=y[k]
        print('Common',len(a),'median centre error xy, axis error, length ratio, breadth ratio',
            np.median(np.linalg.norm(a[:,:2]-b[:,:2],axis=1)).round(2),
            np.median(abs(a[:,2]-b[:,2])).round(2),np.median(b[:,3:5]/a[:,3:5],axis=0).round(3))
def project(view,p):
    q=np.einsum('fij,fkj->fki',view[:,:,:3],p.reshape(len(view),-1,3)*.001)+view[:,None,:,3]
    return np.array([540,960])+q[:,:,:2]/q[:,:,3:]*np.array([540,-960])
def read(tag='stand24'):
    q=np.load(CACHE/f'cast/raised_palm_32_{tag}.npz')
    assert str(q['scene'])==sha(BUILD/tag/'32.blend')
    return q

def ease(x,a,b):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def unit(x):
    return x/np.maximum(.000001,np.linalg.norm(x,axis=-1,keepdims=True))
def turn(v,u,t):
    a=np.cross(u,t);z=np.sum(u*t,axis=-1,keepdims=True)
    d=np.cross(a,v)
    return v+d+np.cross(a,d)/(1+z)
def shape_new(h,shift,raise_mm,shear,outer,thickness=.94):
    c=h.mean(2)
    rel=h-c[:,:,None,:]
    rings=np.arange(c.shape[1])[None,:]
    dist=np.linalg.norm(np.diff(c,axis=1),axis=-1)
    arc=np.column_stack((np.zeros(len(h)),np.cumsum(dist,axis=1)))
    assert np.max(abs(arc[:,-1]-82.4))<.01
    base=ease(arc,11.,45.)
    tip=ease(arc,43.,82.)
    tilt=ease(arc,39.,79.)
    new=c.copy()
    new[:,:,0]+=outer*base*(1-tip) -2.25*tip
    new[:,:,1]+=shift*base -shear*tilt
    new[:,:,2]+=raise_mm*base-6.77*tilt
    # Redistribute arc length without changing the rings at the root.
    # Share the angular correction along the digit. Do not shear the nail.
    segments=unit(np.diff(new,axis=1))*dist[:,:,None]
    new[:,1:]=c[:,:1]+np.cumsum(segments,axis=1)
    before=unit(np.gradient(c,axis=1)[:,:,None,:])
    after=unit(np.gradient(new,axis=1)[:,:,None,:])
    original=rel*(1+(thickness-1)*ease(arc,30.,51.))[:,:,None,None]
    rel=turn(original,before,after)
    pad=new[:,:,None,:]+rel
    contact=ease(pad[:,:,:,2],6.,12.)*ease(arc,4,13)[:,:,None]
    gap=np.minimum(0.,pad[:,:,:,0]-33.45)
    # Shift the centre of a compressed pad before flattening only the contact side.
    deficit=-np.min(gap*contact,axis=2)
    spread=gaussian_filter1d(deficit,1.5,axis=1)*ease(arc,9.,28.)
    pad[:,:,:,0]+=spread[:,:,None]*.844
    pad[:,:,:,0]-=np.minimum(0.,pad[:,:,:,0]-33.45)*contact
    corr=np.linalg.norm(np.diff(pad.mean(2),axis=1),axis=2)
    return pad,corr.sum(1)
def targets():
    a=np.loadtxt(FOLDER/'source.csv',delimiter=',')
    b=np.loadtxt(FOLDER/'stand24.csv',delimiter=',')
    t=np.arange(120)
    k=np.isfinite(a[:,0]+b[:,0])
    smooth=lambda y:gaussian_filter1d(np.interp(t,t[k],y[k]),6.2,mode='nearest')[:,None]
    return a,b,k,smooth
def pose(shift=-6.,lift=4.2,shear=7.,out=6.2,thick=.92,stop=18,modify=1.,tag=None):
    a,b,k,smooth=targets()
    q=read();h=q['thumb'];V=q['view']
    original=project(V,h[:,17:])
    t=np.arange(120)
    delta=b[:,:2]-a[:,:2]
    dx=np.clip(smooth(delta[:,0]),-21.,21.)
    dy=np.clip(smooth(delta[:,1]),-16.,27.)
    yaw=np.clip(smooth(b[:,2]-a[:,2])-21.,-3.,10.)
    x=shift-modify*.29*dx
    y=lift+modify*.228*dy
    o=out+modify*.194*yaw
    z=shear+modify*.36*yaw
    new,length=shape_new(h,x,y,z,o,thick)
    xy=project(V,new[:,stop:])
    pivot=xy.mean(1)-original.mean(1)
    rs=np.array(list(map(shape,original)))
    rt=np.array(list(map(shape,xy)))
    p=b.copy()
    p[:,0:2]+=pivot
    p[:,2]+=rt[:,2]-rs[:,2]
    p[:,3:]=p[:,3:]*rt[:,3:]/rs[:,3:]
    print('arc length',round(length.min(),2),round(length.max(),2),'mm')
    for lo,hi in [(2,35),(35,61),(61,88),(88,120)]:
        print(lo+1,hi,np.round(np.nanmedian(p[lo:hi],axis=0),1))
    def show(v):
        return np.round([np.nanmedian(np.linalg.norm(a[:,:2]-v[:,:2],axis=1)),
             np.nanmedian(abs(a[:,2]-v[:,2])),*np.nanmedian(v[:,3:5]/a[:,3:5],axis=0)],3)
    print('input / predicted',show(b),show(p))
    if tag:
        target=CACHE/f'cast/pad_32_{tag}.npz'
        if target.exists():raise FileExistsError(target)
        np.savez_compressed(target,thumb=new,stop=stop,index=q['index'],matrix=q['transform'],base=q['scene'],length=length,
                            observed=sha(FOLDER/'source.csv'),initial=sha(FOLDER/'stand24.csv'),valid=k)
if __name__=='__main__':
    op,*args=sys.argv[1:]
    if op=='measure':
        for name in args:measure(name)
    else:
        tag,*params=args
        assert op=='pose'
        pose(*map(float,params[:5]),int(params[5]),float(params[6]),tag)
