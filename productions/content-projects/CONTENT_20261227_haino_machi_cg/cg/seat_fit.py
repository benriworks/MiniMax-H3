"""C33-C34 rest the scientist's glove on the actual folds of the seated trousers.
Solve in actor space, y negative in front of him, millimetres.
"""
from config import *
import numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from clasp import Rot,along
from prop_fit import spheres
from pendant import R

def glove(p):
    x=np.zeros(31)
    x[:6]=p[:6]
    x[6:18]=np.outer(p[6:10]*[.83,.876,.922,.968],[74.,100.,62.]).ravel()
    x[18:22]=np.array([-1,0,1,2])*(3+14*p[11])*(1-.81*p[6:10]*[.83,.876,.922,.968])
    k=p[10]
    x[22:]=[15+35*k,26*k,-(33+26*p[11]-22*k),17*k,17*k,23*k,42*k,0,23*k]
    return spheres(x,1)
def fit():
    seat=np.load(SOURCE/'seat.npz')
    faces=seat['p'][seat['ix']]
    faces=faces[(faces[...,1].max(axis=1)>-385)&(faces[...,1].min(axis=1)<-62)]
    v,a,b=faces.transpose(1,0,2);a=a-v;b=b-v
    n=np.cross(a,b);n/=np.maximum(1.e-12,np.linalg.norm(n,axis=1,keepdims=True))
    pts=np.concatenate([v+s*a+t*b for s in np.arange(0,1,.125) for t in np.arange(0,1-s,.125)])
    tree=cKDTree(pts)
    init=np.r_[[146,-145,288],Rot.from_matrix(along([.151,-1,-.358],[-.358,-.344,.84])).as_euler('xyz',degrees=True),
               [.152,.197,.188,.187,.327,.089]]
    scale=np.r_[[28,28,19],[16.,23.,14.],[.17,.15,.13,.115,.18,.097]]
    r=np.r_[R[:90],np.repeat([21.,19.,17.,15.8],6),np.full(5,15.5)]
    def distance(p):
        _,idx=tree.query(p,k=3)
        m=n[idx%len(n)]
        d=np.sum((p[:,None,:]-pts[idx])*m,axis=-1)
        return d.mean(axis=1)-r
    def cost(y):
        x=init+scale*y;g=glove(x)
        sd=distance(g)
        return np.r_[y,np.minimum(0,sd-.27)*2.43,sd[:90].reshape(5,-1).min(axis=1)*.49,sd[90:].min()*.37,
                np.minimum(x[6:11],0)*73,np.diff(x[6:10])*8.3,(g[35]-[151.,-286.,222.])*[.078,.044,.061]]
    q=least_squares(cost,np.zeros_like(init),max_nfev=157,ftol=1.e-7,diff_step=1e-4)
    x=init+q.x*scale;g=glove(x)
    print('cost',q.cost,'e',q.nfev)
    print(x.round(5))
    print('tips',g[17:90:18].round(2))
    print('min',distance(g)[:90].reshape(5,18).min(axis=1),distance(g)[90:].min())
    return x
if __name__=='__main__':
    x=fit()
    jput(SRC/'seat_fit.json',x.round(6).tolist())
