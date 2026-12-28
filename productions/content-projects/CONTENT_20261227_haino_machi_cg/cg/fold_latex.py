"""Bounded elastic projection of a continuous glove to the target grip."""
from rubber_grip import *
from itertools import combinations
from build_flow import compile_solver
import ctypes as ct
from time import perf_counter
def links(data,gain):
    z,r=data['zone'],data['rings']
    layout={}
    def edge(u,v,value=.512,extra=None):
        u,v=sorted((int(u),int(v)))
        if u==v or (u,v) in layout:return
        same=z[u]==z[v]
        lateral=same and r[u]==r[v]
        ratio=1.+gain*(.946 if lateral else .51 if same else .385)
        if same and z[u]!=5 and r[u]!=r[v]:
            if abs(u-v)==12:ratio=1.003
            else:ratio=1.+.419*gain
        if extra is not None:ratio=1.+extra*gain
        layout[u,v]=(ratio,value)
    for poly in data['quads']:
        p=list(dict.fromkeys(poly))
        if len(p)<3:raise ValueError(p)
        for i,j in combinations(p,2):
            if z[i]==z[j] and r[i]==r[j] and min(abs(j-i),abs(len(r)-abs(j-i)))>1:
                edge(i,j,.254,.93)
            else:edge(i,j)
    for part in range(6):
        nv=36 if part==5 else 12
        indices=np.flatnonzero(z==part).reshape(-1,nv)
        for k,line in enumerate(indices):
            for i,u in enumerate(line):
                edge(u,line[(i+nv//2)%nv],.453,1.034)
                edge(u,line[(i+nv//4)%nv],.314,1.052)
                if k>1:edge(u,indices[k-2,i],.172,.069)
                if k>2:edge(u,indices[k-3,i],.094,.019)
                if k>0:
                    edge(u,indices[k-1,(i+nv//2)%nv],.057,.952)
    values=np.array([(*k,*v) for k,v in layout.items()],
        dtype=[('a','<i4'),('b','<i4'),('growth','<f4'),('elastic','<f4')])
    assert values.dtype.itemsize==16
    return values
def elastic(label,reference,version,test,steps,attach,growth,clearance,threads,seed=None,average='1.'):
    inp=CAST/'controller_chemE.npz'
    pose=CAST/f'controller_pose_{label}.npz'
    initial=CAST/f'glove_{reference}.npz'
    out=CAST/f'glove_{version}.npz'
    if not version.isalnum() or out.exists():raise ValueError(out)
    a=np.load(inp);p=np.load(pose);b=np.load(initial)
    assert str(b['base'])==sha(inp) and str(b['pose'])==sha(pose)
    topo=np.load(CAST/'glove_topology.npz')
    assert str(topo['source'])==str(a['scene'])
    assert np.array_equal(topo['zone'],a['zone'])
    F=np.int32(topo['quads']).copy(order='C')
    edges=links(topo,growth)
    m=np.linalg.inv(a['frames'][:,0])@a['frames'][:,1]
    f=np.arange(120) if not test else np.array([0,33,41,45,48,52,58,69,82,85,88,91,93,96,108,119])
    old=np.ascontiguousarray(world(m,a['hand'])[f]*1000.,'f')
    aim=np.ascontiguousarray(world(m,b['hand'])[f]*1000.,'f')
    xi=old
    if seed:
        z=np.load(CAST/f'glove_{seed}.npz')
        assert str(z['pose'])==sha(pose) and str(z['base'])==sha(inp)
        xi=np.ascontiguousarray((world(m,z['hand'])+z['wrist_change'][:,None])[f]*1000.,'f')
        # Once the tips curl around the bottom, use that side of the
        # housing to initialize. The elastic rest lengths are unchanged.
        lo=cyc(f,85.,99.)[:,None,None]*float(average)
        aim[:]=xi+(aim-xi)*lo
    table=a['table']@p['matrix']
    plane=np.ascontiguousarray(np.c_[table[:,2,:3],(a['size'][2]-table[:,2,3])*1000.+.572][f],'f')
    result=np.zeros_like(old)
    ptr=ct.c_void_p
    sf=ct.c_float;si=ct.c_int
    dll=compile_solver('cloth_solid')
    solve=ct.CDLL(str(dll)).fit_rubber
    solve.argtypes=[si,si,si,ptr,si,ptr,ptr,ptr,ptr,ptr,si,sf,sf,si,ptr]
    solve.restype=None
    assert 0<=F.min() and F.max()<old.shape[1] and old.shape==aim.shape and old.shape[2]==3
    assert 0<threads<=16 and 1<=steps<=2000
    print('Solving',len(f),len(F),len(edges),version,dll.parent.name,flush=True)
    t=perf_counter()
    solve(len(f),old.shape[1],len(F),F.ctypes.data,len(edges),edges.ctypes.data,old.ctypes.data,xi.ctypes.data,aim.ctypes.data,plane.ctypes.data,
          steps,attach,clearance,threads,result.ctypes.data)
    assert np.isfinite(result).all()
    print('Time',round(perf_counter()-t,3),'rms mm to aim',np.round(np.mean((result-aim)**2,axis=(1,2))**.5,2),flush=True)
    outv=a['hand']
    outv[f]=world(np.linalg.inv(m)[f],result*.001)
    np.savez_compressed(out,hand=np.float32(outv),base=sha(inp),pose=sha(pose),target=sha(initial),version=version,
        test=bool(test),solved=f,settings=[steps,attach,growth,clearance,threads],seed=seed or '',target_fraction=float(average),solver=sha(Path(__file__).with_name('cloth_solid.cpp')))
if __name__=='__main__':
    a,b,c,d,e,g,h,i,j,*opt=sys.argv[1:]
    elastic(a,b,c,int(d),int(e),float(g),float(h),float(i),int(j),*opt)
