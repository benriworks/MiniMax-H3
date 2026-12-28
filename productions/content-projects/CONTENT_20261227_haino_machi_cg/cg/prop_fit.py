"""Choreographic contact poses for the stage prop in C31 and C32.
The joint chains are those of anatomy.Hand. The silhouette and separation
constraints use a handful of broad volumes that approximate the Blender mesh.
"""
from clasp import WRIST,LENGTH,rot,along,Rot
from pendant import STEPS,THICK
from scipy.optimize import least_squares
import numpy as np
from pathlib import Path
import json

RAD=THICK*(1-.082*STEPS[None,None,:]-.072*np.arange(3)[None,:,None])
CENTERS=np.array([[s*(15+3.58*k),-16-17.83*k,1.41] for k in range(4) for s in np.linspace(-1,1,6)])
R=np.r_[RAD.ravel(),np.repeat([18.5,17.22,15.9,14.76],6),np.full(5,14.8)]
S=np.array([10.,15.,14.,13.,16.,16.,
            23.,23.,16., 21.,24.,19., 21.,24.,19., 22.,24.,16.,
            8.,5.,5.,9., 26.,24.,28., 21.,16.,14., 16.,11.,11.])
BOXES=np.array([[0,-34,47,32,117,41,0],[0,15,-45,20.6,27.5,52.5,18],[0,-108,-70,24.25,44,85,-11],
               [0,-126,-154,24.5,45.5,11,-11],[0,-266,50,32.55,125,36,0],[0,196,42,27,125.5,32,0],
               [0,-24,0,14,31,5,0]])
MATS=rot(np.c_[BOXES[:,-1],np.zeros((len(BOXES),2))])
def spheres(x,side):
    a=np.zeros((5,3,3))
    a[:4,:,0]=x[6:18].reshape(4,3);a[:4,0,2]=x[18:22];a[4]=x[22:].reshape(3,3)
    q=rot(a.reshape(-1,3)).reshape(5,3,3,3)
    q[:,1]=q[:,0]@q[:,1];q[:,2]=q[:,1]@q[:,2]
    d=-q[:,:,:,1]*LENGTH[:,:,None]
    joint=WRIST[:,None,:]*np.array([side,1,1])+np.cumsum(d,axis=1)-d
    leaf=joint[:,:,None,:]+d[:,:,None,:]*STEPS[None,None,:,None]
    thenar=np.array([[-23*side,y,-4] for y in np.linspace(-22,-49,5)])
    return np.concatenate([leaf.reshape(90,3),CENTERS,thenar])@rot(x[3:6]).T+x[:3]
def obb(p,side):
    a=p[None,:,:]-BOXES[:,None,:3]
    d=np.abs(a@MATS)-BOXES[:,None,3:6]
    return np.min(np.sqrt((np.maximum(0,d)**2).sum(axis=2))+np.minimum(0,d.max(axis=2)),axis=0)-R
def targets(mode):
    if mode=='support':
        ea=Rot.from_matrix(along([-.99,-.21,.04],[.016,.114,-1])).as_euler('xyz',degrees=True)
        x=np.r_[[82,-213,-5],ea,[51.,58.,28.,43.,63.,27.,46.,60.,28.,47.,53.,34.,
            -8,-3,3,8,55.,6,-53.,16.,5.,9.,18.,8.,15.]]
        tgt=np.array([[-42.,-267.,55.],[-42.,-248.,61.],[-42.,-228.,57.],[-42.,-208.,48.],[43.,-311.,49.]])
        return x,tgt,np.array([.67,.297,.378])
    ea=Rot.from_matrix(along([.03,-1,-.09],[-1,.016,.09])).as_euler('xyz',degrees=True)
    if mode=='firm':
        x=targets('turn')[0]
        tgt=np.array([[-42,-59,24],[23.,-19.,-36.],[27.,-13.,-56.],[26.,-6.,-75.],[31.,51.,-7.]])
        return x,tgt,np.array([.376,.274,.306])
    if mode=='reach':
        x=targets('turn')[0].copy()
        x[6:18]=[6,4,4,10,18,16,18,23,7,28,21,11]
        tgt=np.array([[-42.,-62.,22.],[-31.,-62.,-16.],[-24.,-56.,-44.],[-11.,-37.,-71.],[17.,56.,-6.]])
        return x,tgt,np.array([.36,.293,.221])
    if mode=='turn':
        x=np.r_[[-51.,94.,-34.],ea,[15.,9.,6.,21.,42.,21.,30.,39.,24.,37.,46.,28.,5,1,-4,-9,48.,-12.,42.,28.,-9.,-13.,14.,-11.,-15.]]
        tgt=np.array([[-41.,-57.,22.],[13.,-29.,-36.],[18.,-24.,-56.],[19.,-15.,-73.],[19.,57.,-5.]])
        return x,tgt,np.array([.4,.32,.346])
def solve(mode):
    side=1 if mode=='support' else -1
    start,tgt,strength=targets(mode)
    def cost(y):
        x=start+S*y
        p=spheres(x,side);f=p[:90].reshape(5,18,3)
        sd=obb(p,side)
        c=[y,np.minimum(sd-.56,0)*1.71,((f[:,-1]-tgt)*strength).ravel(),
           sd[:90].reshape(5,-1).min(axis=1)*1.07, np.array([sd[90:].min()])*.73]
        if mode=='reach':c.append(np.minimum(x[22:23]-9,0))
        if mode in ('reach','turn'):
            c.append(np.maximum(p[:,0]+R-33.4,0)*.83)
        delta=f[:4,5:,None,:]-f[1:,None,5:,:]
        r=RAD.reshape(5,-1)
        sep=r[:4,5:,None]+r[1:,None,5:]
        c.append(np.minimum(np.sqrt((delta**2).sum(axis=3))-sep+1.,0).min(axis=1).ravel()*.52)
        c.append(np.minimum(x[6:18],0)*.614)
        c.append(np.maximum(x[6:18]-95,0)*.51)
        return np.concatenate(c)
    sol=least_squares(cost,np.zeros_like(start),max_nfev=139,ftol=1e-6)
    x=start+S*sol.x
    p=spheres(x,side)
    print(mode,'cost',round(sol.cost,2),sol.nfev,'poses',np.round(x,2))
    print('tips',p[17:90:18].round(2),'closest',obb(p,side).min().round(2),'max X',(p[:,0]+R).max().round(2))
    return x.round(5).tolist()
if __name__=='__main__':
    data={k:solve(k) for k in ['support','firm','reach','turn']}
    Path(__file__).with_name('prop_fit.json').write_text(json.dumps(data,indent=2)+'\n')
