"""Calculate one volumetric element in an isolated offline Blender process.
The editable scenes use only VDB files. No native module is needed for playback.
"""
import sys, time, ctypes as ct, tempfile, argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import openvdb as vdb
import numpy as np

def directional(rho,h,extinction=126.):
    """Integrate optical depth towards an elevated side key and a broad skylight.
    The fields are recomputed from the instantaneous density after each step."""
    fog=rho*.956
    shadow=np.empty_like(fog)
    a=np.zeros(rho.shape[1:],np.float32)
    b=a.copy()
    for k in reversed(range(fog.shape[0])):
        val=fog[k,:,:]
        shadow[k]=a*.71+b*.29+val*.5
        s=a+val
        # Slanted transport with a small angular radius for soft self-shadowing.
        a[1:,:-1]=.6*s[1:,1:]+.4*s[:-1,1:]
        b[1:,1:]=.63*(b[1:,1:]+val[1:,1:])+.37*(b[:-1,:-1]+val[:-1,:-1])
    np.multiply(shadow,-extinction*h,out=shadow)
    np.exp(shadow,out=shadow)
    shadow[rho<.002]=0
    return shadow
def simulate(tag,h,steps,seed,threads,revision):
    if Path(tag).name!=tag or not tag.isalnum():raise ValueError(tag)
    dst=CACHE/'plumes'/tag
    dst.mkdir(parents=True,exist_ok=False)
    dll=Path(tempfile.gettempdir())/'vortex'/sha(SRC/'vortex.cpp')[:12]/'vortex.dll'
    if not dll.exists():raise FileNotFoundError('Use build_flow.py before simulation')
    native=ct.CDLL(str(dll));I=ct.c_int;F=ct.c_float
    native.start_flow.argtypes=[I,I,I,F,I,F,I,I]
    native.start_flow.restype=I
    native.advance_flow.argtypes=[I,ct.c_void_p];native.advance_flow.restype=None
    native.stop_flow.restype=None
    extent,origin,extinction={3:((12.2,8.96,6.82),[-12.,23.5,.029],.842),
        4:((6.8,4.6,11.6),[-3.4,-2.3,-.035],1.397),
        5:((6.8,4.6,11.6),[-3.4,-2.3,-.035],2.03),
        6:((1.085,.739,1.738),[-.35,-.375,-.019],11.85)}.get(revision,((.537,.976,.296),[-.19,.095,.006],126.))
    if (revision==6 and not .0035<=h<=.01) or revision>2 and h>.14:raise ValueError('grid too coarse for inlet')
    dims=tuple(int(8*np.ceil(d/(h*8))) for d in extent)
    start=int(seed*steps)
    print('FLOW',dims,h,steps,seed,threads,flush=True)
    x,y,z=dims
    rho=np.empty((z,y,x),dtype=np.float32)
    ok=native.start_flow(x,y,z,h,steps,-seed/24,threads,revision)
    if ok!=rho.size:raise RuntimeError('domain')
    stats=[];t0=time.monotonic()
    native.advance_flow(start,None)
    print('ESTABLISHED',time.monotonic()-t0,flush=True)
    idx=np.arange(z)*h
    for f in range(1,121):
        native.advance_flow(steps,rho.ctypes.data)
        if not (np.isfinite(rho).all() and rho.max()>.25 and rho.min()>=0):raise ValueError(f)
        g=vdb.FloatGrid()
        g.name='density'
        g.gridClass=vdb.GridClass.FOG_VOLUME
        g.saveFloatAsHalf=True
        g.transform=vdb.createLinearTransform(voxelSize=h)
        data=rho.transpose(2,1,0).copy()
        g.copyFromArray(data,tolerance=.00384)
        p=dst/f'fog_{f:04d}.vdb'
        key=vdb.FloatGrid()
        key.name='skylight';key.gridClass=vdb.GridClass.FOG_VOLUME
        key.saveFloatAsHalf=True;key.transform=g.transform
        key.copyFromArray(directional(rho,h,extinction).transpose(2,1,0).copy(),tolerance=.001)
        vdb.write(str(p),[g,key])
        z95=float(idx[np.searchsorted(np.cumsum(rho.sum(axis=(1,2))),.95*rho.sum())])
        stats.append(dict(frame=f,active=g.activeVoxelCount(),volume_litres=round(float(rho.sum())*h**3*1000,4),
                         z95_mm=round(z95*1000,3),bytes=p.stat().st_size,sha256=sha(p)))
        if f==1 or f%5==0:print('STORE',f,'s',round(time.monotonic()-t0,2),'L',stats[-1]['volume_litres'],'95%',stats[-1]['z95_mm'],'mm',p.stat().st_size,flush=True)
    native.stop_flow()
    desc=dict(revision=tag,model=revision,cpp=sha(SRC/'vortex.cpp'),solver=sha(dll),h=h,substeps=steps,preroll=seed,
        dims=dims,origin=origin,extinction=extinction,files=stats,elapsed=time.monotonic()-t0)
    jput(dst/'flow.json',desc)
    print('DONE',dst,sum(r['bytes'] for r in stats),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('tag');a.add_argument('h',type=float)
    a.add_argument('steps',type=int);a.add_argument('--preroll',type=int,default=29);a.add_argument('--threads',type=int,default=6)
    a.add_argument('--model',type=int,default=1,choices=(1,2,3,4,5,6))
    z=a.parse_args(sys.argv[sys.argv.index('--')+1:])
    simulate(z.tag,z.h,z.steps,z.preroll,z.threads,z.model)
