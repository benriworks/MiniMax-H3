"""Restrict optical fitting to observable performances across occlusion and exits."""
from reconstruction import *
import sys

def solve(n,tag,variant='safe'):
    p,T,lens,c=frames(n,tag)
    src=np.load(OUT/f'lucas_{n:02d}.npz')
    capture={k:src[k] for k in src.files}
    uv=src['uv']
    raw=p['mesh'][:,:468].astype(float)
    N=len(raw)
    # The runner has left the field of view by the time he crosses the
    # virtual near plane. Keep its local basis steady offscreen. His body
    # and head still move normally in world coordinates.
    if n==18:
        assert T[56,2,3]>.5
        T[57:]=T[56]
        lens[57:]=lens[56]
        c[57:]=c[56]
    prior=project(T,raw,lens,c)
    width=norm(uv[:,234]-uv[:,454])
    offset=norm((uv[:,[33,263,6]]-prior[:,[33,263,6]]).mean(1))
    valid=src['used'] & (width>=19.) & (offset<.45*width)
    if n==16:valid[11:]=False
    if n==11:valid[45:]=False
    if n==18:valid[52:]=False
    print('Visibility',n,'observed',src['used'].sum(),'retained',valid.sum(),'reject',np.flatnonzero(~valid & src['used'])+1)
    capture['used']=valid
    # Smooth only the short transition at the two ends of a track.
    # An invisible face must never react to an optical-flow point in the set.
    active=np.flatnonzero(valid)
    nearest=active[np.argmin(abs(np.arange(N)[:,None]-active[None]),axis=1)]
    delta=abs(np.arange(N)-nearest)
    data=sculpt(n,(p,T,lens,c),capture,uv,src['depth'])
    fade=1.-smooth(delta,0.,4.)
    xyz=data['xyz']
    off=xyz-raw
    off[~valid]=off[nearest[~valid]]
    xyz=raw+off*fade[:,None,None]
    # Local predicted centres replace the flow estimates off-camera.
    estimated=project(data['view'],xyz,lens,c)
    iris=src['iris'].copy()
    for j,ids in enumerate(((33,133,159,145),(263,362,386,374))):
        mean=estimated[:,ids].mean(1)
        radius=np.maximum(1.,.223*norm(estimated[:,ids[0]]-estimated[:,ids[1]]))
        dist=norm(mean-iris[:,j,:2])
        use=valid & (dist<radius*1.57)
        iris[~use,j,:2]=mean[~use]
        iris[~use,j,2]=radius[~use]
        iris[~use,j,3]=0.
    data.update(xyz=xyz,iris=iris,newproj=estimated,valid=valid,observed=src['used'])
    file=OUT/f'wrap_{n:02d}_{variant}.npz'
    assert not file.exists()
    np.savez_compressed(file,**data)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        n,tag,*var=arg.split(':')
        solve(int(n),tag,*var)
