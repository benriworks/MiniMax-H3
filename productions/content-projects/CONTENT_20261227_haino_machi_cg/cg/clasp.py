"""Fit the release of the phone in C22 to the real joint chain.
Coordinates are millimetres. Run in the production venv (numpy and scipy) then rebuild.
The dashboard contact.py uses the saved Blender file rather than this solver for review.
"""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
from scipy.spatial.distance import cdist
from pathlib import Path
import json

def smooth(t,start,end):
    t=min(1,max(0,(t-start)/(end-start)))
    return t*t*(3-2*t)

def unit(a):
    return a/np.linalg.norm(a)

def along(forward,back):
    y=unit(-np.array(forward));x=unit(np.cross(y,back))
    return np.stack([x,y,np.cross(x,y)],axis=-1)
def rot(x):return Rot.from_euler('xyz',x,degrees=True).as_matrix()
def quaternion(M):return np.roll(Rot.from_matrix(M).as_quat(),1)
def slerp(a,b,u):
    return a@Rot.from_rotvec(Rot.from_matrix(a.T@b).as_rotvec()*u).as_matrix()

START=np.array([[-97.66,42.308,-53.13,-98.2977,-71.9008,131.9589,.3955,.4273,.4271,.4074,.211,15.09,7.98,23.07],
                [90.84,12.942,-39.913,-79.1688,66.0004,-127.9117,.3116,.2694,.2845,.2953,.324,19.68,-11.3,-22.71]])
THUMB2=np.array([[[44.21,15.52,-10.2],[16.21,1.12,-10.12]],[[21.11,-17.78,8.171],[9.674,-1.04,12.47]]])
SCALE=[.886,.879,.902]
LENGTH=np.array([75,83,78,63,78])[:,None]*np.array([[.465,.286,.249]]*4+[[.39,.32,.29]])
WRIST=np.array([[-29,-78,1],[-9,-81,1],[11,-79,1],[29.5,-73,1],[-30,-28,-5]])
PALM=np.array([[s*(16+3*k),-16-17.6*k,1] for k in range(4) for s in np.linspace(-1,1,4)])
STEPS=np.linspace(0,.982,4)
RADII=np.r_[(np.array([10,10,9.5,8.6,11.4])[:,None,None]*(.98-.12*STEPS[None,None,:]-.076*np.arange(3)[None,:,None])*.884).ravel(),
             np.repeat([15.31-.81*k for k in range(4)],4)]
BOUNDS=np.array([36.45,6.52,74.74])
def pose(u):
    # Hold first, then turn the dark display inwards as the hands settle on the knees.
    origins=[];axes=[];natural=[]
    phone=rot([14.4+34.2*u,2+57.131*u,-19.472*u])
    base=np.array([12,-413+51*u,564-76*u])
    for h,s in enumerate([-1,1]):
        x=START[h]
        p=np.array([109*s,-449-12*s,552+7*s])
        M=along([-s,-.085,-.292-.103*s],[.174*s,-1,.593])
        origins.append(x[:3]*(1-u)+phone.T@(p-base)*u+np.array([s*18,-13,6*s])*np.sin(np.pi*u))
        axes.append(slerp(rot(x[3:6]),phone.T@M,u))
        natural.append(x[6:]*(1-u)+np.r_[[.166,.203,.242,.315,.241],x[11:14]]*u)
    return np.array(origins),np.array(axes),np.array(natural)

def assemble(x,priors):
    loc,axes,controls=priors
    return loc+x[:,:3],axes@rot(x[:,3:6]),controls+x[:,6:]
def spheres(params,scale=SCALE,thumb=THUMB2):
    loc,base,x=params
    a=np.zeros((2,5,3,3))
    g=x[:,:4]*(.83+.046*np.arange(4))
    a[:,:4,:,0]=g[:,:,None]*[74,100,62]
    a[:,:4,0,2]=np.array([[-1],[1]])*(np.arange(4)-1)*(3+14*x[:,4:5])*(1-.81*g)
    a[:,4,0,:]=x[:,5:]
    a[:,4,1:,:]=thumb
    q=rot(a.reshape(-1,3)).reshape(2,5,3,3,3)
    q[:,:,1]=q[:,:,0]@q[:,:,1];q[:,:,2]=q[:,:,1]@q[:,:,2]
    delta=-q[:,:,:,:,1]*LENGTH[None,:,:,None]
    root=WRIST[None,:,:]*np.array([[[-1,1,1]],[[1,1,1]]])
    joint=root[:,:,None,:]+np.cumsum(delta,axis=2)-delta
    leaf=joint[:,:,:,None,:]+delta[:,:,:,None,:]*STEPS[None,None,None,:,None]
    po=np.concatenate([leaf.reshape(2,60,3),np.tile(PALM,(2,1,1))],axis=1)
    return (po*scale)@base.transpose(0,2,1)+loc[:,None,:]
def errors(P,handset=False):
    d=np.abs(P)-BOUNDS
    case=np.linalg.norm(np.maximum(0,d),axis=2)+np.minimum(0,d.max(axis=2))-RADII
    if handset:
        # Rear camera assembly, glass, flash and rocker switch.
        for center,extent in [([-17.6,-8.2,61],[14.5,3.45,7.36]),
                     ([-1.3,-6.76,61],[2.31,.56,2.31]),
                     ([-36.61,0,21],[.95,1.95,7.5]),([36.61,0,27],[.95,1.95,11.5])]:
            d=np.abs(P-center)-extent
            case=np.minimum(case,np.linalg.norm(np.maximum(0,d),axis=2)+np.minimum(0,d.max(axis=2))-RADII)
    between=cdist(*P)-RADII[:,None]-RADII[None,:]
    return case,between
S=np.array([10,10,11,7,7,8,.064,.059,.066,.082,.121,17,16,13])
def step(u,prev=None):
    priors=pose(u)
    original=spheres(assemble(np.zeros((2,14)),priors))
    def residual(s):
        changes=s.reshape(2,14)*S
        params=assemble(changes,priors)
        q=spheres(params)
        case,hands=errors(q,True)
        c=[s]
        if prev is not None:
            c.append((s-prev)*(1.66 if u>.985 else 1.289))
        c.append(((q[:,:48:3,:]-original[:,:48:3,:])/np.array([12.12,19.41,15.62])).ravel())
        # Avoid parallel fingers. Bring the knuckles together at the first joint;
        # let the right index reach just under the other hand.
        grip=1-smooth(u,.0,.55)
        contact=np.tile(np.array([.18,.158,.175,.145,.207,.12]),(2,1))
        contact[:,4]=[.898,.288]
        case=case-np.repeat(contact,[12,12,12,12,12,16],axis=1)
        c.append(np.minimum(0,case).ravel()*3.06)
        goals=np.array([[[4,14],[7,-4],[0,-22],[-11,-41]],
                        [[-9,33],[-29,12],[-27,-9],[-17,-30]]])
        c.append(((q[:,11:48:12][:,:,[0,2]]-goals)*grip/np.array([5.17,5.16])).ravel())
        lower=np.array([[[-55,4],[-48,-12],[-42,-28],[-34,-43]],
                         [[52,8],[44,-8],[36,-24],[32,-39]]])
        c.append(((q[:,:48:12][:,:,[0,2]]-lower)*grip/np.array([6.24,7.41])).ravel())
        c.append(((params[0]-[[-91,47,-74],[87,28,-67]])*grip/np.array([6.16,8.71,5.63])).ravel())
        c.append(((params[2][:,:4]-[[.541,.518,.49,.458],[.397,.384,.368,.324]])*grip/.086).ravel())
        # Monitor the closest point for each finger sample, in both directions.
        c.append(np.minimum(0,hands.min(axis=1)-.047)*2.37)
        c.append(np.minimum(0,hands.min(axis=0)-.047)*2.37)
        # Keep the thumb tips behind the glass during the hold and let them slide to the edge.
        tips=q[:,59]
        c.append((tips[:,1]-15.65)*(1-smooth(u,.02,.4))*.437)
        c.append((tips[:,0]-[-32,32])*(1-smooth(u,.02,.4))*.253)
        c.append(np.minimum(0,np.array([-1,1])*tips[:,0]-42)*np.sin(np.pi*u)*.207)
        c.append(np.array([case[0,:48].min(),case[1,:48].min()])*.881)
        c.append(np.array([case[0,48:].min(),case[1,48:].min()])*(1-smooth(u,.15,.48))*.743)
        c.append(np.array([hands.min()])*.55)
        target=np.array([[[12,-54,33],[11,-58,13],[4,-61,-3],[-18,-62,-18]],
                         [[2,-61,44],[-24,-77,27],[-13,-73,8],[9,-79,-11]]])
        end=rot([48.6,59.131,-19.472])
        c.append(((q[:,11:48:12]@end.T-target)*smooth(u,.51,1)/np.array([7.46,19.11,9.12])).ravel())
        c.append((np.maximum(0,case[:,:48].min(axis=1)-.32)*smooth(u,.707,.967)*1.637).ravel())
        return np.concatenate(c)
    x0=np.zeros(28) if prev is None else prev.copy()
    if prev is None:
        # Initially bring the left thumb behind the case, and put the left fingers
        # in front of the right. Forces point in a physically meaningful direction.
        x0[15]=-.45
        x0[25]=.912
        x0[27]=.32
    lo=np.tile([-5]*6+[-2.04]*4+[-1.37,-1.339,-1.94,-2.1],2)
    hi=np.tile([5]*6+[2.41]*4+[2.23,2.43,2.21,2.38],2)
    sol=least_squares(residual,x0,bounds=(lo,hi),max_nfev=97,ftol=3e-6,xtol=1e-6)
    p=assemble(sol.x.reshape(2,14)*S,priors)
    P=spheres(p);case,hands=errors(P,True)
    idx=np.unravel_index(hands.argmin(),hands.shape)
    print(' u %.3f cost %.2f hand %.2f %d:%d phone %.2f %.2f'%(u,sol.cost,hands.min(),*idx,*case.min(axis=1)),flush=True)
    return sol.x,[[list(p[0][h]/1000),list(quaternion(p[1][h])),list(p[2][h])] for h in range(2)]

def main():
    keys={};prev=None;last=-1
    for f in range(99,118):
        v=smooth((f-1)/24,4.134,4.792)
        if v==last:continue
        prev,k=step(v,prev)
        keys[str(f)]=np.round(np.array([sum(a,[]) for a in k]),8).tolist()
        last=v
    Path(__file__).with_suffix('.json').write_text(json.dumps(keys,indent=1)+'\n',encoding='utf8')
if __name__=='__main__':main()
