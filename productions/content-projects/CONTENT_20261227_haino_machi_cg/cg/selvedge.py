"""Woven shoulder binding. Stitch spacing stays in the material frame during a lift."""
from cvplayer import *


def woven():
    label='Narrow weave • sides and selvedge'
    width=336
    height=832
    x=(np.arange(width,dtype='f')+.5)/width
    y=(np.arange(height,dtype='f')[:,None]+.5)/height
    rng=np.random.default_rng(30451)
    rim=np.minimum(x,1.-x)[None,:]
    def bell(v,w):return np.exp(-np.square(v/w))
    def edge(p,s):return bell(rim-p,s)
    full=cyc(rim,.049,.081)
    bias=y+.0013*np.cos(14*x)+.00091*np.sin(57.*x+pi2*y)
    fibre=np.sin(pi2*(x*81.+.24*np.sin(11*pi2*y)))
    rib=np.cos(pi2*134.*bias)
    diagonal=np.cos(pi2*(26.*x+43.*bias))
    nav=np.cos(pi2*(32.*x-.3*np.sin(23.*bias)))
    fuzzy=rng.normal(size=(height,width)).astype('f')
    mark=.021*np.sin(pi2*6*bias+2.*x)+.024*np.cos(4.*x-23*pi2*bias)
    loom=.071*nav+.069*rib+.04*fibre+.039*diagonal*full+.047*fuzzy+mark
    bar=bell((bias*24.0)%1.-.5,.332)
    thread=edge(.105,.0116)*bar+edge(.157,.0077)*np.roll(bar,4,axis=0)
    chord=edge(.071,.012)+.17*edge(.215,.021)
    trough=edge(.082,.017)+.673*edge(.133,.012)
    # Cross-stitch the reinforcing tab at an interval of 148 mm.
    patch=cyc(bias,.089,.103)*cyc(bias,.314,.301)*cyc(rim,.18,.195)
    line1=bell(bias-.106-.283*(x-.191),.0056)
    line2=bell(bias-.288+.283*(x-.191),.0056)
    line3=bell(bias-.107,.005)+bell(bias-.286,.005)
    end=patch*(line1+line2+line3)*(.654+.346*np.sin(pi2*(32.*x+22.*bias)))
    fold=.041*np.sin(x*63.-19.*y)+.034*np.cos(x*82.+2*pi2*y)
    light=.263+loom+fold+.108*full+.108*patch+.28*chord-.162*trough+.632*thread+.27*end
    raised=.32+loom*.51+.128*full+.124*patch+.254*chord-.236*trough+.371*thread+.268*end
    val=np.stack([light,raised,.59+loom*.51-.261*thread,np.ones_like(light)],axis=-1)
    img=bpy.data.images.new(label,width=width,height=height,alpha=False,float_buffer=False)
    img.colorspace_settings.name='Non-Color'
    img.pixels.foreach_set(np.ascontiguousarray(np.clip(val,0.,1.),dtype='f').ravel())
    img.update();img.pack()
    web=mat(label,'1d2730',.688,luster=.177)
    nt=web.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    inp=newnode(nt,'ShaderNodeUVMap',(-1293,388));inp.uv_map='Weft'
    image=newnode(nt,'ShaderNodeTexImage',(-1021,363));image.image=img;image.interpolation='Linear'
    nt.links.new(inp.outputs[0],image.inputs[0])
    spl=newnode(nt,'ShaderNodeSeparateColor',(-736,212))
    nt.links.new(image.outputs[0],spl.inputs[0])
    tone=newnode(nt,'ShaderNodeValToRGB',(-492,301));r=tone.color_ramp
    for i,(p,c) in enumerate([(.024,'090e11'),(.278,'131d24'),(.449,'1e2830'),(.634,'293a42'),(.878,'617079'),(.991,'89958f')]):
        e=r.elements[i] if i<2 else r.elements.new(p);e.position=p;e.color=color(c)
    nt.links.new(spl.outputs[0],tone.inputs[0])
    nt.links.new(tone.outputs[0],bs.inputs['Base Color'])
    bump=newnode(nt,'ShaderNodeBump',(-434,-116))
    socket(bump,'Strength',.469);socket(bump,'Distance',.00174)
    nt.links.new(spl.outputs[1],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    nt.links.new(spl.outputs[2],bs.inputs['Roughness'])
    socket(bs,'Sheen Weight',.063);socket(bs,'Sheen Roughness',.78)
    socket(bs,'Specular IOR Level',.221)
    return web


def binding(o,material,tube,scale):
    n,m=tube.shape[1:3]
    assert m==14
    # Work on the original lattice so that the fabric follows all 120 poses.
    path=tube.mean(2)
    length=np.median(norm(np.diff(path,axis=1)),axis=0)
    u=.5+.5*np.cos(np.arange(m)*pi2/m)
    y=np.r_[0.,np.cumsum(length)]/(.148*scale)
    uv=np.stack([np.broadcast_to(u,(n,m)),np.broadcast_to(y[:,None],(n,m))],-1).reshape(-1,2)
    mesh=o.data
    layer=mesh.uv_layers.new(name='Weft')
    ids=np.empty(len(mesh.loops),np.int32)
    mesh.loops.foreach_get('vertex_index',ids)
    layer.data.foreach_set('uv',np.float32(uv[ids]).ravel())
    mesh.materials[0]=material
    mesh.materials[1]=material
    o.modifiers[-1].uv_smooth='PRESERVE_BOUNDARIES'
    mesh.update()


def applique(a):
    # The front pocket's zip and pull are on its exterior. Hardware stays with
    # the existing rigid pack. No change to strap, buckle or hand coordinates.
    pack=a.s.objects['Pack • canopy']
    for layer in ['Ripstop • carbon black','Flap • secondary','Binding • graphite','Padded load straps']:
        fabric=bpy.data.materials.get(layer)
        if not fabric:continue
        nt=fabric.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        socket(bs,'Sheen Weight',.082 if layer.startswith('Ripstop') else .049)
        socket(bs,'Sheen Roughness',.679)
        socket(bs,'Specular IOR Level',.296)
        socket(bs,'Roughness',.818)
        co=newnode(nt,'ShaderNodeTexCoord',(-2051,1186))
        grain=newnode(nt,'ShaderNodeTexNoise',(-1765,963))
        socket(grain,'Scale',263.1);socket(grain,'Detail',4.72);socket(grain,'Roughness',.711)
        nt.links.new(co.outputs['Object'],grain.inputs[0])
        dust=newnode(nt,'ShaderNodeValToRGB',(-1372,1295))
        for e,x,c in zip(dust.color_ramp.elements,(.264,.725),('070d11','475861')):
            e.position=x;e.color=color(c)
        nt.links.new(grain.outputs[0],dust.inputs[0])
        aniso=newnode(nt,'ShaderNodeMixRGB',(-612,1226))
        aniso.inputs[0].default_value=.513
        if bs.inputs['Base Color'].links:nt.links.new(bs.inputs['Base Color'].links[0].from_socket,aniso.inputs[1])
        else:aniso.inputs[1].default_value=bs.inputs['Base Color'].default_value[:]
        nt.links.new(dust.outputs[0],aniso.inputs[2]);nt.links.new(aniso.outputs[0],bs.inputs['Base Color'])
        raised=newnode(nt,'ShaderNodeBump',(-523,864))
        socket(raised,'Strength',.478);socket(raised,'Distance',.00106)
        nt.links.new(grain.outputs[0],raised.inputs['Height'])
        if bs.inputs['Normal'].links:nt.links.new(bs.inputs['Normal'].links[0].from_socket,raised.inputs['Normal'])
        nt.links.new(raised.outputs[0],bs.inputs['Normal'])
    m=mat('Case • flat fell','1d292f',.64,grain=.54,scale=136,bump=.00052)
    zip0=mat('Zip • blackened nickel','38454a',.52,.43,grain=.344,scale=166,bump=.00034)
    flat=mat('Zip • shadow','080d13',.768)
    trim=mat('Zip • weathered cord','764238',.583,grain=.72,scale=412,bump=.00062)
    thread=mat('Thread • edge','566165',.679,grain=.51,scale=242,bump=.00011)
    root=empty('Fold • pocket opening',parent=pack)
    def point(t):
        return np.array([-.117+.234*t,.1217-.00237*abs(t*2.-1.)**4,
                         .0888+.0027*cos(4.11*t-.312)+.0096*(1.-t)])
    guide=np.linspace(0.,1.,69)
    curve=np.array([point(t) for t in guide])
    line('Track on gusset',curve,.00464,flat,root,bz=False)
    for z in (-.0068,.0068):
        line('Facing • ripstop',curve+[0,0,z],.00348,m,root,bz=False)
    batch=Batch('Eyelets • black nickel',root)
    for i,t in enumerate(guide):
        p=point(t)
        batch.b(p+[0,.00371,(-1)**i*.00173],(.00229,.00161,.0041),zip0)
        if i%2==1:
            for d in (-.0117,.0117):
                batch.b(p+[0,.00047,d],(.00441,.00074,.00078),thread)
    batch.done()
    xyz=point(.183)
    slide=empty('Pendant • clothing zip',xyz,root)
    box('Slider • cast',(.0,.005,0),(.015,.0071,.011),zip0,slide,.0026)
    hoop('Loop • zip',(.0,.008,-.004),.00453,.00136,zip0,slide,(0,6,90))
    line('Short cord',[(-.003,.009,-.009),(-.0045,.0128,-.018),(-.0018,.0157,-.029),
         (.003,.0162,-.029),(.006,.012,-.018),(.002,.009,-.009)],.00157,trim,slide)
    box('Rubber zip grip',(.002,.016,-.033),(.0109,.0055,.017),m,slide,.00257,(-8,-8,3))
    for j in (0,1,2):box('Pull ridges',(.0018,.0186,-.0312-j*.003),(.0084,.00144,.00091),thread,slide,.00032)
    for f in a.age:
        t=float(f)
        impulse=cyc(t,11,22)*cyc(t,70,44)
        slide.rotation_euler=deg((-7.-18.6*impulse*(.54+.46*sin(.387*t)),13.9*impulse*sin(.503*t),.0))
        key(slide,int(f),'rotation_euler')
    a.s.frame_set(1)
