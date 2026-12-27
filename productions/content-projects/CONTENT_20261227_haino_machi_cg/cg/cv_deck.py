"""C02/03 landing: project the segmented glove tips onto the support plane.

Solve a single planted transform across the edit, then the partial release as
weight transfers to the knee. The deck and camera keep their original motion.
"""
from cv_fingertips import *
from cv_lean import glide
frames=np.arange(1,241)
def trans(m,p):
    return p@m[:,:3,:3].transpose(0,2,1)+m[:,None,:3,3]

def open_pair():
    F,cam,wr,bones,root,uids=meta()
    data=[np.load(OUT/f'landingV2_{n:02d}_r46e.npz') for n in (2,3)]
    for row,uid in zip(data,uids):assert row['uid']==uid
    pair=lambda name:np.concatenate([row[name] for row in data])
    track=np.load(OUT/'floor_pov.npz')
    assert np.array_equal(track['uids'],uids)
    return F,cam,wr,bones,root,uids,data,pair,track

def contact(z,work,label,weight):
    # Spread each load over the palmar face, retaining the nails. Give the
    # bevel, stitching and the roofing joints a small amount of clearance.
    f=frames
    actual=trans(z,work)
    t=ramp(f,49.,51.)*ramp(f,195.,192.)
    limits=np.stack([actual[:,label==j,2].min(1) for j in range(6)],1)
    near=.00215
    lift=near-limits[:,-1]
    z[:,2,3]+=t*lift
    for j in range(5):
        ring=np.flatnonzero(label==j)
        span=np.linspace(0.,1.,len(ring)//12)
        shift=np.repeat(ramp(span,.0,.396),12)
        for _ in range(3):
            w=work[:,ring]
            p=trans(z,w)
            extra=near-p[:,:,2].min(1)
            value=np.minimum(.025,np.maximum(-.019,extra))*t
            work[:,ring,:]+=value[:,None,None]*shift[None,:,None]*np.linalg.inv(z[:,:3,:3])[:,None,:,2]
    model=trans(z,work)
    b=model[:,:,2].min(1)
    z[:,2,3]+=np.maximum(.0,.00194-b)
    return z,work

def nails(positions,labels):
    p=[]
    for j in range(5):
        ids=np.flatnonzero(labels==j).reshape(-1,12)
        p.append(positions[:,ids[-7:-3].ravel()].mean(1))
    return np.stack(p,1)

def rotation(z,phi):
    a=z.copy()
    a[:,:3,:3]=Rot.from_euler('z',phi).as_matrix()@z[:,:3,:3]
    return a

def plane(F,camera,X,goal):
    # The camera is perspective. Intersect each target pixel's camera ray
    # with the plane parallel to the roof through its corresponding nail.
    d=(goal-F[:,None,:2])/F[:,None,2:]
    v=np.concatenate([d,np.ones_like(d[:,:,:1])],axis=2)
    B=np.linalg.inv(camera)
    src=B[:,None,:3,3]
    direction=v@B[:,:3,:3].transpose(0,2,1)
    pos=src+direction*(X[:,:,2:]-src[:,:,2:])/direction[:,:,2:]
    return pos

def fit_support(F,cam,z,nail,guide,side):
    base=trans(z,nail)
    target=plane(F,cam,base,guide)
    def choose(o,p):
        ok=np.isfinite(p[:,:,0])
        mask=(frames>60)&(frames<137)
        # Fit one rigid in-plane pose to the supporting fingers. RANSAC keeps
        # an occasional merged ring and pinky from pulling the wrist sideways.
        yes=ok&mask[:,None]
        mat,flag=cv.estimateAffinePartial2D(o[yes,:2],p[yes,:2],method=cv.RANSAC,
                                          ransacReprojThreshold=.048,confidence=.999)
        angle=np.arctan2(mat[1,0],mat[0,0])
        angle=np.clip(angle,-.096,.096)
        x=rotation(z,np.broadcast_to(angle,240).copy())
        move=p-trans(x,nail)
        static=np.nanmedian(move[mask],axis=(0,1))
        static[2]=0.
        locations=[(1,0.,0.),(42,0.,0.),(47,static[0]*.34,static[1]*.34)]
        for t in [51,136]:locations.append((t,*static[:2]))
        for t in [143,150,156,162,168,173,177,182,187,191]:
            subset=move[t-4:t+3,:,:2]
            valid=subset[np.isfinite(subset[:,:,0])]
            if len(valid):
                d=np.median(valid,axis=0)
                locations.append((t,np.clip(d[0],-.155,.274),np.clip(d[1],-.103,.103)))
        # After release the hand is no longer bound to a horizontal plane.
        locations+=[(199,.024,.012*side),(204,0.,0.),(240,0.,0.)]
        offset=glide(locations,frames)
        ang=angle*ramp(frames,43.,51.)*ramp(frames,204.,190.)
        return ang,offset
    ang,shift=choose(base,target)
    take=rotation(z,ang)
    take[:,:2,3]+=shift
    print('planted change',np.round(np.r_[shift[85]*1e3,np.rad2deg(ang[85])],2))
    return take

def airborne(F,cam,wr,v,label,track,j):
    # The fingers cut the sky in a close cluster before the palm opens.
    # Track the mean of that cluster instead of assigning hidden digits.
    sign=2*j-1
    rel=glide([[1,-16.,7.,.63],[14,-15.,7.,.82],[22,-13.,4.,1.],
                [31,-8.,1.,.84],[38,-3.,0.,.42],[47,0.,0.,0.]],frames)
    r=Rot.from_euler('xyz',np.c_[rel[:,0],rel[:,1]*sign,np.zeros(240)],degrees=True)
    z=wr.copy()
    z[:,:3,:3]=wr[:,:3,:3]@r.as_matrix()
    goal=track['air'][:,j,:2]
    n=nails(v,label)
    tips=trans(z,n)
    uv=view(cam[:,None],F[:,None],tips)
    bias=goal-.5*(uv[:,0]+uv[:,4])
    for k in range(2):
        keep=np.isfinite(bias[:,k])&(frames<34)
        b=np.interp(frames,frames[keep],bias[keep,k]).clip(-82.,82.)
        bias[:,k]=smooth(b,2.12,mode='nearest')*ramp(frames,34.,26.)
    avg=(cam[:,:3,:3]@tips[:,0,:,None])[:,2,0]+cam[:,2,3]
    offset=np.c_[bias,np.zeros(240)]*avg[:,None]/F[:,2:]
    z[:,:3,3]+=np.einsum('nij,nj->ni',cam[:,:3,:3].transpose(0,2,1),offset)
    return z

def release(F,cam,z,nail,guide):
    # The foreshortening changes as she stands up. Refit in the plane of
    # the camera, fading to the existing exit after the last visible hold.
    x=trans(z,nail)
    p=view(cam[:,None],F[:,None],x)
    key=[(191,.0,.0)]
    for f in [194,197,200,204,208,212,216,220,224,228,233]:
        err=(guide-p)[f-3:f+2]
        keep=err[np.isfinite(err[:,:,0])]
        if len(keep)>=4:
            d=np.median(keep,axis=0)
            key.append((f,*np.clip(d,-75.,75.)))
    key.append((240,0.,0.))
    shift=smooth(glide(key,frames),1.448,axis=0,mode='nearest')
    d=(cam[:,:3,:3]@z[:,:3,3,None])[:,2,0]+cam[:,2,3]
    off=np.c_[shift,np.zeros(240)]*d[:,None]/F[:,2:]
    z[:,:3,3]+=np.einsum('nij,nj->ni',cam[:,:3,:3].transpose(0,2,1),off)
    return z

def fit_hand(F,cam,z,v,label,track,j):
    goal=track['track'][:,j,:,:2]
    before=track['initial'][:,j]
    support=airborne(F,cam,z,v,label,track,j)
    support,v=contact(support,v,label,None)
    tip=nails(v,label)
    now=fit_support(F,cam,support,tip,goal,2*j-1)
    now=release(F,cam,now,tip,goal)
    model=trans(now,v)
    now[:,2,3]+=np.maximum(0.,.00194-model[:,:,2].min(1))
    result=view(cam[:,None],F[:,None],trans(now,tip))
    print('wrist travel / frame',np.round(norm(np.diff(now[51:190,:3,3],axis=0)).max()*1000,2))
    for l,r in [(51,60),(61,136),(137,174),(175,192),(193,223)]:
        error=lambda b:np.nanpercentile(norm(goal[l-1:r]-b[l-1:r]),[50,95]).round(1)
        print(l,r,error(before),'to',error(result))
    return now,v,result


def toe_track():
    cap=cv.VideoCapture(str(MASTER))
    cap.set(1,limits(2)[0])
    data=np.full((28,2,3),np.nan)
    for i in range(28):
        ok,im=cap.read()
        if not ok:raise IOError(i)
        g=cv.cvtColor(im[1000:],cv.COLOR_BGR2GRAY)
        m=cv.morphologyEx(np.uint8(g<16),cv.MORPH_CLOSE,np.ones((11,11),'uint8'))
        k,l,c,_=cv.connectedComponentsWithStats(m)
        for j,a in enumerate(c):
            if not (77000<a[4]<302000 and 440<a[3]):continue
            y,x=np.where(l==j)
            t=y.min()
            h=x[y<t+13]
            span=np.ptp(x[y<t+80])
            cx=np.median(h)
            if 42<span<129 and 306<cx<760:
                data[i,int(cx<540)]=cx,t+1000,span
    cap.release()
    return data

def shoes(F,cam,data,pair):
    now=pair('feet')
    track=toe_track()
    for j,name in enumerate('RL'):
        side=1-j*2
        foot=now[:,j]
        v=data[0]['sole'+name]
        keep=np.isfinite(track[:,j,0])
        width=np.nanmedian(track[:,j,2])
        print('toe',name,keep.sum(),'width',width)
        # Exposure of white foxing around the cloth increases the silhouette
        # width relative to the dark-core measurement of the upper.
        base=np.clip((width+29.)/128.,.758,.868)
        mul=glide([[1,base],[19,base+.029],[38,.919],[49,.946],[62,1.]],frames)[:,0]
        foot[:,:3,:3]*=mul[:,None,None]
        foot[:,:3,:3]=foot[:,:3,:3]@Rot.from_euler('z',-side*.096*ramp(frames,37.,16.)).as_matrix()
        old=[]
        for i in range(28):
            d=v@foot[i,:3,:3].T+foot[i,:3,3]
            xy=view(cam[i],F[i],d)
            closest=xy[:,1].min()
            cx=xy[xy[:,1]<closest+9.,0].mean()
            old.append([cx,closest])
        change=track[:,j,:2]-np.array(old)
        delta=np.stack([np.interp(frames,frames[:28][keep],change[keep,k]) for k in range(2)],axis=1)
        delta=smooth(delta,1.39,axis=0,mode='nearest')*ramp(frames,42.,26.)[:,None]
        delta[:,0]+=side*12.*ramp(frames,12.,31.)*ramp(frames,46.,38.)
        d=(cam[:,:3,:3]@foot[:,:3,3,None])[:,2,0]+cam[:,2,3]
        off=np.c_[delta,np.zeros(240)]*d[:,None]/F[:,2:]
        foot[:,:3,3]+=np.einsum('nij,nj->ni',cam[:,:3,:3].transpose(0,2,1),off)
        # The feet pass between her hands as the forearms break the fall.
        root=meta()[4]
        tuck=.0475*ramp(frames,42.,48.)*ramp(frames,56.,51.)
        foot[:,:3,3]+=root[:,:3,0]*(side*tuck[:,None])
        ground=(v@foot[:,2,:3,None]).min(1)[:,0]+foot[:,2,3]
        foot[:,2,3]+=np.maximum(.0,.00251-ground)
    return now,track

def execute(tag):
    F,cam,wr,bones,root,uids,data,pair,track=open_pair()
    result={'uids':uids,'arms':pair('arms'),'legs':pair('legs'),'root':root}
    for j,side in enumerate('RL'):
        print(side)
        label=data[0]['label'+side]
        assert np.array_equal(data[1]['label'+side],label)
        z=wr[:,j]
        v=pair('v'+side).astype(float)
        w,x,uv=fit_hand(F,cam,z,v,label,track,j)
        result['hand'+side]=w
        result['v'+side]=x.astype('f')
        result['uv'+side]=uv
        result['label'+side]=label
    result['boots'],result['toes']=shoes(F,cam,data,pair)
    p=OUT/f'impact_{tag}.npz'
    assert not p.exists()
    np.savez_compressed(p,**result)

if __name__=='__main__':execute(sys.argv[1])
