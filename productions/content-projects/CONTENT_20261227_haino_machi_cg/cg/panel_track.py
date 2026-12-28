"""Measure the tilt of the scientist, bright band in the shield and console in C28.
All coordinates are measured in the 405 x 720 review window of the local original.
"""
from mesh_track import OUT,F,curve,ease
from config import *
import numpy as np,cv2 as cv
from scipy.ndimage import gaussian_filter1d as gf
from scipy.interpolate import PchipInterpolator

# left, right of goggles, bridge, upper teeth, chin, mask, charge indicators, flanking lamps
INITIAL=np.array([[132.,236.],[266,236],[200.,215],[198,315],[198,366],[202,445],
 [55,644],[91,644],[132,644],[234,643],[354,642],[335,211],[80,167],[206,209],
 [142,294],[250,294],[189,312],[210,313],[152,442],[250,442],[44,683],[245,683],[234,143],[119,276]])
def capture():
    p=OUT/'pilot28.npz'
    if p.exists():
        d=dict(np.load(p))
        if np.array_equal(d['initial'],INITIAL):return d
    clip=cv.VideoCapture(str(MASTER))
    clip.set(cv.CAP_PROP_POS_FRAMES,limits(28)[0])
    keys=[];drift=[];linear=[];a=INITIAL.astype('float32')*8/3
    frames=[]
    for f in range(120):
        ok,bgr=clip.read()
        if not ok:raise RuntimeError(f)
        img=cv.cvtColor(bgr,cv.COLOR_BGR2GRAY)
        fb=np.zeros(len(a))
        if f:
            args={'winSize':(57,57),'maxLevel':3,'criteria':(3,42,.021),'minEigThreshold':1e-6}
            b,ok,err=cv.calcOpticalFlowPyrLK(prev,img,a,None,**args)
            c,ok2,_=cv.calcOpticalFlowPyrLK(img,prev,b,None,**args)
            fb=np.linalg.norm(c-a,axis=-1)
            sel=(ok[:,0]>0)&(ok2[:,0]>0)&(fb<3)&(err[:,0]<42)&(np.linalg.norm(b-a,axis=1)<32)
            a[sel]=b[sel]
        keys.append(a.copy()*.375);drift.append(fb)
        prev=img
        l=cv.resize(bgr,(405,720),interpolation=cv.INTER_AREA)
        frames.append(l)
        light=l[635:,270:373,:].astype(float)
        led=(light[:,:,1]>199)&(light[:,:,2]>191)
        rr=np.where(led.mean(axis=1)>.685)[0]
        linear.append(635+np.mean(rr) if rr.size else np.nan)
    clip.release()
    data=dict(initial=INITIAL,frames=frames,xy=keys,drift=drift,strip=linear)
    np.savez_compressed(p,**data)
    return {k:np.asarray(z) for k,z in data.items()}
def find():
    d=capture()
    xy=gf(d['xy'].astype(float),1.03,axis=0)
    for j in range(0,120,9):
        x=xy[j]
        print(j+1,np.round(np.r_[x[[0,1]].mean(0), x[[16,17]].mean(0), x[5],x[11],x[9],x[10],x[20],x[21],d["strip"][j]],1))


from wire_pose import R,mv,T,smooth_track
def references():
    data=capture()
    xy=gf(data['xy'].astype(float),1.316,axis=0)
    glasses=xy[:,:2].mean(1)
    teeth=xy[:,16:18].mean(1)
    shield=xy[:,5]
    # The right edge of the repurposed panel is occluded by the glove from frame 70.
    # The stationary left button and the far indicator constrain the remainder.
    k=np.arange(1,121)
    left=xy[:,20]
    right=np.c_[np.polyval(np.polyfit(k[k<68],xy[k<68,21,0],1),k),left[:,1]]
    valid=(k<68)|(k>=108)
    right[:,0]=np.polyval(np.polyfit(k[valid],xy[valid,21,0],2),k)
    button=np.c_[right[:,0],left[:,1]]
    led=gf(data['strip'],1.61)
    # yellow screen reflection in the original shield
    glints=[]
    for j,(u,v) in enumerate(glasses):
        x,y=round(u),round(v)
        roi=data['frames'][j,y-27:y+32,x-80:x+80].astype(float)
        yy,xx=np.where((roi[:,:,1]>193)&(roi[:,:,2]>175)&(roi[:,:,1]-roi[:,:,0]>16))
        glints.append(len(xx))
    glints=gf(np.array(glints,dtype=float),.93)
    return glasses,teeth,shield,left,button,led,glints,xy

# Camera in actor-space metres. Aim at a stationary switch. Move closer as
# the operator leans forwards, with the dolly constrained independently of the actor.
def calibrate(left,button):
    fl=1195.7
    dist=(button[:,0]-left[:,0])/.192
    depth=fl/dist
    pitch=np.radians(5.361+.149*(F-1)/119)
    c,s=np.cos(pitch),np.sin(pitch)
    direction=np.array([np.tile([1.,0.,0.],(120,1)),np.c_[np.zeros(120),s,c],np.c_[np.zeros(120),c,-s]]).transpose(1,0,2)
    base=[.061,-.571,1.051]-mv(T(direction),np.c_[(button[:,0]-202.5)/dist,(360-button[:,1])/dist,depth])
    def screen(p):
        g=mv(direction,p-base)
        return [202.5,360]+[fl,-fl]*g[:,:2]/g[:,2,None]
    return screen,np.column_stack((base,pitch,np.full(120,fl)))
MAG=np.array([1.151,1.151,1.218])
def body(q):
    h=q[:,:3]
    a=R(q[:,3:6]);r=R(q[:,6:9])
    neck=h+mv(a,q[:,9:12])
    mask=h+a@[0.,-.193,.456]
    lens=neck+r@(MAG*[0.,-.102,.044])
    mouth=neck+r@(MAG*[.00214,-.086,-.026])
    chin=neck+r@(MAG*[.00261,-.071,-.0771])
    return lens,mouth,mask,chin,neck
def track():
    glasses,teeth,shield,left,button,led,glints,xy=references()
    screen,cam=calibrate(left,button)
    t=(F-1)/24.
    lean=ease(F,49,86)*(1.-.81*ease(F,93,120))
    down=ease(F,34,55)*(1.-ease(F,96,120))
    h=curve([(1,.001,0,.866),(20,.0,-.002,.866),(46,-.003,0,.861),(75,.004,.002,.858),(90,.008,-.007,.855),(120,.006,.004,.859)])
    a=np.c_[16.+lean*3.73+.713*np.sin(2.123*t),-.81+5.657*lean,-2.44+9.83*lean]
    r=np.c_[3.119+21.14*down-.724*lean-.821*np.sin(t*2.157),-.16+3.97*lean,1.339-3.683*lean+.484*np.cos(1.42*t)]
    n=np.tile([.0,-.018,.616],(120,1))
    start=np.c_[h,a,r,n]
    width=np.array([.014,.027,.018,3.81,2.411,3.641,3.172,1.31,2.63,.0092,.016,.0113])
    def score(q):
        lens,mouth,mask,chin,neck=body(q)
        aa=R(q[:,3:6])
        return np.column_stack([(q-start)/width,(screen(lens)-glasses)/[.939,1.164],(screen(mouth)-teeth)/[1.612,1.431],
            (screen(mask)-shield)/[1.739,1.981],(screen(chin)-xy[:,4])/[5.73,5.931],
            np.maximum(0,q[:,2]-.884)/.00113,
            np.minimum(0,q[:,2]-.819)/.00174,
            np.maximum(0,q[:,11]-.631)/.0015,
            np.minimum(0,q[:,11]-.597)/.0015])
    q=smooth_track(start,score,[.00001]*3+[.001]*6+[.00001]*3,[.000353]*3+[.044,.034,.041,.114,.071,.064]+[.000181,.000224,.00018],39)
    lens,mouth,mask,chin,neck=body(q)
    residual=np.column_stack([np.linalg.norm(screen(p)-ref,axis=1) for p,ref in [(lens,glasses),(mouth,teeth),(mask,shield),(chin,xy[:,4])]])
    for name,a in [('cam',cam),('pose',q),('error',residual)]:
        print(name,np.round(np.vstack([a.min(0),np.median(a,axis=0),a.max(0)]),4))
    print('frames',q[[0,45,60,86,119]].round(3))
    print('reflections',np.rint(glints[::5]))
    jput(SOURCE/'switch.json',dict(keys=q.round(8).tolist(),mag=MAG.tolist(),camera=cam.round(9).tolist(),
         measurements=np.c_[glasses,teeth,shield,button,led,glints].round(4).tolist()))

if __name__=='__main__':track()
