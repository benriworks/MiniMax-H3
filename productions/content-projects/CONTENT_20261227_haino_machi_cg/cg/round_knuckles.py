"""Remove short-wavelength surface buckling without lifting the gripping pads."""
from rubber_grip import *

def trim(name,new,sigma,blade,time,boost=0.,raise_hand=0.,reserve=0.):
    src=CAST/f'glove_{name}.npz'
    dst=CAST/f'glove_{new}.npz'
    assert new.isalnum() and not dst.exists()
    a=np.load(CAST/'controller_chemE.npz')
    src_info=dict(np.load(src))
    pose=np.load(CAST/'controller_pose_lift2.npz')
    assert not bool(src_info['test']) and str(src_info['pose'])==sha(CAST/'controller_pose_lift2.npz')
    v=src_info['hand'].astype('d')
    v=a['hand']+gaussian_filter1d(v-a['hand'],time,axis=0,mode='nearest')
    f=a['frames'];M=np.linalg.inv(f[:,0])@f[:,1]
    r=world(M,v)*1000.
    tags=a['zone'];t=np.arange(1,121)
    for k in range(4):
        ids=np.flatnonzero(tags==k)
        p=r[:,ids].reshape(len(v),-1,12,3)
        h=np.arange(p.shape[1])[None,:,None,None]
        crease=cyc(h,1.,6.)*cyc(h,20.,14.)*cyc(t,43,55)[:,None,None,None]
        pad=cyc(h,14.,24.)*cyc(h,37.,33.)*cyc(t,52,62)[:,None,None,None]
        p+=crease*(gaussian_filter1d(p,sigma,axis=1,mode='nearest')-p)
        p+=pad*(gaussian_filter1d(p,blade,axis=1,mode='nearest')-p)
        r[:,ids]=p.reshape(len(v),-1,3)
    B=a['table']@pose['matrix'];I=np.linalg.inv(B)
    if boost:
        # Keep the outer edge round after Catmull-Clark subdivision.
        for j in range(4):
            ids=np.flatnonzero(tags==j)
            x=r[:,ids]
            edge=cyc(-x[:,:,0],34.,39.)*cyc(x[:,:,0],-61.,-43.)*cyc(-x[:,:,2],5.,13.)*cyc(x[:,:,2],-27.,-17.)
            x[:,:,0]-=boost*edge*cyc(t,78,86)[:,None]
            x[:,:,2]-=boost*.726*edge*cyc(t,78,86)[:,None]
            # Compress the pad slightly against the wall of the enclosure.
            before=cyc(t,54,65)*cyc(t,87,78)
            inward=cyc(x[:,:,0],-60.,-49.)*cyc(-x[:,:,0],31.,39.)*cyc(x[:,:,2],-13.,-4.)*cyc(x[:,:,2],24.,12.)
            x[:,:,0]+=inward*before[:,None]*[1.414,1.089,.837,.817][j]
            r[:,ids]=x
        r[:,tags==4,0]+=(.373+reserve*.972)*cyc(t,63.,90.)[:,None]
        if reserve:
            # Compensation for the limit surface as it rounds the sharp
            # edge of the case while the pads are being folded underneath.
            use=cyc(t,81.,89.)*cyc(t,99.,93.)
            for j in [0,1,2,3]:
                v0=r[:,tags==j]
                band=cyc(-v0[:,:,0],28.,38.)*cyc(v0[:,:,0],-54.,-42.)*cyc(-v0[:,:,2],4.,13.)*cyc(v0[:,:,2],-26.,-15.)
                extra=band*use[:,None]*reserve
                v0[:,:,0]-=extra
                v0[:,:,2]-=extra*.84
                r[:,tags==j]=v0
    for _ in range(3):
        block(r,[-.17,0.,1.],[38.705,67.5,15.5],.674)
        block(r,[0,0,-14.],[36.,63.,3.],.623)
        block(r,[0,-22.,17.],[33.5,36.,2.],.696)
        block(r,[0,-27.,21.],[21.,21.,2.],.879)
        capsule(r)
        table=world(B,r*.001)*1000
        block(table,[0.,0.,0.],a['size']*1000.,.576)
        r=world(I,table*.001)*1000
    v=world(np.linalg.inv(M),r*.001)
    if raise_hand:
        offset=arch(t)*.001*raise_hand
        v-=np.einsum('fij,fj->fi',np.linalg.inv(M)[:,:3,:3],offset)[:,None,:]
        src_info['wrist_change']=offset
    print('Glove pass',new,'displacement p99',np.percentile(np.linalg.norm(v-src_info['hand'],axis=-1),99)*1000.)
    src_info.update(hand=np.float32(v),version=new,previous=sha(src),smoothing=[sigma,blade,time,boost,raise_hand,reserve])
    np.savez_compressed(dst,**src_info)
if __name__=='__main__':trim(sys.argv[1],sys.argv[2],*map(float,sys.argv[3:]))
