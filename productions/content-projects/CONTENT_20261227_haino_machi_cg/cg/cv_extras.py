"""Recover the four foreground pursuers in C18 inside their tracked windows."""
from faces import *

OUT=CACHE/'cast'
def detect(cv,finder,im,marks):
    x,y,theta=marks
    x*=8/3;y*=8/3
    # Normalise roll about the eyes for detection, then undo the transform
    # exactly. The eyelids are difficult to see through the mist.
    aff=cv.getRotationMatrix2D((x,y),theta,1.72)
    aff[:,2]+=[160.-x,135.-y]
    inv=cv.invertAffineTransform(aff)
    roi=cv.warpAffine(im,aff,(320,320),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    pts=None
    for u,gamma in enumerate([.593,1.,.388]):
        lut=np.uint8(255.*np.clip((np.arange(256)/167.)**gamma,0.,1.).round(5))
        rgb=cv.cvtColor(cv.LUT(roi,lut),cv.COLOR_BGR2RGB)
        r=finder.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb))
        if len(r.face_landmarks)==0:continue
        q=np.asarray([[p.x*320,p.y*320,p.z*320] for p in r.face_landmarks[0]])
        if np.linalg.norm(q[[468,473],:2].mean(0)-[160.,135.])>42:continue
        q[:,:2]=q[:,:2]@inv[:,:2].T+inv[:,2]
        q[:,2]/=1.72
        if np.linalg.norm(q[263,:2]-q[33,:2])<28:continue
        pts=q
        break
    return pts

def track():
    cv2.setNumThreads(2)
    path=OUT/'extras_18.npz'
    assert not path.exists()
    marks=np.asarray(jget(SOURCE/'stragglers.json')['marks'])
    n=18;src=cv2.VideoCapture(str(MASTER))
    assert src.set(cv2.CAP_PROP_POS_FRAMES,limits(n)[0])
    xyz=np.full((4,120,478,3),np.nan)
    with Face.create_from_options(options) as finder:
        for f in range(120):
            ok,im=src.read();assert ok
            if f<47:continue
            for j in range(4):
                r=detect(cv2,finder,im,marks[j,f])
                if r is not None:xyz[j,f]=r
    src.release()
    used=np.isfinite(xyz[:,:,0,0])
    print('Face fits',used.sum(1),flush=True)
    for j in range(4):
        for k,l in [(33,263),(468,473),(159,145),(386,374),(13,14),(10,152)]:
            z=np.linalg.norm(xyz[j,used[j],k,:2]-xyz[j,used[j],l,:2],axis=1)
            if len(z):print(j,k,l,np.round(np.percentile(z,[1,10,50,90,99]),1),flush=True)
    np.savez_compressed(path,xyz=xyz,used=used,marks=marks,mp=mp.__version__,cv=cv2.__version__)
if __name__=='__main__':track()
