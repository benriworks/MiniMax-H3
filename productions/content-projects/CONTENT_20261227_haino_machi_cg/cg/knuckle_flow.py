"""Extend C22 joint displacements to a smooth moving volume.

Each local solve sees the contact targets, phalanges, webbing, a few links
along the thumb and a ring of fixed points in the cuff. Integrate in short
increments to avoid flipping tight folds in the skin of the bent fingers.
"""
from cv_cradle import *
from scipy.spatial.distance import cdist

def load_take(src):
    d=dict(np.load(OUT/'cloth_22_r44j.npz'))
    q=dict(np.load(OUT/'controls_22_vfx14.npz'))
    h=dict(np.load(OUT/'cradle_pivot2.npz'))
    pose=d['camera'][:,None]@h['pose']
    pose[:,:,:3,3]*=1e3
    previous=np.stack([h[s] for s in 'RL'],1)*1000.
    tags=np.stack([q[s+'tags'] for s in 'RL'])
    take=dict(np.load(OUT/f'strain_{src}.npz'))
    return d,q,h,pose,previous,tags,take

def phi(p,q,r):
    return np.exp(-cdist(p,q,'sqeuclidean')/(2.*r*r))

def volume(src,dst,r=24.4,w=.068,count=4,amount=1.,extra=0.,buffer=0.,hook=0.):
    out=OUT/f'strain_{dst}.npz'
    if out.exists():raise FileExistsError(out)
    d,q,h,pose,previous,tags,take=load_take(src)
    goal=take['skin']*1000.
    skin=previous.copy()
    frames=np.arange(120)
    relax=ease(frames,110.,100.)
    for j in (0,1):
        rings=np.stack([np.where(tags[j]==k)[0].reshape(38,12) for k in range(4)])
        ix=np.where(tags[j]==4)[0].reshape(35,12)
        knots=[0,5,11,17,22,29,34,37]
        def pins(v):
            return v[:,j,rings[:,knots]].mean(-2).reshape(120,-1,3)
        current=pins(previous)
        move=amount*(pins(goal)-current)
        # Constraints along the inside of the opposing thumb. Leave enough
        # skin around the palm for a continuous deformation of the saddle.
        lock=previous[:,j,ix[[4,14,22,31,34]]].mean(-2)
        cuff=np.array([[0.,0.,0.],[25.,0.,0.],[-25.,0.,0.],[.0,-.2,17.],[0.,.0,-18.]])
        pad=np.concatenate([lock,np.broadcast_to(cuff,(120,len(cuff),3))],1)
        current=np.concatenate([current,pad],1)
        move=np.concatenate([move,np.zeros_like(pad)],1)
        if extra:
            # Additional pressure on the dorsal surface of the lifted hand.
            v=np.zeros_like(move)
            direction=np.array([1.,-.11,.01])*(1.-2.*j)
            v[:,:32]=np.tile(np.array([1.,.875,.707,.61,.42,.17,.08,0.]),4).reshape(1,32,1)*direction
            move+=extra*relax[:,None,None]*(v@pose[:,j+1,:3,:3])
        if j:
            v=np.zeros_like(move)
            # A thin glide plane for the near fingertips. The opposing
            # knuckles remain visible below them throughout the read.
            curve=np.array([0.,.28,.61,.83,.986,1.,1.,1.])
            v[:,:32,2]=-buffer*(.232+.768*relax[:,None])*np.outer([.62,1.,1.,.91],curve).reshape(1,-1)
            slant=np.outer([.81,1.04,.93,.68],curve).reshape(1,-1)
            v[:,:32,0]=-hook*.733*slant
            v[:,:32,1]-=hook*relax[:,None]*slant
            v[:,:32,1]+=hook*(1.-relax[:,None])*np.outer([.81,-.01,.72,1.04],curve).reshape(1,-1)
            move+=v@pose[:,j+1,:3,:3]
        stiff=w*np.eye(current.shape[1])
        for i,points in enumerate(skin[:,j]):
            n=int(count)
            increment=move[i]/n
            for k in range(n):
                center=current[i]+k*increment
                kernel=phi(center,center,r)
                load=np.linalg.solve(kernel+stiff,increment)
                vector=phi(points,center,r)@load
                # The wrist and cuff maintain their exact surface.
                strength=ease(-previous[i,j,:,1],-1.,37.)
                points+=vector*strength[:,None]
    # The CPU solve is only a construction guide. Measure the actual
    # camera-space contacts a second time on saved and evaluated geometry.
    take['skin']=skin*.001
    take['volume']=sha(__file__)
    take['flow_base']=sha(OUT/f'strain_{src}.npz')
    take['flow']=[r,w,count,amount,extra,buffer,hook]
    np.savez_compressed(out,**take)
    print('VOLUME',dst,'delta to target',np.round(np.percentile(np.linalg.norm(skin-goal,axis=-1),[50,75,90,99,100]),2),flush=True)

if __name__=='__main__':volume(*sys.argv[1:3],*[float(v) for v in sys.argv[3:]])
