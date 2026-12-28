"""Fit a latex-gloved hand around the side walls of the controller.
The handle is a rigid prop. All dimensions are millimetres and Euler angles are XYZ.
Use NumPy and SciPy outside Blender. Keys are saved to pendant.json beside this file.
"""
from clasp import WRIST,PALM,LENGTH,rot
from scipy.optimize import least_squares
import numpy as np
from pathlib import Path
import json

STEPS=np.linspace(.0,.988,6)
THICK=np.array([10,10,9.5,8.6,11.4])[:,None,None]
RAD=(THICK*(1-.095*STEPS[None,None,:]-.075*np.arange(3)[None,:,None])*np.array([1.161,1.108,1.108])[None,:,None])
RAD[0,2]*=.9025
CENTERS=np.array([[s*(16+2.91*k),-16-17.83*k,1.83] for k in range(4) for s in np.linspace(-1,1,7)])
R=np.r_[RAD.ravel(),np.repeat([22.,19.,17.7,16.9],7)]
START=np.array([-24.,73.,54.,11.,-24.,-19.,
                27.,27.,21., 37.,38.,27., 42.,49.,28., 49.,56.,34.,
                3.,-2.,-3.5,-8., 46.,-12.,42., 21.,-12.,-10., 18.,-14.,-11.])
S=np.array([16.,14.,19.,17.,18.,17.,
            17.,24.,16., 16.,24.,16., 15.,24.,16., 18.,24.,13.,
            9.,6.,6.,9., 31.,23.,27., 19.,16.,11., 16.,11.,11.])
def spheres(x):
    a=np.zeros((5,3,3))
    a[:4,:,0]=x[6:18].reshape(4,3);a[:4,0,2]=x[18:22];a[4]=x[22:].reshape(3,3)
    q=rot(a.reshape(-1,3)).reshape(5,3,3,3)
    q[:,1]=q[:,0]@q[:,1];q[:,2]=q[:,1]@q[:,2]
    d=-q[:,:,:,1]*LENGTH[:,:,None]
    joint=WRIST[:,None,:]*np.array([-1,1,1])+np.cumsum(d,axis=1)-d
    leaf=joint[:,:,None,:]+d[:,:,None,:]*STEPS[None,None,:,None]
    return np.concatenate([leaf.reshape(90,3),CENTERS])@rot(x[3:6]).T+x[:3]
def obb(P):
    d=np.abs(P)-[38.,67.5,17.1]
    return np.linalg.norm(np.maximum(0,d),axis=1)+np.minimum(0,d.max(axis=1))-R
def button(P):
    z=P[:,2]-24;d=np.linalg.norm(P[:,:2]+[0,27],axis=1)
    return np.hypot(np.maximum(0,d-17),np.maximum(0,np.abs(z)-9))-R

def solve():
    target=np.array([[-47.,-46.,-1.],[-47.,-23.,-.4],[-47.,-1.,-.4],[-46.,20.,-.3],[48.,-19.,-.3]])
    def cost(y):
        x=START+S*y
        P=spheres(x);f=P[:90].reshape(5,18,3)
        sd=obb(P)
        c=[y, (np.minimum(sd-.25,0)*1.36).ravel(),np.minimum(P[:,2]-R+16.8,0)*1.95,
            np.minimum(button(P)-.71,0)*1.21,((f[:,-1]-target)*[.56,.198,.268]).ravel(),
            sd[:90].reshape(5,-1).min(axis=1)*.82]
        for i in range(4):
            for j in range(i+1,5):
                dist=np.linalg.norm(f[i,5:,None,:]-f[j,None,5:,:],axis=2)
                sh=RAD[i].ravel()[5:,None]+RAD[j].ravel()[None,5:]
                c.append(np.minimum(dist-sh+1.3,0).min(axis=0)*.413)
        c.append(np.minimum(x[6:18],0)*.719)
        c.append(np.maximum(x[6:18]-91,0)*.525)
        return np.concatenate(c)
    solution=least_squares(cost,np.zeros_like(START),max_nfev=86,ftol=1e-6)
    x=START+solution.x*S
    P=spheres(x)
    print('cost',solution.cost,'nfev',solution.nfev)
    print(np.round(x,3))
    print('tips',P[17:90:18].round(2))
    print('obb',obb(P).min(), 'floor clearance',np.min(P[:,2]-R+17),'button',np.min(button(P)))
    return x
if __name__=='__main__':
    x=solve()
    Path(__file__).with_name('pendant.json').write_text(json.dumps(x.round(5).tolist(),indent=2)+'\n')
