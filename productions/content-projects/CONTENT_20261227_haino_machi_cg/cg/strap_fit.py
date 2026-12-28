"""Choose a displacement that brings the glove against the web without piercing it."""
from cinch_pose import *
from build_flow import compile_solver
from functools import lru_cache
import ctypes
@lru_cache(None)
def engine():
    lib=ctypes.CDLL(str(compile_solver('strap_depth')))
    I,P=ctypes.c_int32,ctypes.c_void_p
    lib.layers.argtypes=[I,I,ctypes.c_float,I,I,P,P,I,P,P,I]
    lib.layers.restype=None
    return lib
def layer(groups,triangles,pitch=.47,threads=4):
    a=np.ascontiguousarray(np.concatenate(groups,axis=1),dtype=np.float32)
    idx=np.cumsum([0]+[g.shape[1] for g in groups])
    t=np.ascontiguousarray(np.concatenate([v+off for v,off in zip(triangles,idx[:-1],strict=True)]),dtype=np.int32)
    labels=np.repeat(np.arange(len(groups),dtype=np.int32),[len(q) for q in triangles])
    frames,n,_=a.shape
    assert np.isfinite(a).all() and t.min()>=0 and t.max()<n
    ret=np.empty((frames,5),dtype=np.float32)
    width=int(305./pitch)
    assert 32<width<=2048 and 1<=threads<=12 and len(t)>len(triangles[0])
    engine().layers(frames,width,pitch,n,len(t),a.ctypes.data,t.ctypes.data,len(triangles[0]),
                    labels.ctypes.data,ret.ctypes.data,threads)
    return ret[:,:4],ret[:,4].copy().view('i4')
def surface(data,w,j,axes,pitch=.47,cache=None):
    c='RL'[j]
    names=[c+k for k in ['hand','clip','belt','pad','tab','ring']]
    basis=at(axes,w[:,j,:3,3])
    basis[:,:3,3]-=w[:,j,:3,1]*76.
    inv=np.linalg.inv(basis)
    mats=[inv@w[:,j],*[inv]*5]
    v=[tx(M[:41],data[key]) for M,key in zip(mats,names)]
    t=[data[k+'_tri'] for k in names]
    raw,obj=layer(v,t,pitch)
    origin=tx((np.linalg.inv(w[:,j])@basis)[:41],raw[:,None,1:4])[:,0]
    return raw[:,0],obj,origin
def relative(x,y):
    # Rotation given the desired normal in local hand coordinates.
    norm=unit(np.stack([x,y,np.ones_like(x)],axis=1))
    across=unit(np.cross(np.array([0,1,0]),norm))
    return np.stack([across,np.cross(norm,across),norm],axis=2)
def read(tag='thread1',seed='thread1'):
    d,b,p=init()
    source=CAST/f'straps_all_{tag}.npz'
    props=dict(np.load(source));actions=dict(np.load(CAST/f'cinch_{seed}.npz'))
    assert str(props['source'])==sha(BUILD/tag/'25.blend')
    assert str(actions['root'])==str(d['source'])
    return d,b,p,props,actions
def diagnostic(tag,seed,x=0.,y=0.,pitch=.47):
    d,b,p,props,v=read(tag,seed)
    w=v['wrist']
    rows=[]
    for j in range(2):
        axes=w[:,j,:3,:3]@relative(np.full(54,x*(1-j*2)),np.full(54,y))
        m,k,o=surface(props,w,j,axes,pitch)
        rows.append(np.column_stack([m,k,o]))
    print('clip 1, belt 2, pad 3, tab 4, ring 5')
    for f,r in enumerate(np.column_stack(rows),1):
        if f in [1,9] or f>=11:print(f,' '.join('%5.1f'%z if i%5==0 else '%4d'%round(z) for i,z in enumerate(r)))
if __name__=='__main__':diagnostic(sys.argv[1],sys.argv[2],*map(float,sys.argv[3:]))
