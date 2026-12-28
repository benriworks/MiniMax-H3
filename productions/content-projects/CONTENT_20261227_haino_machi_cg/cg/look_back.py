"""C24. The wind dislodges two locks as Nagi turns towards the plume."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from sprint import fibre_field
from counterlight import principal
from reel import SOURCE_SHA

def read(q):
    raw=np.empty(len(q)*3,'f')
    q.foreach_get('co',raw)
    return raw.reshape(-1,3)

def put_shape(block,xyz):
    assert np.isfinite(xyz).all()
    block.foreach_set('co',np.ascontiguousarray(xyz,dtype='f').ravel())

def shape(o,edit):
    if o.type=='CURVE':
        for line in o.data.splines:
            if line.type=='BEZIER':
                pts=list(line.bezier_points)
                for k in ('co','handle_left','handle_right'):
                    p=np.array([tuple(getattr(pt,k)) for pt in pts])
                    edit(p)
                    for pt,xyz in zip(pts,p,strict=True):
                        if k=='co' or getattr(pt,k+'_type')=='FREE':setattr(pt,k,xyz)
                continue
            assert len(line.points)
            p=np.array([point.co[:3] for point in line.points])
            edit(p)
            for point,xyz in zip(line.points,p,strict=True):point.co=(*xyz,1.)
        return
    blocks=[o.data.vertices]
    if o.data.shape_keys:blocks.extend(k.data for k in o.data.shape_keys.key_blocks)
    for block in blocks:
        p=read(block)
        edit(p);put_shape(block,p)
    o.data.update()

def hairline(s):
    # Keep the forehead, reduce the bulk behind the ear, and draw the
    # outer fibres in to the back of the neck. Operate on every key.
    def curve(p):
        x,y,z=p.T.copy()
        rim=cyc(y,.034,.109)*cyc(z,.161,.085)
        p[:,1]-=rim*(.0087+.0038*cyc(z,.046,.006))
        cut=cyc(y,.019,.067)*cyc(z,.021,-.042)
        p[:,1]+=.0053*cut
        p[:,2]+=(.0036*cyc(y,.024,.051)+.0087*cyc(y,.073,.108))*cut
        p[:,2]+=.0081*cyc(y,.049,.075)*cyc(z,.022,-.035)*cyc(x,.013,-.054)
        p[:,0]*=1.-.052*cyc(z,.018,-.038)*cyc(y,.029,.047)
        p[:,0]*=1.-.078*cyc(z,.079,.017)*cyc(z,-.027,.004)*cyc(y,-.034,-.012)*cyc(y,.041,.008)
        p[:,1]+=.0039*cyc(y,-.013,.012)*cyc(y,.049,.026)*cyc(z,.068,.011)
    base=s.objects['Pixie • crown to ear']
    for o in list(base.children):
        if not o.hide_render and o.type=='MESH':
            shape(o,curve)
            if o.name.startswith('Gust • flyaways'):
                wind=o.data.shape_keys.key_blocks[-1]
                ref=read(o.data.shape_keys.key_blocks[0].data)
                q=read(wind.data)
                q[:,2]=ref[:,2]+.512*(q[:,2]-ref[:,2])
                put_shape(wind.data,q)
    mats=list(s.objects['Pixie • 1'].data.materials)
    # Tousled ends behind the ear. Short curved groups blend the cropped
    # edge into the sideburn, with a little space between adjacent groups.
    rng=np.random.default_rng(36141)
    n=978
    phi=rng.uniform(-1.,1.,(n,1))
    t=np.linspace(0.,1.,20)[None,:]
    noise=lambda a:rng.normal(0,a,(n,1))
    wave=noise(3.914)
    to=phi*.056+.011
    y=-.005+.87*to+.0061*np.sin(phi*6.2)+t*.015+noise(.0026)-.0067*np.sin(t*4.431)
    ztip=.0037+.0311*cyc(phi,-.05,-.991)-.0306*cyc(phi,.272,.84)+.00471*np.cos(14.7*phi)+noise(.00461)
    z=.103+noise(.0115)+(ztip-.103)*t+.0051*np.sin(2.7*t+phi)
    x=.061+noise(.00234)+.0307*np.sin(np.pi*t*.923)
    x-=.0173*cyc(phi,.44,.972)*t+.0077*cyc(phi,-.39,-.914)
    x+=.00241*np.cos(5.*t+wave)+.0062*t
    p=np.stack([x,y,z],axis=2)
    rad=rng.uniform(.000134,.000536,(n,1))*(1.-t**3.175)
    tone=rng.choice(7,n,p=[.181,.229,.221,.128,.117,.093,.031])
    fibre_field('Temple • combed around ear',base,p,rad,mats,tone,shadow=False)
    # The nape is narrower than the occiput. Alternate several longer
    # wisps, tapering to the same dark line on the left and right.
    n=1359
    v=rng.uniform(-1.,1.,(n,1))
    x=v*(.062-.0231*t)+noise(.0032)+.0028*np.sin(8.*v+3.41*t)
    y=.0783+.0305*np.sin(3.211*t)-.0157*t-.0113*v*v+noise(.00241)
    ztip=-.0436+.0058*np.abs(v)+.00227*np.sin(18.*v)+noise(.00396)
    z=.0642+noise(.0093)+(ztip-.0642)*t
    p=np.stack([x,y,z],axis=2)
    rad=rng.uniform(.000105,.000531,(n,1))*(1.-t**3.22)
    tone=rng.integers(0,6,n)
    fibre_field('Nape • tapered tips',base,p,rad,mats,tone,shadow=False)
    return base,mats

def gusts(base,mats,env):
    # Sweep individual tufts over the crown and away from the ear when
    # the gust lands. Every strip remains attached for all blend weights.
    rng=np.random.default_rng(2791)
    for j,a in enumerate((.62,.86,1.09,1.32,1.54,1.83,2.21,2.45,2.71,2.9,3.08,3.32,3.52,3.91)):
        n=68
        t=np.linspace(0,1,21)[None,:]
        ns=lambda scale:rng.normal(0.,scale,(n,1))
        phi=a+ns(.054)+.13*t+ns(.04)*t
        polar=.108+ns(.044)+t*(.791+ns(.09)+.29*np.sin(9.*a)**2)
        L=np.sin(polar)
        w=np.sin(phi)
        r=-np.cos(phi)
        x=.087*w*L
        y=.013+.113*r*L
        z=.039+.119*np.cos(polar)
        p=np.stack([x,y,z],axis=2)
        p+=unitv(p-[0,.01,.04])*(ns(.00194)+.0046*np.sin(np.pi*t))[:,:,None]
        tone=rng.integers(0,7,n)
        rad=rng.uniform(.000077,.000314,(n,1))*(.88+.12*t)*(1.-t**4.11)
        obj=fibre_field('Lift • lock '+str(j+1),base,p,rad,mats,tone,shadow=False)
        obj.shape_key_add(name='Settle')
        tip=obj.shape_key_add(name='Headwind')
        tip.slider_max=1.31
        vtx=read(obj.data.vertices).reshape(n,-1,2,3)
        lift=(.042+.0138*np.sin(6.1*a)+ns(.00436))*np.sin(2.05*t)*t
        spread=(.024+ns(.00341))*(t**1.328)
        vtx[:,:,:,0]+=(w*spread+.0022*np.cos(6.7*t+ns(.71))*t)[:,:,None]
        vtx[:,:,:,1]+=(r*spread+.0037*np.sin(6.72*t+ns(1.6))*t)[:,:,None]
        vtx[:,:,:,2]+=lift[:,:,None]
        put_shape(tip.data,vtx)
        for f,k in enumerate(env,1):
            tip.value=min(1.29,(.764*k+.289*cyc(f,94,113)+.066)*(.92+.17*np.sin(.48*f+1.71*j)))
            key(tip,f,'value')


def pullover(s):
    def sleeve(p):
        q=p.reshape(-1,48,3)
        z=q[:,:,2].copy()
        phi=np.arctan2(q[:,:,1],q[:,:,0])
        # Tuck each cap back inside the yoke and carry some tension
        # diagonally down the front. The bottom row stays in the cuff.
        weight=cyc(z,.218,.029)
        wide=cyc(z,-.032,.023)
        core=cyc(z,.096,.176)*cyc(z,.491,.41)
        radius=norm(q[:,:,:2])
        pad=np.pad(radius,((14,14),(0,0)),mode='edge')
        filtered=sum(pad[i:i+len(q)] for i in range(29))/29.
        q[:,:,:2]*=(1.+.714*cyc(z,-.01,.046)*cyc(z,.495,.383)
            *(filtered-radius)/np.maximum(radius,.026))[:,:,None]
        fold=.028*np.sin(3.3*phi+21.*z)+.0191*np.sin(6.*phi-11.*z+1.96)
        pinch=.017*np.sin(56.*(z+.027*np.cos(2.*phi))-.71*phi)
        q[:,:,:2]*=(1.-.112*weight*wide+core*(fold+pinch-.039))[:,:,None]
        q[:,:,0]+=.0194*weight+.0037*cyc(z,.18,.45)*cyc(z,.513,.457)
        q[:,:,1]-=.0123*weight+.0074*cyc(z,.226,.461)*cyc(z,.534,.432)
        q[:,:,2]+=.0103*weight
    def back(p):
        x,y,z=p.T.copy()
        shoulder=cyc(z,.328,.45)*cyc(abs(x),.089,.188)
        p[:,0]-=np.sign(x)*shoulder*.034
        p[:,2]-=.0158*shoulder
        p[:,1]+=.0093*cyc(y,-.016,-.11)*cyc(z,.364,.49)
        cloth=cyc(y,-.016,.087)*cyc(z,.418,.225)*cyc(z,-.002,.1)
        ridge=np.cos(64.*x+5.01*z+.98*np.sin(14.7*z-13.*x))
        fold=.0062*np.sin(18.1*x+42.*z+1.42*np.sin(32.*x))
        p[:,1]+=(fold+.0056*ridge+.0093)*cloth
    def rim(p):
        x,y,z=p.T.copy()
        gather=cyc(z,.375,.546)
        p[:,1]+=.015*cyc(y,-.016,-.163)*gather
        p[:,2]+=gather*(.0154+.0054*np.sin(43.*x+3.93*y)-.0041*np.cos(42.*y))
        p[:,0]*=1.-.064*gather
    def hood(p):
        x,y,z=p.T.copy()
        lip=cyc(z,.411,.539)*cyc(y,-.052,.093)
        p[:,1]-=.0121*lip
        p[:,2]+=lip*(.0086+.0091*np.sin(17.*x+9.73*y))
        p[:,2]-=.0063*cyc(z,.471,.358)
        p[:,0]*=1.-.077*cyc(z,.479,.347)
    for o in s.objects:
        if o.hide_render:continue
        if o.name.startswith('Fleece • folds'):shape(o,sleeve)
        if o.name.startswith('Pullover • shaped back'):shape(o,back)
        if o.name.startswith(('Cowl • double ply','Cowl • folded throat')):shape(o,rim)
        if o.name.startswith(('Hood • slack and returned','Turned hood • hem','Overlocked seam')):shape(o,hood)

def skylight(s):
    def expose(mat0,level,fill,emission,sheen):
        tree=mat0.node_tree
        surf=principal(mat0)
        pin=surf.inputs['Base Color']
        if pin.is_linked:
            node=newnode(tree,'ShaderNodeVectorMath',(-334,408))
            node.operation='SCALE';node.inputs['Scale'].default_value=level
            tree.links.new(pin.links[0].from_socket,node.inputs[0])
            tree.links.new(node.outputs['Vector'],pin)
        else:
            for i in range(3):pin.default_value[i]*=level
        socket(surf,'Emission Color',color(fill))
        socket(surf,'Emission Strength',emission)
        socket(surf,'Sheen Weight',sheen)
    for i,mat0 in enumerate(s.objects['Pixie • 1'].data.materials):
        expose(mat0,1.52,'0b1821',.203,.008)
        socket(principal(mat0),'Specular IOR Level',.202+.016*i)
    expose(bpy.data.materials['Pinna • skin'],1.19,'98826e',.104,.012)
    expose(bpy.data.materials['Throat • skin'],1.077,'665449',.169,.011)
    for key in ('Pullover • diagonal knit','Rib • double layer','Raised seam • hem'):
        expose(bpy.data.materials[key],1.81,'223237',.174,.101)
    socket(principal(bpy.data.materials['Dermis • nagi']),'Emission Strength',.774)
    s.camera.data.dof.aperture_fstop=4.41

def build(tag):
    src=BUILD/'sideI'/'24.blend'
    folder=DATA/'look_back02'
    data=np.load(folder/'gust.npz')
    assert data['prior']==sha(src) and data['source']==sha(folder/'profile.npz')
    assert data['original']==SOURCE_SHA
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    assert s['version']=='sideI'
    Set.N=120;Set.shot=24;Set.group=s.collection
    s.frame_set(1)
    base,mats=hairline(s)
    gusts(base,mats,data['strength'])
    pullover(s)
    skylight(s)
    s.frame_set(1)
    s['version']=tag;s['previous']=sha(src)
    s['Plume • gust']=sha(folder/'gust.npz')
    configure(s,1080,44,'cpu')
    save(s,BUILD/tag/'24.blend')
if __name__=='__main__':
    tag=sys.argv[-1]
    assert tag.isalnum()
    build(tag)
