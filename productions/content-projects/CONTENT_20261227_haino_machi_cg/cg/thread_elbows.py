"""Order the elbow swivel angles over a take, maintaining a 2-bone reach.

The palm is 59mm along the forearm and turns inward 28mm. Choose a path
through feasible elbow circles and find an orientation that yields that grip.
"""
import numpy as np
from numpy.linalg import norm
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
from math import *

def normed(x):return x/np.maximum(1.e-9,norm(x,axis=-1,keepdims=True))
def capsule(pts,a,b):
    d=b-a
    t=np.clip(((pts-a)*d).sum(-1)/(d@d),0.,1.)
    return norm(pts-a-t[...,None]*d,axis=-1)
def through(b,s,guide):
    centers=guide[:,0];hold=guide[:,2];delta=hold-centers
    l=norm(delta,axis=1)
    l1=.285;l2=norm([.002,.314,.028])
    axis=normed(delta)
    high=np.maximum(0.,l-l1-l2+.006)
    near=np.maximum(0.,.174-l)
    # Raise the shoulder, or let the hand move out if the elbow would close on itself.
    centers+=axis*np.minimum(.037,high*.63)[:,None]
    hold+=axis*(near-np.maximum(0,high-.037))[:,None]
    delta=hold-centers;l=norm(delta,axis=1)
    hold-=axis*np.maximum(0,l-l1-l2+.006)[:,None]
    l=norm(hold-centers,axis=1)
    h=(l*l+l1*l1-l2*l2)/(2*l)
    r=np.sqrt(np.maximum(0,l1*l1-h*h))
    v=guide[:,1]-centers
    x=normed(np.cross(np.cross(axis,v),axis));y=np.cross(axis,x)
    o=centers+axis*h[:,None]
    alpha=np.arange(144)*pi/72
    choices=o[:,None,:]+(r*np.cos(alpha[:,None])).T[:,:,None]*x[:,None,:]+(r*np.sin(alpha[:,None])).T[:,:,None]*y[:,None,:]
    costs=[];back=[]
    for j,st in enumerate(b['frames']):
        p=choices[j];a,e,w=guide[j]
        u=np.linspace(.09,1,9)[None,:,None];v=np.linspace(.08,.96,10)[None,:,None]
        cloud=np.concatenate([p[:,None,:]*u+a*(1-u),p[:,None,:]*(1-v)+w*v],axis=1)
        radii=np.array([.063]*5+[.058]*4+[.057]*4+[.051]*4+[.044]*2)
        q=st['roll'];hip=st['hip']
        local=(cloud-hip)@q
        neck=st['neck']+st['face']@[0,-.015,.061]
        head=norm((cloud-neck)@st['face']*[1.061,.958,1],axis=-1)
        case=np.abs((cloud-st['pack'])@st['bag'])
        box=norm(np.maximum(case-[.15,.087,.222],0),axis=-1)
        chest=norm(local[:,:,:2]*[.788,1],axis=-1)
        ang=radians(st['pelvis']);off=.079*np.array([cos(ang),sin(ang),0.])
        left=capsule(cloud,hip+off,st['lift'])
        right=capsule(cloud,hip-off,b['knee'])
        plane=.334-cloud[:,:,0]
        # Bias the right sleeve toward the audience when she arcs the pack over her head.
        root=(p-hip)@q
        pref=(norm(p-e,axis=1)/.104)**2
        if s>0 and 18<=j<=46:
            pref+=np.maximum(0,.165-(p[:,0]-neck[0]))**2/(.0051**2)
        pref+=np.maximum(0,.168-root[:,0]*s)**2/(.061**2)
        pref+=np.maximum(0,root[:,1]-.224)**2/(.043**2)
        pref+=np.maximum(0,.129-root[:,2])**2/(.046**2)
        pref+=np.maximum(0,cloud[:,:,0]-.268).max(axis=1)**2/(.026**2)
        for field,shell,strength in [(box,.028,.008),(left,.089,.006),(right,.078,.009),(head,.131,.0057),
                                       (plane,.009,.008),
                                       (chest+(np.maximum(0,local[:,:,2]-.443)+np.maximum(0,-local[:,:,2]))*.744,.105,.015)]:
            dep=np.maximum(0,shell+radii-field)/strength
            pref+=np.max(dep,axis=1)**2+.12*np.square(dep).sum(1)
        if j:
            diff=p[:,None,:]-choices[j-1,None,:,:]
            speed=norm(diff,axis=-1)
            trans=(speed/.026)**2+(np.maximum(0,speed-.049)/.012)**2
            path=costs[-1]+trans
            back.append(np.argmin(path,axis=1))
            pref+=np.min(path,axis=1)
        costs.append(pref)
    seq=[np.argmin(costs[-1])]
    for prev in reversed(back):seq.append(prev[seq[-1]])
    E=choices[np.arange(len(seq)),seq[::-1]]
    for sigma in [1.457,1.228]:
        d=gaussian_filter1d(E,sigma,axis=0)-o
        E=o+normed(np.cross(np.cross(axis,d),axis))*r[:,None]
    return centers,E,hold

def align(s):
    src=normed(np.array([.002*s,-.314,-.028]))
    dst=np.array([0.,-1.,0.])
    return Rotation.from_rotvec(normed(np.cross(src,dst))*acos(src@dst)).as_matrix()
