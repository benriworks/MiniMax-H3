"""Drape the last phalanges around the pendant as the palm rolls over it."""
import numpy as np
from scipy.interpolate import CubicSpline

def smooth(u,a,b):
    q=np.clip((u-a)/(b-a),0.,1.)
    return q*q*(3.-2.*q)
def unit(v):return v/np.maximum(1.e-7,np.linalg.norm(v,axis=-1,keepdims=True))

def fold(k,prev,reach):
    ids=np.array([-47.2,-23.75,-.24,21.84])
    x=ids[k]
    width=[10.43,11.042,10.736,9.243][k]
    yz=[14.28,8.61,7.29,8.94][k]
    mid=-39.71-width
    t=np.linspace(.0,1.,prev.shape[1])
    # Arc-length sampling through both joints avoids concentrating
    # vertices around the inner bend when the pads flatten.
    path=np.array([
        [mid-.5,x+6.24,yz],
        [mid-.67,x+4.73,yz*.542],
        [mid-.29,x+2.33,-8.46],
        [mid+.26,x+.72,-14.],
        [-46.3,x-.28,-23.3],
        [-39.38,x-.467,-27.4],
        [-28.4,x-.247,-28.7],
        [-12.66,x+.298,-28.6],
        [[15.21,26.17,19.38,1.74][k]+reach,x+1.57,-27.385]])
    dist=np.r_[.0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=-1))]
    q=CubicSpline(dist/dist[-1],path,bc_type='natural')(t)
    tangent=unit(np.gradient(q,axis=0))
    a=unit(np.array([0.,1.,0.])-tangent*tangent[:,1:2])
    b=np.cross(tangent,a)
    theta=np.arange(12)[None,:,None]*np.pi/6+.021
    cross=a[:,None]*np.cos(theta)+b[:,None]*np.sin(theta)
    radius=width*np.interp(t,[0.,.19,.268,.37,.479,.636,.699,.76,.88,.946,.98,1.],
          [1.097,1.032,1.077,1.028,.989,1.061,.979,.94,.977,.931,.677,.342])
    wrinkle=np.sin(84.6*t[:,None]+1.13*np.cos(theta[0,:,0]*2.))
    r=radius[:,None]+wrinkle*.633*smooth(t,.0,.176)[:,None]*smooth(t,.85,.692)[:,None]
    return q[:,None]+r[:,:,None]*cross

def curl(v,tags,time,amount,reach):
    close=smooth(time,26.,54.)*smooth(time,99.,80.)
    roll=amount*smooth(time,83.,100.)
    for k in [5,0,1,2,3,4]:
        ids=np.flatnonzero(tags==k)
        z=v[:,ids].reshape(len(v),-1,36 if k==5 else 12,3)
        t=np.linspace(.0,1.,z.shape[1])[None,:,None,None]
        r=z.mean(2,keepdims=True)
        # Base of thumb over the red button, closed fingers just behind.
        if k==5:
            u=smooth(t,.06,.874)
            z+=close[:,None,None,None]*u*[12.1,-16.61,-14.6]
            z+=(z-z.mean(2,keepdims=True))*close[:,None,None,None]*[.166,.143,.174]
            # Transport the cross sections toward the ulnar edge, rotating
            # the palm plane from the top of the case around its left side.
            da=unit(z[:,:,12:13]-z[:,:,0:1])
            db=z[:,:,24:25]-z[:,:,6:7]
            db=unit(db-da*(da*db).sum(-1,keepdims=True))
            dv=z-z.mean(2,keepdims=True)
            h=(dv*da).sum(-1,keepdims=True)
            y=(dv*db).sum(-1,keepdims=True)
            a=unit(np.array([.051,-.993,.034]))
            b=unit(np.array([-.973,-.043,.248]))
            def axis0(vec):
                return np.interp(t,[0.,.28,.491,.67,.797,.916,1.],vec)
            mid=np.concatenate([axis0([1.,-11.,-29.,-45.,-51.,-54.,-54.]),
                                axis0([94.,66.,38.,18.,4.,-6.,-9.]),
                                axis0([59.,55.,48.,39.,27.,16.,9.8])],-1)
            goal=mid+1.112*h*a+y*b
            z+=(goal-z)*smooth(t,.127,.84)*roll[:,None,None,None]
        if k<4:
            z+=close[:,None,None,None]*smooth(t,.491,.0)*[10.71,-14.76,-14.71]
            goal=fold(k,z,reach)[None]
            z+=(goal-z)*roll[:,None,None,None]
        if k==4:
            z+=close[:,None,None,None]*smooth(t,.865,.059)*[9.3,-7.57,-8.51]
            z+=(z-r)*smooth(t,.0,.234)*smooth(t,1.,.82)*[.242,.136,.261]
            z+=roll[:,None,None,None]*smooth(t,.852,.0)*[-3.46,-10.05,-.8]
        v[:,ids]=z.reshape(len(v),-1,3)
