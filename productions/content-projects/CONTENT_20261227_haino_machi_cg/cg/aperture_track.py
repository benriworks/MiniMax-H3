"""Measure the lit strip and the actor's silhouette in C36.
Measurements at actual frame times, rescaled to 270 px. No frames are edited.
"""
from config import *
import cv2 as cv, numpy as np
cv.setNumThreads(3)
def measure(im):
    a=cv.resize(im,(1080,1920),interpolation=cv.INTER_AREA)
    p=cv.cvtColor(a,cv.COLOR_BGR2GRAY)
    b=p[395:627].mean(axis=0)
    x=np.flatnonzero(b[360:740]>163)+360
    if len(x):x=max(np.split(x,np.flatnonzero(np.diff(x)>1)+1),key=len)
    visible=len(x)>0
    left=x[0]/4 if visible else 135.
    right=(x[-1]+1)/4 if visible else 135.
    peak=np.max(b[360:740])
    lx=int(.66*left+right*.34);rx=int(.34*left+.66*right)
    ytop=ytopbody=centre=-1.
    if right-left>=2.3 and rx>lx:
        top=np.flatnonzero(p[100:539,4*lx:4*rx].mean(axis=1)>168)
        if len(top):ytop=(top[0]+100)*.25
    if right-left>=32:
        top=p[735:1070,4*lx:4*rx].astype(float)
        k=np.flatnonzero(np.quantile(top,.14,axis=1)<169)
        if len(k):
            ytopbody=(735+k[0])*.25
            cols=np.flatnonzero(top[min(k[0]+34,333)]<185)
            if len(cols):centre=np.median(cols)*.25+lx
        # Column averages cut through the body. The feet below it are inspected separately.
    area=p[859:1079,523:571].mean()
    return left,right,right-left,peak,ytop,ytopbody,centre,area,p[530:1175,264:322].mean(),p[575:1175,744:810].mean(),p[1639:1792,374:701].mean()

def scan(path,name):
    cap=cv.VideoCapture(str(path));cap.set(cv.CAP_PROP_POS_FRAMES,limits(36)[0])
    rows=[]
    for i in range(120):
        ok,im=cap.read()
        assert ok
        rows.append([i+1]+list(measure(im)))
    cap.release()
    dst=ROOT/'qa/aperture';dst.mkdir(exist_ok=True,parents=True)
    np.savetxt(dst/f'{name}.csv',rows,delimiter=',',fmt='%.3f',
       header='frame,lit_left,lit_right,lit_width,peak,lintel,hairline,head_x,body,left_panel,right_panel,floor')
    return np.array(rows)

if __name__=='__main__':
    if len(sys.argv)==1:
        src=scan(MASTER,'original')
        print('f left right width peak lintel head x body leftPanel rightPanel floor')
        for j in [*range(0,52,8),*range(52,111,5),111,115,119]:print(*src[j].round(1))
    elif sys.argv[1]=='final':
        from reel import MOVIES
        a=np.loadtxt(ROOT/'qa/aperture/original.csv',delimiter=',')
        b=scan(next(MOVIES.glob('Hai-no-Machi_3DCG_v01.mp4')),'3dcg')
        for k in (0,46,83,102,110):
            print(k+1,*b[k].round(1))
        print('Mean and worst absolute aperture error at 270w',abs(a[:,3]-b[:,3]).mean(),abs(a[:,3]-b[:,3]).max())
    else:
        src=np.loadtxt(ROOT/'qa/aperture/original.csv',delimiter=',')
        for p in sorted((DAILY/sys.argv[1]/'36').glob('*.png')):
            k=int(p.stem);x=np.array(measure(cv.imread(str(p))))
            print(k,*x.round(1),'/ delta',*(x-src[k-1,1:]).round(1))
