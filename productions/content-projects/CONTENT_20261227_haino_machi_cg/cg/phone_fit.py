"""Fit the hand controls for cut 35 in millimetres in phone space. Run outside Blender with SciPy."""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
def rot(v):
    return R.from_euler('xyz',v,degrees=True).as_matrix()
def solve(s):
    # Mirror anatomically about the centre of the handset. The thumb rests on its glass.
    w=np.array([-121,19,-20,0,8,0,.334,.334,.327,.303,.55,.18,32,-4,15,21,0,0,14,0,0.])
    if s>0:w[2]=-36
    forward=np.array([.92,-.423,.25])
    back=np.array([-.44,-1,.07])
    y=-forward/np.linalg.norm(forward);x=np.cross(y,back);x/=np.linalg.norm(x)
    h=np.array([x,y,np.cross(x,y)]).T
    def compute(a,debug=False):
        e=[]
        base=a[:3];q=rot(a[3:6])@h
        grip=lambda xyz:base+q@(np.array(xyz)*(.925,.918,.946))
        target=-29 if s>0 else 0
        for i,(x1,y1,l) in enumerate([(-29,78,75),(-9,81,83),(11,79,78),(29.5,73,63),(-30,28,78)]):
            k=a[i+6];p=grip((-x1,-y1,1 if i!=4 else -5))
            cur=q.copy();pts=[p]
            A=k*(.83+.046*i)
            rx=[(74*A,0,-(i-1)*(3+14*a[11])*(1-A*.81)),(100*A,0,0),(62*A,0,0)] if i<4 else np.reshape(a[12:],(3,3))
            for t,length in zip(rx, [.465,.286,.249] if i!=4 else [.39,.32,.29]):
                cur=cur@rot(t)
                p=p-cur[:,1]*l*.918*length
                pts.append(p)
            p0,p1,p2,p3=pts
            if i!=4:
                end=[-15,-13,-14,-21][i]
                # Bend round the back without going through the hard case.
                e.extend((p0[:2]+np.array([62,15]))/8.2)
                e.extend((p1[:2]+np.array([36,23]))/7.8)
                e.extend((p2[:2]+np.array([18,19]))/6.3)
                e.extend((p3-np.array([end,-14.6,[39,21,4,-12][i]+target]))/np.array([1.3,1.08,7.3]))
                for point in [p1,p1*.5+p2*.5,p2]:
                    if point[0]>-42:e.append(max(0,point[1]+15)*2)
                    else:e.append(0.)
            else:
                e.extend((p1[:2]-[-77,19])/7.3)
                e.extend((p2[:2]-[-50,19])/3.5)
                e.extend((p3-np.array([-35,14.9,38+target]))/[2.22,1.14,7])
            if debug:print(' ',i,'/'.join(str(np.round(g,1)) for g in pts))
        e.extend((a-w)/[17,18,28,12,14,21,.21,.21,.21,.21,.2,.16,20,14,23,14,10,10,12,7,10])
        return e
    z=least_squares(compute,w,bounds=([-152,0,-78,-39,-44,-33,0,0,0,0,.01,.0,0,-41,-11,0,-32,-25,0,-28,-31],
             [-91,87,18,35,33,29,.72,.72,.8,.8,.79,.5,69,33,72,56,28,34,49,31,36]),max_nfev=300)
    a=z.x
    mirror=np.diag([-s,1,1])
    r=R.from_matrix(mirror@rot(a[3:6])@h@mirror).as_euler('xyz',degrees=True)
    print(s,'fit',z.cost,'wrist',list(np.round(mirror@a[:3],3)),list(np.round(r,3)))
    print('curl',np.round(a[6:12],3),'thumb',np.round(a[12:].reshape(3,3)*[1,-s,-s],2))
    compute(a,True)
if __name__=='__main__':
    for s in [-1,1]:solve(s)
