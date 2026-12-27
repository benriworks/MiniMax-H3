"""Measure the exposed fingertips of the black half-gloves and the two shoes
in the first-person landing. Coordinates in original 1080 x 1920 frames.
"""
from cv_vigil import *
from scipy.optimize import linear_sum_assignment
from scipy.signal import medfilt

def meta():
    shots=[np.load(OUT/f'cloth_{n:02d}_r46e.npz') for n in (2,3)]
    def pair(name):return np.concatenate([row[name] for row in shots])
    F=pair('film')/.375
    cam=pair('camera')
    wr=pair('hands')
    bones=pair('bones')
    return F,cam,wr,bones,pair('root'),np.array([d['sha'] for d in shots])

def image_points(F,cam,wr,bones):
    lens=np.array([.075,.083,.078,.063,.078])
    m=wr[:,:,None]@bones[:,:,:,0]@bones[:,:,:,1]@bones[:,:,:,2]
    z=lens*np.array([.249]*4+[.29])
    end=m[...,:3,3]-m[...,:3,1]*(z*.984)[None,None,:,None]
    uv=view(cam[:,None,None],F[:,None,None],end)
    palm=view(cam[:,None],F[:,None],wr[:,:,:3,3])
    joints=view(cam[:,None,None],F[:,None,None],m[...,:3,3])
    return end,uv,palm,joints

def segment(bgr):
    # Warm skin protrudes from cool gloves and asphalt. Separate components
    # only when a gap can be seen. Do not invent digits in the motion blur.
    t=cv.cvtColor(bgr,cv.COLOR_BGR2YCrCb)
    m=cv.inRange(t,np.array([40,134,68]),np.array([251,176,153]))
    m=cv.morphologyEx(m,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5)))
    m=cv.morphologyEx(m,cv.MORPH_OPEN,cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5)))
    contours,hierarchy=cv.findContours(m,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_NONE)
    blobs=[]
    for c in contours:
        x,y,w,h=cv.boundingRect(c)
        area=cv.contourArea(c)
        if not (42<area<6250 and 8<h<113 and 5<w<125):continue
        if y+h>=len(bgr)-2 or x<1 or x+w>=len(bgr[0])-1:continue
        L=cv.moments(c)
        centre=np.array([L['m10'],L['m01']])/L['m00']
        a=c[:,0].astype(np.float64)
        axis=np.array([0.,-1.])
        if h>w*.87:
            eig,vec=np.linalg.eigh(np.cov(a.T))
            axis=vec[:,1]
            if axis[1]>.0:axis=-axis
            if abs(axis[0])>.733:axis=np.array([0.,-1.])
        dv=(a-centre)@axis
        tag=np.median(a[dv>=np.quantile(dv,.861)],axis=0)
        # The projected nail centre is a little proximal to the leading edge.
        tip=.71*tag+.29*centre
        blobs.append(np.r_[tip,centre,w,h,area,axis])
    return np.asarray(blobs).reshape(-1,9)

def measure():
    F,cam,wr,bones,root,uids=meta()
    end,uv,palm,joints=image_points(F,cam,wr,bones)
    output=np.full((240,2,5,9),np.nan)
    aggregates=np.full((240,2,4),np.nan)
    cap=cv.VideoCapture(str(MASTER))
    cap.set(1,limits(2)[0])
    for i in range(240):
        ok,im=cap.read()
        if not ok:raise IOError(i)
        top=642 if i<50 else 890
        pts=segment(im[top:])
        pts[:,[1,3]]+=top
        for j in range(2):
            group=pts[(pts[:,0]>540)==(j==0)]
            if not len(group):continue
            reference=uv[i,j]
            limit=218 if i<51 else 272
            good=norm(group[:,None,:2]-reference[None]).min(1)<limit
            group=group[good]
            if not len(group):continue
            if i<47:
                near=group[(np.abs(group[:,1]-reference.mean(0)[1])<152)&(group[:,6]>145)]
                if len(near):
                    aggregates[i,j]=np.r_[np.average(near[:,2:4],weights=near[:,6],axis=0),
                                                    np.ptp(near[:,0]),len(near)]
                continue
            if len(group)>5:
                idx=np.argsort(norm(group[:,None,:2]-reference[None]).min(1))
                group=group[idx[:5]]
            if 5==len(group):
                # Centroid order stays consistent when the thumb is depressed.
                order=np.argsort(group[:,2])
                if not j:order=order[::-1]
                order=order[[3,2,1,0,4]]
                pred=group[order]
                delta=pred[:,:2]-reference
                if norm(delta-np.median(delta,0)).max()>83:continue
                output[i,j]=pred
            else:
                if i<51 or i>222:continue
                recent=output[max(48,i-5):i,j,:,:2]-uv[max(48,i-5):i,j]
                valid=recent[np.isfinite(recent[:,:,0])]
                if not len(valid):continue
                delta=np.median(valid,axis=0)
                cost=norm(group[:,None,:2]-reference[None]-delta)
                rows,cols=linear_sum_assignment(cost)
                for b,n in zip(rows,cols):
                    if cost[b,n]<31:output[i,j,n]=group[b]
    cap.release()
    for i in range(2):
        good=np.isfinite(output[:,i,:,0])
        print('complete',i,good.all(1).sum(),'per digit',good.sum(0),'total',good.sum())
        for l,r in [(51,59),(61,136),(137,174),(175,192),(193,223)]:
            delta=(output[l-1:r,i,:,:2]-uv[l-1:r,i])
            print(l,r,np.rint(np.nanmedian(delta,axis=0)).astype(int).ravel(),np.round(np.nanpercentile(norm(delta),[50,95]),2))
    path=OUT/'floor_pov.npz'
    assert not path.exists()
    np.savez_compressed(path,track=output,air=aggregates,uids=uids,initial=uv,
                        joints=joints,world=end,wrists=palm)
if __name__=='__main__':measure()
