"""Motion and 3-D reference measurements from the creator's local 179-second original.
Uses the installed MediaPipe interpreter, OpenCV VideoCapture and PnP. No service calls.
"""
from faces import *
from time import perf_counter
from pathlib import Path

PATH=STORE/'Source'/VERSION/'Performance'
CACHE_CV=CACHE/'cast'
cv2.setNumThreads(2)
def window(n,f):
    if n in [4,7,8,9,11,13,16,18,19]:
        from rooftop_track import region
        return np.asarray(region(n,f))*8/3
    if n==22:return (215,206,864,946)
    if n==24:return (434,236,1077,891)
    if n==25:return (224,254,858,1001)
    if n==26:return (319,139,940,834)
    if n==27:return (366,378,819,1083)
    if n==28:return (122,116,1069,1179)
    if n==29:return (-641,-99,1721,2190)
    if n==30:return (238,359,1044,1164)
    if n==31:return (133,199,951,1002)
    if n==32:return (52,30,1003,1010)
    if n==33:return (300,647,678,1065)
    if n==34:return (22,232,702,946)
    if n==35:return (-53,-31,1203,1311)
    raise ValueError(n)

def try_recognition(im,n,f,detector):
    x1,y1,x2,y2=map(int,window(n,f))
    hh,ww=im.shape[:2]
    crop=im[max(0,y1):y2,max(0,x1):x2]
    if x1<0 or y1<0 or x2>ww or y2>hh:
        crop=cv2.copyMakeBorder(crop,max(0,-y1),max(0,y2-hh),max(0,-x1),max(0,x2-ww),cv2.BORDER_REPLICATE)
    assert crop.shape[:2]==(y2-y1,x2-x1)
    cast=detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(crop,cv2.COLOR_BGR2RGB)))
    if not cast.face_landmarks:return None
    v=np.asarray([(x1+w.x*(x2-x1),y1+w.y*(y2-y1),w.z*(x2-x1)) for w in cast.face_landmarks[0]])
    return v

def scan(src,detector,n):
    t=perf_counter()
    u,v=limits(n)
    obs=np.full((v-u,478,3),np.nan)
    if n in [4,7,8,9,11,13,16,18,19]:
        old=jget(ROOT/f'qa/parapet/track-{n}.json')
        for row in old:obs[row['frame']-1]=np.asarray(row['points'])*8/3
    elif n==22:
        for row in jget(ROOT/'qa/sorrow/reference.json'):obs[row['frame']-1]=np.asarray(row['points'])
    else:
        src.set(cv2.CAP_PROP_POS_FRAMES,u)
        for j in range(v-u):
            ok,im=src.read();assert ok
            pts=try_recognition(im,n,j+1,detector)
            if pts is not None:obs[j]=pts
    used=np.isfinite(obs[:,0,0])
    x=obs[used]
    print('SHOT',n,used.sum(),'of',len(obs),'with pupils',np.nanmedian(x[:,[468,473],:2],axis=0).round().tolist() if len(x) else 'none','sec',round(perf_counter()-t,1),flush=True)
    np.savez_compressed(CACHE_CV/f'features_{n:02d}.npz',xyz=obs,used=used,frame0=u,cv=cv2.__version__,mp=mp.__version__)
if __name__=='__main__':
    source=cv2.VideoCapture(str(MASTER))
    assert int(source.get(cv2.CAP_PROP_FRAME_COUNT))==4296
    print('OpenCV',cv2.__version__,'backend',source.getBackendName(),mp.__version__,flush=True)
    CACHE_CV.mkdir(exist_ok=True,parents=True)
    PATH.mkdir(exist_ok=True,parents=True)
    shots=list(map(int,sys.argv[1:])) or [4,7,8,9,11,13,16,18,19,22,24,25,26,28,29,30,31,32,33,34,35]
    with Face.create_from_options(options) as detector:
        for n in shots:scan(source,detector,n)
    source.release()
