"""Refine the curved held-light reflection at the switch. C28, after lens14."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from counterlight import principal
from visor_rays import DIR,SOURCE_SHA
from switch_lens import length
from atmos import mathop,vectorop,blend,variation

def visor(s,data):
    obj=s.objects['Wraparound lens']
    mat0=obj.active_material
    bs=principal(mat0)
    tree=mat0.node_tree
    img=next(n for n in tree.nodes if n.type=='TEX_IMAGE' and n.image.name.startswith('plant.'))
    assert img.image.packed_file
    uv0=img.inputs[0].links[0].from_node
    # Previous take: the reflection vector intersected the world plane.
    # Keep the intersection, replace the portion of the light seen past
    # the glove. UV metres on the wall are independent of screen position.
    assert uv0.operation=='MULTIPLY'
    uv=uv0.inputs[0].links[0].from_socket
    def wire(node,port):
        if isinstance(node,(float,int)):port.default_value=node
        elif isinstance(node,(tuple,list)):port.default_value=node
        else:tree.links.new(node,port)
    lanes={}
    def node(kind,k,j=None):
        if j is None:j=lanes.get(k,0)
        lanes[k]=j+1
        return newnode(tree,kind,(-1972+208*k,2868-266*j))
    def op(name,a,b,k,clamp=False):
        q=node('ShaderNodeMath',k)
        q.operation=name
        q.use_clamp=clamp
        for i,p in enumerate((a,b)):wire(p,q.inputs[i])
        return q.outputs[0]
    def prod(a,b,k):return op('MULTIPLY',a,b,k)
    def sub(a,b,k):return op('SUBTRACT',a,b,k)
    def add(a,b,k):return op('ADD',a,b,k)
    def low(a,b,k):return op('MINIMUM',a,b,k)
    def high(a,b,k):return op('MAXIMUM',a,b,k)
    def vec(a,b,k,op='MULTIPLY'):
        q=node('ShaderNodeVectorMath',k)
        q.operation=op
        wire(a,q.inputs[0]);wire(b,q.inputs[1])
        return q.outputs[0]
    def scale(a,b,k):
        q=node('ShaderNodeVectorMath',k)
        q.operation='SCALE'
        wire(a,q.inputs[0]);wire(b,q.inputs['Scale'])
        return q.outputs[0]
    def soft(a,lr,hr,k):
        q=node('ShaderNodeMapRange',k)
        q.clamp=True;q.interpolation_type='SMOOTHSTEP'
        wire(a,q.inputs[0]);wire(lr,q.inputs[1]);wire(hr,q.inputs[2])
        return q.outputs[0]
    def val(title,keys):
        q=node('ShaderNodeValue',0)
        q.label=title
        out=q.outputs[0]
        for i,v in enumerate(keys):
            out.default_value=float(v)
            out.keyframe_insert('default_value',frame=i+1)
        return out
    xy=node('ShaderNodeSeparateXYZ',-1)
    wire(uv,xy.inputs[0])
    x,z=xy.outputs[:2]
    delta=sub(z,1.1,1)
    field=data['coeff']
    x0,u,x1,r,z0,z1=[val(name,v) for name,v in zip(
        ('Glove edge','Finger angle','Plate edge','Bevel','Lower rail','Upper rail'),field.T)]
    lift=val('Return at release',data['side'])
    left=sub(sub(x,x0,2),prod(u,delta,2),3)
    right=add(sub(x1,x,2),prod(r,delta,2),3)
    bottom=sub(z,z0,2)
    top=sub(z1,z,2)
    edge=low(low(left,right,4),low(bottom,top,4),5)
    face=soft(edge,-.034,.047,6)
    feather=prod(soft(edge,-.124,.048,6),.067,7)
    lip=sub(z,1.031,1)
    dx=sub(sub(x,.331,2),prod(lip,1.07,2),3)
    dw=add(sub(.612,x,2),prod(lip,1.14,2),3)
    flare=low(low(dx,dw,4),low(sub(z,.978,3),sub(1.389,z,3),4),5)
    leak=prod(soft(flare,-.019,.048,6),lift,7)
    source=high(prod(face,.901,7),leak,8)
    amount=add(source,feather,9)
    # Narrow milled joint on the right side, a dim lower border, and
    # a small reflected overhead bar at the left-return step.
    split=op('ABSOLUTE',sub(right,.148,4),0.,5)
    ridge=prod(sub(1.,soft(split,.004,.021,6),7),soft(top,.009,.035,7),8)
    ridge=prod(ridge,soft(bottom,.041,.071,8),9)
    strip=add(amount,prod(prod(ridge,amount,10),.562,11),12)
    tint=scale((.547,.896,.114),strip,13)

    # The map above the switch uses the same projected service pipes.
    coord=vec(vec(uv,(.861,.932,0.),4),(.124,.168,0.),5,'ADD')
    tc=vec(coord,(1./length,1./length,0.),6)
    view=node('ShaderNodeTexImage',7,8)
    view.image=img.image;view.extension='CLIP'
    view.label='Distribution map'
    tree.links.new(tc,view.inputs[0])
    dissolve=soft(z,1.557,1.596,7)
    chart=scale(vec(view.outputs[0],(.683,1.187,.891),8),dissolve,10)
    m=vec(tint,chart,14,'ADD')
    # Tinted visor and faint sheen at steep angles.
    out=vec(m,(.0017,.00787,.0102),15,'ADD')
    lum=node('ShaderNodeRGBToBW',16)
    wire(m,lum.inputs[0])
    alpha=op('ADD',prod(lum.outputs[0],.454,17),.176,18,True)
    socket(bs,'Base Color',color('485d5a'))
    socket(bs,'Roughness',.132)
    socket(bs,'Metallic',.11)
    socket(bs,'Specular IOR Level',.302)
    socket(bs,'Emission Strength',3.17*2.**(-s.view_settings.exposure))
    wire(alpha,bs.inputs['Alpha'])
    wire(out,bs.inputs['Emission Color'])
    bs.location=(2220,2813)
    next(q for q in tree.nodes if q.type=='OUTPUT_MATERIAL').location=(2642,2503)
    obj['reflection']='World-space plate with animated light boundary, sampled from 33 poses.'

def dental_arch(s,data):
    import cvplayer
    from neckline import readco
    obj=s.objects['Enamel • arc']
    keys=obj.data.shape_keys.key_blocks
    # Follow both mouth corners from the existing acting keys. Use ten
    # narrow, rounded crowns with an open embrasure at the incisal edge.
    src=np.stack([readco(k.data) for k in keys]).reshape(120,8,7,9,3)
    before=np.array([.09,.16,.243,.349,.497,.65,.757,.848,.91])
    after=np.array([.134,.187,.247,.324,.405,.499,.594,.681,.752,.809,.862])
    shape=np.array([-.16,-.024,.078,.348,.67,.891,1.])
    v=np.linspace(-.5,.5,9)
    strips=np.stack([src[:,:,k].reshape(120,-1,3) for k in range(7)],axis=1)
    groups=[]
    # The head tilt changes which edge of the upper row is illuminated.
    # The lower lip stays mobile underneath the teeth.
    tilt=cyc(np.load(DIR/'lens14'/'rays.npz')['p'][:,:,3].mean(1),1.18,1.68)
    def positions(edges,shrink):
        points=.5*(edges[:-1]+edges[1:])[:,None]+np.diff(edges)[:,None]*(shrink*v)
        return points.ravel()
    for k,phi in enumerate(shape):
        u=positions(before,.967*(1.-.026*phi-.071*phi**6))
        x=positions(after,.988*(1.-.023*phi-.088*phi**6))
        t=np.interp(x,u,np.arange(len(u)))
        a=np.minimum(t.astype(int),len(u)-2)
        b=t-a
        sample=strips[:,k]
        p=sample[:,a]*(1.-b[None,:,None])+sample[:,a+1]*b[None,:,None]
        groups.append(p.reshape(120,10,9,3))
    full=np.stack(groups,axis=2)
    # Soften indentations inherited from the previous enamel layout.
    for _ in range(4):
        full[:,:,:,1:-1]=.52*full[:,:,:,1:-1]+.24*(full[:,:,:,2:]+full[:,:,:,:-2])
    t=full-full[:,:,2:3]
    envelope=(.046+.111*tilt[:,None])*(1.-.063*np.abs(np.arange(10)-4.45))
    crown=(.024*np.sin(3.53*np.arange(10))[:,None]-.123*(v*2)**4)
    full+=t*(envelope[:,:,None,None,None]+crown[None,:,None,:,None])
    shine=np.outer([.09,.28,.67,1.016,1.126,.909,.632],[.47,.808,.945,1.024,1.,.976,.902,.737,.385])
    mats=list(obj.data.materials)
    idx=np.array([3,3,2,1,0,0,1,2,3,3])
    fs=np.array(grid(9,7))
    polys=(fs[None]+np.arange(10)[:,None,None]*63).reshape(-1,4)
    hide(obj)
    o=cvplayer.surface('Enamel • arc at the switch',full.reshape(120,-1,3),
        polys,mats,obj.parent,mid=np.repeat(idx,len(fs)),level=1)
    attr=o.data.attributes.new(name='Bite shadow',type='FLOAT',domain='POINT')
    attr.data.foreach_set('value',np.float32(np.tile(shine.ravel(),10)))
    for i,mat0 in enumerate(mats):
        pin=principal(mat0).inputs['Base Color'].links[0].from_node.inputs[2]
        for j,f in enumerate([1.036,1.179,1.07]):
            pin.default_value[j]*=f*(1.+i*.031)

def shadow(s):
    # Keep highlights on the enamel, suppress reflections carried over
    # from the plate on the edge of the moving inner lip.
    obj=s.objects['Performance • skin']
    m=obj.data
    field=np.zeros(len(m.vertices),'f')
    assert m.materials[2].name.startswith('Mouth • recess')
    for q in m.polygons:
        if q.material_index==2:field[list(q.vertices)]=.958
    # A gradual, narrow transition towards the red lip. Retain the
    # rest of the expression texture, including the corners of the mouth.
    for e in m.edges:
        i,j=e.vertices
        if field[i]>.9 and field[j]==0.:field[j]=.217
        if field[j]>.9 and field[i]==0.:field[i]=.217
    attr=m.attributes.new('Vermilion • inner rim','FLOAT','POINT')
    attr.data.foreach_set('value',field)
    for mat0 in [m.materials[0]]:
        t=mat0.node_tree;bs=principal(mat0)
        tag=newnode(t,'ShaderNodeAttribute',(-564,1924));tag.attribute_name=attr.name
        for i,name in enumerate(('Emission Color','Base Color')):
            pin=bs.inputs[name]
            if pin.is_linked:
                q=blend(t,pin.links[0].from_socket,'331917',tag.outputs['Fac'],(-168,2046-i*294),'MULTIPLY')
                t.links.new(q,pin)

def corner_light(s):
    # Diffuse reflections on the inside corners of the curved shield.
    # Coordinates of the glints stay with the radius of the polished lip.
    m=s.objects['Wraparound lens'].active_material
    t=m.node_tree
    bs=principal(m)
    tc=newnode(t,'ShaderNodeTexCoord',(63,4362))
    tiny=newnode(t,'ShaderNodeSeparateXYZ',(238,4175))
    t.links.new(tc.outputs['Generated'],tiny.inputs[0])
    small=mathop(t,'SUBTRACT',tiny.outputs[0],.5,(441,4327))
    side=mathop(t,'ABSOLUTE',small,0.,(652,4147))
    u=mathop(t,'SUBTRACT',side,.417,(861,4262))
    v=mathop(t,'SUBTRACT',tiny.outputs[2],.244,(632,3875))
    scan=mathop(t,'MULTIPLY',u,2.61,(1054,4212))
    a=mathop(t,'SUBTRACT',v,scan,(1241,3983))
    q0=mathop(t,'MULTIPLY',a,a,(1432,4023))
    q1=mathop(t,'MULTIPLY',u,u,(1268,4281))
    q0=mathop(t,'MULTIPLY',q0,114.,(1624,4007))
    q1=mathop(t,'MULTIPLY',q1,381.,(1474,4345))
    dist=mathop(t,'ADD',q0,q1,(1849,4221))
    scale=mathop(t,'SUBTRACT',1.327,dist,(2012,4011),True)
    tint=newnode(t,'ShaderNodeVectorMath',(2207,3959))
    tint.operation='SCALE';tint.inputs[0].default_value=(.062,.081,.063)
    t.links.new(scale,tint.inputs['Scale'])
    pin=bs.inputs['Emission Color']
    combined=newnode(t,'ShaderNodeVectorMath',(2442,3692))
    combined.operation='ADD'
    t.links.new(pin.links[0].from_socket,combined.inputs[0])
    t.links.new(tint.outputs[0],combined.inputs[1])
    t.links.new(combined.outputs[0],pin)
    bs.location=(2769,2866)
    next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL').location=(3140,2610)

def finish(s):
    # The reflected instrument light runs along the lower moulding.
    for name,c,emission in [('Moulded plastic','e0e6d4',.093),
                         ('Worn shield • rim','c5e1e4',.36),
                         ('Moulded corners','b8c2bf',.165)]:
        m=bpy.data.materials[name];bs=principal(m)
        socket(bs,'Emission Color',color(c))
        socket(bs,'Emission Strength',emission)
        socket(bs,'Specular IOR Level',.452)
    # A pair of long softboxes travel along the rounded gasket. Keep
    # them on the actual curved rim, strongest near the outside corners.
    m=s.objects['Shield rim'].active_material
    tree=m.node_tree
    edge=principal(m)
    geo=newnode(tree,'ShaderNodeNewGeometry',(-1782,-512))
    tc=newnode(tree,'ShaderNodeTexCoord',(-1872,-1248))
    xyz=newnode(tree,'ShaderNodeSeparateXYZ',(-1680,-1264))
    tree.links.new(tc.outputs['Generated'],xyz.inputs[0])
    x,z=xyz.outputs[0],xyz.outputs[2]
    normal=geo.outputs['Normal']
    def lobe(vec,power,y):
        dot=vectorop(tree,'DOT_PRODUCT',normal,tuple(unitv(np.array([vec]))[0]),(-1510,y))
        rate=mathop(tree,'MAXIMUM',dot,.0,(-1300,y))
        return mathop(tree,'POWER',rate,power,(-1110,y))
    line0=lobe((-.321,-.958,.731),14.,-396)
    line1=lobe((-.129,-.677,-.711),12.,-683)
    spot=mathop(tree,'ADD',line0,mathop(tree,'MULTIPLY',line1,.727,(-935,-683)),(-735,-491))
    along=mathop(tree,'SUBTRACT',x,.5,(-1210,-1016))
    fall=mathop(tree,'MULTIPLY',along,along,(-917,-998))
    glow=mathop(tree,'MULTIPLY',fall,21.,(-692,-1057))
    glow=mathop(tree,'ADD',glow,.419,(-499,-1030))
    gain=mathop(tree,'MULTIPLY',glow,spot,(-359,-724))
    power=mathop(tree,'ADD',gain,.133,(-121,-762))
    tree.links.new(power,edge.inputs['Emission Strength'])
    socket(edge,'Coat Weight',.356)
    socket(edge,'Coat Roughness',.118)
    socket(edge,'Base Color',color('939d98'))
    # Shift the colour temperature under the viewing shield, maintaining
    # the key light on his smile and the material on his facial creases.
    m=bpy.data.materials['Dermis • doctor'];t=m.node_tree
    bs=principal(m)
    pin=bs.inputs['Emission Color']
    if pin.is_linked:
        xy=(-88,1174)
        screen=blend(t,pin.links[0].from_socket,'d8f0d6',.17,xy,'MULTIPLY')
        t.links.new(screen,pin)

def build(tag):
    path=BUILD/'lens14'/'28.blend'
    folder=DIR/'lens14'
    assert np.load(folder/'rays.npz')['source']==sha(path)
    data=np.load(folder/'light-board.npz')
    assert data['source']==SOURCE_SHA and data['rays']==sha(folder/'rays.npz')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    Set.N=120;Set.shot=28;Set.group=s.collection
    s.frame_set(1)
    visor(s,data);finish(s);dental_arch(s,data)
    shadow(s);corner_light(s)
    s.frame_set(1)
    s['version']=tag;s['provenance']=sha(path)
    s['visor adaptation']=sha(folder/'light-board.npz')
    configure(s,1080,54,'cpu')
    save(s,BUILD/tag/'28.blend')

if __name__=='__main__':
    tag=sys.argv[-1]
    assert tag.isalnum()
    build(tag)
