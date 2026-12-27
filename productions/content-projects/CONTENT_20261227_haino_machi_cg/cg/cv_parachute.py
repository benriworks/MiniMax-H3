"""Refit the face while the parachute harness passes over the shoulders in C09.

Use the torso to separate re-framing from head-down motion. A broad optical-axis
prior prevents a fast turn from changing the width of the skull. Exclude any
implausible tracks before interpolating the first-order camera correction.
"""
import sys
from reconstruction import *
from scipy.interpolate import PchipInterpolator

def fit9(rev):
    n=9
    p,T,lens,c=frames(n,'r51f')
    pos=np.load(ROOT/'qa'/'parapet'/f'pose{n}.npz')['screen']
    anchor=np.load(OUT/'joints_09_r51f.npz')
    assert anchor['uid']==p['uid']
    old=anchor['screen']
    src=dict(np.load(OUT/f'lucas_{n:02d}.npz'))
    uv=src['uv']
    raw=p['mesh'][:,:468].astype(float)
    eye=[33,263,6]
    focus=[6,168,197,195,5,1,98,327,33,133,263,362,117,346,50,280,152,199,134,
           363,103,332,127,356,105,334,21,251,70,300,454,234,64,294]
    Y=apply(T,raw)
    orig=project(T,raw,lens,c)[:,eye].mean(1)*.375
    observed=uv[:,eye].mean(1)*.375
    nframes=len(raw)
    used=src['used'].copy()
    correction=[]
    for i in range(nframes):
        K=np.eye(3);K[:2,:2]*=lens[i];K[:2,2]=c[i]
        q=Y[i,focus]
        center=q.mean(0)
        target=np.float64(uv[i,focus])
        ok,r,t=cv.solvePnP(q-center,target,K,None,np.zeros(3),center.copy(),True,flags=cv.SOLVEPNP_ITERATIVE)
        expected,jac=cv.projectPoints(q-center,r,t,K,None)
        err=np.median(norm(expected[:,0]-target))
        mag=center[2]/t.ravel()[2]
        bound=np.linalg.norm(uv[i,33]-uv[i,263])
        if not ok or err>.145*bound or abs(r).max()>.771 or mag<.748 or mag>1.173:
            used[i]=False
        correction.append([*r.ravel(),mag,err])
    x=np.arange(nframes)
    ix=x[used]
    def reliable(q,sigma):
        return sm(PchipInterpolator(ix,q[used])(np.clip(x,ix.min(),ix.max())),sigma)
    rotation=reliable(np.array(correction)[:,:3],1.884)
    # There is no support for a scale variation within the shot. Keep zoom
    # bounded and derive a single fitted physical dimension for all poses.
    mag=reliable(np.array(correction)[:,3],5.134)
    size=np.clip(np.median(mag)+.02,.922,.979)
    zoom=np.clip(1.+.337*(mag-size),.969,1.013)
    delta=reliable(observed-orig,1.71)
    target=orig+delta
    pivot=Y[:,eye].mean(1)
    initial=np.eye(4)[None].repeat(nframes,axis=0)
    amp=np.clip(rotation*np.array([.71,.646,.793]),[-.26,-.163,-.273],[.166,.146,.154])
    initial[:,:3,:3]=size*R.from_rotvec(amp).as_matrix()
    initial[:,:3,3]=pivot-np.einsum('nij,nj->ni',initial[:,:3,:3],pivot)
    h=initial@T
    goal=target-orig*zoom[:,None]
    # Downweight the elbows and hands in the fast re-grasp, and the ankles
    # as she exits toward camera. Ignore the reflection on the metal casing.
    ids=[11,12,13,14,15,16,23,24,25,26,27,28]
    confidence=pos[:,ids,3]*pos[:,ids,4]
    miss=pos[:,ids,:2]-old[:,ids]*zoom[:,None,None]
    residual=miss-goal[:,None]
    weight=confidence*np.array([1.,1.,.38,.38,.2,.2,.59,.59,.33,.33,.27,.27])
    weight*=np.exp(-.5*(norm(residual)/28.)**2)
    lean=np.sum(residual*weight[:,:,None],axis=1)/(weight.sum(1)[:,None]+.38)
    pan=sm(delta+lean*[.222,.297],1.592)
    offset=pan+(1.-zoom[:,None])*orig
    center=(c*.375*zoom[:,None]+offset)/.375
    # The face is still on screen in the shortest missed runs. The longest
    # gaps get a smoothly predicted eye centre and a lower deformation weight.
    gap=np.min(np.abs(x[:,None]-ix),axis=1)
    src['used']=gap<=1
    data=sculpt(9,(p,h,lens*zoom,center),src,uv,src['depth'])
    ref=data['newproj']
    eye2=ref[:,eye].mean(1)*.375
    iris=src['iris'].copy()
    for j,ids0 in enumerate(((33,133,159,145),(263,362,386,374))):
        mean=ref[:,ids0].mean(1)
        radius=np.maximum(1.,.225*norm(ref[:,ids0[0]]-ref[:,ids0[1]]))
        valid=(gap<=1)&(norm(mean-iris[:,j,:2])<radius*1.81)
        iris[~valid,j,:2]=mean[~valid]
        iris[~valid,j,2]=radius[~valid]
        iris[~valid,j,3]=0.
    data.update(observed=used,trans=np.linalg.inv(T)@data['view'],film=T,pre_frame=orig,
                fit_camera=np.array(True),iris=iris,pan=offset,zoom=zoom)
    stats=lambda a:np.percentile(a,[50,95,100]).round(2)
    print('optical inliers',len(ix),'single size',size,'zoom',zoom.min(),zoom.max())
    print('EYES',stats(norm(observed-orig)[used]),stats(norm(observed-eye2)[used]))
    print('SHOULDERS',stats(norm(pos[:,11:13,:2]-old[:,11:13])),
        stats(norm(pos[:,11:13,:2]-old[:,11:13]*zoom[:,None,None]-offset[:,None])))
    print('turn',np.degrees(amp).min(0).round(1),'motion',stats(norm(np.diff(pan,axis=0))))
    dst=OUT/f'wrap_09_{rev}.npz'
    assert not dst.exists()
    np.savez_compressed(dst,**data)

if __name__=='__main__':fit9(sys.argv[1])
