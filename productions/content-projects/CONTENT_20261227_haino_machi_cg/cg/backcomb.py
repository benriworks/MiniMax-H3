"""Fine grey sideburns and tapered locks at the nape, grown on the actual cap."""
from cvplayer import *

def grow(s,n,stage):
    cap=s.objects['Underpaint • greying roots']
    pts=np.array([tuple(v.co) for v in cap.data.vertices]).reshape(24,96,3)
    swatches=s.objects['Asymmetric parting'].data.materials
    assert len(swatches)==12
    # Arrange neighbouring fibres in small wavy clumps. Bicubic angles
    # wrap smoothly around the back of the head. Extrapolate over the rim.
    def sample(theta,z):
        a=theta*96/(2*pi)
        i=np.floor(a).astype(np.int32)
        h=np.clip(np.floor(z).astype(np.int32),0,22)
        fy=(z-h)[...,None]
        fx=(a-i)[...,None]
        def rr(k):
            return pts[h,(i+k)%96]*(1-fy)+pts[h+1,(i+k)%96]*fy
        u,v,w,x=(rr(k) for k in (-1,0,1,2))
        return v+.5*fx*((w-u)+fx*((2*u-5*v+4*w-x)+fx*(-u+3*v-3*w+x)))
    rng=np.random.default_rng(39109)
    layout=[(391,21,12),(181,9,16)]
    if stage>=6:layout+=[(302,17,19)]
    for j,(locks,members,count) in enumerate(layout):
        t=np.linspace(0,1,count)[None,:]
        def spread(x,sd):return np.repeat(x,members,axis=0)+rng.normal(0.,sd,(locks*members,1))
        def one(x,y):return rng.uniform(x,y,(locks,1))
        g=locks*members
        roots=one(1.511,4.773)
        a=spread(roots,.031)
        front=cyc(np.cos(a),-.414,.085)
        side=np.sin(a)
        y0=spread(one(.391,8.431),.338)
        y1=spread(one(-2.91,.313),.423)
        y1-=j*1.103
        y1=np.maximum(y1,-3.62+3.174*front)
        if j==2:
            y0=spread(one(10.61,22.19),1.297)
            y0=np.minimum(y0,22.7)
            y1=spread(one(.619,7.31),1.14)
        a0=a-(1.-t)*side*spread(one(.037,.278),.011)
        a0+=side*cyc(t,.37,1.)*front*.078
        a0+=spread(one(.017,.056),.005)*np.sin(spread(one(0,6.283),.312)+t*spread(one(2.4,7.3),.763))
        a0=np.clip(a0,1.462,4.829)
        y=y0+(y1-y0)*t
        Q=sample(a0,y)
        N=unitv(Q-np.array([0,.004,.048]))
        lift=spread(one(.00113,.00477),.000589)*np.sin(t*pi)
        lift+=(-.00064+.00014*j)+cyc(t,0.,.321)*(.00233+j*.00176)
        lift+=np.sin(7.*t+spread(one(.0,5.98),.229))*t*.00135
        Q+=lift[...,None]*N
        Q[:,:,2]-=t**2*(.00342+.00531*j)*(.75-.418*front)
        Q[:,:,0]-=cyc(-y,.1,3.63)*np.sin(a0)*.0017
        Q[:,:,1]+=cyc(t,.235,.978)*.00476*front
        tangent=unitv(np.gradient(Q,axis=1))
        across=unitv(np.cross(N,tangent))
        tilt=spread(one(-.437,.437),.416)
        roll=across*np.cos(tilt)[...,None]+unitv(np.cross(tangent,across))*np.sin(tilt)[...,None]
        radius=spread(one(.000058,.000122),.000013)
        taper=(.083+.917*cyc(t,1.,.655))*(.454+.546*cyc(t,.0,.189))
        strip=roll*(taper*np.clip(radius,.000034,.00014))[...,None]
        v=np.stack([Q-strip,Q+strip],axis=2).reshape(-1,3)
        ia=np.arange(g*count,dtype='i').reshape(g,-1)[:,:-1].ravel()*2
        fs=np.stack([ia,ia+1,ia+3,ia+2],axis=1)
        light=spread(one(2.28,9.51),1.243)+.529*j
        layer=np.clip(np.rint(light+1.435*np.sin(.27+t[:,:-1]*2.63)-1.94*cyc(t[:,:-1],.32,.0)),0,11)
        label=('Short grey hair • roots','Loose grey hair • neck','Hair • back of crown')[j]
        geom=bpy.data.meshes.new(label)
        geom.vertices.add(len(v));geom.vertices.foreach_set('co',np.float32(v).ravel())
        geom.loops.add(fs.size);geom.loops.foreach_set('vertex_index',np.int32(fs).ravel())
        geom.polygons.add(len(fs));geom.polygons.foreach_set('loop_start',np.arange(0,fs.size,4,dtype='i'))
        for m in swatches:geom.materials.append(m)
        geom.polygons.foreach_set('material_index',np.int32(layer).ravel())
        geom.polygons.foreach_set('use_smooth',np.ones(len(fs),bool))
        geom.update()
        o=bpy.data.objects.new(label,geom)
        cap.users_collection[0].objects.link(o)
        o.parent=cap.parent;o.matrix_basis=cap.matrix_basis.copy()
        for mod in cap.modifiers:
            if mod.type=='SHRINKWRAP':
                v=o.modifiers.new('Follow crown contact','SHRINKWRAP')
                v.target=mod.target;v.offset=mod.offset+.000697;v.wrap_method=mod.wrap_method;v.wrap_mode=mod.wrap_mode
        o['strands']=g
        print('LOCKS',n,label,g,flush=True)
