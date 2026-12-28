"""Footprints and root path for C16. Constrain the rendered shoe to the steel deck.
Each step is expressed in the stair's coordinate system. The sole rolls about the
point of support, clears the next nosing, and reaches the *same* planted position.
"""
from stair_cam import *
from scipy.interpolate import PchipInterpolator as PC
from math import sin,cos,pi
from functools import lru_cache
cfg=jget(SOURCE/'stairs.json')
W,T,H,RAIL=[cfg[k] for k in ('width','going','rise','rail')]
D=T*13;Z=H*14;X=.557;U=X-W*.5;X1=X-W-.054;T2=.274
S=1.049
F=np.arange(1,121)
soles={int(k):v*.001*S for k,v in np.load(SOURCE/'soles.npz').items()}

def spline(k):
    y=np.asarray(k)
    return PC(y[:,0],y[:,1:],axis=0,extrapolate=False)(np.clip(F,y[0,0],y[-1,0]))

def footprints():
    steps=[]
    def plant(s,start,x,y,z,theta,roll=0):
        steps.append((start,s,x,y,z,theta,roll))
    plant(-1,-4,.614,-.077,H,207,22.8)
    plant(1,6,.441,T-.089,2*H,216,0)
    for k,f in enumerate([22.7,30.8,36.5,41.9,47.4,53.1,58.4,63.6,69.,74.8,80.2,85.6],start=2):
        s=2*(k%2)-1
        plant(s,f,.514-s*.089+.009*cos(k*.767),T*k-.085,(k+1)*H,180+s*6.+(4 if k==13 else 0))
    plant(-1,91.1,.534,D+.287,Z,215)
    plant(1,96.2,.196,D+.408,Z,248)
    plant(-1,101.4,-.034,D+.608,Z,284)
    plant(1,106.5,X1+.083,D+.334,Z,330)
    plant(-1,111.7,X1-.097,D+.094,Z+H,352)
    plant(1,116.8,X1+.103,D-T2+.09,Z+2*H,365)
    plant(-1,122.4,X1-.091,D-2*T2+.089,Z+3*H,354)
    plant(1,128.1,X1+.083,D-3*T2+.089,Z+4*H,367)
    return np.array(steps)

def levels(x,y):
    v=np.zeros_like(x)
    front=y<=D+T*.5
    k=(x>=U-.006)&(y>=-.5*T)&front
    v[k]=H*(1+np.floor((y[k]+T*.5)/T))
    k=(x<U-.018)&front
    v[k]=Z+H*(1+np.floor((D+T2*.5-y[k])/T2))
    v[~front]=Z
    return v

@lru_cache(None)
def roll(s):
    P=soles[s];angles=np.arange(-15,75.1,.125)
    a=np.deg2rad(angles)
    z=-np.min(P[:,2,None]*np.cos(a)+P[:,1,None]*np.sin(a),axis=0)
    d=np.r_[0,np.cumsum((z[1:]+z[:-1])*.5*np.diff(a))]
    d-=np.interp(0,angles,d)
    return angles,z,d

def smooth(t):
    u=np.clip(t,0.,1.)
    return u*u*(3.-2.*u)

def foot(s,steps):
    p=steps[steps[:,1]==s];frames=[];diagnostics=[]
    q=soles[s]
    # Angle at push-off, phase of horizontal displacement, vertical progress,
    # and extra clearance in millimetres. Real shoes have a rounded forefoot.
    swing=PC([0,.158,.294,.438,.584,.729,.864,1],
         [[0,0,0,0],[27,0.,.031,8],[48,.009,.292,33],
          [60,.139,.63,55],[50,.437,.816,66],[28,.799,.965,52],[10,.98,1.,19],[0,1,1,0]])
    for f in F:
        j=max(0,np.searchsorted(p[:,0],f,side='right')-1)
        g,k=p[j],p[j+1]
        if g[0]<0:lift=13.81
        elif g[0]<7:lift=22.35
        else:lift=g[0]+(k[0]-g[0])*.321
        t=np.clip((f-lift)/(k[0]-lift),0,1)
        u,v,h,r=swing(t);u=float(u+g[6]*(1.-smooth(t/.164)))
        if g[0]<0:u+=3.846*smooth((f-5.7)/7.3)
        if g[0]<0 and t>.0:u-=3.846*smooth(t/.239)
        if 85<g[0]<106:u*=.734
        theta=g[5]+(k[5]-g[5])*smooth((t-.245)/.723)
        if g[0]==6:theta-=4.09*smooth((f-11.)/10.)*(1.-smooth(t/.423))
        a,b,d=roll(s)
        z=np.interp(u,a,b);travel=np.interp(u,a,d)*(1.-smooth((t-.083)/.293))
        if g[6]:travel-=np.interp(g[6],a,d)*(1.-smooth((t-.18)/.41))
        M=R([u,0,theta])
        x,y=g[2:4]+v*(k[2:4]-g[2:4])-R([0,0,theta])[:2,1]*travel
        x-=s*.019*(sin(t*pi)**2)*(1.-smooth((g[0]-87)/8))
        px,py,pz=q@M[0]+x,q@M[1]+y,q@M[2]
        floor=levels(px,py)
        lower=max(floor-pz)+.00076
        ideal=g[4]+(k[4]-g[4])*h+r*.001+z+.00076
        height=max(ideal,lower)
        frames.append([x,y,height,u,0,theta])
        diagnostics.append([f,j,t,1000*(height-lower),1000*(height-ideal)])
    d=np.array(diagnostics)
    print('sole',s,'max excess mm',d[:,4].max().round(1),'clearance',d[d[:,4]>11,:].round(2).tolist())
    return np.array(frames),d

def main():
    steps=footprints()
    feet,diag=zip(*(foot(s,steps) for s in [-1,1]))
    u=np.interp(F,steps[:,0],np.arange(len(steps)))
    w=smooth((F-13.)/9.)*(1.-smooth((F-83.)/11.))
    start=1.-smooth((F-11.)/9.)
    v=spline([(1,.526,.058,198.),(9,.517,.06,199.),(14,.515,.118,192.),
              (18,.501,.233,185.),(22.7,.503,.393,181.9),(30.8,.502,.674,180.1),
              (80.2,.512,3.315,180.),(85.6,.51,3.588,181.),
              (91.1,.471,3.957,201.),(96.2,.306,4.21,235.),
              (101.4,-.008,4.296,276.),(106.5,-.256,4.159,317.),
              (111.7,X1-.006,3.934,354.),(116.8,X1,3.71,360.),(122.4,X1,3.423,360.)])
    swing=np.cos(pi*(u-.328));x=v[:,0]+.0187*swing*w
    y=v[:,1]
    yaw=v[:,2]+2.813*swing*w
    # Roll the hips toward the supporting side, without exceeding the actual bone length.
    base=np.interp(F,steps[:,0],steps[:,4])
    z=base+.732*S+.017*np.sin((u-.168)*2*pi)*w
    z=np.minimum(z,Z+.763*S+.051*smooth((F-103)/11))+np.maximum(0,base-Z)*.993
    z[:20]=np.interp(F[:20],[1,9,14,17,20],[1.149,1.153,1.094,1.115,1.132])
    z=np.where((F>89)&(F<105),np.maximum(z,Z+.75*S),z)
    origin=np.c_[x,y,z]
    caps=[]
    for i,s in enumerate([-1,1]):
        pelvis=R(np.c_[np.zeros((120,2)),yaw])[:,:,0]*S*s*.079
        delta=feet[i][:,:3]-(pelvis+origin)
        cap=feet[i][:,2]+np.sqrt(np.maximum(0.,(.80583*S)**2-np.sum(delta[:,:2]**2,axis=1)))
        caps.append(cap)
    z=np.min(np.array([caps[0],caps[1],z]),axis=0)
    for _ in range(3):z=np.minimum(gaussian_filter1d(z,.84),np.minimum(*caps))
    origin[:,2]=z
    out=np.c_[origin,yaw,u,w,start,*feet]
    print('root max vertical speed',max(abs(np.diff(z)))*24,'airborne',np.where(np.minimum(diag[0][:,3],diag[1][:,3])>2)[0]+1)
    for k in [0,12,15,17,21,24,32,55,74,84,89,92,99,106,110,115,119]:
        print(k+1,out[k,:5].round(3),np.round([d[k,3] for d in diag],1))
    np.savetxt(ROOT/'qa'/'parapet'/'steps16.csv',np.c_[F,*diag,out],delimiter=',',fmt='%.6f')
    jput(SOURCE/'climb.json',dict(offset=X,scale=S,keys=out.tolist(),footprints=steps.tolist()))
if __name__=='__main__':main()
