"""Local millimetre fit for both hands in shot 22. The centre of the case is the origin.
Run with scipy outside Blender. The resulting control values are keyed in report.py.
"""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
def rot(v):
    return R.from_euler('xyz',v,degrees=True).as_matrix()
def chain(x,s):
    root=x[:3]
    q=rot(x[3:6])@rot([-100.345,-76.659,131.666])
    allpts=[]
    for i,(u,v,L) in enumerate([(-29,78,75),(-9,81,83),(11,79,78),(29.5,73,63),(-30,28,78)]):
        a=x[6+i]*(.83+.046*i)
        p=root+q@(np.array([-u,-v,1 if i!=4 else -5])*[.886,.879,.902])
        h=q.copy()
        pts=[p]
        rots=[(74*a,0,-(i-1)*(3+14*x[11])*(1-a*.81)),(100*a,0,0),(62*a,0,0)] if i<4 else np.reshape(x[12:],(3,3))
        for l,angles in zip([.465,.286,.249] if i<4 else [.39,.32,.29],rots):
            h=h@rot(angles)
            p=p-h[:,1]*L*.956*l
            pts.append(p)
        allpts.append(pts)
    return np.array(allpts)
def solve(s):
    over=s==1
    w=np.array([-95,24,-42 if over else -50,0,18,-7,.365,.357,.377,.369,.47,.263,
                29.51,-.24,19.12,21.1,2.07,-3.15,7,.25,-3.87])
    def compute(a):
        e=[]
        for i,(p0,p1,p2,p3) in enumerate(chain(a,s)):
            if i!=4:
                # The right hand from screen right overlays the fingertips of the other.
                height=[35,12,-9,-30][i] if over else [22,1,-18,-39][i]
                end=[15,22,18,8][i] if over else [-7,2,-4,-19][i]
                depth=([-19,-33,-34,-33] if over else [-15,-15,-15,-15])[i]
                e.extend((p3-[end,depth,height])/[2.41,1.23,2.165])
                e.extend((p2-[end-14,depth-6,height-(6 if over else 5)])/[6,4,4.3])
                e.extend((p1-[-31,depth-9,height-(13 if over else 10)])/[8,4.38,5.2])
                e.extend((p0-[-47,depth-3,height-(25 if over else 19)])/[8,6.2,7.2])
                for pt in [p0,p1,p2,p3]:
                    e.append(max(0,pt[1]+15)*1.52 if pt[0]>-44 else 0.)
            else:
                e.extend((p1[:2]-[-66,16.5])/7.3)
                e.extend((p2[:2]-[-51,16])/3.5)
                e.extend((p3-[-32,15,18 if over else -3])/[2.22,1.14,7])
        e.extend((a-w)/[4.62,13,7,21,32,25,.21,.21,.21,.21,.23,.28,20,15,21,15,16,10,12,7,10])
        return e
    z=least_squares(compute,w,bounds=([-146,-17,-78,-43,-49,-52,.09,.08,.08,.09,.01,.211,-11,-41,-11,0,-32,-25,0,-28,-31],
             [-71,87,33,51,45,43,.72,.72,.8,.8,.79,.67,69,33,72,56,28,34,49,31,36]),max_nfev=258)
    x=z.x
    mirror=np.diag([-s,1,1])
    q=R.from_matrix(mirror@rot(x[3:6])@rot([-100.345,-76.659,131.666])@mirror).as_euler('xyz',degrees=True)
    print(s,'error',round(z.cost,2))
    print('wrist',*(round(float(c),6) for c in mirror@x[:3]/1000))
    print('angles',q.round(4),'grip',x[6:12].round(4))
    print('thumb X,Y,Z', (x[12:].reshape(3,3)*[1,-s,-s]).round(2))
    print('contacts',np.round(chain(x,s)@mirror,1))
    return x
if __name__=='__main__':
    for s in (-1,1):solve(s)
