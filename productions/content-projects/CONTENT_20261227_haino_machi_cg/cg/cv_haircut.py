"""Estimate fringe lengths in millimetres from the rotated head and original negative.

The seam must cross dark-to-light edges between the crown and eyebrows. A chain
model rewards continuity within a clump without straightening the tips. This is
a measurement-only module. Geometry is built separately by groom_close.py.
"""
from reconstruction import *
def samples(n,idx=None):
    data=np.load(OUT/f'wrap_{n:02d}.npz')
    v=data['view'];p=data['film']
    # Depth correction is uniform about camera origin and cancels under project().
    theta=np.linspace(-.922,.922,113)
    ds=np.linspace(.059,.111,107)
    X,Z=np.meshgrid(theta,ds)
    rad=np.sqrt(np.maximum(0,1-((Z-.038)/.1215)**2))
    x=.0901*rad*np.sin(X)
    y=.002-.1142*rad*np.cos(X)
    P=np.stack([x,y,Z],-1).reshape(-1,3)
    xyz=np.broadcast_to(P,(len(v),len(P),3))
    nav=project(v,xyz,data['lens'],data['center']).reshape(len(v),len(ds),len(theta),2)
    angle=-np.stack([np.sin(theta),-np.cos(theta),theta*0],-1)@v[:,2,:3].T
    vis=angle.T/np.maximum(norm(v[:,2,:3])[:,None],.001)
    # Unknown or partly occluded contours carry less weight in the aggregate.
    f0,f1=limits(n)
    src=cv.VideoCapture(str(MASTER));src.set(cv.CAP_PROP_POS_FRAMES,f0)
    losses=[];coords=[];confidence=[]
    grid=np.arange(len(ds),dtype=np.float64)
    transition=np.minimum(.112*np.abs(grid[:,None]-grid[None,:]),1.19)
    peak=.084 if n!=35 else .087
    if n in (26,31,32):peak=.082
    default=peak-.014*smooth(abs(theta),.57,.901)+.0018*np.cos(18*theta)
    for f,xy in enumerate(nav):
        if not src.grab():raise RuntimeError(f)
        if f%3 or not data['valid'][f]:continue
        ok,bgr=src.retrieve();assert ok
        gray=cv.cvtColor(bgr,cv.COLOR_BGR2GRAY)
        g=cv.remap(gray,np.float32(xy),None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        g=cv.GaussianBlur(g,(3,5),.62,1.03).astype(float)
        u=np.pad(g,((10,10),(0,0)),mode='edge')
        bright=.4*u[5:-15]+.34*u[7:-13]+.26*u[2:-18]
        dark=.4*u[15:-5]+.34*u[13:-7]+.26*u[18:-2]
        contrast=np.maximum(0.,bright-dark)
        good=smooth(contrast,4,71)*smooth(bright,11,63)*smooth(dark,82,14)
        fit=good*4.37-((ds[:,None]-default[None,:])/.0186)**2
        fit=fit.T
        score=fit[0].copy();back=[]
        for row in fit[1:]:
            costs=score[:,None]-transition
            back.append(np.argmax(costs,axis=0))
            score=costs.max(0)+row
        order=[int(np.argmax(score))]
        for b in reversed(back):order.append(int(b[order[-1]]))
        best=np.array(order[::-1])
        confid=good[best,np.arange(len(theta))]*smooth(vis[f],.03,.534)
        losses.append(ds[best])
        coords.append(f)
        confidence.append(confid)
    src.release()
    if not losses:raise ValueError(n)
    z=np.array(losses);confidence=np.array(confidence)
    m=np.median(z,0)
    w=np.maximum(confidence,.001)*np.exp(-.47*((z-m)/.013)**2)
    cut=(np.sum(w*z,0)+2*default)/(w.sum(0)+2)
    var=sm((z-cut)*confidence,1.43)
    values=np.array([np.interp(np.arange(len(v)),coords,vr) for vr in var.T]).T
    origins=(np.stack([x,y,Z],axis=-1))
    print('Hair',n,len(z),'shots',np.percentile(confidence,[25,50,75]).round(2),'heights mm',np.round(cut[::7]*1000,1),flush=True)
    np.savez_compressed(OUT/f'hair_{n:02d}.npz',rad=theta,cut=cut,motion=values,measured=z,quality=confidence,frames=coords)
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):samples(n)
