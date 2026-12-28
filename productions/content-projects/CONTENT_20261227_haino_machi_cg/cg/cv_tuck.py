"""Estimate the visible knee arc on the original dark landing area at C02."""
from cv_fingertips import *
def observe():
    cv.setNumThreads(2)
    r=cv.VideoCapture(str(MASTER))
    r.set(cv.CAP_PROP_POS_FRAMES,limits(2)[0])
    marks=[]
    # Before frame 24 the ankle is the salient point. Keep the same shoe
    # tracking through the interval where the knees rise past both shoes.
    for f in range(1,53):
        ok,bgr=r.read()
        assert ok and bgr.shape[:2]==(1920,1080)
        frame=cv.cvtColor(bgr,cv.COLOR_BGR2GRAY)
        a=cv.GaussianBlur(frame[1080:1880].astype('f'),(0,0),7.2)
        alt=[]
        for j,x in enumerate([1,-1]):
            p=a[:,540:] if j==0 else a[:,:540][:,::-1]
            yref=round(np.interp(f,[1,22,26,32,39,43,45,47,52],[410,406,387,321,231,212,225,293,427]))
            xref=round(np.interp(f,[1,22,26,32,39,41,43,45,47,52],[160,156,161,184,191,213,301,394,475,517]))
            # Follow the broad, dark material rising in front of the shoe.
            loose=cv.morphologyEx(np.uint8(p<27.5),cv.MORPH_OPEN,np.ones((106,136),np.uint8))
            span=cv.boxFilter(loose.astype('f'),-1,(89,47),borderType=cv.BORDER_CONSTANT)
            q=span[:-116,:]>.708
            q[:max(yref-117,107)]=False
            q[:,:max(xref-143,37)]=False
            q[:,min(xref+133,517):]=False
            y=int(np.argmax(q.any(1)))
            if y==0 or not q[y].any():
                alt.append([np.nan]*3)
                continue
            valid=q[y+9] if y+10<len(q) and q[y+9].any() else q[y]
            cols=np.flatnonzero(valid)
            cx=np.median(cols)
            alt.append([540.+x*cx,1080.+y,float(len(cols))])
        marks.append(alt)
    r.release()
    return np.array(marks)

def project(M,x):
    a=x@M[:,:3].T+M[:,3]
    return a[...,:2]/np.maximum(a[...,3:],.05)*[540,-960]+[540,960]

def top(v,k,M):
    take=norm(v-k)<.128
    small=v[take]
    assert len(small)
    uv=project(M,small)
    low=uv[:,1].min()
    return np.array([np.mean(uv[uv[:,1]<low+25.,0]),low])

def marks():
    target=OUT/'knee02_reference.npz'
    if not target.exists():
        xyz=observe()
        np.savez_compressed(target,reading=xyz,source=sha(MASTER))
    q=np.load(target)
    assert q['source']==sha(MASTER)
    goal=q['reading'][:,:,:2].copy()
    # Only a visible upper boundary constrains the pose. The knees move
    # beyond the sides at f46 and the earlier shoes overlap the dark slacks.
    assert np.all(np.isfinite(goal[24:46]))
    goal[:24]=goal[24]
    goal[46:]=goal[45]
    goal[:,:,1]-=12.
    return smooth(goal,.923,axis=0)

def measure(tag):
    src=np.load(OUT/f'knee02_{tag}.npz')
    assert src['src']==sha(BUILD/tag/'02.blend')
    v=src['pants'];M=src['transform']
    legs=src['legs'];boots=src['boots']
    O=np.array([[top(v[i,j],legs[i,j,1],M[i]) for j in range(2)] for i in range(52)])
    offset=marks()-O
    med=np.median(norm(offset[24:46]),axis=0)
    energy=np.mean(norm(offset[24:46]),axis=0)
    detail=[(f,offset[f-1].round().astype(int).tolist()) for f in (26,32,37,41,43,45,46)]
    print(tag,'matched f25–46 median',med.round(1),'mean',energy.round(1),'offset',detail,flush=True)
    return v,M,legs,boots,O

def solve(label,tag,scale=1.,limit=.064):
    v,M,legs,boots,O=measure(tag)
    goal=marks()
    frames=np.arange(1,53)
    weight=ramp(frames,15,27)*ramp(frames,50.1,46.)
    source=np.load(OUT/'knee02_brick1.npz')
    new=legs[:,:,1].copy()
    reference=source['legs']
    k0=reference[:,:,1]
    F=source['transform']
    dv=np.zeros_like(new)
    for i in range(52):
        f=i+1
        if weight[i]<=0:
            new[i]=k0[i]
            continue
        # The padded centre of the kneecap follows a smoothly lifted bow.
        # Fit the projected upper contour with the measured ankle unchanged.
        target=goal[i]-O[i]
        target[:,0]=target[:,0]*.901
        target[:,1]=target[:,1]*1.063
        if f>46:target[:]=goal[45]-O[45]
        x0=k0[i]
        mat=M[i]
        origin=reference[i,:,0]
        b=boots[i]
        lens=norm(origin-x0)
        shins=norm(b-x0)
        aim=project(mat,new[i])+scale*target
        def residual(dx):
            p=x0+dx.reshape(2,3)
            fit=(project(mat,p)-aim)/np.array([38.,23.])
            return np.r_[fit.ravel(),dx/.105,(norm(origin-p)-lens)/.036,
                     (norm(p-b)-shins)/.043,np.minimum(0.,np.sign(x0[:,0])*p[:,0]-limit)/.0033,
                     np.minimum(0.,norm(p[1]-p[0])-2.*limit)/.0031]
        result=least_squares(residual,(new[i]-x0).ravel(),max_nfev=33)
        dv[i]=result.x.reshape(2,3)
    dv[46:]=dv[45]
    dv[:24]=dv[24]
    # The last observed arc leaves the frame before the palms take over.
    dv=smooth(dv,1.08,axis=0)*weight[:,None,None]
    new=k0+dv
    print('knee',np.round(1000*dv.min((0,1)),2),np.round(1000*dv.max((0,1)),2),
          'separation',round(1e3*min(norm(new[:,1]-new[:,0])),2))
    path=OUT/f'patella_{label}.npz'
    assert not path.exists()
    np.savez_compressed(path,knee=new,base=k0,hip=reference[:,:,0],ankle=source["boots"],
           pose='brick1',source=source['src'],frame=frames,tag=tag,target=goal,pre=O,
           scale=scale,limit=limit,version=cv.__version__)
if __name__=='__main__':
    if sys.argv[1]=='check':measure(sys.argv[2])
    else:solve(sys.argv[1],sys.argv[2],*map(float,sys.argv[3:]))
