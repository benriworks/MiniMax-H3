"""Measure the over-shoulder edge and the backlit exit at native plate size.

Track silhouette order on the image itself. A back-facing performer in
silhouette is a common left/right failure mode for a general pose detector.
Only measured intervals inside the open doorway are used for the fit.
"""
from config import *
import cv2 as cv,numpy as np
from scipy.ndimage import gaussian_filter1d,median_filter
import sys
cv.setNumThreads(3)
BASE={5:'r49g',36:'r43h'}
DATA=CACHE/'cast'
Y5=np.array([667,706,755,812,894,951,993,1021,1049,1070,1092,1112,1137,1162,1190,1218,1251,1281,1327,1370,1412])
# locations of the upper arm, elbow and hanging hand are sampled independently
Y36=np.array([.046,.086,.112,.138,.166,.191,.208,.237,.27,.298,.328,.36,.397,.411,.439,.47,.493,.511,.529,.543,.558,.571,.59,.633,.66,.68,.697])
def borders(a,rows):
    m=a[np.clip(np.rint(rows[:,None]+np.arange(-3,4)).astype(int),0,a.shape[0]-1)]>0
    pair=np.stack([np.argmax(m,axis=2),a.shape[1]-1-np.argmax(m[:,:,::-1],axis=2)],2).astype(float)
    pair[~m.any(2)]=np.nan
    return np.median(pair,axis=1)
def front(im):
    p=cv.cvtColor(im[550:,:572],cv.COLOR_BGR2GRAY)
    p=cv.GaussianBlur(p,(9,9),3)
    y=np.arange(len(p))+550
    line=np.interp(y,[939,994,1075,1110,1283,1334,1609,1648,1906],[43,35,26,50,65,72,58,36,30])
    mask=(p<line[:,None]).astype('uint8')
    mask=cv.morphologyEx(mask,cv.MORPH_OPEN,cv.getStructuringElement(cv.MORPH_ELLIPSE,(19,19)))
    mask[884:]=0
    labels=cv.connectedComponents(mask)[1]
    mask=((labels==labels[404,37])|(labels==labels[740,139])).astype('uint8')
    top=np.where(mask[:,:100]>0)[0].min()+550
    flat=mask.max(axis=0)
    x=borders(mask,Y5-550)[:,1]
    x[x>=563]=np.nan
    return [top,flat.sum()],x
def final(im,t):
    p=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
    q=cv.GaussianBlur(p[777:1417,376:724],(5,5),1.3)
    level=175+np.interp(t,[19,33,52,64,71],[0,15,43,49,60])
    mask=cv.threshold(q,level,255,cv.THRESH_BINARY_INV)[1]
    mask=cv.morphologyEx(mask,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5)))
    labels=cv.connectedComponents(mask)[1]
    core=labels[349,173]
    assert core!=0
    mask=(labels==core).astype('uint8')
    top=np.where(mask[:,:]>0)[0].min()
    h=top+777
    # Use a smooth virtual arc for the floor. A lifted heel cannot change
    # the sampling interval along the trunk.
    bot=1613.-t*1.19+t*t*.00308
    heights=(bot-h)*Y36+top
    edges=borders(mask,heights)+376
    bad=(edges[:,0]<379)|(edges[:,1]>721)
    edges[bad]=np.nan
    return [h,bot],edges
def fit(n,tag):
    data=np.load(DATA/f'joints_{n:02d}_{BASE[n]}.npz')
    cap=cv.VideoCapture(str(MASTER))
    cap.set(1,limits(n)[0])
    count=120 if n==5 else 64
    records={}
    for typ in ('reference',tag):
        metrics=[]
        for f in range(1,count+1):
            if typ=='reference':ok,im=cap.read();assert ok
            else:im=cv.imread(str(FRAMES/tag/f'{n:02d}/{f:04d}.png'))
            a,x=front(im) if n==5 else final(im,f)
            metrics.append(np.r_[a,x.ravel()])
        m=np.asarray(metrics)
        records[typ]=m
    cap.release()
    base=records['reference']
    prev=records[tag]
    delta=base-prev
    print('Source',n,base.shape,'found',np.isfinite(base).mean().round(4),flush=True)
    if n==5:
        for y,b,c in zip(np.r_[-1,0,Y5],base.T,prev.T):
            print(int(y),np.array([np.nanmedian(p[i:j]) for i,j in ((0,57),(80,87),(101,116)) for p in (b,c)]).round(1))
    else:
        for i,y in enumerate(Y36):
            p=2+i*2
            q=np.column_stack([base[:,p+1]-base[:,p],prev[:,p+1]-prev[:,p],delta[:,p:p+2]])
            print(round(y,3),np.nanmedian(q[:40],axis=0).round(2),np.nanmedian(q[41:],axis=0).round(2))
    out=DATA/f'back_r2_{n:02d}_{tag}.npz'
    if out.exists():raise FileExistsError(out)
    np.savez_compressed(out,ref=base,previous=prev,delta=delta,uid=data['uid'],source_tag=tag,y=Y5 if n==5 else Y36)
if __name__=='__main__':
    for token in sys.argv[1:]:
        shot,*tag=token.split(':')
        n=int(shot)
        fit(n,tag[0] if tag else BASE[n])
