"""Track the original respirator's moving hardware in the C35 negative."""
from cv_features import *
from scipy.ndimage import gaussian_filter1d as gaussian

def project(h,p):
    p=np.asarray(p)
    h0=h[:,:,:3]@np.swapaxes(p,-1,-2)+h[:,:,3:4]
    return np.swapaxes(h0[:,:2]/h0[:,2:3],1,2)

def measure():
    ref=SOURCE/'valve-marks.json'
    frames,station=zip(*jget(ref)['waypoints'])
    pin=np.array(frames)-1
    hints=np.array(station,float)
    base=np.load(OUT/'station35_griefL.npz')
    lo,hi=limits(35)
    vp=base['camera']
    guide=project(vp,base['marks'])
    guide+=PchipInterpolator(pin,hints-guide[pin])(np.arange(len(vp)))
    cap=cv.VideoCapture(str(MASTER))
    cap.set(cv.CAP_PROP_POS_FRAMES,lo)
    negative=[]
    for _ in guide:
        ok,frame=cap.read();assert ok
        # Keep a crop of the original negative in memory for the reverse pass.
        gray=cv.cvtColor(frame[458:1314,208:1040],cv.COLOR_BGR2GRAY)
        gray=cv.createCLAHE(1.45,(8,8)).apply(gray)
        negative.append(cv.GaussianBlur(gray,(5,5),1.1))
    cap.release()
    origin=np.array([208,458])
    def walk(indices):
        a=indices[0];p=guide[a]-origin
        traj=[p]
        wt=[]
        for b in indices[1:]:
            motion=guide[b]-guide[a]
            pred=p+motion
            # A centre patch plus a ring helps when a dark filter mesh carries
            # too little structure near its rotational axis.
            t=np.arange(8)*np.pi*.25
            r=np.array([9,6,5,8,18,7,7,32,17,12,8,7])
            q=r[:,None,None]*np.c_[np.cos(t),np.sin(t)][None]
            q=np.concatenate((q,np.zeros((len(p),1,2))),axis=1)
            anchors=(p[:,None]+q).reshape(-1,2)
            flow,confidence=optflow(negative[a],negative[b],anchors,(pred[:,None]+q).reshape(-1,2),138.)
            vec=flow.reshape(len(p),-1,2)
            conf=confidence.reshape(len(p),-1)
            v=np.median(vec,1)
            conf*=np.exp(-np.square(norm(vec-v[:,None])/1.473))
            m=np.sum(vec*conf[:,:,None],1)
            sum0=conf.sum(1)
            p=p+(m+.773*motion)/(sum0+.773)[:,None]
            p+=.159*(guide[b]-origin-p)
            traj.append(p.copy());wt.append(sum0/vec.shape[1]);a=b
        return np.stack(traj)+origin,np.stack(wt)
    take=guide.copy()
    strength=np.ones(guide.shape[:2])
    for a,b in zip(pin,pin[1:]):
        lead,c=walk(range(a,b+1));trail,d=walk(range(b,a-1,-1))
        w=np.linspace(.0,1.,len(lead))[:,None,None]
        take[a:b+1]=lead*(1.-w)+trail[::-1]*w
        strength[a+1:b]=.5*(c[:-1]+d[::-1][1:])
    silicone=np.load(OUT/'silicone_35.npz')
    take[:,0]=silicone['peaks']
    strength[:,0]=np.clip(silicone['confidence'],.2,1.)
    take=gaussian(take,1.26,axis=0,mode='nearest')
    out=OUT/'valve_ref35.npz'
    np.savez_compressed(out,target=take,strength=strength,prior=guide,keys=pin,
              original=sha(MASTER),cue=sha(ref),mount=base['source'])
    print('C35 landmarks',take.shape,'mean LK confidence by zone',strength.mean(0).round(2))
    print('Deviation from rigid motion prior',np.percentile(norm(take-guide),[50,95,100]))
    report('griefL')
def report(tag):
    base=np.load(OUT/f'station35_{tag}.npz')
    ref=np.load(OUT/'valve_ref35.npz')
    assert base['source']==sha(BUILD/tag/'35.blend')
    p=project(base['camera'],base['marks'])
    err=norm(p-ref['target'])
    m=np.median(err,0)
    print('Measurement',tag,'median in px',np.round(np.median(err),3),'p95',np.round(np.percentile(err,95),3))
    print('Per anchor',np.round(m,2))
    print('Residual vector',np.round(np.median(p-ref['target'],0),1).T)
    folder=ROOT/'qa'/'contact';folder.mkdir(parents=True,exist_ok=True)
    jput(folder/f'valve_{tag}.json',{'shape':list(err.shape),'p50':float(np.median(err)),
           'p95':float(np.percentile(err,95)),'anchors':m.tolist(),'ref':sha(OUT/'valve_ref35.npz'),
           'scene':str(base['source'])})
if __name__=='__main__':
    if sys.argv[-1]=='read':measure()
    else:report(sys.argv[-1])
