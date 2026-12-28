"""Pinch the visible surface of each shoulder pad as the clasp drops free."""
from strap_fit import *
def axis_set(w,b,j):
    # Shoulder space. Flatten the arc briefly when both arms extend.
    curves=[
        [[1,.11,0],[12,.11,0],[16,.35,.12],[20,.26,.19],[23,-.35,.17],[27,-1.05,.06],
         [31,-1.21,-.21],[35,-.69,-.23],[38,-.47,-.02],[42,-.21,.02]],
        [[1,.14,0],[10,.14,0],[15,.38,.09],[20,.61,.03],[24,.88,-.14],[27,1.12,-.25],
         [31,.96,-.24],[35,.39,-.31],[38,.39,-.18],[42,.22,.01]]]
    xy=curve(curves[j])
    n=unit(np.column_stack([xy[:,0],-np.ones(54),xy[:,1]]))
    h=unit(np.cross([0,0,1],n))
    return b[:,:3,:3]@np.stack([h,np.cross(n,h),n],axis=2)
def axis_push(props,w,b,j,dx=.78,detail=0,pitch=.28):
    axes=axis_set(w,b,j)
    m,k,o=surface(props,w,j,axes,pitch)
    lower=np.clip(m[:39]+dx,-4.6,200.)
    pad=np.r_[lower,np.zeros(15)]
    pad[39:43]=np.array([.79,.51,.19,.064])*max(pad[38],0.)
    # Smooth accelerations without passing below the required clearance.
    initial=pad.copy()
    for _ in range(55):
        a=pad[1:-1]
        a+=.30*(pad[:-2]+pad[2:]-2.*a)+.073*(initial[1:-1]-a)
        a[:38]=np.maximum(a[:38],initial[1:39])
        pad[44:]=0.
    if detail:print('offset',j,np.rint(initial[:39]).astype(int),np.rint((pad-initial)[:39]).astype(int))
    # Bound separation while the hardware is in the hands. Smooth the
    # approach to pickup and the release, leaving the cloth free to fall.
    cap=np.full(39,1.275)
    cap[:10]=.28;cap[10:12]=.9
    cap[12:15]=[2.5,8.,4.]
    pad[:39]=np.minimum(pad[:39],initial[:39]+cap)
    return axes[:,:,2]*pad[:,None]
def operate(d,b,p,props,v,split,dx,roll,detail=False):
    h=v['hand']
    w=v['wrist'].copy()
    motion=np.stack([axis_push(props,w,b,j,dx,detail) for j in range(2)],axis=1)
    # Where the harness has more slack than the arm, share the correction
    # between the hand and the free portion of the shoulder strap.
    frac=np.c_[blend(F,20,27)*blend(F,41,36),blend(F,22,29)*blend(F,41,36)*.43]*split
    shift=-motion*frac[:,:,None]
    w[:,:,:3,3]+=motion+shift
    if np.any(shift):
        center=curve([[1,32],[16,31],[19,29],[22,26],[25,22],[28,17],[31,16],[36,16.7],[39,17]])[:,0]
        u=np.arange(49)
        zone=blend(abs(u-center[:,None]),17,9)*blend(u,3,11)*blend(u,39,32)
        v['pad']=(v['pad'].reshape(54,2,49,14,3)+zone[:,None,:,None,None]*shift[:,:,None,None,:]).reshape(v['pad'].shape)
        v['adjust']+=shift[:,:,None,:]
        v['guide'][:,::2,:3,3]+=shift
    # A travelling fold passes over the cuff as the forearms rotate out.
    # Keep it off the anchored portion of the pad and off the upper D-ring.
    time=np.exp(-((F-30.92)/.841)**2)*blend(F,27,29)*blend(F,35,33)
    for j,force in enumerate([[-2.31,21.52,-10.68],[9.72,-8.13,-17.91]]):
        center=23. if not j else 24.
        def fold(k):
            size=blend(np.abs(np.array(k)-center),5.4,1.15)
            return time[:,None,None]*size[None,:,None]*np.array(force)
        m=v['pad'][:,j].reshape(54,49,14,3)
        m+=fold(np.arange(49))[:,:,None,:]
        v['adjust'][:,j]+=fold(np.interp(np.arange(17),[0,4,8,12,16],[16,16,20,21.7,24]))
    poles=np.zeros((54,2))
    poles[:,0]=-roll*blend(F,15,11)
    v['arm']=limbs(p,w[...,:3,3],poles)
    v['wrist']=w
    a,t,q=p.transpose(2,0,1,3);e=tx(v['arm'][:,:,0],t[:,:,None,:])[:,:,0]
    pose=np.arccos(np.clip((unit(w[...,:3,3]-e)*-w[...,:3,1]).sum(-1),-1,1))*180./np.pi
    print('aim',np.max(pose[:42],axis=0).round(2),np.argmax(pose[:42],axis=0)+1)
    meter(w,h,d,detail)
    return v
def solve(tag,split=.713,dx=.78,roll=16.,detail=0):
    d,b,p,props,v=read()
    out=operate(d,b,p,props,v,split,dx,roll,detail)
    out['pressure']=[split,dx,roll]
    if tag=='-':return
    file=CAST/f'cinch_{tag}.npz'
    if file.exists():raise FileExistsError(file)
    np.savez_compressed(file,**out)
def verify(tag,seed):
    d,b,p,props,v=read(tag,seed)
    snapshot=dict(np.load(CAST/f'unclip_{tag}.npz'))
    assert str(snapshot['source'])==str(props['source'])
    w=snapshot['wrist']
    assert np.max(abs(w-v['wrist']))<.003
    results={}
    for j,c in enumerate('RL'):
        m,labels,_=surface(props,w,j,axis_set(w,b,j),.24)
        assert np.isfinite(m[:39]).all()
        row={}
        for a,z in [(1,12),(13,18),(19,34),(35,39)]:
            clearance=-m[a-1:z]
            spread=np.percentile(clearance,[0,50,100]).round(4).tolist()
            print(c,a,z,spread,flush=True)
            row[f'{a}-{z}']=dict(mm=spread,frontObject=labels[a-1:z].tolist())
        results[c]=row
    jput(QC/'palm'/f'clearance-{tag}.json',
         dict(sha=str(props['source']),pitch=.24,summary=results,
              metric='Min/median/max directional clearance in mm, sampled against the same-side hardware and straps. Not an exact shortest distance.'))
if __name__=='__main__':
    if sys.argv[1]=='--check':verify(*sys.argv[2:])
    else:solve(sys.argv[1],*map(float,sys.argv[2:]))
