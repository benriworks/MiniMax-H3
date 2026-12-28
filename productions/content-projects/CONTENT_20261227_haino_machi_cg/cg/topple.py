"""A bystander loses his footing in C15. Millimetres in a fixed local frame.
Track knees and feet as individual constraints, including the last toe roll.
"""
from config import *
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation
from scipy.optimize import minimize
from scipy.ndimage import gaussian_filter1d

F=np.arange(1,121)
L=1.088
yaw=-32.
anchor=np.array([-.38,-.267,0])
rot=Rotation.from_euler('z',yaw,degrees=True).as_matrix()
def track(*points):
    t,v=zip(*points)
    return PchipInterpolator(t,v)(np.clip(F,t[0],t[-1]))
def local(pos):return ((pos-anchor)@rot)*1000/L

def hip():
    p=track((1,(-.375,-.267,.913)),(9,(-.382,-.306,.879)),(18,(-.399,-.342,.863)),
            (29,(-.414,-.444,.834)),(34,(-.42,-.529,.792)),(39,(-.455,-.633,.691)),
            (46,(-.541,-.792,.478)),(48,(-.569,-.826,.442)),(51,(-.574,-.837,.468)),
            (60,(-.598,-.897,.472)),(69,(-.605,-.919,.463)),(77,(-.604,-.911,.462)),
            (89,(-.612,-.926,.435)),(98,(-.631,-.956,.423)),(104,(-.664,-1.041,.401)),
            (111,(-.702,-1.127,.378)),(114,(-.685,-1.13,.385)),(120,(-.679,-1.125,.358)))
    return local(p)

def leg(s,H):
    if s==-1:
        k=track((1,(-.517,-.464,.484)),(19,(-.574,-.548,.444)),(30,(-.619,-.678,.413)),
            (36,(-.642,-.854,.36)),(42,(-.735,-.998,.229)),(46,(-.781,-1.068,.102)),
            (50,(-.808,-1.104,.077)),(62,(-.81,-1.116,.078)),(102,(-.812,-1.114,.078)),
            (112,(-.904,-1.206,.079)))
        a=track((1,(-.495,-.418,0.,0,0,-22)),(23,(-.495,-.418,0.,0,0,-22)),
            (32,(-.543,-.469,0.,21,1,-24)),(39,(-.55,-.502,0.,43,1,-26)),
            (46,(-.578,-.623,0.,75,-8,-32)),(51,(-.591,-.739,0.,87,-11,-37)),
            (61,(-.608,-.789,0.,89,-14,-39)),(99,(-.602,-.802,0.,92,-12,-39)),
            (112,(-.62,-.892,0.,86,-18,-39)))
    else:
        k=track((1,(-.309,-.25,.496)),(18,(-.34,-.443,.456)),(29,(-.367,-.544,.439)),
            (38,(-.393,-.811,.376)),(44,(-.421,-.98,.23)),(48,(-.459,-1.136,.11)),
            (51,(-.476,-1.182,.078)),(70,(-.496,-1.181,.078)),(104,(-.511,-1.188,.078)),
            (112,(-.609,-1.386,.078)))
        a=track((1,(-.226,-.162,0,0,0,3)),(18,(-.226,-.162,0,0,0,3)),(27,(-.274,-.216,0,23,5,-8)),
            (35,(-.292,-.268,.036,52,4,-17)),(44,(-.29,-.481,.058,72,1,-27)),
            (49,(-.255,-.734,.014,83,4,-29)),(57,(-.202,-.845,0,91,8,-33)),
            (94,(-.207,-.856,0,96,6,-33)),(112,(-.312,-1.032,0,91,8,-41)))
    foot=local(np.column_stack([a[:,:2],np.zeros(len(F))]))
    d=a[:,3:].copy();d[:,2]-=yaw
    sole=np.load(SOURCE/'soles.npz')[str(s)]
    z=-(Rotation.from_euler('xyz',d,degrees=True).as_matrix()[:,2]@sole.T).min(axis=1)+.47
    foot[:,2]=z+a[:,2]*1000/L
    guide=np.c_[local(k),foot]
    weights=np.tile([41.,52.,44.,39.,42.,29.],(120,1))
    weights[F<22,3:5]=1.41
    weights[a[:,2]<.0001,5]=.593
    weights[F>(46 if s<0 else 48),2]=1.312
    guide[:,2]+=np.clip((F-36)/9,0,1)*2.04
    weights[(F>55)&(F<101),:2]=26.
    E=np.diff(np.eye(len(F)),n=2,axis=0)
    def loss(kp):
        y=kp.reshape(120,6)
        v=y-guide
        g=v/weights**2
        cost=(g*v).sum()
        acc=E@y
        cost+=np.sum(acc**2)/2.97**2
        g+=E.T@acc/2.97**2
        knee=y[:,:3];ankle=y[:,3:]
        for j,(diff,target) in enumerate(((knee-H,402),(knee-ankle,405))):
            length=np.linalg.norm(diff,axis=1)
            delta=(length-target)
            cost+=(delta**2).sum()/1.268**2
            grad=(delta/length)[:,None]*diff/1.268**2
            g[:,:3]+=grad
            if j:g[:,3:]-=grad
        for i,h in [(5,z),(2,69.4)]:
            v=np.minimum(y[:,i]-h,0)
            cost+=(v**2).sum()/.27**2
            g[:,i]+=v/.27**2
        return cost*.5,g.ravel()
    sol=minimize(loss,guide.ravel(),jac=True,method='L-BFGS-B',options={'maxiter':2523,'maxcor':28,'ftol':1e-11})
    v=sol.x.reshape(-1,6)
    print('leg',s,sol.message,sol.nit,'knee',v[:,2].min(),'floor',(v[:,5]-z+.47).min())
    for u in (v[:,:3]-H,v[:,:3]-v[:,3:]):
        ext=np.linalg.norm(u,axis=1)
        print('  path mm',round(ext.min(),2),round(ext.max(),2))
    return np.c_[v[:,3:]*.001,d,v[:,:3]*.001]
def main():
    H=hip()
    angles=track((1,(24,-1,9)),(11,(31,-3,9)),(17,(29,-3,6)),(29,(27,-1,7)),
        (37,(23,3,11)),(45,(26,-1,14)),(49,(22,-4,16)),(55,(28,-7,12)),
        (63,(30,-7,7)),(75,(32,-4,5)),(82,(31,-2,2)),(92,(39,-6,1)),
        (98,(50,-9,-3)),(104,(66,-9,-6)),(109,(89,-14,-10)),(112,(103,-12,-14)),
        (115,(101,-11,-11)),(120,(105,-12,-11)))
    cough=sum(np.exp(-((F-f)/2.24)**2) for f in (3,11,22,30,42,58,65,72,83,91))
    angles[:,0]+=cough*4.641
    angles[:,1]+=np.sin(F*.21)*1.22
    head=track((1,(18,-4,-6)),(20,(14,-1,1)),(37,(19,2,2)),(48,(22,4,3)),
        (63,(18,-2,-7)),(90,(22,-2,-9)),(104,(14,-3,-5)),(111,(8,1,-41)),(120,(6,2,-41)))
    head[:,0]+=cough*8.424
    rows=np.c_[H*.001,angles,head,cough,leg(-1,H-[79,0,0]),leg(1,H+[79,0,0])]
    jput(SOURCE/'topple.json',dict(scale=L,base=anchor.tolist(),yaw=yaw,keys=rows.round(7).tolist()))
if __name__=='__main__':main()
