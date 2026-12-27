"""Estimate the scientist's white hair silhouette, visor glints and speech
from the local drama. Only numerical measurements leave the analysis stage."""
from reconstruction import *
from scipy.ndimage import gaussian_filter1d as blur
def chemist(n):
    d=np.load(OUT/f'wrap_{n:02d}.npz')
    f0,f1=limits(n)
    N=f1-f0
    view=d['view']
    uv=d['uv']
    theta=np.linspace(-1.878,1.878,139)
    radius=np.linspace(.593,1.338,91)
    th,h=np.meshgrid(theta,radius,indexing='ij')
    # Visible envelope in camera coordinates. Use the projection of the skull
    # to rotate it when the scientist lowers his chin.
    m=apply(view,np.broadcast_to([[0.,0.,.043],[0.,0.,.143]],(N,2,3)))
    origin=m[:,0]
    w=norm(view[:,2,:3])
    direction=m[:,1,:2]-m[:,0,:2]
    up=direction/norm(direction)[:,None]
    R=np.stack([-up[:,1],up[:,0]],axis=1)
    factor=d['lens']*w/origin[:,2]
    center=d['center']+d['lens'][:,None]*origin[:,:2]/origin[:,2:]
    dx=.113*h*np.sin(th)
    dz=.146*h*np.cos(th)
    span=R[:,None,None]*dx[None,:,:,None]+up[:,None,None]*dz[None,:,:,None]
    path=np.float32(center[:,None,None]+span*factor[:,None,None,None])
    # A small arc around the face shield is sampled separately from the skin.
    gy,gx=np.meshgrid(np.linspace(.0,.071,57),np.linspace(-.072,.072,96),indexing='ij')
    z=.006 if n==28 else .051
    glass=np.stack([gx,-.128+.032*(gx/.072)**2,gy+z],2).reshape(-1,3)
    grid=project(view,np.broadcast_to(glass,(N,len(glass),3)),d['lens'],d['center']).reshape(N,57,96,2)
    tx,ty=np.meshgrid(np.linspace(0.,1.,39),np.linspace(0.,1.,17),indexing='xy')
    def lip(c):
        t=tx*10;j=np.minimum(9,np.int32(t))
        return uv[:,np.asarray(c)[j]]*(1.-(t-j)[None,:,:,None])+uv[:,np.asarray(c)[j+1]]*(t-j)[None,:,:,None]
    mouth=lip(TOP)*(1-ty)[None,:,:,None]+lip(BOTTOM)*ty[None,:,:,None]
    prev=[]
    movie=cv.VideoCapture(str(MASTER))
    movie.set(cv.CAP_PROP_POS_FRAMES,f0)
    for f in range(N):
        ok,src=movie.read();assert ok
        def extract(v):return cv.remap(src,np.float32(v[f]),None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        hair=extract(path)
        b,g,r=cv.split(np.float32(hair))
        brightness=.117*b+.567*g+.316*r
        white=brightness-.529*np.abs(b-r)-.292*np.abs(g-r)
        a=cv.GaussianBlur(white,(7,5),1.61,1.1)
        near=np.roll(a,5,axis=1)
        outer=np.roll(a,-3,axis=1)
        slope=(near-outer)
        likelihood=smooth(slope,2.,81.)*smooth(near,27.,126.)
        likelihood[:,:6]=0.
        likelihood[:,-6:]=0.
        gl=extract(grid)
        l=cv.cvtColor(gl,cv.COLOR_BGR2GRAY)
        flash=np.percentile(l,[71,91,97,99.5]);count=float((l>197).mean())
        v=cv.cvtColor(extract(mouth),cv.COLOR_BGR2GRAY)
        teeth=[np.percentile(v[3:13,9:-9],j) for j in (21,50,87,97)]
        prev.append((likelihood,flash,count,teeth))
    movie.release()
    costs,level,active,enamel=map(np.array,zip(*prev))
    # Neighbouring radii must be physically consistent across the parting.
    maxd=np.minimum(1.27,.063*np.abs(np.subtract.outer(np.arange(len(radius)),np.arange(len(radius)))))
    prior=1.004-.121*abs(np.sin(theta))**3
    if n==28:prior+=.031
    if n==34:prior+=.05*np.maximum(0,-np.sin(theta))
    weight=costs*.75+blur(costs,5.,axis=0)*.25
    bests=[];qualities=[]
    for x in weight:
        score=x*2.409-((radius[None]-prior[:,None])/.274)**2
        opt=score[0];back=[]
        for row in score[1:]:
            cost=opt[:,None]-maxd
            back.append(cost.argmax(0))
            opt=row+cost.max(0)
        ids=[opt.argmax()]
        for fold in reversed(back):ids.append(fold[ids[-1]])
        ids=ids[::-1];bests.append(radius[ids]);qualities.append(x[np.arange(len(ids)),ids])
    r=np.array(bests)
    q=np.array(qualities)
    data=(r*q+(1.-q)*prior[None])
    summary=blur(np.median(data,0),2.6)
    print(n,'scale',np.round(np.percentile(factor,[25,75]),1),'envelope',np.round(summary[::13],3),'weight',round(float(q.mean()),3),flush=True)
    print(n,'glint',np.round(active[::15],2),'mouth',np.round(enamel[::15,2],0),flush=True)
    np.savez_compressed(OUT/f'chemist_{n:02d}.npz',theta=theta,contour=summary,samples=r,weight=q,origin=center,up=up,scale=factor,glint=level,highlight=active,enamel=enamel,version=cv.__version__)
if __name__=='__main__':
    cv.setNumThreads(2)
    for n in [28,30,33,34]:chemist(n)
