"""C18. Track the front rank in the clear, bridge the runner occlusion separately."""
from race_track import *
import cv2 as cv
# Frame, midpoint between eye sockets and head roll, read on the street plate.
key=[
[(1,76.5,324,-7),(12,62,329,-18),(24,52,325,-21),(36,73,325,-6),(49,52,334,-21),
 (60,50,326,-17),(69,68,327,-8),(80,56,327,-5),(91,31,327,-19),(101,47,323,-11),(111,47,323,-7),(120,23,326,-15)],
[(1,157,312,-17),(12,148,321,-23),(24,139,313,-26),(36,155,320,-12),(49,154,313,-11),
 (60,138,315,-24),(69,135,312,-23),(80,151,313,-8),(91,144,310,-3),(101,128,309,-20),(111,132,310,-21),(120,143,301,-9)],
[(1,287.5,316,25),(12,281,321,20),(24,264,315,7),(36,279,321,13),(49,283,314,21),
 (60,266,316,9),(69,271,315,11),(80,299,317,26),(91,296,316,26),(101,273,314,7),(111,282,313,17),(120,305,311,24)],
[(1,333,326,-11),(12,352,331,-4),(24,359,326,0),(36,342,328,-15),(49,352,324,-9),
 (60,368,321,0),(69,352,327,-7),(80,355,326,-11),(91,380,323,-4),(101,364,326,-8),(111,355,323,-9),(120,378,326,-2)]]
def track():
    init=np.array([k[0][1:3] for k in key],dtype='f')
    path=ROOT/'qa/parapet/street18.npz'
    if path.exists():track=np.load(path)['xy']
    else:
        v=cv.VideoCapture(str(MASTER));v.set(1,limits(18)[0]);rows=[]
        ref=np.stack([curve(m)[:,:2] for m in key],axis=1)
        x=init*8/3
        for i in range(120):
            ok,im=v.read();assert ok
            g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
            if i:
                x,st,err=cv.calcOpticalFlowPyrLK(prev,g,x,None,winSize=(41,41),maxLevel=3,
                    criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,33,.003))
                for j in range(4):
                    if not st[j] or np.linalg.norm(x[j]*.375-ref[i,j])>15 or (j>0 and 22-j*3<i<37+j*8):
                        x[j]=ref[i,j]*8/3
            rows.append(x*.375);prev=g
        v.release();track=np.array(rows)
        np.savez(path,xy=track)
    out=[]
    for j,keys in enumerate(key):
        ref=curve(keys);idx=np.asarray(keys)[:,0].astype(int)-1
        corr=PC(idx,track[idx,j]-ref[idx,:2])(np.arange(120))
        xy=gaussian_filter1d(track[:,j]-corr,1.34,axis=0)
        ret=1.-ease(F,21-j*3,25-j*3)*ease(F,42+j*8,36+j*8) if j else F**0
        ref[:,:2]+=(xy-ref[:,:2])*ret[:,None]
        out.append(ref.round(5).tolist())
        print(j,'velocity max',np.round(np.linalg.norm(np.diff(ref,axis=0)[:,:2],axis=1).max(),2))
    jput(SOURCE/'stragglers.json',dict(marks=out,camera=CAM.tolist(),focal=FL))
if __name__=='__main__':track()
