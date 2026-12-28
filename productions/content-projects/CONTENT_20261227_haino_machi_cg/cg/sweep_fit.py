"""C23 | fit the planted feet, both knees and cowl to the same camera.
Projection error is not allowed to override leg lengths or floor contact."""
from search_track import *
from scipy.spatial.transform import Rotation as Rot
def Q(*angles):return Rot.from_euler('xyz',angles,degrees=True).as_matrix()
def ease(t,a,b):
    u=min(1.,max(0.,(t-a)/(b-a)))
    return u*u*(3-2*u)
base=np.array([.594,-.089,.00545]);az=-116.1
look=Q(0,0,az)
def fit():
    plan=jget(SOURCE/'search.json')
    data=np.load(SOURCE/'posture.npz')
    cloud=data['cowl']
    feet=[data[s] for s in 'LR']
    poses=[];prev=None;curves=[]
    for i in range(120):
        f=i+1;duck=ease(f,45,71);t=i/24.
        tilt=Q(-9.4+5.369*duck,0,-4)
        M=cam.F/tan(radians(plan['fov'][i]*.5))*tan(radians(cam.angle*.5))/cam.F
        offset=np.array(plan['shift'][i])*960
        def project(p):
            return (cam.project(base+look@p)-[270,480])*M+[270,480]+offset
        aL=Q(6.3*sin(pi*duck),1.41,-84.379-az)
        aR=Q(68-4*duck,-1.41,-96.1-az)
        heel=look.T@(np.r_[.371+.033*duck,-.106,0.]-base)
        toe=np.r_[-.159-.009*duck,.122+.018*duck,0.]
        for p,a,v in zip([heel,toe],[aL,aR],feet):
            p[2]=.00112-base[2]-(v@a[2]).min()
        chin=plan['hood'][i]
        pref=np.r_[.016-.015*duck,-.007+.026*duck,.386-.026*duck,31+18*duck,-1.7-5.3*duck,2-6*duck,
            .21,-.372,.466,-.261,-.253,.109]
        def errors(d,report=False):
            hip=d[:3];angles=d[3:6]
            torso=Q(*angles)
            v=cloud@(look@torso@tilt).T
            mid=look.T@(.5*(v.min(axis=0)+v.max(axis=0)))
            sub=hip+torso@[0,-.018,.608]+mid
            k1=d[6:9];k2=d[9:]
            A=hip+[.079,0,0];B=hip-[.079,0,0]
            lengths=np.array([np.linalg.norm(k1-A),np.linalg.norm(k1-heel),np.linalg.norm(k2-B),np.linalg.norm(k2-toe)])
            drop=project(sub)-chin
            deviation=(d-pref)/[.047,.035,.034,6,7,7,.063,.08,.13,.067,.066,.051]
            comfort=np.array([np.linalg.norm(heel-A),np.linalg.norm(toe-B)])
            # Three-dimensional separations, actual contact heights, room to fold.
            if report:return np.r_[lengths,comfort,drop,project(k1),project(k2),project(hip)]
            return np.r_[(lengths-[.402,.405,.402,.405])*1607,drop*.624,
                deviation*.743,min(0,k2[2]-.089)*263,min(0,k2[1]+.445)*47,
                max(0,k2[0]+.109)*59,min(0,k1[0]-.12)*36,
                np.minimum(0,comfort-[.253,.233])*52,
                (project(k1)-[335+16*duck,691+16*duck])*.016,
                (project(hip)-[450+32*duck,712+32*duck])*.022]
        v=ls(errors,pref if prev is None else prev,max_nfev=26,ftol=2e-6,xtol=1e-6).x
        prev=v
        poses.append(v);curves.append([*heel,*toe])
    poses=gf(np.array(poses),1.573,axis=0)
    if not np.isfinite(poses).all() or poses[:,11].min()<.085:raise ValueError('knees')
    print('hip,torso,L knee,R knee',poses[[0,53,66,119]].round(3))
    p=poses[:,:3];q=np.array(curves)
    d=np.stack([np.linalg.norm(poses[:,6:9]-p-[.079,0,0],axis=1),
        np.linalg.norm(poses[:,6:9]-q[:,:3],axis=1),np.linalg.norm(poses[:,9:]-p+[.079,0,0],axis=1),
        np.linalg.norm(poses[:,9:]-q[:,3:],axis=1)],axis=1)
    print('largest smoothed length error mm',np.max(np.abs(d-[.402,.405,.402,.405]),axis=0)*1000)
    print('min height right joint mm',min(poses[:,11])*1000)
    print('max step mm',np.max(np.abs(np.diff(poses[:,6:],axis=0)))*1000)
    jput(SOURCE/'knees.json',np.c_[poses,curves].round(7).tolist())
if __name__=='__main__':fit()
