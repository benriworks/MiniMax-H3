"""Track the hand below Nagi's free sleeve in the shopping arcade.

The original animated character is a guide. Keep the silhouette target
separate from the wrist joint and constrain the thumb against the jeans.
"""
from reel import *
import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d as blur,maximum_filter1d
from scipy.spatial.transform import Rotation
D=CACHE/'cast'

def measure():
    pose=np.load(ROOT/'qa'/'parapet'/'pose13.npz')['screen']
    prior=pose[:,[15,17,19,21],:2].mean(axis=1)/.375
    cap=cv.VideoCapture(str(MASTER))
    cap.set(cv.CAP_PROP_POS_FRAMES,CUTS[13].start)
    rows=[]
    for frame,c in enumerate(prior):
        ok,bgr=cap.read()
        assert ok
        u,v=np.rint(c-[95,110]).astype(int)
        crop=bgr[v:v+220,u:u+190]
        hsv=cv.cvtColor(cv.GaussianBlur(crop,(5,5),1.09),cv.COLOR_BGR2YCrCb)
        l,r,b=hsv.transpose(2,0,1)
        select=((l>39)&(r>134)&(b<130)&(b>90))
        mask=cv.morphologyEx(select.astype('uint8'),cv.MORPH_CLOSE,np.ones((4,4),'uint8'))
        k,cc,stats,means=cv.connectedComponentsWithStats(mask,connectivity=8)
        obs=[]
        for j,(x,y,w,h,n) in enumerate(stats[1:],1):
            if not (300<n<5400 and 17<w<93 and 42<h<106):continue
            score=np.linalg.norm(means[j]-[95,110])+abs(n-1670)*.0046+abs(h-68)*.37
            p,q=np.where(cc==j)
            x0,x1=np.percentile(q,[1,99])+u
            y0,y1=np.percentile(p,[1,99])+v
            # The top of the visible skin at the cuff is the tracking feature.
            xu=u+np.median(q[p<y0-v+14])
            obs.append((score,xu,y0,x0,y0,x1,y1,n))
        rows.append(min(obs) if obs else [np.inf,*([np.nan]*7)])
    cap.release()
    a=np.array(rows)
    good=a[:,0]<54.
    print('Visible cuffs',good.sum(),'omitted',np.flatnonzero(~good)+1)
    x=np.stack([np.interp(np.arange(120),np.flatnonzero(good),v[good]) for v in a[:,1:7].T],axis=1)
    top=blur(x*0.375,1.37,axis=0)
    print('Wrist and outline in pixels',np.round(top[::12],1))
    target=D/'free_13.npz'
    if target.exists():
        assert np.allclose(np.load(target)['top'],top)
    else:
        assert good.sum()>100
        np.savez_compressed(target,top=top,observed=good,raw=a,cv=cv.__version__,source=sha(MASTER))

if __name__=='__main__' and 'observe' in sys.argv:measure()

def smooth(x,a,b):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def solve(tag,turn=39.,roll=-6.,closer=.055):
    data=np.load(D/'swing_13_bag9.npz')
    cloth=np.load(D/'cloth_13_r55e.npz')
    fabric=np.load(D/'cloth_take13_bag9.npz')
    target=np.load(D/'free_13.npz')['top']
    assert data['hash']==fabric['sha']
    old=data['pose'];rot=old[:,:3,:3];pos=old[:,:3,3]
    T=cloth['camera']@cloth['body']
    film=cloth['film'];inv=np.linalg.inv(T)
    def project(p):
        q=np.einsum('fij,f...j->f...i',T[:,:3,:3],p)
        q=q+T[:,None,:3,3]
        return q[:,:,:2]/q[:,:,2:]*film[:,None,2:]+film[:,None,:2]
    def deproject(u,d):
        v=np.column_stack([(u-film[:,:2])/film[:,2:],np.ones(len(u))])
        dir=np.einsum('fij,fj->fi',inv[:,:3,:3],v)
        loc=inv[:,:3,3]
        return loc+dir*((d-loc[:,1])/dir[:,1])[:,None]
    # Let the back of her hand face the viewer at the crest of the step.
    t=np.linspace(0.,1.,len(old))
    phase=np.sin(6*np.pi*t+.41)
    newrot=Rotation.from_euler('zy',np.c_[turn+phase*3.4,roll-1.7*phase],degrees=True).as_matrix()@rot
    local=data['arm'];skin=local@newrot.transpose(0,2,1)
    origin=pos.copy()
    # The projected cuff edge is below the pivot, usually by 9 to 18 mm.
    proposal=deproject(target[:,:2],np.clip(pos[:,1]-closer,-.209,-.047))
    proposal-=np.array([.001,-.006,-.015])
    proposal[:,2]=np.clip(proposal[:,2],-.161,-.078)
    # An elliptical lower bound on the distance of the wrist to the hip
    # constrains the shirt and the free sleeve. Choose an earlier swing
    # rather than displacing the arm sideways past the desired silhouette.
    w=proposal.copy()
    radius=.217*np.sqrt(np.maximum(.0,1.-(w[:,1]/.202)**2))
    w[:,0]=np.maximum(w[:,0],radius+.006)
    w[:,0]=np.maximum(w[:,0],.172)
    limit=np.sqrt(np.maximum(0,1.-((w[:,0]-.007)/.225)**2))
    w[:,1]=np.minimum(w[:,1],-.203*limit)
    # Find the envelope of the outward facing half of the jeans. For a
    # fixed Y/Z grid, move the hand to the outside of any occupied cell.
    from scipy.ndimage import maximum_filter
    correction=[]
    for r,h,leg in zip(w,skin,data['pants']):
        valid=(leg[:,2]>-.44)&(leg[:,0]>.02)
        x,y,z=leg[valid].T
        grid=np.full((185,185),-.5,dtype=float)
        def iy(y):return np.clip(np.rint(92.+y*375),0,184).astype(int)
        def iz(z):return np.clip(np.rint(154.+z*375),0,184).astype(int)
        np.maximum.at(grid,(iy(y),iz(z)),x)
        grid=maximum_filter(grid,size=(18,19),mode='constant',cval=-.5)
        x,y,z=(h+r).T
        correction.append(max(0.,np.max(grid[iy(y),iz(z)]-x)+.0056))
    w[:,0]+=blur(maximum_filter1d(correction,size=4),1.3)
    w=blur(w,.917,axis=0)
    Q=old.copy()
    Q[:,:3,:3]=newrot;Q[:,:3,3]=w
    def compare(q):
        v=project(local@q[:,:3,:3].transpose(0,2,1)+q[:,None,:3,3])
        box=np.c_[v.min(1),v.max(1)]
        a=project(q[:,None,:3,3]+[[.001,-.006,-.015]])[:,0]
        delta=np.linalg.norm(target[:,:2]-a,axis=1)
        print('Cuff anchor offset median,p95,max',np.percentile(delta,[50,95,100]).round(3))
        print('Skin extents in pixels',np.percentile(box-target[:,2:],50,axis=0).round(2))
        return a
    print('Shifts mm',np.round(np.percentile((w-pos)*1e3,[0,50,100],axis=0),1))
    before=compare(old)
    after=compare(Q)
    dst=D/f'swing_13_{tag}.npz'
    if dst.exists():assert np.allclose(np.load(dst)['pose'],Q)
    else:np.savez_compressed(dst,pose=Q,shift=w-pos,rig=data['rig'],before=before,after=after,source=data['hash'])
if __name__=='__main__' and 'observe' not in sys.argv:solve(sys.argv[1],*map(float,sys.argv[2:]))
