"""Track rigid features around the door or glove compartment, never the moving hand."""
from pathlib import Path
import cv2 as cv
import numpy as np
import sys,json
from scipy.ndimage import gaussian_filter1d
cv.setNumThreads(3)
base=Path(sys.argv[1])
# Coordinates in a reduced 320x180 raster. Locks and edges stay fixed to the vehicle.
ranges={'door':(64,112,77,[(0,0,320,44),(0,44,89,180),(174,22,319,85)]),
        'box':(161,225,176,[(0,0,320,42),(0,40,87,148),(201,40,319,162)]),
        'back':(120,307,142,[(0,0,320,52),(0,52,78,172),(193,45,319,159)])}
def measure(name,begin,end,ref,areas):
    cap=cv.VideoCapture(str(base/'Cache/v001'/(name+'.avi')))
    cap.set(1,begin)
    mask=np.zeros((360,640),np.uint8)
    for x,y,r,b in areas:mask[y*2:b*2,x*2:r*2]=255
    M=np.eye(3); all_m=[];scores=[]
    last=None
    for j in range(begin,end+1):
        ok,im=cap.read();assert ok
        g=cv.cvtColor(cv.resize(im,(640,360)),cv.COLOR_BGR2GRAY)
        if last is not None:
            feat=cv.goodFeaturesToTrack(last,340,.006,8,mask=mask)
            nxt,good,err=cv.calcOpticalFlowPyrLK(last,g,feat,None,winSize=(21,21),maxLevel=3)
            take=(good.ravel()!=0)&(err.ravel()<34)
            T,use=cv.estimateAffinePartial2D(feat[take],nxt[take],ransacReprojThreshold=2.7,maxIters=750)
            if T is None or use.sum()<6:
                T=np.eye(3)[:2];scores.append(0)
            else:scores.append(int(use.sum()))
            M=np.vstack((T,[0,0,1]))@M
        all_m.append(M.copy());last=g
    cap.release()
    relative=np.array(all_m)@np.linalg.inv(all_m[ref-begin])
    relative[:,:2,2]*=.5
    # Keep the slow intentional reframing. Compensate frame-to-frame translation and roll.
    trajectory=gaussian_filter1d(relative,sigma=7,axis=0,mode='nearest')
    fix=relative@np.linalg.inv(trajectory)
    mid=np.array([160,90,1])
    before=(relative@mid)[:,:2]
    delta=(fix@mid)[:,:2]-mid[:2]
    print(name,'inliers',min(scores),'movement',np.round(np.ptp(before,axis=0),1),'max correction',np.round(np.max(abs(delta),axis=0),2))
    return dict(first=begin,transforms=np.round(fix,7).tolist(),inliers=scores)
out=base/'Cache/v004'/'tracks.json'
assert not out.exists()
data={n:measure(n,*p) for n,p in ranges.items()}
with out.open('x') as fp:json.dump(data,fp)
