"""C18. Project the businessman's run under a fixed long lens.
Measured eye centres define a ray. Pick a depth consistent with the interocular
distance and contact cadence, then solve the torso beneath the head.
"""
from config import *
from math import pi,sin,cos,radians,degrees,atan
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator as PC
from scipy.spatial.transform import Rotation
F=np.arange(1,121)
S=1.088
FL=1660.
CAM=np.array([0.,-8.267,1.413])
UV=np.array([202.5,360.])
def R(b):return Rotation.from_euler('xyz',b,degrees=True).as_matrix()
def Q(b):return Rotation.from_matrix(b).as_euler('xyz',degrees=True)
def back(p,d):
    v=(np.array(p)-UV)*[1.,-1.]/FL
    return np.array([v[...,0]*d,d,v[...,1]*d]).T+CAM
def project(v):
    p=v-CAM
    return UV+p[...,[0,2]]*[FL,-FL]/p[...,1:2]
def ease(v,a,b):
    u=np.clip((v-a)/(b-a),0,1)
    return u*u*(3.-2.*u)
def curve(k,x=F):
    a=np.array(k,dtype=float)
    return PC(a[:,0],a[:,1:])(np.clip(x,a[0,0],a[-1,0]))

def details():
    a=np.loadtxt(ROOT/'qa'/'parapet'/'track-18.csv',delimiter=',')[:50]
    assert np.all(a[:,0]==np.arange(1,51))
    d=FL*S*.06186/np.linalg.norm(a[:,3:5]-a[:,1:3],axis=1)
    depth=curve([(1,7.631),(12,6.514),(25,5.102),(36,4.012),(44,3.289),(51,2.551),(63,1.349),(74,.116),(120,-4.93)])[:,0]
    center=gaussian_filter1d((a[:,1:3]+a[:,3:5])*.5,.482,axis=0)
    center=curve([*[list(r) for r in np.c_[a[:,0],center]],(52,411,251.4),(55,492,221),(58,582,244),(62,818,224)])
    eye=back(center,depth)
    eye[:,0]=np.where(F<=57,eye[:,0],eye[56,0]+.0198*(F-57.))
    eye[:,2]=np.where(F<=57,eye[:,2],1.573+.024*np.sin(2*pi*(F-55)/9.1))
    targetYaw=np.degrees(np.arctan2(a[:,4]-a[:,2],a[:,3]-a[:,1]))-1.89
    headroll=np.interp(F,a[:,0],gaussian_filter1d(targetYaw,.694))
    blink=np.interp(F,a[:,0],a[:,12])
    jaw=np.interp(F,a[:,0],np.clip(.0123*a[:,11],.014,.338))
    # Right stance on entering, two complete steps, then feet leave the image.
    ph=(F-1.+.14)/18.245
    osc=np.cos(2*pi*ph);sw=np.sin(2*pi*ph)
    drift=ease(F,22,59)
    yaw=1.2-2.7*osc+10.11*drift
    chest=np.stack([9.71+1.667*np.sin(ph*4*pi-.715)+2.422*drift,-2.194*sw,
                   -11.37*osc+4.13*sw],axis=1)
    face=np.stack([3.611+2.412*np.sin(ph*4*pi-.462),headroll,-1.437+4.263*drift+.679*osc],axis=1)
    head=R(face);world=R(np.stack([0*yaw,0*yaw,yaw],axis=1));body=world@R(chest)
    rel=Q(body.transpose(0,2,1)@head)
    neck=np.array([0.,-.044,.626]);offset=np.array([-.00089,-.078,.04536])
    hip=eye-S*(body@neck+head@offset)
    print('interocular distance error (percentiles)',np.percentile(abs(depth[:50]-d),[0,50,95]).round(3))
    return hip,world,body,head,yaw,ph,chest,rel,blink,jaw

def legs(s,hip,world):
    # The stance revolves about the outsole. Swing and reach are separate.
    plant=np.arange(-.4 if s==-1 else 8.68,153.,18.245)
    plant=np.r_[plant[0]-18.245,plant]
    soles=np.load(SOURCE/'boots.npz')[str(s)]*.001
    def trace(q):
        return np.array([np.interp(q,F,hip[:,i]) for i in range(2)])+[0,-.112*(q-np.clip(q,1.,120.))]
    def stamp(g):
        p=trace(g+2.535)
        p[0]+=.091*s
        if g<1 and g>-10:p[0]=-.061;p[1]-=.079
        if g<10 and g>1:p[0]=.067;p[1]-=.033
        return p
    feet=[]
    fn=PC([0,.075,.193,.27,.34,.44,.56,.665,.763,.857,.938,1.],
       [[-.048,0,-7,0],[-.03,0,-1,0],[.012,0,7,0],[.056,0,24,0],[.119,.071,50,.032],
        [.148,.207,73,.127],[.097,.291,71,.354],[.034,.253,52,.595],
        [.004,.151,22,.811],[-.036,.097,4,.965],[-.073,.057,-12,.998],[-.048,0,-7,1]])
    diag=[]
    for i,f in enumerate(F):
        k=np.searchsorted(plant,f)-1
        u=(f-plant[k])/(plant[k+1]-plant[k])
        roll,air,pitch,b=fn(u)
        x,y=(1.-b)*stamp(plant[k])+b*stamp(plant[k+1])
        yaw=s*5.271+10.36*ease(f,18,64)
        angle=np.array([pitch,1.275*s*sin(pi*u),yaw])
        z=-np.min(soles@R(angle)[2])*S+.00068+air
        p=np.array([x+roll*sin(radians(yaw))+.026*s*sin(pi*b),y-roll*cos(radians(yaw)),z])
        thigh=hip[i]+world[i]@np.array([s*.079*S,0.,0.])
        v=p-thigh
        diff=np.linalg.norm(v)-.80571*S
        if diff>0:
            # Along the portion of the stride behind the runner, draw the
            # heel forward before lifting it further. The sole never descends.
            maxlen=np.sqrt(max(0,(.80571*S)**2-v[0]**2-v[2]**2))
            p[1]=thigh[1]+np.sign(v[1])*min(maxlen,abs(v[1]))
        diag.append([f,u,diff,z,air,np.linalg.norm(p-thigh)])
        feet.append([*p,*angle])
    a=np.asarray(diag)
    print('reach',s,'mm limited',np.round(1000*np.maximum(0,a[:54,2]).max(),2),'distance',np.max(a[:54,5]).round(4))
    return np.array(feet)
def main():
    hip,world,body,head,yaw,ph,chest,rel,blink,jaw=details()
    feet=[legs(s,hip,world) for s in [-1,1]]
    row=np.c_[hip,yaw,ph,chest,rel,blink,jaw,*feet]
    for i in [0,3,6,8,13,16,25,34,47,54]:
        print(i+1,'hip',hip[i].round(3),'boot',np.array([project(p[i,:3]) for p in feet]).round().tolist())
    jput(SOURCE/'race.json',dict(scale=S,focal=FL,camera=CAM.tolist(),keys=row.tolist()))
if __name__=='__main__':main()
