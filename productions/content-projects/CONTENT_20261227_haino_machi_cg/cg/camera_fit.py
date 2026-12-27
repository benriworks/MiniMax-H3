"""Match a live action camera, upper-body turn and head to their reference.

The measured face and pose tracks are in the same timebase as the actor. The
knees and feet are only used to constrain the camera. The feet remain planted
and the grips retain the local coordinates computed by the IK solver.
"""
from reconstruction import *
from scipy.interpolate import PchipInterpolator

def envelope(n,keys):
    u,v=np.array(keys).T
    return PchipInterpolator(u,v)(np.clip(np.arange(1,n+1),u[0],u[-1]))
def lens_fit(n,tag,spec='focus'):
    p,T,lens,c=frames(n,tag)
    src=np.load(OUT/f'lucas_{n:02d}.npz')
    tracks={k:src[k] for k in src.files}
    pos=np.load(ROOT/'qa'/'parapet'/f'pose{n}.npz')['screen']
    anchor=np.load(OUT/f'joints_{n:02d}_{tag}.npz')
    assert anchor['uid']==p['uid']
    real=pos[:,:,:2];old=anchor['screen']
    N=len(real);raw=p['mesh'][:,:468].astype(float)
    eye=[33,263,6]
    original=project(T,raw,lens,c)[:,eye].mean(1)*.375
    ref=src['uv'][:,eye].mean(1)*.375
    if n==31:
        yaw=envelope(N,[(1,-11.1),(20,-9.4),(39,-3.),(56,4.5),(71,1.4),(96,2.2),(120,2.45)])
        pitch=envelope(N,[(1,-5.3),(23,-7.94),(45,-5.9),(61,-2.4),(91,-1.8),(120,1.)])
        zoom=envelope(N,[(1,.994),(18,1.016),(40,1.057),(61,1.11),(76,1.086),(97,1.039),(120,1.011)])
        size=1.086
    elif n==32:
        yaw=envelope(N,[(1,2.98),(13,4.74),(96,5.11),(120,5.6)])
        pitch=envelope(N,[(1,1.48),(25,-1.776),(108,-1.441),(120,-3.11)])
        zoom=envelope(N,[(1,.989),(20,1.003),(35,1.041),(63,1.091),(82,1.076),(99,1.013),(120,.944)])
        size=1.071
    else:raise ValueError(n)
    goal=ref-original
    # A robust weighted mean limits the effect of the occluded arm and the
    # near heel that the full pose network loses when it leaves the frame.
    points=[11,12,13,14,15,16,23,24,25,26,27,28]
    reliability=pos[:,points,3]*pos[:,points,4]
    weight=np.array([1.,1.,.52,.52,.6,.63,.37,.37,.539,.536,.312,.341])*reliability
    miss=real[:,points]-old[:,points]*zoom[:,None,None]
    goal=ref-original*zoom[:,None]
    delta=miss-goal[:,None]
    weight*=np.exp(-.5*(norm(delta)/36.)**2)
    body=(weight[:,:,None]*delta).sum(1)/(weight.sum(1)[:,None]+.81)
    bias=sm(goal+(.289 if n==31 else .266)*body,2.257 if n==31 else 2.45)
    center=(c*.375*zoom[:,None]+bias)/.375
    # Rotate around the eye-line instead of the world origin.
    pivot=apply(T,raw[:,eye]).mean(1)
    P=np.tile(np.eye(4),(N,1,1))
    P[:,:3,:3]=size*R.from_euler('xy',np.c_[pitch,yaw],degrees=True).as_matrix()
    P[:,:3,3]=pivot-np.einsum('nij,nj->ni',P[:,:3,:3],pivot)
    adjusted=P@T
    # Short gaps already interpolated by the optical-flow stage must not cause
    # a sudden snap to the neutral rig. Preserve the observation mask for QA.
    valid=tracks['used'].copy()
    dt=np.min(abs(np.arange(N)[:,None]-np.flatnonzero(valid)[None]),axis=1)
    tracks['used']|=(dt<=2)
    data=sculpt(n,(p,adjusted,lens*zoom,center),tracks,src['uv'],src['depth'])
    data.update(observed=valid,trans=np.linalg.inv(T)@data['view'],film=T,pre_frame=original,fit_camera=np.array(True))
    err=norm(ref-data['newproj'][:,eye].mean(1)*.375)
    med=lambda x:np.percentile(x,[50,95,100]).round(2)
    q=old*zoom[:,None,None]+bias[:,None]
    print('EYES',n,med(norm(ref-original)),med(err),'frame peak',err.argmax()+1)
    print('BODY',n,med(norm(real[:,points]-old[:,points])[reliability>.69]),med(norm(real[:,points]-q[:,points])[reliability>.69]))
    print('SENSOR SHIFT',((center-[540,960])*.375)[::12].round(2).ravel())
    file=OUT/f'wrap_{n:02d}_{spec}.npz'
    assert not file.exists()
    np.savez_compressed(file,**data)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        n,tag,name=arg.split(':')
        lens_fit(int(n),tag,name)
