"""C19. Keep the high frequency labial motion and lightly articulate the inner mouth.
The source measurements are luminance only, never a projected photograph.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from weight_of_news import regrade
from anchor_finish import mixrgb
from hall_wash import bounce

def pts(data):
    co=np.empty(3*len(data),np.float32)
    data.foreach_get('co',co)
    return co.reshape(-1,3)
def tone(mat0):
    return next(g for g in mat0.node_tree.nodes if g.type=='BSDF_PRINCIPLED')
def smooth(t,width):
    distance=(np.arange(len(t))[None,:]-np.arange(len(t))[:,None])/width
    bell=np.exp(-.5*distance**2)
    return (bell/bell.sum(1,keepdims=True))@t
def modulation(bs,level):
    socket0=bs.inputs['Emission Strength']
    assert not socket0.is_linked
    for f,v in enumerate(level,1):
        socket0.default_value=float(v)
        key(socket0,f,'default_value')
def support(s,signal,teethgain,shorten,base,front,rouge):
    arc=s.objects['Enamel • arc']
    skin=s.objects['Performance • skin']
    interior=s.objects['Oral cavity']
    assert len(interior.data.vertices)==505 and len(arc.data.vertices)==504
    # Retain just a little of the original irregularity of the incisal edge.
    for i,block in enumerate(arc.data.shape_keys.key_blocks):
        q=pts(block.data).reshape(8,7,9,3)
        q[:,2:]-=(q[:,2:]-q[:,1:2])*shorten
        v=np.float32(q).ravel()
        block.data.foreach_set('co',v)
        if i==0:arc.data.vertices.foreach_set('co',v)
    shade=np.outer([.131,.31,.622,.922,.985,.871,.631],[.718,.858,.962,.993,1.,.986,.954,.849,.702])
    arc.data.attributes['Bite shadow'].data.foreach_set('value',np.float32(np.tile(shade.ravel(),8)))
    # Only adjust reflected brightness in the visible interval. Short closed
    # consonants have no reliable area to sample. Smooth over the neighbouring images.
    opened=np.clip((signal[:,0]-.69)/2.78,0.,1.)
    bright=smooth((opened*np.clip(signal[:,1]/74.,.18,1.44)+(1.-opened)*.68),.792)
    middle=smooth((opened*np.clip(signal[:,3]/75.,.32,1.4)+(1.-opened)*.783),.834)
    for j,m in enumerate(arc.data.materials):
        bs=tone(m)
        modulation(bs,teethgain*np.maximum(.012,bright**2.36-.109))
        tint=bs.inputs['Base Color'].links[0].from_node.inputs[2]
        rgb=tint.default_value[:]
        for f,z in enumerate(bright,1):
            k=.326+.674*min(1.,z/.872)**1.588
            tint.default_value=tuple(q*k for q in rgb[:3])+(1.,)
            key(tint,f,'default_value')
        socket(bs,'Specular IOR Level',.059)
        socket(bs,'Roughness',.483)
    m=interior.active_material
    bs=tone(m)
    socket(bs,'Emission Color',color('65252a'))
    socket(bs,'Base Color',color('492327'))
    socket(bs,'Specular IOR Level',.072)
    modulation(bs,base*middle**1.53)
    # A soft rounded surface inside the jaw, with the front edge tucked behind
    # the lower lip. The upper teeth project in front of it.
    gj=np.stack([pts(block.data) for block in interior.data.shape_keys.key_blocks]).reshape(120,5,101,3)
    v=np.linspace(0.,1.,11)[None,:,None,None]
    x=np.linspace(-1,1,75)[None,None,:,None]
    top=gj[:,0:1,13:88]
    bottom=gj[:,-1:,13:88]
    lead=np.clip(.493+(.865-middle[:,None,None,None])*.195+.237*x*x+.016*np.cos(x*5.),.32,.891)
    g=lead+(1.-lead)*v
    tongue=top+(bottom-top)*g
    bulge=(1.-x*x)**1.71*np.sin(v*np.pi)**.741
    tongue[:,:,:,1]-=(.00015+.000745*bulge[:,:,:,0])
    tongue[:,:,:,2]+=.000127*bulge[:,:,:,0]*opened[:,None,None]
    blush=mat('Inside lower lip','593236',.642,.018,glow=.6)
    t=surface('Speech • tongue',tongue,grid(75,11),blush,interior.parent,level=1)
    b=tone(blush)
    socket(b,'Emission Color',color('895c5a'))
    socket(b,'Specular IOR Level',.144)
    modulation(b,front*middle**2.14)
    fold=np.array([.218,.32,.568,.781,.925,1.,1.027,1.08,1.096,1.151,1.2])[:,None]
    w=fold*(.36+.64*(1.-x[0,:,:,0]**2)**.615)
    attr=t.data.attributes.new('Shade of lip','FLOAT','POINT')
    attr.data.foreach_set('value',np.float32(w).ravel())
    a=b.id_data.nodes.new('ShaderNodeAttribute')
    a.attribute_name=attr.name;a.location=(-812,-672)
    regrade(b.id_data,b.inputs['Emission Color'],a.outputs['Fac'],(-564,-667))
    # The lower vermilion should continue into the tongue without a hard black edge.
    m=tone(skin.data.materials[0]);tree=m.id_data
    local=tree.nodes.new('ShaderNodeAttribute');local.attribute_name='Rose and taupe';local.location=(-1512,-5973)
    sep=tree.nodes.new('ShaderNodeSeparateXYZ');sep.location=(-1319,-5951)
    tree.links.new(local.outputs['Vector'],sep.inputs[0])
    pin=m.inputs['Emission Color']
    lifted=mixrgb(tree,pin.links[0].from_socket,(rouge*.179,rouge*.102,rouge*.109,1.),
              sep.outputs[1],-633,-5882,'ADD')
    tree.links.new(lifted,pin)

def makeup(s):
    # Both catchlights already track the animated iris in its own coordinates.
    # A tiny reflective rectangle is otherwise lost when the 27 mm eye covers 18 pixels.
    for side in 'RL':
        m=tone(s.objects['Sclera and cornea • '+side].active_material)
        b=m.inputs['Emission Color'].links[0].from_node
        if b.blend_type=='MULTIPLY':b=b.inputs[1].links[0].from_node
        a=b.inputs[1].links[0].from_node
        assert all(x.blend_type=='ADD' for x in [a,b])
        a.inputs[2].default_value=(1.09,1.28,1.392,1.)
        b.inputs[2].default_value=(.237,.214,.197,1.)
        socket(m,'Specular IOR Level',.069)
        socket(m,'Coat Weight',.068)
    ob=s.objects['Performance • skin']
    bs=tone(ob.material_slots[0].material)
    tree=bs.id_data
    # Slightly cool the fill on the cheeks and temper the fringe shadow.
    xyz=pts(ob.data.vertices)
    local=xyz[:,2]
    def gate(f):return f*f*(3.-2.*f)
    fringe=gate(np.clip((local-.079)/.031,0.,1.))*gate(np.clip((-xyz[:,1]-.018)/.048,0.,1.))
    attr=ob.data.attributes.new('Softbox • edge','FLOAT','POINT')
    attr.data.foreach_set('value',np.float32(fringe))
    p=tree.nodes.new('ShaderNodeAttribute');p.location=(-1800,-6349);p.attribute_name=attr.name
    pin=bs.inputs['Emission Color']
    warm=mixrgb(tree,pin.links[0].from_socket,(.012,.034,.037,1.),p.outputs['Fac'],-1320,-6432,'ADD')
    tree.links.new(warm,pin)
    socket(bs,'Specular IOR Level',.168)
    regrade(tree,bs.inputs['Base Color'],(1.049,1.063,1.129),(627,-5079))
    bounce(s,'Key • autocue',(-.561,-.563,1.596),(-.383,-.13,1.182),'fff5eb',
                 .666,.263,[ob],.152,.79)
    adjust=tone(s.objects['Neckline'].active_material)
    regrade(adjust.id_data,adjust.inputs['Base Color'],(1.022,1.065,1.106),(629,-331))
    # Both surfaces share one shader. Use the same soft clavicle and tendon
    # values in local space, including their overlap below the neck.
    for name in ['Neck','Neckline']:
        o=s.objects[name]
        x,y,z=pts(o.data.vertices).T
        k=np.abs(x-.0013)
        path=.013+(z-.511)*.374
        taper=np.exp(-((z-.542)/.057)**2)
        value=1.+taper*(.132*np.exp(-((k-path)/.0063)**2)-.167*np.exp(-((k-path+.0124)/.0098)**2))
        value+=.097*np.exp(-((z-.49-.23*k)/.012)**2)-.124*np.exp(-((z-.515-.261*k)/.0091)**2)
        value-=.178*np.exp(-((z-.507)/.014)**2-(k/.00934)**2)
        val=o.data.attributes.new('Clavicular shading','FLOAT','POINT')
        val.data.foreach_set('value',np.float32(1.+.752*(value-1.)))
    tree=adjust.id_data
    patch=tree.nodes.new('ShaderNodeAttribute')
    patch.location=(132,-4340);patch.attribute_name='Clavicular shading'
    for k,pin in enumerate(['Base Color','Emission Color']):
        regrade(tree,adjust.inputs[pin],patch.outputs['Fac'],(477,-4295-314*k))

def newsroom(s):
    # The guide rulings in the original desk file sat below the last sheet.
    # Use separate geometry, flush with the paper and below the fingers.
    page=s.objects['Breaking news | printed copy.003']
    top=page.location.z+page.dimensions.z*.5
    for o in [item for item in s.objects if item.name.startswith('Lines') and item.type=='MESH']:
        j=int(o.name.split('.')[-1]) if '.' in o.name else 0
        o.location.z=top+.000047
        o.dimensions.y=.0022 if j in (3,10) else .00197
        o.location.x=-.239-.009*cos(j*1.31)
        o.dimensions.x=.176+.025*cos(j*1.31)
        o.rotation_euler.z=page.rotation_euler.z
    for j in range(4):
        p=s.objects['Breaking news | printed copy'+('' if j==0 else f'.{j:03d}')]
        stock=mat('News desk • vellum '+str(j),['d9d5cf','c7d1de','e0d9ca','f2f2ed'][j],.757,.013,glow=.158)
        p.data.materials[0]=stock
    pen=s.objects['Pen']
    nib=mat('Clip • brushed silver','bfc3cd',.231,.837)
    for i,z in enumerate([.025,.052,.066]):
        cyl('Ballpoint • band',(0,0,z),.00623,.00184 if i<2 else .0046,nib,pen,36)
    box('Clip on pen',(.00569,0,.041),(.0027,.00341,.042),nib,pen,bev=.00091)

def work(tag,teethgain=.648,shorten=.173,base=.349,front=1.328,rouge=.357):
    src=BUILD/'read14'/'19.blend'
    scan=ROOT/'qa/v01/announcer/tone-reference.npz'
    readings=np.load(scan)
    assert str(readings['sha'])==sha(MASTER)
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene;Set.N=120;Set.shot=19;Set.group=s.collection
    s.frame_set(1)
    support(s,readings['readings'],teethgain,shorten,base,front,rouge)
    newsroom(s)
    makeup(s)
    s['version']=tag
    s['studio base']=sha(src)
    s['Syllable timing and luminance']=sha(scan)
    configure(s,1080,46,'cpu')
    save(s,BUILD/tag/'19.blend')
if __name__=='__main__':
    name,*p=sys.argv[sys.argv.index('--')+1:]
    work(name,*map(float,p))
