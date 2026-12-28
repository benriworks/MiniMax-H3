"""C24. A sloping shoulder seam, inside of the hood, and strands at the crown.

Keep the exact geometry and deformation of the sleeve, hands and trousers.
The welt uses a scalar sampled on the cloth itself, including at subdivision.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from look_back import *

def setin(s):
    o=s.objects['Raglan • fleece']
    assert len(o.data.vertices)==25918
    tag='24 • seam across the shoulder'
    attr=o.data.attributes.new(name=tag,type='FLOAT',domain='POINT')
    a=np.full(len(o.data.vertices),.08,'f')
    q=read(o.data.vertices)[146*48:292*48].reshape(146,48,3)
    drift=.912*np.sin(np.arange(48)*np.pi/24-1.142)
    w=np.cumsum(norm(np.diff(q,axis=0,prepend=q[0:1])),axis=0)
    field=w-w[16]+.007*drift[None]
    a[146*48:292*48]=np.minimum(.08,np.maximum(-.08,field)).ravel()
    attr.data.foreach_set('value',a)
    m=o.data.materials[0].copy()
    m.name='Wool • shoulder seam'
    o.data.materials[0]=m
    tree=m.node_tree
    L=tree.links.new
    N=lambda name,x,y:newnode(tree,'ShaderNode'+name,(x,y))
    b=principal(m)
    pos=N('Attribute',-1290,-1100)
    pos.attribute_name=tag
    def lobe(source,offset,spread,y):
        offset0=N('Math',-1080,y);offset0.operation='ADD'
        L(source,offset0.inputs[0]);offset0.inputs[1].default_value=offset
        absolute=N('Math',-891,y);absolute.operation='ABSOLUTE'
        L(offset0.outputs[0],absolute.inputs[0])
        width=N('Math',-701,y);width.operation='MULTIPLY_ADD';width.use_clamp=True
        width.inputs[1].default_value=-1./spread
        width.inputs[2].default_value=1.
        L(absolute.outputs[0],width.inputs[0])
        return width.outputs[0]
    profile=lobe(pos.outputs['Fac'],0.,.0049,-1026)
    edging=lobe(pos.outputs['Fac'],-.0059,.00157,-1297)
    recess=lobe(pos.outputs['Fac'],.00406,.00343,-1542)
    def mathop(x,y,a,c,op):
        nd=N('Math',x,y);nd.operation=op
        L(a,nd.inputs[0]);L(c,nd.inputs[1])
        return nd.outputs[0]
    relief=mathop(-457,-1271,profile,edging,'MAXIMUM')
    relief=mathop(-266,-1271,relief,recess,'SUBTRACT')
    bump=N('Bump',-31,-1126)
    bump.inputs['Distance'].default_value=.00248
    bump.inputs['Strength'].default_value=.813
    L(relief,bump.inputs['Height'])
    if b.inputs['Normal'].is_linked:L(b.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    L(bump.outputs[0],b.inputs['Normal'])
    mix=N('MixRGB',-106,-760);mix.blend_type='MULTIPLY'
    mix.inputs[2].default_value=(.291,.294,.312,1.)
    L(recess,mix.inputs[0]);L(b.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    L(mix.outputs[0],b.inputs['Base Color'])
    o.data.update()

def binding(s):
    # Let the front roll hide the near side of the opening, leaving the
    # turned lining visible only where the back catches the wind.
    for ob in s.objects:
        if ob.hide_render:continue
        if ob.name.startswith(('Hood • slack and returned','Turned hood • hem','Overlocked seam')):
            def slack(p):
                x,y,z=p.T.copy()
                crest=cyc(z,.432,.521)*cyc(y,.023,.115)
                p[:,1]+=crest*(.018+.0059*np.sin(x*25.))
                p[:,2]-=crest*(.005+.013*cyc(x,.005,.112))
                p[:,1]-=cyc(y,.172,.213)*.005
            shape(ob,slack)
    hood=s.objects['Hood • slack and returned']
    m=mat('Hood • shaded interior','1b2531',.94,.01,grain=.102,scale=204,bump=.000214,luster=.006)
    i=len(hood.data.materials)
    hood.data.materials.append(m)
    for p in hood.data.polygons:
        if p.index//118<13:p.material_index=i

def tuft(s):
    # Fan one thin lock out with separate bends at the root. The leading
    # strands tilt first, then sweep aside. Leave the key timings untouched.
    o=s.objects['Parting • return']
    keys=o.data.shape_keys.key_blocks
    assert len(keys)==3
    t=np.linspace(0.,1.,31)[None,:,None,None]
    h=np.array([-.768,.64,.0])
    d=np.array([.64,.768,.0])
    for block in list(keys)[1:]:
        points=read(block.data).reshape(-1,31,2,3)
        rng2=np.random.default_rng(512)
        group=np.arange(len(points))%7
        side=np.array([-.047,-.036,-.018,-.004,.013,.025,.048])[group,None,None,None]
        side+=rng2.normal(0,.0037,size=side.shape)
        amp=np.sin(group*3.731+1.3)[:,None,None,None]
        floor=(.76-.49*cyc(abs(side),.016,.047))
        bend=.75*side*t**1.33+.0048*amp*np.sin(t*np.pi)
        points+=h*bend+d*(amp*.0067*t**1.8)
        points[:,:,:,2]+=((-abs(side)*.43+.014*amp)*cyc(t,.14,.947))[...,0]
        points[:,:,:,2]+=(.008*floor*np.sin(t*np.pi))[...,0]
        width=(points[:, :, 1]-points[:, :, 0])*.5
        radius=norm(width)
        normal=(.683*h+np.array([0.,0.,.715]))
        points[:,:,0]-=radius[...,None]*normal*.51
        points[:,:,1]+=radius[...,None]*normal*.51
        put_shape(block.data,points)
    o.data.update()

def build(tag):
    src=BUILD/'mist03'/'24.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    assert s['version']=='mist03'
    Set.N=120;Set.shot=24;Set.group=s.collection
    s.frame_set(1)
    setin(s);binding(s);tuft(s)
    s['version']=tag;s['previous']=sha(src)
    configure(s,1080,48,'cpu')
    save(s,BUILD/tag/'24.blend')
if __name__=='__main__':
    tag=sys.argv[-1]
    assert tag.isalnum()
    build(tag)
