"""Refit the mask shell to the new 3-D face, guided by the frame-wise measured upper seam."""
from cvplayer import *

def fit(a):
    src=DATA/f'silicone_{a.n:02d}.npz'
    if a.n==29:data=dict(peaks=a.data["nose"],confidence=np.ones(a.N)*1.22)
    elif src.exists():data=np.load(src)
    else:return
    m=next(o for o in a.skull.children if o.name.startswith('Respirator'))
    from numpy.linalg import inv
    dx=V(m.location)
    sx,sy,sz=m.scale
    if a.n==35:
        m.scale=(.889,.948,.868)
        # In profile a wide elastic strap catches a dull highlight on the left.
        for obj in m.children:
            if obj.name.startswith('Woven elastic'):
                vv=obj.data.vertices
                for i in range(len(vv)//6):
                    p=sum((vv[6*i+k].co for k in range(6)),V((0,0,0)))/6
                    for k in range(6):
                        t=i/63
                        q=vv[i*6+k]
                        q.co=p+(q.co-p)*1.214
                        q.co.x+=(.00313*ease(t,.08,.24)*ease(t,.786,.352))*(-1 if p.x<0 else 1)
            elif obj.name.startswith('Band stitching'):
                for sp in obj.data.splines:
                    for i,v in enumerate(sp.points):
                        v.co.x+=copysign(.0029*ease(i,5,16)*ease(i,47,24),v.co.x)
        m.location.y-=.0047
        m.location.x-=.0031
        d=bpy.data.materials.get('Moulded silicone')
        if d:
            bs=next(p for p in d.node_tree.nodes if p.type=='BSDF_PRINCIPLED')
            socket(bs,'Specular IOR Level',.391)
            socket(bs,'Roughness',.359)
            socket(bs,'Coat Weight',.114)
            socket(bs,'Coat Roughness',.413)
    elif a.n==26:
        m.scale=(.935*float(sx)/.847,1.023*float(sy),1.144*float(sz))
    elif a.n in (31,32):
        m.scale=(.923*float(sx),.973*float(sy),.947*float(sz))
    a.s.frame_set(1)
    top=V(m.location)+m.rotation_euler.to_quaternion()@V((0,-.013*m.scale.y,.0488*m.scale.z))
    p=np.tile(top,(a.N,1,1))
    observed=data['peaks']
    ref=a.project(p)[:,0]
    offset=observed-ref
    # A compliant contact seal follows the nasal bone; reject an isolated wrong
    # edge during muzzle flash or when the barrel occludes the top of the mask.
    def axis(vec):
        return (a.project(p+np.array(vec)[None,None,:])[:,0]-ref)*1000
    X=axis([.001,0,0]);Z=axis([0,0,.001])
    blend=inv(np.stack([X,Z],axis=2))@offset[:,:,None]
    d0=blend[:,:,0]
    w=cyc(data['confidence'],.437,1.111)
    raw=np.array(m.location)
    gain=1. if a.n==35 else .781 if a.n==26 else .651
    rz=np.clip(d0[:,1]*gain,(-.004 if a.n==35 else -.005),.0178 if a.n==35 else .0073)
    rx=np.clip(d0[:,0]*.41,-.0057,.0057)
    if a.n==35:rz+=.00159
    if a.n==26:rz+=.00399
    if a.n==29:
        rz+=.00129*cyc(a.age,67,109)+.000279
        # Rough silicone scatters reflected light from the console.
        d=bpy.data.materials.get('Moulded silicone')
        if d:
            bs=next(p for p in d.node_tree.nodes if p.type=='BSDF_PRINCIPLED')
            socket(bs,'Emission Color',color('54859b'));socket(bs,'Emission Strength',.244*a.gain)
            socket(bs,'Specular IOR Level',.22)
        from seal import seal
        seal(a,m)
    # The rigid mask is held by the elastic, with sub-millimetre flex.
    duration=np.arange(a.N)
    fitted=[]
    for k in range(a.N):
        wt=np.exp(-.5*((duration-k)/5.134)**2)*w
        if wt.sum()<.0001:wt=np.ones(a.N)
        delta=np.average(np.array([rx,rz]).T,axis=0,weights=wt)
        delta=.52*delta+.48*np.median(np.array([rx,rz]).T,axis=0)
        adjust=np.asarray([delta[0],0.,delta[1]])
        fitted.append(adjust)
        put(m,k+1,raw+adjust)
    if a.n==35:
        from mask_finish import hardware
        hardware(a,m)
        from silicone import adjust
        adjust(a,m)
    m['original rim']=sha(src) if src.exists() else sha(a.actor)
    m['mask_worn']=True
    print('Respirator',a.n,'fit',np.round(np.median(fitted,0)*1000,2),'mm',flush=True)
