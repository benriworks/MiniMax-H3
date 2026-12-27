"""Use the reference elbow to choose the free rotation in a two-bone IK chain."""
from config import *
import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d
import sys

def measure(n,tag,fit='focus3'):
    folder=CACHE/'cast'
    a=np.load(folder/f'joints_{n:02d}_{tag}.npz')
    b=np.load(ROOT/'qa'/'parapet'/f'pose{n}.npz')['screen']
    d=np.load(folder/f'wrap_{n:02d}_{fit}.npz')
    assert a['uid']==d['sha']
    C=a['T'];A=a['P'][:,11];E=a['P'][:,13];W=a['P'][:,15]
    axis=W-A;axis/=np.linalg.norm(axis,axis=1,keepdims=True)
    def rotation(angles):
        return np.array([[cv.Rodrigues(ax*np.radians(th))[0] for th in degrees] for ax,degrees in zip(axis,angles)])
    def positions(R):
        world=A[:,None,:]+np.einsum('ftij,fj->fti',R,E-A)
        v=np.einsum('fij,ftj->fti',C[:,:3,:3],world)+C[:,None,:3,3]
        return world,((v[:,:,:2]/v[:,:,2:])*d['lens'][:,None,None]+d['center'][:,None,:])*.375
    angles=np.arange(-40.,40.01,.5)
    world,uv=positions(rotation(np.tile(angles,(len(A),1))))
    target=b[:,13,:2]
    conf=b[:,13,3]*b[:,13,4]
    errors=np.linalg.norm(uv-target[:,None,:],axis=-1)
    # Reject occlusion and accidental solutions at near-full extension. A
    # regulariser keeps the roll small near the cylindrical symmetry of the arm.
    radius=np.linalg.norm(np.cross(axis,E-A),axis=-1)
    valid=np.clip((conf-.225)/.57,0.,1.)*np.clip((radius-.019)/.062,.0,1.)
    score=errors**2+(.365*angles[None,:])**2
    j=np.argmin(score,axis=1)
    wanted=angles[j]
    if n==31:
        valid[:46]=.0
        wanted=np.clip(wanted,.0,34.)
    filt=lambda x:gaussian_filter1d(x,4.516,mode='nearest')
    roll=filt(wanted*valid)/(filt(valid)+.0418)
    if n==31:
        u=np.clip((np.arange(len(roll))-45.)/22.,.0,1.)
        roll*=u*u*(3.-2.*u)
    assert np.abs(np.diff(roll)).max()<3
    new,projection=positions(rotation(roll[:,None]))
    new=new[:,0];projection=projection[:,0]
    err0=errors[:,len(angles)//2];err=np.linalg.norm(projection-target,axis=1)
    use=conf>.57
    show=lambda x:np.round(np.percentile(x,[50,90,100]),2)
    print('ELBOW',n,'fitted',np.count_nonzero(use),'before',show(err0[use]),'after',show(err[use]),'twist',np.round(roll[::7],2))
    print('motion',np.abs(np.diff(roll)).max(),'maximum',np.abs(new-E).max())
    for end in (A,W):assert np.abs(np.linalg.norm(new-end,axis=1)-np.linalg.norm(E-end,axis=1)).max()<1e-8
    file=folder/f'arm_{n:02d}_{tag}.npz'
    assert not file.exists()
    np.savez_compressed(file,A=A,E=E,W=W,theta=roll,axis=axis,altered=new,uv=projection,target=target,
        confidence=conf,original=err0,error=err,reference=d['sha'],opencvd=cv.__version__)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        n,tag=arg.split(':')
        measure(int(n),tag)
