"""Re-pose the two hands in the over-shoulder shot.
Use the tracked glove seams and fingertips in the 405-wide reference gate.
Keep finger contacts as the body turns, without fusing the two hands.
"""
from cv_gesture import read,apply
from reconstruction import OUT
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
from scipy.spatial.distance import cdist
from scipy.ndimage import gaussian_filter1d
import sys

def grasp(label):
    d,poses=read(7)
    first=np.load(OUT/'gesture_07.npz')
    assert first['sha']==d['sha']
    hands=first['hands']
    v=d['camera'][:,None]@hands
    film=d['film']
    u=poses[0]
    # Sample both phalanges and the fleshy sides of each palm for the IK solve.
    h=np.concatenate((u[:,:,:-1],.684*u[:,:,3:]+.316*u[:,:,2:3]),2)
    ball=np.concatenate([h,h[:,:,:-1]*.5+h[:,:,1:]*.5],2)
    rad=(np.array([.00987,.00976,.00917,.00832,.01113])[:,None]*[1.03,.97,.871,.687,1.001,.923,.823]).ravel()
    c=np.array([[x,y,z] for x in [-.025,-.012,.0,.012,.025] for y in [-.011,-.034,-.056] for z in [.0,.003]])
    radii=np.linalg.norm(c[:,:1],axis=1)
    rad=np.r_[rad,.0169-.0047*(radii/.025)]
    test=np.concatenate([ball.reshape(2,-1,3),np.broadcast_to(c,(2,*c.shape))],axis=1)
    radius=rad[:,None]+rad[None,:]
    def take(x):
        q=v[0].copy();z=x.reshape(2,6)
        q[:,:3,:3]=Rotation.from_rotvec(z[:,:3]).as_matrix()@q[:,:3,:3]
        q[:,:3,3]+=.1*z[:,3:]
        return q
    def image(q):
        return film[0,:2]+q[...,:2]/q[...,2:]*film[0,2:]
    def loss(x,log=False):
        q=take(x)
        centers=apply(q,test)
        gap=cdist(*centers)-radius
        wrist=image(q[:,:3,3])
        p=apply(q,u.reshape(2,-1,3)).reshape(2,5,4,3)
        pt=image(p)
        goal=d['measure'][0]
        # Upper hand laid over the knuckles of the foreground hand.
        hits=[
            (wrist[0]-goal[3]-[1.,11.])*.139,
            (wrist[1]-[303.,608.])*.097,
            (pt[1,0,0]-[357.,588.])*.117,
            (pt[1,0,1]-goal[4]-[.6,3.2])*.407,
            (pt[1,0,2]-[397.,610.])*.158,
            (pt[1,0,3]-[402.,622.])*.107,
            (pt[1,1,1]-[381.,604.])*.087,
            (pt[1,1,2]-[377.,614.])*.119,
            (pt[1,4,2]-[348.,602.])*.112,
            (pt[1,4,3]-[362.,610.])*.114,
            (pt[0,4,2]-[348.,618.])*.153,
            (pt[0,4,3]-goal[5]+[.6,3.8])*.421,
            (pt[0,0,0]-[366.,637.])*.156,
            (pt[0,0,1]-[383.,610.])*.164,
            (pt[0,0,2]-[378.,612.])*.073,
            (pt[0,0,3]-[376.,620.])*.062,
            (pt[0,1,1]-[395.,626.])*.087,
            (pt[0,2,1]-[403.,638.])*.075,
            (pt[0,3,1]-[402.,647.])*.051,
            (q[0,:3,2]-[.25,.36,-.9])*1.68,
            (q[1,:3,2]-[-.17,-.964,-.272])*2.11,
            (p[1,0,2,2]-p[0,0,1,2]-.018)*139.,
            (p[1,4,2,2]-p[0,4,3,2]-.017)*114.,
            x.reshape(2,6)*[1.79,1.91,1.606,2.64,2.75,3.16],
            np.minimum(gap-.00174,0.)*1631.,
            np.maximum(.0,gap[:7,:14].min()-.0029)*216.,
            np.maximum(.0,gap[28:35,28:35].min()-.0031)*220.,
            np.maximum(.0,gap[7:21,7:28].min()-.004)*131.
        ]
        if log:
            print('Wrist',np.round(wrist,2))
            print('Tip tracks',np.round(pt).astype(int))
            print('gap mm',np.round([gap.min()*1000,gap[:7,:14].min()*1000,gap[28:35,28:35].min()*1000],2))
        return np.concatenate([np.asarray(val).ravel() for val in hits])
    start=np.array([-.18,.21,-.035,-.08,-.19,.161, .07,-.14,.091,.012,.232,-.09])
    candidates=[]
    for seed in (np.zeros(12),start,start*np.array([1,-1,-1,1,1,1,1,-1,1,1,1,1])):
        solve=least_squares(loss,seed,method='lm',max_nfev=118,ftol=3e-7)
        candidates.append(solve)
    result=min(candidates,key=lambda r:r.cost)
    print('cost',round(result.cost,3),result.x.round(3),flush=True)
    loss(result.x,True)
    # Maintain the spatial contacts in the right hand's moving frame.
    pose=take(result.x)
    # Per-hand correction measured on the evaluated meshes. Share the remaining
    # distance between the two wrists to keep the palm midpoint stationary.
    if label!='c2':
        squeeze=np.array([1.474,.527,2.17])*5.e-4
        pose[0,:3,3]+=squeeze
        pose[1,:3,3]-=squeeze
    mid=v[:,:,:3,3].mean(axis=1)
    rotation=(v[:,0,:3,:3]@np.linalg.inv(v[0,0,:3,:3]))
    move=Rotation.from_rotvec(.326*Rotation.from_matrix(rotation).as_rotvec()).as_matrix()
    ans=np.broadcast_to(pose,(len(v),*pose.shape)).copy()
    center=pose[:,:3,3].mean(0)
    updated=(pose[:,:3,3]-center)@move.transpose(0,2,1)
    updated+=center+(mid-mid[:1])[:,None,:]
    ans[:,:,:3,3]=updated
    ans[:,:,:3,:3]=move[:,None]@pose[None,:,:3,:3]
    def projected():
        p=apply(ans.reshape(-1,4,4),poses.reshape(-1,20,3)).reshape(len(v),2,5,4,3)
        return film[:,None,None,None,:2]+p[...,:2]/p[...,2:]*film[:,None,None,None,2:]
    evidence=d['measure'][:,4:6]
    tracks=lambda q:np.stack([q[:,1,0,1],q[:,0,4,3]],1)
    residual=evidence-tracks(projected())
    correction=gaussian_filter1d(np.mean(residual,axis=1),3.17,axis=0)
    delta=np.clip(correction,[-37,-25],[39,47])
    fade=np.clip((96.-np.arange(len(v)))/31.,0.,1.)
    shift=delta*fade[:,None]+delta[65]*(1.-fade[:,None])
    ans[:,:,:2,3]+=(shift*updated[:,:,2:3].mean(1)/film[:,2:])[:,None,:]
    error=np.linalg.norm(tracks(projected())[:56]-evidence[:56],axis=2)
    print('Error px, two anchors',np.round(np.percentile(error,[50,95],axis=0),2),flush=True)
    mats=np.linalg.inv(d['camera'])[:,None]@ans
    save=OUT/f'clench_{label}.npz'
    if save.exists():raise FileExistsError(save)
    np.savez_compressed(save,hands=mats,measure=evidence,error=error,sha=d['sha'],fit=result.x)
if __name__=='__main__':grasp(sys.argv[1])
