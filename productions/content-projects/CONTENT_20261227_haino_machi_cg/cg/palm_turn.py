"""The supporting palm rises and closes before Nagi comes to a standstill."""
from cvplayer import *
from hand_probe import region
def grip(s,n):
    hand=s.objects['Glove and fingertip • L']
    prop=s.objects['Prop • rifle']
    tags=region(hand)
    blocks=hand.data.shape_keys.key_blocks
    assert len(blocks)==120
    co=np.empty((120,len(tags),3),'f')
    T=[]
    for k,b in enumerate(blocks):
        s.frame_set(k+1)
        b.data.foreach_get('co',co[k].ravel())
        T.append(np.array(prop.matrix_world.inverted()@hand.matrix_world))
    T=np.array(T,dtype=float)
    # The frame of reference for a finger is the palm, even at the bottom
    # of the sweep. Curl the outers a touch earlier than the index.
    f=np.arange(1,121)
    engagement=cyc(f,49.,63.) if n==31 else np.ones(120)
    if n==31:
        for j in range(4):
            ix=np.flatnonzero(tags==j)
            into=cyc(f,51.-j*.47,62.-j*.24)*cyc(f,65.,61.)
            w=cyc(np.arange(len(ix))//12,0,4)
            co[:,ix]=co[:,ix]+(.89*into[:,None,None]*w[None,:,None])*(co[68:69,ix]-co[:,ix])
    v=transform(T,co)
    thumb=np.flatnonzero(tags==4).reshape(-1,12)
    q=v[:,thumb].copy()
    c=q.mean(2)
    # Slide the first metacarpal slightly higher. The tip flattens and
    # rotates across the visible side. Maintain ring spacing and pad volume.
    d=np.diff(c,axis=1)
    arc=np.cumsum(norm(d[:,:,1:]),axis=1)
    arc=np.concatenate((np.zeros((120,1)),arc),1)
    u=arc/np.maximum(.001,arc[:,-1:])
    phi=np.deg2rad(np.interp(u,[0.,.21,.32,.556,.673,.783,.96,1.],
                                  [53.,67.,71.,69.,52.,38.,28.,26.]))
    a=engagement[:,None]
    offset=np.zeros_like(c)
    offset[:,:,1]=-.0051*cyc(u,0.,.638)
    offset[:,:,2]=.0064*cyc(u,0.,.46)
    # Redistribute the bend from the first joint to the last one.
    b=.5*(phi[:,:-1]+phi[:,1:])
    travel=np.diff(arc,axis=1)
    offset[:,1:,1:]+=np.cumsum(travel[:,:,None]*np.stack([-np.cos(b),np.sin(b)],-1)-d[:,:,1:],axis=1)
    offset[:,:,0]=-.00368*cyc(u,.293,.89)
    crease=np.gradient(c,axis=1)
    twist=(np.arctan2(crease[:,:,2],-crease[:,:,1])-phi)*a*cyc(u,0.,.33)
    origin=q-c[:,:,None,:]
    v0=origin[:,:,:,1].copy()
    v1=origin[:,:,:,2].copy()
    angle=twist[:,:,None]
    origin[:,:,:,1]=v0*np.cos(angle)-v1*np.sin(angle)
    origin[:,:,:,2]=v1*np.cos(angle)+v0*np.sin(angle)
    h=(c+offset*a[:,:,None])[:,:,None,:]+origin
    h[:,:,:,0]+=np.maximum(.0,.03373-h[:,:,:,0])*a[:,:,None]*cyc(h[:,:,:,2],.006,.016)
    # Relax nonuniform spacing around the two compression creases while
    # keeping nail, cap and the socket at the palm in place.
    weight=a[:,:,None,None]*cyc(u,0.,.21)[:,:,None,None]*cyc(u,.853,.671)[:,:,None,None]
    weight=weight[:,1:-1]
    for _ in range(5):
        h[:,1:-1]+=weight*.243*(h[:,:-2]+h[:,2:]-2.*h[:,1:-1])
    v[:,thumb]=h
    out=transform(np.linalg.inv(T),v)
    for b,p in zip(blocks,out):
        b.data.foreach_set('co',np.float32(p).ravel())
    # The wool stops at the joint. Draw the narrow binding just beneath it.
    fingers=np.full(len(tags),-1)
    fingers[thumb]=np.arange(len(thumb))[:,None]
    mats=np.empty(len(hand.data.polygons),'i')
    hand.data.polygons.foreach_get('material_index',mats)
    for j,poly in enumerate(hand.data.polygons):
        r=np.min(fingers[list(poly.vertices)])
        if 9<=r<16:mats[j]=1
        if r==16:mats[j]=2
    hand.data.polygons.foreach_set('material_index',mats)
    hand.data.update()
    s.frame_set(1)
    print('SUPPORT',n,'shift mm',(norm(q-h).max()*1000.).round(2),'last',np.round(h[-1,-1].mean(0)*1e3,1),flush=True)
