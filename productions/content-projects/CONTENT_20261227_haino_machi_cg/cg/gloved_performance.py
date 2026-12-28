"""Anatomical, connected rubber gloves for the lift and the scene by the map."""
from cvplayer import *
from dexterity import sculpt
from mathutils.bvhtree import BVHTree

def matrices(a,o):
    p=[]
    for f in a.age:
        a.s.frame_set(int(f))
        p.append(np.asarray(o.matrix_world))
    a.s.frame_set(1)
    return np.stack(p)
def squeeze(pts,center,extent,clearance=.00067):
    d=pts-np.array(center)
    sd=np.abs(d)-np.array(extent)
    i,j=np.nonzero(sd.max(2)<clearance)
    h=sd[i,j]
    if len(h):
        ids=np.argmax(h,axis=1)
        v=np.maximum(.0,h)
        near=norm(v)
        dirs=unitv(v)
        inside=near<1.e-7
        dirs[inside]=np.eye(3)[ids[inside]]
        distance=np.where(inside,h.max(1),near)
        correction=(np.maximum(0,clearance-distance)[:,None])*dirs*np.sign(d[i,j])
        pts[i,j]+=correction
def desk(a,v,T,tags):
    prop=a.s.objects['Control pendant'];table=a.s.objects['Metal panel']
    C=matrices(a,prop);P=np.linalg.inv(C)@T
    B=np.asarray(table.matrix_world.inverted())@C
    ext=np.array([max(q.co[i] for q in table.data.vertices)-min(q.co[i] for q in table.data.vertices) for i in range(3)])*.5
    c=transform(P,v)
    center=np.array([-.00017,.0,.001]);d=np.array([.038705,.0675,.0155])
    pad_t=cyc(a.age,41,62)
    order=np.r_[0:5]
    # Let the pads of the fingertips deform against the rigid sides.
    for k in order:
        ids=np.where(tags==k)[0]
        control=cyc(np.linspace(.0,1.,len(ids)),.349,.86)
        x=c[-1,ids,0]-center[0]
        side=1 if k==4 else -1
        wall=side*x-d[0]
        h=np.maximum(.0,np.abs(c[-1,ids,2]-center[2])-d[2])
        onwall=(control>.46)&(h<.002)
        if np.any(onwall):
            target=np.clip(wall[onwall].min()-.00029,-.0011,.00271)
            c[:,ids,0]-=side*target*control*pad_t[:,None]
    for _ in range(2):
        squeeze(c,center,d)
        x=transform(B,c)
        squeeze(x,[0.,0.,0.],ext,.00044)
        c=transform(np.linalg.inv(B),x)
    return transform(np.linalg.inv(P),c)
def rested(a,v,T,right):
    # Both seated poses use stationary wrist anchors, independent of the slump.
    # Adjust the lower surface of the fingers to the seat/floor in frame 1.
    p=transform(T,v)
    if right:
        p[:,:,2]=np.maximum(.00039,p[:,:,2])
    else:
        legs=next(o for o in a.head.parent.parent.children if o.name.startswith('Cargo trousers • L'))
        obj=legs.evaluated_get(bpy.context.evaluated_depsgraph_get())
        verts=[obj.matrix_world@vert.co for vert in obj.data.vertices]
        B=BVHTree.FromPolygons(verts,[tuple(f.vertices) for f in obj.data.polygons])
        for i,x in enumerate(p[0]):
            q,n,_,dist=B.find_nearest(x)
            signed=dist*(1. if n.dot(V(x)-q)>=0. else -1.)
            if signed<.00052:p[:,i]+=min(.0041,.00052-signed)*np.asarray(n)
    return transform(np.linalg.inv(T),p)
def make(a):
    root=a.head.parent.parent
    seed=DATA/f'cloth_{a.n:02d}_{a.input}.npz'
    d=dict(np.load(seed))
    assert d['sha']==a.data['sha']
    latex=bpy.data.materials['Protective latex']
    for j,sgn in enumerate((-1,1)):
        side='RL'[j]
        wrist=next(o for o in root.children if o.name.startswith(side+' • wrist'))
        for o in wrist.children_recursive:
            if o.type in ('MESH','CURVE'):hide(o)
        if a.n==27:
            from rim_contact import rubber
            rubber(d,j)
        v,fs,mid,tags=sculpt(a.n,sgn,d['bones'][:,j],True)
        # Taut knuckles, padded fingertips, softer transitions around the nail.
        for k in range(5):
            digit=np.flatnonzero(tags==k).reshape(-1,12)
            p=v[:,digit]
            h=np.array([-.407,-.829,-1.,-.829,-.407,0.,.407,.829,1.,.829,.407,0.])
            row=np.arange(len(digit))[:,None]
            ridge=.00238*np.exp(-((row-9.)/8.7)**2)+.00123*np.exp(-((row-22.)/9.)**2)
            width=np.interp(row,[0,3,7,11,18,22,28,34,38],[.995,.977,.982,.975,1.017,1.031,1.099,1.123,1.107])
            c=p.mean(2,keepdims=True)
            p=c+(p-c)*width[None,:,:,None]
            p+=unitv(p-c)*(ridge*np.maximum(0.,h)**1.03)[None,:,:,None]
            for _ in range(3):
                patch=p[:,19:31,:6]
                patch[:,1:-1]+=.386*((patch[:,2:]+patch[:,:-2])*.5-patch[:,1:-1])
            v[:,digit]=p
        wrist_frames=d['hands'][:,j]
        # Connect the radial and ulnar sides to the turned gauntlet, allowing
        # the fabric to bend in the same direction as the wrist.
        controls=next(t for t in root.children if t.name.startswith('Rubber gauntlet') and ('.001' in t.name)==(j==1))
        if a.n==30 and j==1:wrist_frames=matrices(a,wrist)
        fore=np.linalg.inv(wrist_frames)@matrices(a,controls)
        axis=unitv(.483*unitv(fore[:,:3,2])+np.array([.0,1.,.0]))
        for k in range(6):
            w=[.916,.826,.612,.342,.212,.049][k]
            at=v[:,36*k:36*(k+1)]
            y=np.array([.032,.022,.013,.006,-.004,-.013])[k]
            goal=np.array([.034,.033,.032,.031,.03,.029])[k]
            for u in range(len(at)):
                r=np.asarray(V((0,1,0)).rotation_difference(V(axis[u])).to_matrix())
                x=at[u].copy();x[:,1]=.0
                x=unitv(x)*goal
                x=x@r.T+axis[u]*y
                at[u]+=w*(x-at[u])
        if a.n==30 and j==1:
            # His hanging hand relaxes when the other hand lifts the switch.
            # A slight curl at the thumb base points down the outside seam.
            ij=np.flatnonzero(tags==4).reshape(-1,12)
            p=v[:,ij].copy()
            c=p[:,0].mean(1)[:,None,None,:]
            q=p-c
            r=-.758*cyc(np.arange(len(ij)),.0,14.)
            co=np.cos(r)[None,:,None];sn=np.sin(r)[None,:,None]
            p[:,:,:,1]=c[:,:,:,1]+co*q[:,:,:,1]-sn*q[:,:,:,2]
            p[:,:,:,2]=c[:,:,:,2]+sn*q[:,:,:,1]+co*q[:,:,:,2]
            v[:,ij]=p
        if a.n==30 and j==0:
            # The two pads meet as his wrist turns over. Flatten the opposed
            # sides, keeping the tips anchored to the wall of the case.
            for k,direction,center in [(0,1.,24.),(1,-1.,22.)]:
                ids=np.flatnonzero(tags==k).reshape(-1,12)
                u=v[:,ids]
                inner=cyc((u[:,:,:,0]-u[:,:,:,0].mean(2,keepdims=True))*direction,.0006,-.0078)
                zone=np.exp(-((np.arange(len(ids))-center)/6.93)**2)
                v[:,ids,0]+=direction*(.000291+.00121*inner)*zone[None,:,None]*cyc(a.age,29.,51.)[:,None,None]
            v=desk(a,v,wrist_frames,tags)
        if a.n==27:
            from rim_contact import vessel
            v=vessel(a,j,v,wrist_frames,tags)
        if a.n in (33,34):v=rested(a,v,wrist_frames,j==0)
        g=surface('Hand • black latex '+side,v,fs,latex,wrist,level=2 if a.n==30 else 1,step=1 if a.n in (27,30) else 6)
        region=g.data.attributes.new(name='Anatomical region',type='FLOAT',domain='POINT')
        region.data.foreach_set('value',np.float32(tags))
        attr=g.data.attributes.new(name='Zone',type='INT',domain='FACE')
        attr.data.foreach_set('value',np.array([tags[f[-1]] for f in fs],np.int32))
        print('Fitted glove',a.n,side,len(tags),flush=True)
