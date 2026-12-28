"""Estimate screen-space centres of Nagi's pupils from the licensed local cut.
Black inner disc, yellow-green eye-white on the horizontal sides. This is an offline
measurement. The gaze controls in the rig are hand keyed against this reference.
"""
from config import *
import numpy as np,cv2 as cv
cv.setNumThreads(2)
def measure(im):
    # Work at reference 405x720 pixel coordinates; the rendered shot is vertical.
    a=cv.resize(im,(405,720),interpolation=cv.INTER_AREA)
    g=cv.GaussianBlur(a[:,:,1],(7,7),1.8)
    pts=[]
    x,y=np.meshgrid(np.arange(-41,42),np.arange(-34,35))
    rad=np.hypot(x,y)
    p=(rad<18);n=(rad>23)&(rad<36)&(abs(y)<14)
    filt=np.float32(n/n.sum()-p/p.sum())
    for center in (83,320):
        l=center-86;u=293
        obj=g[u:417,max(0,l):center+86]
        score=cv.filter2D(obj,cv.CV_32F,filt)
        score[:35,:]=0;score[91:,:]=0;score[:,:48]=0;score[:,obj.shape[1]-48:]=0
        _,power,_,(cx,cy)=cv.minMaxLoc(score)
        x0=max(0,l)+cx;y0=u+cy
        pts.extend([x0,y0,round(power,1)])
    return pts
def main():
    src=cv.VideoCapture(str(MASTER));src.set(cv.CAP_PROP_POS_FRAMES,limits(29)[0])
    results=[]
    for k in range(120):
        ok,im=src.read()
        assert ok
        row=[k+1]+measure(im);results.append(row)
        if (k<51 and k%2==0) or (k%8==0) or (k==119):print(*row)
    out=ROOT/'qa'/'gaze';out.mkdir(parents=True,exist_ok=True)
    np.savetxt(out/'original.csv',results,delimiter=',',fmt='%.2f',header='f,xL,yL,cL,xR,yR,cR')
def verify(tag):
    out=ROOT/'qa'/'gaze'
    src=np.loadtxt(out/'original.csv',delimiter=',')
    rows=[]
    if tag=='final':
        from reel import CG
        capture=cv.VideoCapture(str(CG))
        assert capture.set(cv.CAP_PROP_POS_FRAMES,limits(29)[0])
    for f in range(1,121):
        if tag=='final':
            ok,image=capture.read()
            assert ok,f
        else:
            image=cv.imread(str(FRAMES/tag/'29'/f'{f:04}.png'))
            assert image is not None,f
        rows.append([f]+measure(image))
    a=np.array(rows)
    err=np.linalg.norm((a-src)[:,[1,2,4,5]].reshape(120,2,2),axis=2)
    print('eyes',len(a),'mean/median/p95/max',np.round([np.mean(err),np.median(err),np.percentile(err,95),err.max()],3))
    print('weakest correlation response',src[:,[3,6]].min(),a[:,[3,6]].min())
    for j in (0,1):
        k=err[:,j].argmax()
        print('peak',k+1,'px',round(err[k,j],1),'ref',src[k,1:],'cg',a[k,1:])
    np.savetxt(out/f'{tag}.csv',np.column_stack([a,err]),delimiter=',',fmt='%.3f',header='f,xL,yL,cL,xR,yR,cR,err_L,err_R')

if __name__=='__main__':
    if len(sys.argv)==1:main()
    else:verify(sys.argv[-1])
