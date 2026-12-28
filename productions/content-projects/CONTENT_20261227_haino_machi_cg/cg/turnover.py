"""C35. Rotate a phone as the two grips slide around opposite corners.
Run with SciPy. Axis in mm: +y faces the character, +z is the top of the display.
"""
import numpy as np
import clasp as c
from pathlib import Path
import json
from scipy.optimize import least_squares

SCALE=[.925,.918,.946]
PHALANGES=np.array([[[21.1,2.07,-3.15],[7,.25,-3.87]],[[21.1,-2.07,3.15],[7,-.25,3.87]]])
CURVE=np.array([[.477,.505,.496,.462,.104,29.51,-.24,19.12],
                [.477,.505,.496,.462,.104,29.51,.24,-19.12]])
BASE=np.array([[-109.1,41.8,-13.41],[109.1,41.8,-41.69]])
AXES=c.rot([[-99.792,-76.308,131.121],[-100.345,76.659,-131.666]])
TIPS=np.array([11,23,35,47,59])
S=np.array([10.,8.14,10.,6.,7.6,6.,.067,.058,.066,.078,.094,7.,8.,6.])
def pose(u):
    axes=[];origin=[]
    for h,s in enumerate((-1,1)):
        # Occupy each adjacent edge. The thumb slides along the glass, while the index
        # and middle fingers maintain pressure on the graphite back.
        v=c.smooth(u,.063 if h==0 else .176,.966 if h==0 else 1.)
        theta=c.smooth(v,.14,.972 if h==0 else .91)*np.pi*.5
        m=c.rot([0,np.degrees(theta),0])
        target=np.array([s*36.5,0,[-1,-16][h]])
        edge=np.array([s*(36.5*np.cos(theta)**.483+8*np.sin(np.pi*v)),
               0,-s*(74.6*np.sin(theta)**.582+14.*np.sin(np.pi*v))])
        edge[2]+=(1-v)*target[2]
        edge[0]+=(-8 if h==0 else -6)*v
        origin.append(edge+m@(BASE[h]-target))
        axes.append(m@AXES[h])
    return np.array(origin),np.array(axes),CURVE

def distance(q):
    # Glass and rounded metal case, bearing surfaces of the camera array and the pushbuttons.
    case,between=c.errors(q)
    def extra(center,extent):
        d=np.abs(q-center)-extent
        return np.linalg.norm(np.maximum(0,d),axis=2)+np.minimum(0,d.max(axis=2))-c.RADII
    case=np.minimum(case,extra([-17.6,-8.2,61],[14.5,3.45,7.36]))
    case=np.minimum(case,extra([0,-6.82,16],[8,.86,13]))
    # Thumb pad and nail extend beyond the joint spheres.
    case[:,48:60]-=1.201
    case[:,:48]-=.126
    return case,between

def solve(u,prev):
    priors=pose(u)
    def state(x):
        p=c.assemble(x.reshape(2,14)*S,priors)
        q=c.spheres(p,SCALE,PHALANGES)
        return p,q
    _,goal=state(np.zeros(28))
    def residual(x):
        p,q=state(x)
        d,b=distance(q)
        cost=[x*.667]
        if prev is not None:cost.append((x-prev)*.96)
        cost.append(((q[:,TIPS,:]-goal[:,TIPS,:])/[19.,15.,19.]).ravel())
        cost.append(np.minimum(d-.22,0).ravel()*2.647)
        cost.append(np.minimum(b.min(axis=1)-.26,0)*2.429)
        cost.append(np.minimum(b.min(axis=0)-.26,0)*2.429)
        cost.append(((d[:,TIPS]-[.73,.33,.43,1.53,.32])*[.187,.34,.27,.091,.533]).ravel())
        cost.append((d[:,:48].min(axis=1)-.35)*1.318)
        cost.append((q[:,TIPS[:4],1]+14.21).ravel()*.134)
        cost.append((q[:,59,1]-16.317)*.278)
        # Keep a clamp formed between thumb and fingers, even in the shift between edges.
        cost.append(np.maximum(np.abs(q[:,59,::2])-[33.8,72.],0).ravel()*.517)
        return np.concatenate(cost)
    x0=prev if prev is not None else np.zeros(28)
    lo=np.tile([-5.4]*6+[-2.91]*4+[-1.07,-3,-3,-3],2)
    hi=np.tile([5.4]*6+[2.91]*4+[2.19,3,3,3],2)
    r=least_squares(residual,x0,bounds=(lo,hi),max_nfev=41,ftol=5.e-6,xtol=5.e-6)
    p,q=state(r.x);d,b=distance(q)
    row=[[*(p[0][h]/1000),*c.quaternion(p[1][h]),*p[2][h]] for h in range(2)]
    print('u %.3f  residual %.1f min %.3f %.3f %.3f'%(u,r.cost,*d.min(axis=1),b.min()),p[0].round(1).ravel(),flush=True)
    return r.x,np.asarray(row)
def main():
    out={};last=None
    for f in range(43,74):
        t=(f-1)/24
        u=c.smooth(t,1.791,2.99)
        last,row=solve(u,last)
        out[str(f)]=row.round(9).tolist()
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1)+'\n',encoding='utf-8')
if __name__=='__main__':main()
