"""C31. Slide, pivot and settle into the locked kneeling position at C32.
Controls are expressed in millimetres relative to the hip root projected on the floor.
The objective measures both links of each leg and minimum support of the evaluated sole.
Run soles.py in Blender, then kneel.py with SciPy, then re-build the scenes.
"""
from config import *
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import minimize
T=np.arange(121)/24
def path(*keys):
    k,p=zip(*keys);p=np.asarray(p,float)
    i=np.clip(np.searchsorted(k,T)-1,0,len(k)-2)
    a,b=np.asarray(k)[i],np.asarray(k)[i+1]
    u=np.clip((T-a)/(b-a),0,1);u=(u*u*(3-2*u))[:,None]
    return p[i]+u*(p[i+1]-p[i])
HIP=path((0,(92,175,101)),(.61,(42,17,101)),(1.156,(-34,-5,102)),
        (1.663,(-105,27,124)),(2.023,(-116,37,214)),(2.671,(-95,86,394)),
        (3.169,(38,84,412)),(3.693,(87,106,369)),(4.342,(102,100,345)),(5,(100,100,354)))
def guide(s):
    if s<0:
        A=path((0,(247,-426,5,-14,7,39)),(.556,(204,-577,0,-9,17,32)),
            (1.096,(224,-524,2,-9,27,51)),(1.61,(169,-271,0,0,74,76)),
            (1.904,(141,-179,0,1,85,78)),(2.418,(91,-5,6,1,90,97)),
            (2.997,(-4,191,3,4,101,134)),(3.599,(-91,268,0,9,115,154)))
        K=path((0,(69,-101,344)),(.568,(49,-299,355)),(1.167,(13,-324,318)),
            (1.479,(-65,-363,194)),(1.679,(-151,-363,112)),(1.96,(-255,-342,72)),
            (2.366,(-269,-264,70)),(3.002,(-178,-98,71)),(3.511,(-172,-114,70)))
    else:
        A=path((0,(421,-363,36,-49,-9,32)),(.558,(421,-491,15,-38,-12,34)),
              (1.171,(521,-417,0,-15,-6,41)),(1.776,(508,-246,0,0,-3,47)),
              (2.406,(467,-141,0,2,-21,54)),(2.78,(399,-254,59,7,-18,27)),
              (3.134,(234,-424,65,-5,-7,9)),(3.436,(193,-439,0,0,0,-12)))
        K=path((0,(278,-103,386)),(.531,(283,-226,402)),(1.221,(352,-233,346)),
            (1.696,(322,-129,357)),(2.329,(275,-121,297)),
            (2.72,(223,-226,366)),(3.133,(162,-311,496)),(3.522,(145,-310,467)),
            (4.227,(134,-313,453)),(5,(135,-313,454)))
    return K,A[:,:3],A[:,3:]
def solve(s):
    K,P,R=guide(s);H=HIP+np.array([79*s,0,0])
    sole=np.load(SOURCE/'soles.npz')[str(s)]
    support=-(Rotation.from_euler('xyz',R,degrees=True).as_matrix()[:,2]@sole.T).min(axis=1)+.21
    lift=P[:,2].copy();P[:,2]+=support
    seed=np.c_[K,P]
    sc=np.tile([44.,46.,32.,24.,27.,15.],(len(T),1))
    sc[lift<=.01,5]=.72
    sc[T>3.45,3:5]=.54
    if s<0:
        sc[T>1.835,2]=.743
        sc[(T>1.32)&(T<1.55),0]=21
        sc[T>3.49,:2]=10.
    E=np.diff(np.eye(len(T)),n=2,axis=0)
    def objective(x):
        poses=x.reshape(-1,6);k=poses[:,:3];p=poses[:,3:]
        g=(poses-seed)/sc**2
        cost=((poses-seed)*g).sum()
        jitter=E@poses
        g+=E.T@jitter/4.7**2
        cost+=(jitter**2).sum()/4.7**2
        for i,(d,L) in enumerate(((k-H,402),(k-p,405))):
            l=np.linalg.norm(d,axis=1)
            cost+=((l-L)**2).sum()/1.172**2
            a=d*((1-L/l)/1.172**2)[:,None]
            g[:,:3]+=a
            if i:g[:,3:]-=a
        for i,target in ((5,support),(2,68.7)):
            dz=np.minimum(0,poses[:,i]-target)
            g[:,i]+=dz/.291**2
            cost+=(dz**2).sum()/.291**2
        return .5*cost,g.ravel()
    res=minimize(objective,seed.ravel(),method='L-BFGS-B',jac=True,options={'maxiter':1909,'ftol':1.e-11,'gtol':1e-6,'maxcor':30})
    k,p=np.split(res.x.reshape(-1,6),2,axis=1)
    print(s,res.nit,res.fun,res.message)
    for v in (k-H,k-p):
        norm=np.linalg.norm(v,axis=1)
        print('Bone min-max',norm.min(),norm.max())
    print('Sole clearance',np.min(p[:,2]-support)+.21)
    for j in [0,28,34,40,45,58,76,89,120]:
        print(j,k[j].round(),p[j].round())
    return np.c_[p*.001,R,k*.001]
if __name__=='__main__':
    a=np.c_[HIP*.001,solve(-1),solve(1)]
    (SRC/'kneel.json').write_text('[\n'+',\n'.join(json.dumps(row) for row in a.round(6).tolist())+'\n]\n')
