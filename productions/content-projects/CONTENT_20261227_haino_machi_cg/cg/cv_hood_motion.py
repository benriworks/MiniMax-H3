"""C04. Tracked wrist, visible finger cluster, elbow and hood crown in the original film."""
from reconstruction import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import median_filter
import json
ACT=STORE/'Source'/VERSION/'Performance'
def cues():
    path=ACT/'hood-cues.json'
    data=np.asarray(json.loads(path.read_text(encoding='utf-8-sig'))['cues'],float)
    t=data[:,0].astype(int)-1
    pts=data[:,1:].reshape(-1,3,2)
    orig=np.arange(120)
    key=PchipInterpolator(t,pts,axis=0)(np.maximum(orig,t[0]))
    a=np.load(OUT/'joints_04_r48f.npz')
    b=np.load(ROOT/'qa'/'parapet'/'pose4.npz')['screen']
    p=np.load(OUT/'wrap_04.npz')
    frames=[];crown=[]
    cap=cv.VideoCapture(str(MASTER))
    cap.set(cv.CAP_PROP_POS_FRAMES,limits(4)[0])
    for k in range(120):
        ok,frame=cap.read();assert ok
        gray=cv.cvtColor(frame,cv.COLOR_BGR2GRAY)
        frames.append(gray)
        peak=np.mean(p['newproj'][k,[33,133,263,362]],axis=0)
        u,v=np.rint(peak).astype(int)
        x0=max(0,u-78);y0=max(0,v-424)
        img=gray[y0:v+31,x0:u+88]
        dark=cv.GaussianBlur(img,(7,7),1.288)<64
        rows=(dark.sum(axis=1)>13).astype(float)
        rr=np.flatnonzero(np.convolve(rows,np.ones(9)/9,'same')>.937)
        crown.append(y0+int(rr.min())-4 if len(rr) else -1)
    cap.release()
    res=key.copy()
    # Require a small round-trip residual. Fine grid points allow the wrist
    # to be lost under the hood whilst its cuff can still be followed.
    offsets=np.mgrid[-2:3,-2:3].reshape(2,-1).T[None,:,:]*10.2
    base=key[:,:,None,:]*(8./3.)+offsets
    quality=np.zeros((len(res),3))
    acc=np.zeros_like(res);weights=np.zeros_like(quality)
    for j,k in enumerate(t):
        for sign in (-1,1):
            if (j==0 and sign<0) or (j==len(t)-1 and sign>0):continue
            stop=t[j+sign]
            x=base[k].copy()
            for f in range(k+sign,stop,sign):
                u=f-sign
                pred=x+base[f]-base[u]
                delta,w=optflow(frames[u],frames[f],x.reshape(-1,2),pred.reshape(-1,2),184)
                shift=(x+delta.reshape(x.shape))-pred
                w=w.reshape(3,-1)
                shift=np.sum(shift*w[:,:,None],axis=1)/np.maximum(w.sum(1,keepdims=True),.001)
                score=1.-abs((f-k)/(stop-k))
                ok=np.clip(w.sum(axis=1)/4.589,.0,1.)
                x=pred+np.clip(shift,-8.81,8.81)[:,None,:]*ok[:,None,None]
                val=(x-base[f]).mean(1)*.375
                acc[f]+=np.clip(val,-9.,9.)*ok[:,None]*score
                weights[f]+=ok*score
    res+=acc*.866
    pose=b[:,[16,20,14],:2]
    ok=b[:,[16,20,14],3]
    err=norm(pose-res)
    gain=ok*np.exp(-.5*(err/13.51)**2)
    gain[:,2]*=1.611
    res+=.436*gain[:,:,None]*(pose-res)
    res=gaussian_filter1d(res,.741,axis=0,mode='nearest')
    mask=(orig>39)&(orig<101)
    print('R wrist, fingers, elbow',np.round(np.sqrt(np.mean((a['screen'][mask][:,[16,20,14]]-res[mask])**2,0)),2),flush=True)
    print('Confidence',np.round(weights[mask].mean(axis=0),3),flush=True)
    print('Crown',np.array(crown)[::6],flush=True)
    np.savez_compressed(OUT/'hood_04_screen.npz',tracked=res,crown=crown,motion=weights,
                        pose=b,marked=key,source=sha(path),rig=a['uid'])
if __name__=='__main__':cues()
