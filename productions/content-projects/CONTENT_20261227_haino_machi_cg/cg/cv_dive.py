"""C11. Read the wind silhouette and sleeve lighting in the original leap.

The hair/sunset boundary is measurable from the top only while the sky
remains behind the subject. Forearms are sampled within the projected coat.
"""
from finish import *
import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d
DATA=CACHE/'cast'
DEG=np.arange(-66,69,2)
AXES=np.column_stack((np.sin(np.deg2rad(DEG)),-np.cos(np.deg2rad(DEG))))

def project(T,p):
    p=np.asarray(p)
    q=np.einsum('ijk,lk->ilj',T[:,:,:3],p)+T[:,None,:,3]
    return q[:,:,:2]/q[:,:,3:]*[540.,-960.]+[540.,960.]

def silhouette(gray,center,r):
    reach=np.linspace(.39,3.13,194)
    x,y=(center+AXES[:,None,:]*reach[None,:,None]*r).astype('f').transpose(2,0,1)
    strip=cv.remap(gray,x,y,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=255)
    # Start inside the hair mass. Permit small gaps between locks near the tips.
    # The reference contains motion blur and the tip itself can be translucent.
    outside=np.median(strip[:,156:])
    threshold=np.clip(.563*outside,41.,79.)
    dark=cv.morphologyEx(np.uint8(strip<threshold),cv.MORPH_CLOSE,np.ones((1,10),'uint8'))
    run=np.argmin(dark,axis=1)
    end=reach[np.clip(run-1,0,len(reach)-1)]
    end[(run==0)|(run<17)]=np.nan
    return np.round(end*r,2)

def swatch(image,verts):
    # Compare the inner forearm, away from the sleeve seams and the straps.
    x,y,w,h=cv.boundingRect(verts)
    crop=np.zeros((h,w),dtype=np.uint8)
    hull=cv.convexHull(np.int32(np.rint(verts-[x,y])))
    cv.fillConvexPoly(crop,hull,255)
    disk=cv.distanceTransform(crop,cv.DIST_L2,5)
    i,j=np.nonzero(disk>.57*np.max(disk))
    u=i+y;v=j+x
    ok=(u>=0)&(u<1920)&(v>=0)&(v<1080)
    if int(ok.sum())<85:return [np.nan]*3
    return np.median(image[u[ok],v[ok]],axis=0)[::-1].tolist()

def sample(file,offset,d):
    cap=cv.VideoCapture(str(file))
    if offset:cap.set(1,offset)
    P=project(d['projection']@d['head'],[[0.,0.,.059],[0.,0.,.159],[0.,.1,.059],[-.1,0,.059]])
    radius=np.sqrt(np.sum((P[:,1:]-P[:,:1])**2,axis=(1,2))*.5)
    hair=[];cloth=[]
    for f in range(120):
        ok,im=cap.read()
        if not ok or im.shape!=(1920,1080,3):raise ValueError((file,f))
        if f<40:
            gray=cv.GaussianBlur(cv.cvtColor(im,cv.COLOR_BGR2GRAY),(5,5),1.32)
            hair.append(silhouette(gray,P[f,0],radius[f]))
        cloth.append([swatch(im,k) for k in [*d['arms'][f],d['skirt'][f]]])
    cap.release()
    return np.array(hair),np.array(cloth),radius

def describe(ref,trial):
    for f in (1,7,12,16,20,24,28,32,36,40):
        a,b=(q[0][f-1] for q in (ref,trial))
        print('f',f,'radius',round(ref[2][f-1]),'at -66 to 66 degrees')
        print('source',np.rint(a[::5]).tolist())
        print('render',np.rint(b[::5]).tolist())
    for lo,hi in [(1,16),(17,32),(33,47),(48,64),(65,82),(83,101),(102,120)]:
        print((lo,hi),'left/right sleeves + torso (RGB, approx.)')
        for r in (ref,trial):
            print(np.nanmedian(r[1][lo-1:hi],0).tolist())
    # Use the upper-left and overhead sectors, where the sky is unobstructed.
    for lo,hi,a,b in [(1,14,-66,2),(15,27,-54,33),(28,40,-28,51)]:
        sl=ref[0][lo-1:hi]-trial[0][lo-1:hi]
        ok=np.isfinite(sl)&(DEG>=a)&(DEG<=b)
        print(lo,hi,'paired',ok.sum(),'error in px',round(np.median(abs(sl[ok])),3))

def main(tag):
    cv.setNumThreads(3)
    if sha(MASTER)!=SOURCE_SHA:raise ValueError(MASTER)
    projectfile=DATA/'flight_roofA.npz'
    d=dict(np.load(projectfile))
    assert d['scene']==sha(BUILD/'roofA'/'11.blend')
    c=Cut(11,tag,47)
    media=clip(c)[0]
    assert media.exists()
    ref=sample(MASTER,limits(11)[0],d)
    trial=sample(media,0,d)
    describe(ref,trial)
    file=DATA/f'wind11_{tag}.npz'
    if file.exists():
        assert np.load(file)['trial']==sha(media)
        return
    np.savez_compressed(file,source=SOURCE_SHA,projection=sha(projectfile),
            trial=sha(media),reference=ref[0],render=trial[0],
            radius=ref[2],degrees=DEG,cloth=ref[1],clothCG=trial[1],cv=cv.__version__)
if __name__=='__main__':main(sys.argv[-1])
