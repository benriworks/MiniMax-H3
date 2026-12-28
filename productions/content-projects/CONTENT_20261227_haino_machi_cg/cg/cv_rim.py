"""Action shots. Register the cold metal across the nose to the lit rubber shell.

Two-way Lucas-Kanade, initialized by sparse notes on the original. The camera
is used only to score the resulting points and to adjust the model later.
An obscured fitting is excluded, never replaced by the computer model.
"""
from cv_valve import *
def reference(n):
    f=SOURCE/'filter-pattern-v1.json'
    marker=jget(f)[str(n)]
    pin=np.array([row[0]-1 for row in marker])
    targets=np.array([[q if q else [np.nan,np.nan] for q in r[1:]] for r in marker],dtype=float)
    seal=OUT/f'silicone_{n}.npz'
    top=np.load(seal)
    path=top['peaks']
    if n==31:offset=np.round(path[pin]/2.)*2.-[144,90]
    else:offset=np.tile([230.,346.],(len(pin),1))
    goals=targets+offset[:,None]
    mask=np.isfinite(goals[:,:,0])
    guide=np.full((120,8,2),np.nan)
    for i,v in enumerate(mask.T):
        if v.sum()<2:continue
        guide[:,i]=PchipInterpolator(pin[v],goals[v,i]-path[pin[v]],extrapolate=False)(np.arange(120))+path
    uv=guide.copy()
    cap=cv.VideoCapture(str(MASTER))
    cap.set(cv.CAP_PROP_POS_FRAMES,limits(n)[0])
    neg=[]
    shift=np.round(path/2.)*2 if n==31 else np.tile([462.,533.],(120,1))
    shift-=np.array([210.,162.]) if n==31 else np.array([312.,256.])
    w,h=(432,388) if n==31 else (672,656)
    for x,y in shift.astype(int):
        ok,img=cap.read();assert ok
        gray=cv.cvtColor(img[y:y+h,x:x+w],cv.COLOR_BGR2GRAY)
        gray=cv.createCLAHE(clipLimit=1.9,tileGridSize=(7,7)).apply(gray)
        neg.append(cv.GaussianBlur(gray,(3,3),.74))
    cap.release()
    # Avoid following the moving background through the honeycomb holes.
    phase=np.arange(8)*np.pi*.25
    ring=np.r_[np.stack([np.cos(phase),np.sin(phase)],1),np.zeros((1,2))]
    radius=np.array([6.,5.,4.,6.,14.,6.,6.,11.])
    scale=np.ones(120) if n==31 else sm(norm(guide[:,4]-guide[:,0])/88.,2.)
    def walk(indices,valid):
        i=indices[0];p=guide[i,valid]-shift[i]
        rows=[p+shift[i]];conf=[]
        for j in indices[1:]:
            step=(guide[j,valid]-guide[i,valid])-(shift[j]-shift[i])
            a=radius[valid,None,None]*ring[None]
            sample=p[:,None]+scale[i]*a
            dest=(p+step)[:,None]+scale[j]*a
            delta,reliability=optflow(neg[i],neg[j],sample.reshape(-1,2),dest.reshape(-1,2),119.*scale[i])
            delta=delta.reshape(len(p),-1,2)-(scale[j]-scale[i])*a
            alpha=reliability.reshape(len(p),-1)
            alpha*=np.exp(-np.square(norm(delta-np.median(delta,1)[:,None])/(1.26*scale[i])))
            mass=alpha.sum(1)
            p+=(np.einsum('ik,ikj->ij',alpha,delta)+step*.823)/(mass+.823)[:,None]
            p+=.139*(guide[j,valid]-shift[j]-p)
            rows.append(p+shift[j]);conf.append(mass/len(ring));i=j
        return np.stack(rows),np.stack(conf)
    confidence=np.ones(guide.shape[:2])
    for k,(a,b) in enumerate(zip(pin,pin[1:])):
        valid=mask[k]&mask[k+1]
        x,w1=walk(range(a,b+1),valid)
        y,w2=walk(range(b,a-1,-1),valid)
        r=np.linspace(0.,1.,b-a+1)[:,None,None]
        uv[a:b+1,valid]=(1-r)*x+r*y[::-1]
        confidence[a+1:b,valid]=(w1[:-1]+w2[::-1][1:])*.5
    fixed=np.concatenate([path[:,None],uv],axis=1)
    valid=np.isfinite(fixed[:,:,0])
    fixed=np.where(valid[...,None],fixed,0.)
    fixed=sm(fixed,.926)/np.maximum(sm(valid.astype(float),.926)[...,None],.001)
    strength=np.c_[np.clip(top['confidence'],.2,1.),confidence]*valid
    np.savez_compressed(OUT/f'rim_take_{n}.npz',points=fixed,strength=strength,used=valid,notes=pin,
                       original=sha(MASTER),guide=sha(f),edge=sha(seal))
    print('C',n,'usable',int(valid.sum()),'of',valid.size,'confidence',np.mean(strength,0).round(2))
    report(n,'stand9')
def report(n,tag):
    scene=np.load(OUT/f'rim_{n}_{tag}.npz')
    assert scene['source']==sha(BUILD/tag/f'{n}.blend')
    q=np.load(OUT/f'rim_take_{n}.npz')
    diff=project(scene['vp'],scene['p'])-q['points']
    ok=q['used']
    err=norm(diff)
    v=err[ok]
    med=np.percentile(v,[50,95,100])
    print(n,tag,len(v),'median p95 max',med.round(2))
    print(np.round(np.vstack([np.median(diff[ok[:,j],j],0) if ok[:,j].any() else [np.nan]*2 for j in range(9)]).T,1))
    dest=ROOT/'qa'/'contact'/f'rim-{n}-{tag}.json'
    jput(dest,dict(points=len(v),median_px=med[0],p95_px=med[1],max_px=med[2],scene=str(scene['source'])))
if __name__=='__main__':
    for job in sys.argv[1:]:
        if job.isdigit():reference(int(job))
        else:
            n,tag=job.split(':')
            report(int(n),tag)
