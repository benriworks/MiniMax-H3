"""Camera and expression controls from local landmark measurements.
In the camera basis X runs across the image, Y is depth, Z is up.
"""
from config import *
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d,median_filter
from scipy.interpolate import PchipInterpolator
D=ROOT/'qa/parapet'
FOCALS={4:29.,7:34.65,9:47.,11:50.,13:35.1,16:46.}
IDS=[33,133,263,362,168,1,4,152,234,454,13,61,291,10,50,280,97,326,70,300,199,6,17]
WT=[1.48,1.26,1.24,1.2,.87,1.53,1.35,.963,.391,.348,.915,.591,.591,.441,.493,.522,.733,.654,.393,.383,.571,.698,.53]
def rot(v):return Rot.from_euler('xyz',v,degrees=True).as_matrix()
def face():
    data=jget(SOURCE/'faces.json')['nagi']
    v=np.array(data['pts'],float)
    v=(v-v[[468,473]].mean(axis=0))*(.063/np.linalg.norm(v[473]-v[468]))
    v=np.stack([v[:,0],v[:,2]*.96-.15*v[:,1]-.074,-v[:,1]-.15*v[:,2]+.045],axis=-1)
    v[:,2]-=v[:,0]*.008;v[:468,0]*=1.015
    eyes=[]
    for a,b,t,l,ids in [(33,133,159,145,[33,246,161,160,159,158,157,173,133,7,163,144,145,153,154,155]),
        (263,362,386,374,[263,466,388,387,386,385,384,398,362,249,390,373,374,380,381,382])]:
        x=(v[a,0]+v[b,0])*.5
        r=max(.0168,abs(v[a,0]-x)*1.22)
        z=(v[t,2]+v[l,2])*.5
        y=min(v[ids,1])+.0018+r
        eyes.append([x,y,z,r+.00035])
        for i in ids:
            v[i,1]=y-np.sqrt(max(1e-8,r*r-(v[i,0]-x)**2-(v[i,2]-z)**2))-.00065
    return v,np.array(eyes)
def project(x,F,points):
    p=points@rot(x[:3]).T+x[3:6]
    return [202.5,360]+F*p[:,[0,2]]*[1,-1]/p[:,1:2]
def fit_frame(points,F,model,eyes,n):
    eye=points[[33,263,133,362],:2].mean(axis=0)
    dist=.092*F/np.linalg.norm(points[33]-points[263])
    q0=[4.,0.,31. if n==7 else 0.]+[((eye[0]-202.5)*dist/F),dist+.074,(360.-eye[1])*dist/F-.044]
    def loss(x):
        p=project(x,F,model[IDS])
        return ((p-points[IDS,:2])*np.array(WT)[:,None]).ravel()
    x=least_squares(loss,q0,loss='soft_l1',f_scale=4.7,max_nfev=31).x
    def eyeball(a):
        qs=[[a[1],0,a[0]+d] for d in [1.8,-1.8]]
        target=eyes[:,:3]-rot(qs)[:,:,1]*eyes[:,3:]
        eyeP=project(x,F,target)
        return np.r_[((eyeP-points[[468,473],:2])*[[1,.921],[.594,.561]]).ravel(),a[0]*.061,a[1]*.105]
    gaze=least_squares(eyeball,[0.,0.],bounds=([-39,-24],[36,29]),max_nfev=19).x
    gap=1000*np.linalg.norm(points[14]-points[13])*.092/np.linalg.norm(points[33]-points[263])
    opening=.046*1000*(np.linalg.norm(points[159]-points[145])+np.linalg.norm(points[386]-points[374]))/np.linalg.norm(points[33]-points[263])
    return np.r_[x,gaze[0],-gaze[1],gap,opening]
def solve(n):
    data=jget(D/f'track-{n}.json')
    model,eyes=face()
    F=360/np.tan(np.deg2rad(FOCALS[n]*.5))
    track=np.array([[ob['frame'],*fit_frame(np.array(ob['points']),F,model,eyes,n)] for ob in data])
    control=track[:,1:]
    timing=track[:,0]
    sm=control.copy()
    for i,col in enumerate(control.T):
        radius=1.127 if i>=6 else (2.327 if n==4 else 1.657)
        if i in (6,7) and n==7:radius=.951
        sm[:,i]=gaussian_filter1d(median_filter(col,size=3),radius,mode='nearest')
    sm=PchipInterpolator(timing,sm)(np.clip(np.arange(1,121),timing.min(),timing.max()))
    jput(SOURCE/f'acting-{n}.json',dict(shot=n,fov=FOCALS[n],keys=sm.round(7).tolist()))
    np.savetxt(D/f'fit-{n}.csv',sm,fmt='%.5f',delimiter=',',header='pitch,roll,yaw,x,d,y,gazeX,gazeY,gap,eyegap')
    print('shot',n,'missing frames',sorted(set(range(1,121))-set(timing)))
    print('pitch roll yaw center depth height irisXY mouth eye')
    for i in [1,14,28,47,65,80,89,102,120]:
        print(i,np.r_[sm[i-1,:3],sm[i-1,3:6]*1000,sm[i-1,6:]].round(1))
if __name__=='__main__':
    for n in (list(map(int,sys.argv[1:])) or [4,7,9]):solve(n)
