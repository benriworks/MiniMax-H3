"""Travel of cloth on the folded knee. Build corrective shape keys for the rig.

All measurements before the last conversion are in millimetres. X is across
the knee, Y is the front of the knee. The two halves of the sleeve around
the leg approach the flexion plane without inverting at its inner fold.
"""
from config import *
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
import numpy as np
import sys
D=CACHE/'cast'
def smooth(z,lo,hi):
    h=np.clip((z-lo)/(hi-lo),0.,1.)
    return h*h*(3.-2.*h)
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1)[...,None],1.e-9)
def dot(x,y):
    return np.sum(x*y,axis=-1)
def cross(x,y):
    return np.cross(x,y,axis=-1)
def plate(j,hem=724.,count=56,ease=0.):
    # A continuous strip from the seat to the turned-up hems. The profile
    # narrows at the kneecap. Increase the sampling around the piping.
    sign=1-2*j
    rows=np.r_[[-56.,-49.,-42.,-27.],np.linspace(-16.,570.,92),np.linspace(576.,hem-19.,26),np.linspace(hem-15.,hem,7)]
    z=rows[None,:,None]
    a=np.arange(count)*2.*np.pi/count
    a=a[None,None,:]
    level=(z-402.)
    bones=np.array([[-56,25,28],[-41,85,96],[-14,96,107],[13,98,109],[64,99,113],[103,98,109],
        [136,95,104],[178,90,96],[213,86,89],[245,81,86],[281,73,76],[314,68,71],
        [341,65,68],[357,66,68],[383,65,68],[405,67,74],[422,66,69],[456,60,65],
        [494,61,66],[527,63,67],[564,62,63],[596,59,61],[639,53,56],[659,51,55],
        [679,48,53],[695,48,50],[708,44,45],[716,45,43],[725,37,38]])
    profile=PchipInterpolator(bones[:,0],bones[:,1:])(rows)
    # Twist the bias from the outside seam to the inner ankle. The moving
    # stress lines are anchored to this pattern, so they travel with it.
    phase=(.41*np.cos(2*a+sign*.9)+.59*np.sin(a+z*.0081+sign*.85))
    angular=(.49*np.cos(a*4.-z*.029)+.51*np.sin(a*3+z*.027))
    crease=np.zeros((1,len(rows),count))
    for i,(pos,slope,bow,width,strength) in enumerate([
       (52,39,11,10,4.1),(99,-20,9,10,3.4),(146,-45,-11,10,6.2),(203,12,19,11,7.4),
       (246,32,-12,8,6.3),(279,58,9,10,6.1),(313,43,-13,10,4.3),(343,17,2,8,3.5),
       (379,3,6,7,3.3),(421,-29,7,7,3.0),(448,-31,-2,7,4.1),(478,-14,18,9,6.4),
       (506,22,15,8,6.1),(541,41,7,11,6.4),(605,-32,21,9,5.4),(639,-32,15,8,6.3),
       (655,12,8,7,5.4),(679,-11,-8,6,4.6),(698,5,4,5,4.3),(712,0,1,4,2.5)]):
        u=(z-pos-slope*np.sin(a+.49*sign+i*.22)-bow*np.sin(a*2+sign*.47+i*.7)-phase*11.43-angular*3.2)/width
        f=.519+.398*np.cos(2*a+.836*i)+.201*np.cos(3*a+.587*i)
        crease+=strength*(.671*np.exp(-((u-1.716)/1.76)**2)-1.183*np.exp(-u*u))*f
    seam=a+.055*np.sin(z*.0122+sign*.692)
    outer=np.exp(-((np.sin(seam)/.087)**2))
    dart=1.78*outer-1.823*np.exp(-((np.abs(np.sin(seam))-.126)/.045)**2)
    yarn=1.072*np.sin(4*a+z*.04)*np.cos(z*.013)+.47*np.sin(9*a+.011*z)
    radius=smooth(z,-32.,96.)*smooth(z,727.,711.)*(crease+dart+yarn+phase)
    x=(profile[None,:,0,None]+radius)*np.cos(a)
    y=(profile[None,:,1,None]+radius)*np.sin(a)
    if ease:
        # Additional room over the outer thigh. Do not push the cloth
        # into the flexion crease or the shin under the knee.
        thigh=smooth(z,83.,261.)*smooth(z,558.,358.)
        calf=smooth(z,401.,523.)*smooth(z,713.,584.)
        bottom=smooth(z,679.,711.)
        across=.874+.126*np.sin(a+phase)
        x+=ease*(thigh*across+.697*calf+.31*bottom)*np.cos(a)
        y+=ease*(.374*thigh+.319*calf+.161*bottom)*smooth(np.sin(a),-.3,.713)*np.sin(a)
        bias=(.623*crease+.313*dart)*smooth(z,69.,316.)*smooth(z,731.,518.)
        x+=ease*.076*bias*np.cos(a)
        y+=ease*.047*bias*np.sin(a)
    return x,y,level,rows,outer

def skin(m,z):
    # The rotations of both bones have the same centre at the knee.
    u=smooth(z,-87.,87.)
    q=Rotation.from_matrix(m.reshape(-1,3,3)).as_quat().reshape(-1,2,4)
    q[:,1]*=np.sign(dot(q[:,0],q[:,1]))[:,None]
    v=q[:,0,None,:]*(1.-u)+q[:,1,None,:]*u
    return Rotation.from_quat(v.reshape(-1,4)).as_matrix().reshape(len(m),-1,3,3)

def bend(k,m,j,ease=0.):
    x,y,z,rows,outer=plate(j,ease=ease)
    hi=m[:,0,:,1];lo=m[:,1,:,1]
    A=unit(cross(hi,lo))
    B=unit(hi+lo)
    F=unit(hi-lo)
    c=dot(hi,B)[:,None,None];s=dot(hi,F)[:,None,None]
    # On the inside the two legs of the strip are compressed, leaving a
    # smooth, positive distance to the plane through the knee.
    tx=np.tanh(z/68.)
    h=np.abs(z)
    crease=smooth(h,9.,44.)*smooth(h,181.,57.)
    pressure=(s-.32)*.827
    fold=np.sin(h*.183+np.cos(x*.026)*2.33+y*.036)*crease
    dx=3.17*pressure*smooth(np.abs(x),24.,64.)*fold*np.sign(x)
    dy=5.73*pressure*smooth(y,33.,-31.)*fold
    x=x+dx
    y=y+dy
    distance=h*c+s*np.abs(tx)*y
    bound=h*.091*c
    gap=distance-bound
    q=(bound+.5*(gap+np.sqrt(gap*gap+(5.7*tx)**2)))*np.sign(z)
    r=y*c-z*tx*s+(1.-c)*np.maximum(y,0.)*(1.-tx**2)
    body=(A[:,None,None]*x[...,None]+F[:,None,None]*r[...,None]+B[:,None,None]*q[...,None])+k[:,None,None]
    return body,rows,outer

def inset_seam(P,K,M,z,j,allow):
    # Construct a medial gusset from the two centre lines. Both legs
    # use the same section at any point on the common longitudinal axis.
    root=K-402.*M[:,:,0,:,1]
    origin=root.mean(1)
    axis=unit(M[:,:,0,:,1].mean(1))
    ids=np.flatnonzero(z< -135.)
    p=P[:,ids]
    alpha=dot(p-origin[:,None,None],axis[:,None,None])
    cross=[]
    for side in [j,1-j]:
        v=root[:,side];w=M[:,side,0,:,1]
        side_d=dot(v-origin,axis)
        t=(alpha-side_d[:,None,None])/dot(w,axis)[:,None,None]
        cross.append(v[:,None,None]+t[...,None]*w[:,None,None])
    centre=.5*(cross[0]+cross[1])
    N=unit(cross[0]-cross[1])
    signed=dot(p-centre,N)
    # A hidden overlap is retained where the two cotton panels join
    # under the waistband. Substantial ease below the crotch.
    limit=smooth(alpha,3.,allow)*smooth(alpha,259.,222.)
    lift=np.logaddexp(0.,(2.51-signed)/6.24)*6.24*limit
    P[:,ids]=p+N*lift[...,None]
    print('SEAT',j,round(float(lift.max()),1))
    return P
def limit_hem(P,K,M,z,parts,slack):
    # Measure the chest and arm against the centreline of the leg. A
    # weighted support plane gives the fabric an unbroken contact crease.
    # Do not alter the sewn waist or the lower shin.
    frames=len(P)
    H=K[:,None]+M[:,0,None,:,1]*np.minimum(z,0.)[None,:,None]+M[:,1,None,:,1]*np.maximum(z,0.)[None,:,None]
    orig=P.copy()
    for name,vs in parts:
        ids=np.flatnonzero((z>-220.)&(z<220.))
        mid=H[:,ids]
        other=np.zeros_like(mid)
        for i,cloud in enumerate(vs):
            a=cKDTree(cloud).query(mid[i],k=18)[1]
            other[i]=cloud[a].mean(1)
        face=other-mid
        face=gaussian_filter1d(gaussian_filter1d(face,.902,0),1.38,1)
        dist=np.linalg.norm(face,axis=-1)
        normal=unit(face)
        v=P[:,ids]-mid[:,:,None]
        depth=dot(v,normal[:,:,None])
        # Signed, softened distance against the nearest garment.
        g=depth-dist[:,:,None]+slack
        z0=z[ids]
        ease=smooth(z0,-214.,-131.)*smooth(z0,216.,129.)
        shrink=np.logaddexp(0.,g/3.37)*3.37*ease[None,:,None]
        shrink*=smooth(depth,0.,32.)
        shrink=np.minimum(shrink,np.maximum(depth*.773,0.))
        P[:,ids]-=normal[:,:,None]*shrink[...,None]
        print('CONTACT',name,round(float(shrink.max()),2),flush=True)
    return P
def solve(tag,fit='step5',base='stand3',slack=6.35,seat=0.,ease=0.,release=0.):
    out=D/f'trouser_{tag}.npz'
    if out.exists():raise FileExistsError(out)
    d=np.load(D/f'balance_fit_{fit}.npz')
    R=d['bones'][:,:,:,:3,:3];K=d['knee']
    a={'match':fit,'source':str(d['source']),'guide':base}
    for n in (31,32):
        i=slice((n-31)*120,(n-30)*120)
        mesh=np.load(D/f'brace_shapes_{n}_{base}.npz')
        chest=mesh['Chest']
        for j,c in enumerate('LR'):
            k=K[i,j];m=R[i,j]
            pos,rows,seam=bend(k,m,j,ease*(1. if j==0 else .662))
            if ease and release and n==31:
                # Through the slide the legs are in contact with the sleeve
                # and the prop. Let the fabric relax as the torso rises.
                tight=bend(k,m,j)[0]
                t=smooth(np.arange(1.,121.),release,release+16.5)
                pos=tight+(pos-tight)*t[:,None,None,None]
            z=rows-402.
            pos=limit_hem(pos,k,m,z,[('chest',chest),('sleeve'+c,mesh['Arm'+c])],slack)
            if seat:pos=inset_seam(pos,K[i],R[i],z,j,seat)
            lift=np.reshape(pos,(120,-1,3))
            delta=np.linalg.norm(np.diff(lift,n=1,axis=0),axis=2)
            jump=np.linalg.norm(np.diff(lift,n=2,axis=0),axis=2)
            print('RANGE',n,c,np.percentile(delta,[50,99,100]).round(2),np.percentile(jump,[90,99,100]).round(2),
                'ground',np.percentile(lift[:,:,2].min(-1),[0,25,50,100]).round(2),flush=True)
            r=skin(m,z[None,:,None])
            local=(pos-k[:,None,None])@r
            bind=np.stack([local[...,0],-local[...,2],402.+local[...,1]],axis=-1)
            a[f'b{n}{c}']=np.float32(bind*.001)
            a[f'p{n}{c}']=np.float32(pos*.001)
            a['seam']=np.float32(seam[0])
            a['rows']=rows
    np.savez(out,**a)
    print(out.name,out.stat().st_size)
if __name__=='__main__':
    solve(*sys.argv[1:4],*map(float,sys.argv[4:]))
