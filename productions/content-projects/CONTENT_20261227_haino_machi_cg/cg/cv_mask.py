"""Fit a chromatic seam on the original blue respirator across the bridge of the nose.
Return coordinates for the moulded silicone rim and its tilt in the shot camera.
"""
from cv_features import *
def detect(img,uv,n):
    mid=uv[168]
    u=uv[263]-uv[33]
    span=max(norm(u),.01)
    right=u/span
    down=np.asarray([-right[1],right[0]])
    t,h=np.meshgrid(np.linspace(-.373,.373,117),np.linspace(-.04,.516,108))
    pp=mid[None,None,:]+(t[:,:,None]*right+h[:,:,None]*down)*span
    zone=cv.remap(img,np.float32(pp),None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    score=zone[:,:,0].astype(float)-zone[:,:,2].astype(float)
    score=cv.GaussianBlur(score,(5,5),1.2)
    gap=cv.Sobel(score,cv.CV_64F,0,1,ksize=3)
    prior=.081 if n==35 else .191 if n==26 else .127
    prior+=.697*np.maximum(.0,abs(t)-.024)
    a=np.pad(score,((7,7),(0,0)),mode='edge')
    pre=a[:-14];post=a[14:]
    likelihood=np.clip(.01453*(post-pre)+.0031*gap,-.841,2.133)
    likelihood+=.331*smooth(post,1,26)+.349*smooth(pre,9,-17)
    normed=likelihood-((h-prior)/.11)**2
    l=np.arange(len(h),dtype=float)
    trans=.025*(l[None,:]-l[:,None])**2
    values=normed[:,0]
    back=[]
    for j in range(1,h.shape[1]):
        mul=values[:,None]-trans
        values=mul.max(0)+normed[:,j]
        back.append(mul.argmax(0))
    trace=[int(np.argmax(values))]
    for prev in reversed(back):trace.append(int(prev[trace[-1]]))
    trace=trace[::-1]
    rows=np.arange(len(trace))
    p=pp[trace,rows]
    conf=likelihood[trace,rows]
    smoothline=blur(h[trace,rows],3.)
    j=np.argmin(smoothline+(.053 if n==35 else .138)*(t[0]/.108)**2)
    return p,p[j],np.median(conf)
def measure(n):
    info=np.load(OUT/f'wrap_{n:02d}.npz')
    src=cv.VideoCapture(str(MASTER));src.set(cv.CAP_PROP_POS_FRAMES,limits(n)[0])
    uv=info['uv'];marks=[]
    for frame in uv:
        ok,img=src.read();assert ok
        marks.append(detect(img,frame,n))
    src.release()
    seam,marks,confidence=map(np.asarray,zip(*marks))
    top=sm(marks,1.211)
    np.savez_compressed(OUT/f'silicone_{n:02d}.npz',curve=sm(seam,1.3),peaks=top,confidence=confidence)
    print('Mask',n,'confidence',np.percentile(confidence,[5,50,95]).round(2),'bridge at 1/78/116',np.round(top[[0,77,115]],1).ravel(),flush=True)
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):measure(n)
