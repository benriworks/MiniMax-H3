"""Two-hand pose at the rooftop. Fit the visible ends of the half-gloves
to the actor's motion with a soft non-intersection constraint in camera space."""
from reconstruction import *
from scipy.optimize import least_squares
from scipy.spatial.distance import cdist
def read(n):
    file=next(OUT.glob(f'cloth_{n:02d}_*.npz'))
    d=dict(np.load(file))
    d['measure']=np.load(OUT/f'wardrobe_{n:02d}.npz')['measured']
    b=d['bones']
    s=b[:,:,:,0]
    m=s@b[:,:,:,1]
    z=m@b[:,:,:,2]
    length=np.array([.075,.083,.078,.063,.078])
    tip=z[:,:,:,:3,3]-z[:,:,:,:3,1]*(length*[.326,.326,.326,.326,.376])[None,None,:,None]
    poses=np.stack([s[:,:,:,:3,3],m[:,:,:,:3,3],z[:,:,:,:3,3],tip],axis=3)
    return d,poses
def fit():
    d,poses=read(7)
    goals=d['measure'][:,3:6]
    view=d['camera'][:,None]@d['hands']
    contour=d['film']
    N=len(view)
    # Finger segments in the neutral wrist coordinate system.
    unit=np.array([.011,.0096,.0092,.0086,.0122])
    knuckles=np.stack([*np.moveaxis(poses,3,0)[:3],.29*poses[:,:,:,2]+.71*poses[:,:,:,3]],3)
    balls=np.concatenate([knuckles,.5*(knuckles[:,:,:,1:]+knuckles[:,:,:,:-1])],3)
    rad=(unit[:,None]*[1.,.965,.817,.657,1.01,.87,.81]).ravel()
    rad1=rad[:,None]+rad[None,:]
    def form(f,x):
        # Translation in screen units and camera depth. Local rotation is
        # expressed in the unscaled coordinate system of each individual wrist.
        g=view[f].copy()
        y=x.reshape(2,6)
        z=contour[f]
        for j in range(2):
            p=g[j,:3,3].copy()
            g[j,:3,:3]=R.from_rotvec(y[j,:3]).as_matrix()@g[j,:3,:3]
            g[j,2,3]+=y[j,5]*.1
            g[j,:2,3]=(p[:2]/p[2]+y[j,3:5]*100/z[2:])*g[j,2,3]
        return g
    def report(f,x,pr=False):
        g=form(f,x)
        p=apply(g,poses[f].reshape(2,-1,3)).reshape(2,5,4,3)
        c=apply(g,balls[f].reshape(2,-1,3))
        l=contour[f]
        def image(p):return l[:2]+l[2:]*p[...,:2]/p[...,2:]
        pix=image(p)
        wrist=image(g[:,:3,3])
        target=goals[f]
        # Wrist, knuckle, finger and cuff observations in the 405-pixel gate.
        q0=target[2]
        q1=target[1]
        delta=cdist(*c)-rad1
        if pr:
            print('f',f+1,'wrist',wrist.round(1).ravel(),'gap',delta.min().round(4),'finger tips',pix[:,:,-1].round().astype(int).ravel(),'dorsal',g[:,:3,2].round(2).ravel(),flush=True)
        errors=[
            (wrist[0]-target[0]-[7.,27.])*.061,
            (wrist[1]-q1-[-89.,3.])*.057,
            (pix[0,0,3]-q0)*.082,
            (pix[1,0,2]-q1)*.127,
            (pix[1,0,3]-q1-[10.,18.])*.071,
            (pix[0,0,0]-q0-[5.,33.])*.06,
            (pix[0,1,0]-q0-[19.,42.])*.058,
            (pix[0,4,3]-q0-[-3.,6.])*.045,
            (pix[1,4,3]-q0)*.051,
            (pix[1,2,1]-q1-[-28.,8.])*.043,
            (g[0,:3,2]-[.04,-.492,-.87])*2.78,
            (g[1,:3,2]-[.163,-.964,-.204])*1.89,
            x.reshape(2,6)*np.array([1.25,1.37,.977,1.2,1.4,1.26]),
            (np.minimum(delta-.0026,0.)*510.),
            np.array([np.maximum(0,delta.min()-.006)*64.])
        ]
        return np.concatenate([v.ravel() for v in errors])
    x0=np.array([.0,.0,.453,-.138,-.243,-.186,0.,0.,-.449,-.05,-.047,0.])
    res=least_squares(lambda x:report(0,x),x0,method='lm',max_nfev=94)
    x=res.x
    print(res.cost,x.round(4),flush=True)
    matrices=[]
    for f in range(N):
        p=form(f,x)
        if f in (0,45,80,119):report(f,x,True)
        matrices.append(np.linalg.inv(d['camera'][f])@p)
    np.savez_compressed(OUT/'gesture_07.npz',hands=matrices,offset=x,sha=d['sha'])
if __name__=='__main__':fit()
