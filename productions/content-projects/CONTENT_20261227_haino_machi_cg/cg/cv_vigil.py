"""C23. Fit the visible elbow and knee to the original performance.
Keep both feet, look direction and light path anchored to the parapet.
"""
from config import *
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d as smooth,median_filter
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Rot
import cv2 as cv
import numpy as np

OUT=CACHE/'cast'
norm=lambda p:np.linalg.norm(p,axis=-1)
def unit(p):return p/np.maximum(norm(p)[...,None],1.e-9)
def ramp(v,a,b):
    u=np.clip((v-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)
def prep():
    data=np.load(OUT/'joints_23_r64e.npz')
    pose=np.load(ROOT/'qa/parapet/pose23-roof.npz')['screen']
    w=data['P']
    A=np.linalg.inv(data['root'])
    p=w@A[:,:3,:3].transpose(0,2,1)+A[:,None,:3,3]
    B=np.linalg.inv(data['body'])@data['root']
    T=data['T']@data['root']
    film=data['film']/.375
    goal=pose[:,:,:2]/.375
    ids=np.flatnonzero(np.isfinite(pose[:,11,0]))
    guided=np.arange(120).clip(0,ids.max())
    sample=median_filter(goal[ids],(5,1,1),mode='nearest')
    fit=PchipInterpolator(ids,sample,axis=0)(guided)
    fit=smooth(fit,2.53,axis=0,mode='nearest')
    return data,p,B,T,film,goal,fit

def view(T,film,x):
    p=np.einsum('...ij,...j->...i',T[...,:3,:3],x)+T[...,:3,3]
    return film[...,:2]+p[...,:2]*film[...,2:]/p[...,2:]

def knee(p,T,film,g):
    # The knee describes a single circle at fixed hip-to-ankle length.
    # Find the angle that matches the nearer trouser leg and the image
    # plane while favouring the actor's original knee orientation.
    a,b=p[:,23],p[:,27]
    old=p[:,25]
    axis=unit(b-a)
    r=norm(b-a)
    d=(.402**2-.405**2+r*r)/(2*r)
    origin=a+axis*d[:,None]
    u=unit(old-origin)
    v=unit(np.cross(axis,u))
    length=np.sqrt(.402**2-d*d)
    h=np.arange(-.561,.561,.0025)
    y=origin[:,None]+length[:,None,None]*(u[:,None]*np.cos(h)[None,:,None]+v[:,None]*np.sin(h)[None,:,None])
    uv=view(T[:,None],film[:,None],y)
    e=uv-g[:,25,None]
    cost=(e[:,:,0]/18.)**2+(e[:,:,1]/28.)**2+(h/.423)**2
    cost+=(np.maximum(.087-y[:,:,0],0.)/.023)**2
    k=smooth(h[np.argmin(cost,axis=1)],2.46)
    return origin+length[:,None]*(u*np.cos(k[:,None])+v*np.sin(k[:,None]))

def fit_arm(p,B,T,film,g,leg):
    # Keep the near wrist on the cheek while the other hand stays folded.
    # At the sweep it drops and tucks between shoulder and raised thigh.
    results=[]
    for i in range(len(p)):
        f=i+1
        duck=ramp(f,49.,66.)
        a=p[i,11];k=leg[i]
        convert=B[i,:3,:3];ofs=B[i,:3,3]
        near=np.array([.128,-.154,.524])
        near=(near-ofs)@convert
        tucked=np.array([.179,-.291,.457])
        hand=(1.-duck)*near+duck*tucked
        old_elbow=p[i,13]
        lead=np.array([.211,-.269,.543])*(1.-duck)+duck*np.array([.257,-.128,.532])
        def fun(x):
            e=x[:3];w=x[3:]
            # Sliding distances are scaled to millimetres near the hard
            # length constraints. Landmark priors are soft under occlusion.
            a0=(norm(e-a)-.285)/.0013
            a1=(norm(w-e)-.255)/.0013
            ray=(view(T[i],film[i],e)-g[i,13])/[23.,29.]
            screen=(view(T[i],film[i],w)-g[i,15])/[62.,79.]
            q=np.linspace(0.,1.,7)[:,None]
            ps=(1.-q)*e+q*w
            d=np.maximum(0.,np.linspace(.148,.097,7)-norm(ps-k))/.0055
            core=ps@convert.T+ofs
            error=np.maximum(.0,1.-norm(core[:,:2]/[.255,.219]))*11.
            wrist=(w-hand)/[.032,.042,.055]
            soft=(e-lead)/[.085,.076,.093]
            side=min(.0,e[0]-k[0]-.028)/.027
            return np.r_[a0,a1,d,error,ray,screen,wrist,soft,side]
        start=results[-1] if results else np.r_[lead,hand]
        results.append(least_squares(fun,start,max_nfev=60,ftol=1.e-7).x)
    coarse=smooth(np.array(results),1.86,axis=0,mode='nearest')
    # Enforce both segment lengths after filtering the orientation.
    elbow=p[:,11]+.285*unit(coarse[:,:3]-p[:,11])
    wrist=elbow+.255*unit(coarse[:,3:]-elbow)
    return elbow,wrist
def solve():
    d,p,B,T,film,goal,g=prep()
    left=knee(p,T,film,g)
    elbow,wrist=fit_arm(p,B,T,film,g,left)
    for j,target in [(13,elbow),(15,wrist),(25,left)]:
        before=d['screen'][:,j]/.375
        after=view(T,film,target)
        dx=np.nanpercentile(norm(before-goal[:,j]),[50,95])
        dy=np.nanpercentile(norm(after-goal[:,j]),[50,95])
        print(j,'median/95',dx.round(1),'to',dy.round(1),'peak step',np.round(norm(np.diff(target,axis=0)).max()*1000,2))
    print('reach',np.c_[elbow,wrist,left][[0,44,50,55,59,66,80,110]].round(3))
    print('hip/knee',np.abs(norm(p[:,23]-left)-.402).max(),'knee/shin',np.abs(norm(p[:,27]-left)-.405).max())
    return dict(elbow=elbow,wrist=wrist,knee=left,root=p,uid=d['uid'])

def creases(img,c,r0=42,r1=178):
 a=np.deg2rad(np.arange(-55.,59.,.5))[:,None]
 r=np.arange(r0,r1,1.)[None,:]
 g=cv.cvtColor(img,cv.COLOR_BGR2GRAY).astype('f')
 g=(cv.GaussianBlur(g,(0,0),2.23)-cv.GaussianBlur(g,(0,0),12.8))
 data=cv.remap(g,(c[0]+r*np.cos(a)).astype('f'),(c[1]+r*np.sin(a)).astype('f'),cv.INTER_LINEAR)
 q=data.mean(1)
 from scipy.signal import find_peaks
 peak=find_peaks(-q,prominence=1.5,distance=11)[0]
 return np.c_[np.rad2deg(a[peak]),q[peak]]

def main_panel():
    # Cross-section pattern. Turn the cut edges under, narrow the two short
    # rows sewn into the cuff, keep a little tension around the shoulder.
    rows=np.array([
        [-62,185,147,0],[-64,193,155,0],[-60,195,158,0],[-22,198,161,0],
        [-16,200,163,0],[-11,197,159,0],[-8,201,164,0],[-2,210,174,0],
        [14,211,178,0],[64,204,164,0],[114,197,157,1],[164,192,154,4],
        [222,189,154,5],[279,192,155,3],[320,198,155,-6],[368,213,151,-8],
        [406,222,144,-11],[435,222,135,-8],[456,211,126,-7],[471,185,117,-6],
        [487,147,102,-5],[503,120,89,-5],[512,102,82,-5],[521,74,67,0],[526,59,52,0]
    ],float)*.001
    u=np.r_[0.,1.,2.,np.arange(3,6,.333),np.linspace(6,24,177)]
    v=PchipInterpolator(np.arange(len(rows)),rows,axis=0)(u)
    z,w,d,c=v[:,:,None].transpose(1,0,2)
    t=np.arange(168)[None,:]*np.pi/84
    x=w*np.cos(t);y=c+d*np.sin(t)
    z=z+.0047*np.sin(3*t+7.*z)+.00385*np.cos(2*t-4.*z)
    z-=.011*ramp(z,.34,.467)*np.maximum(.0,np.cos(t))**3
    # The far side folds away as the actor hunches over the knee.
    z+=.117*ramp(z,.239,-.041)*ramp(np.sin(t),-.116,-.94)
    return np.stack((x,y,z),axis=2),t,u
def contour(D,i,p):
    T=(D['T'][i]@D['body'][i])
    return view(T,D['film'][i]/.375,p)
def read_rays():
    cap=cv.VideoCapture(str(MASTER))
    cap.set(1,limits(23)[0])
    data=[]
    for f in range(1,121):
        ok,im=cap.read()
        if not ok:raise OSError(f)
        if f not in (1,24,48,71,80,90,105,115):continue
        c=[772.,1307.+f*.24] if f<55 else [826.,1389.+(f-86)*.6]
        for angle,contrast in creases(im,c,41,142):
            data.append([f,*c,angle,contrast])
    cap.release()
    return np.array(data)

def relief(D,rays,bent):
    """The direction of each low-frequency luminance trough controls one
    crease in the actual knitted surface. No source image is projected onto
    the garment. Further folds can be edited in the two geometric poses."""
    p,t,u=main_panel()
    frame=90 if bent else 24
    data=rays[rays[:,0]==frame]
    xy=contour(D,frame-1,p)
    offset=data[0,1:3]+np.array([-21.,-7.] if bent else [-10.,-2.])
    x,y=(xy-offset).transpose(2,0,1)
    z=p[:,:,2]
    r=np.hypot(x,y)
    edge=ramp(u[:,None],5.75,9.53)*ramp(z,.512,.402)
    shape=.0021*np.cos(11.*t+15.*z+.54*np.cos(4.*t+46.*z))
    shape+=.00141*np.sin(18.*t-22.*z+np.cos(7.*t))
    shape+=.00187*np.cos(6.*t-47.*z+.613*np.cos(3.2*t-38.*z))
    shape+=.00157*np.sin(89.*z+7.*t+.769*np.sin(3.*t-17.*z))
    folds=np.zeros_like(z)
    for j,(_,_,_,angle,c) in enumerate(data):
        if c>-.7:continue
        rad=np.deg2rad(angle)
        v=x*np.cos(rad)+y*np.sin(rad)
        v0=.37*np.sin(t*7.)+2.063*np.cos(x*.023+.26*j)+.00016*(v-69.)**2
        h=-x*np.sin(rad)+y*np.cos(rad)+v0
        a=(.0057+.011*np.clip((-c-1.)/18.,0.,1.))*(.9 if bent else 1.)
        depth=159. if angle>6. else 116.
        h0=5.12+.0196*v
        crevasse=np.exp(-(h/np.maximum(2.,h0))**2)
        ridge=np.exp(-((h-1.343*h0)/np.maximum(3.,1.17*h0))**2)
        folds+=a*(.724*ridge-.89*crevasse)*ramp(v,-9.,63.)*ramp(v,depth+54.,depth*.667)
    folds*=ramp(np.sin(t),-.291,.094)*ramp(np.cos(t),-.489,-.017)
    shoulder=ramp(np.cos(t),-.22,.45)*ramp(np.sin(t),-.229,.19)*ramp(z,.282,.453)
    a=(z-.412+.19*np.sin(t)*.181+.0126*np.sin(4*t+16*z))
    folds+=shoulder*(.00871 if bent else .00413)*np.cos(a*98.-3.2*t)*ramp(z,.52,.427)
    # Twin channels at the topstitched hem and a vertical side join.
    move=edge*(shape+folds)
    move+=.00061*np.sin(71*t)*ramp(u[:,None],6.,3.)
    move+=.00182*np.cos(t+.012)**316*ramp(z,.525,.409)
    p[:,:,0]+=move*np.cos(t)
    p[:,:,1]+=move*np.sin(t)
    return p,u

def tailor(tag):
    data=np.load(OUT/'joints_23_r64e.npz')
    rays=read_rays()
    before,u=relief(data,rays,False)
    after,u=relief(data,rays,True)
    print('Reference',len(rays),'folds',before.shape,'max movement mm',1000*norm(before-after).max())
    result=OUT/f'parapet23_{tag}.npz'
    assert not result.exists()
    np.savez_compressed(result,front=before.astype('f'),lower=after.astype('f'),levels=u,rays=rays,uid=data['uid'])

if __name__=='__main__':
    if sys.argv[1]=='panel':
        tailor(sys.argv[2])
    else:
        data=solve()
        out=OUT/('vigil23_'+sys.argv[1]+'.npz')
        assert not out.exists()
        np.savez_compressed(out,**data)
