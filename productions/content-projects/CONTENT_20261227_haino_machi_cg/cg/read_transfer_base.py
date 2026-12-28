"""Prepare a local hand-contact proxy for the camera-space grip optimizer."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dexterity import *

def prepare():
    d=dict(np.load(next(DATA.glob('cloth_35_*.npz'))))
    surfaces=[]
    centers=[]
    radii=[]
    for j,s in enumerate([-1,1]):
        v,fs,mids,tags=sculpt(35,s,d['bones'][:,j],True)
        # A small offset on the rolling thumb pad is also present in the
        # Blender tailor. Capture edge centres and quad centres so the web
        # between thumb and index finger cannot cross a corner of the phone
        # even if all control vertices themselves pass outside the case.
        loops=np.array([poly for poly in fs if len(poly)==4],dtype='i')
        pairs=np.unique(np.sort(np.vstack([loops[:,[j,(j+1)%4]] for j in range(4)]),axis=1),axis=0)
        ix=np.flatnonzero(tags==4).reshape(-1,12)
        a=np.zeros(len(v[0]))
        a[ix]=cyc(np.linspace(0.,1.,len(ix))[:,None],.122 if not j else .24,.918 if not j else .869)
        vs=[np.column_stack((m,a)) for m in v]
        def enrich(m):
            return np.concatenate((m,m[loops].mean(1),m[pairs].mean(1)),axis=0)
        surfaces.append(np.float32([enrich(m) for m in vs]))
        group=[];radius=[]
        for digit in range(5):
            ix=np.where(tags==digit)[0].reshape(-1,12)
            sel=np.unique(np.r_[0,1,2,np.arange(4,len(ix)-2,4),len(ix)-5,len(ix)-3])
            loops=v[:,ix[sel]]
            p=loops.mean(2)
            w=np.max(norm(loops-p[:,:,None]),2)
            group.append(p)
            radius.append(w)
        for k in [0,4,7,9,11,13]:
            for side in [-1,0,1]:
                p=v[:,36*k+8+side*5]+v[:,36*k+26-side*5]
                group.append(p[:,None]*.5)
                radius.append(norm(v[:,36*k+8+side*5]-v[:,36*k+26-side*5])[:,None]*.5)
        centers.append(np.concatenate(group,axis=1))
        radii.append(np.concatenate(radius,axis=1))
    b=np.asarray([[x,y] for x,y in device_boxes(35)])
    dst=DATA/'transfer_proxy2.npz'
    if dst.exists():raise FileExistsError(dst)
    print('Skeleton spheres',centers[0].shape,'vertices',surfaces[0].shape)
    np.savez_compressed(dst,sha=d['sha'],mesh=sha(SRC/'dexterity.py'),
        centers=np.stack(centers,axis=1),radius=np.stack(radii,axis=1),boxes=b,points=np.stack(surfaces,axis=1))
if __name__=='__main__':prepare()
