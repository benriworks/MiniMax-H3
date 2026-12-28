"""Procedural effects in object space. The original plates are never composited into the shots."""
from atmos import *

def vapor_material(label,c,density,glow=0,frequency=4,soft=.44,flow=(.1,.04,.43),detail=4.1):
    """Wind-advected, continuous noise with radial attenuation, no volume cache dependency."""
    Set.scene.cycles.volume_biased=True
    Set.scene.cycles.volume_max_steps=112
    Set.scene.cycles.volume_step_rate=2.1
    name='Plume '+label
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.use_nodes=True
    t=m.node_tree;t.nodes.clear()
    target=newnode(t,'ShaderNodeOutputMaterial',(1330,181))
    volume=newnode(t,'ShaderNodeVolumePrincipled',(1040,175))
    socket(volume,'Color',color(c));socket(volume,'Anisotropy',.116)
    socket(volume,'Density Attribute','');socket(volume,'Color Attribute','')
    t.links.new(volume.outputs[0],target.inputs['Volume'])
    coord=newnode(t,'ShaderNodeTexCoord',(-1210,106)).outputs['Generated']
    center=vectorop(t,'SUBTRACT',coord,(.5,.5,.5),(-1010,527))
    radius=vectorop(t,'LENGTH',center,(0,0,0),(-804,531))
    fade=newnode(t,'ShaderNodeMapRange',(-573,600))
    fade.interpolation_type='SMOOTHERSTEP'
    fade.inputs['From Min'].default_value=max(.025,.5-soft)
    fade.inputs['From Max'].default_value=.499
    fade.inputs['To Min'].default_value=1;fade.inputs['To Max'].default_value=0
    t.links.new(radius,fade.inputs['Value'])
    a=newnode(t,'ShaderNodeVectorMath',(-977,124));a.operation='SUBTRACT'
    t.links.new(coord,a.inputs[0])
    for f in (1,Set.N):
        a.inputs[1].default_value=V(flow)*timeat(f)
        key(a.inputs[1],f,'default_value')
    no=variation(t,a.outputs[0],frequency,detail,.624,(-770,141),.56)
    v=ramp(t,no,[(.283,(0,0,0)),(.476,(.183,)*3),(.647,(.94,)*3),(.81,(1,1,1))],(-535,129))
    if 14<=Set.shot<=18 or Set.shot==23 or (Set.shot in (31,32) and label in ('Flakes','Burst of steam','Hall mist')) or (Set.shot==25 and label=='Toxic haze') or (Set.shot==26 and label.startswith('Fumes')) or (Set.shot==27 and label in ('Thin sulphur','Rising from the pipe')) or (Set.shot==24 and label not in ('Base jet','Stack mouth')):
        v=ramp(t,no,[(.385,(0,0,0)),(.461,(.014,)*3),(.536,(.213,)*3),(.635,(.908,)*3),(.747,(1,1,1))],(-529,-129))
    if Set.shot==36 and label=='Day':
        v=ramp(t,no,[(.216,(.231,)*3),(.473,(.357,)*3),(.817,(.661,)*3)],(-529,-129))
    h=mathop(t,'MULTIPLY',v,fade.outputs[0],(-154,271))
    amount=mathop(t,'MULTIPLY',h,density,(138,376))
    t.links.new(amount,volume.inputs['Density'])
    if glow:
        socket(volume,'Emission Color',color(c))
        t.links.new(mathop(t,'MULTIPLY',amount,glow,(492,208)),volume.inputs['Emission Strength'])
    m.cycles.volume_sampling='DISTANCE'
    return m
def plume(label,p,size,m,parent=None,rot=(0,0,0)):
    o=box('Volume • '+label,p,(1,1,1),m,parent,rot=rot)
    o.scale=size
    o.display_type='WIRE'
    return o
def impacts(p,t0,power=1,seed=5,scale=1):
    rng=random.Random(seed)
    p=V(p)
    with group('Impact • %.2fs'%t0):
        hot=mat('Hot spark','ffda90',.28,.07,glow=15)
        warm=mat('Amber spark','ff8a2d',glow=5.7)
        debris=mat('Loose concrete','a39a8b',.8)
        steel=mat('Scorch','14181c',.86)
        flash=point('Ricochet',p+V((0,0,.091)),'ffb34c',83,.134)
        pit=ball('Mark',p+V((0,0,.001)),(.064,.06,.009),steel,n=16,k=9)
        fire=ball('Flash',p+V((0,0,.042)),(.08,.07,.07),hot)
        for f in sorted(set([1,Set.N]+list(range(max(1,round(24*t0)-3),min(Set.N,round(24*t0)+13))))):
            t=timeat(f)-t0
            u=path(t,(-.043,0),(0,1),(.052,.86),(.139,.045),(.205,0))
            flash.data.energy=166*u*power*scale;key(flash.data,f,'energy')
            put(fire,f,sc=(.059*u*power+.00001,.037*u+.00001,.038*u+.00001))
            put(pit,f,sc=V((.062,.046,.006))*max(.0001,ease(t,-.017,.041)))
        for i in range(14):
            v=V((rng.gauss(-.021,.086),rng.gauss(.001,.041),rng.uniform(.031,.215)))
            blade=lathe('Flash shard',[(0,.015),(.43,.006),(1,.0001)],rng.choice([hot,warm]),loc=p)
            blade.rotation_mode='QUATERNION';blade.rotation_quaternion=v.to_track_quat('Z','Y')
            for f in sorted(set([1,Set.N]+list(range(max(1,round(24*t0)-1),min(Set.N,round(24*t0)+9))))):
                dt=timeat(f)-t0
                k=max(.0001,path(dt,(-.03,0),(.036,1),(.093,.473),(.154,0)))
                put(blade,f,sc=(k,k,v.length*k))
        for i in range(80):
            a=rng.uniform(0,pi2);v=rng.uniform(.563,3.467)*scale
            vel=V((cos(a)*v-.39,sin(a)*v,rng.uniform(.69,3.264)*scale))
            life=rng.uniform(.22,.675);d=rng.uniform(.0,.084)
            o=ball('Spark',p,.0045,rng.choice([hot,hot,warm,debris]),n=8,k=5)
            o.visible_shadow=False
            frames=sorted(set([1,Set.N]+list(range(max(1,round(24*t0)-1),min(Set.N,round(24*(t0+life+d+.16))+1)))))
            for f in frames:
                t=timeat(f)-t0-d
                g=V((0,0,-9.8))
                u=max(0,min(t,life))
                pos=p+vel*u+g*(.5*u*u)
                r=.00605*power*(1-.63*u/life) if 0<t<life and pos.z>=p.z else .000001
                put(o,f,pos,(vel+g*u).to_track_quat('Z','Y'),(r,r,r*(1 if i%3 else 4.6)))
        m=vapor_material('Dust','abc3d4',5.25,.48,4.45,flow=(-.325,.05,.53))
        dust=plume('Dust',p,(1,1,1),m)
        for f in Set.frames(3):
            t=timeat(f)-t0
            u=sat(t/2.046)
            ctr=p+V((-.694*u+.13*sin(u*3.1),.27*u,.063+.56*u))
            alpha=.09+.91*ease(t,-.02,.389)*ease(t,2.042,.596)
            dust.hide_render=(t<-.08 or t>1.98);key(dust,f,'hide_render')
            put(dust,f,ctr,sc=V((.446+u*2.18,.551+u*.834,.712+.506*u))*alpha*scale)
def line_between(o,p,q,f,width):
    p=V(p);q=V(q);d=q-p
    put(o,f,(p+q)*.5,d.to_track_quat('Z','Y'),(width,width,max(.00001,d.length)))
def make_line(label,m,parent=None):
    return cyl(label,(0,0,0),1,1,m,parent,8)


def updraft(label,centre,dims,col='dae8a8',concentration=24):
    """Wind-advected plume with one evolving volume rather than a stack of fog shells.
    The radial profile is broken by the curl at each scale. Only one shader is sampled
    per ray-march step. World +Y is the line of the grating.
    """
    Set.scene.cycles.volume_biased=True;Set.scene.cycles.volume_max_steps=108
    Set.scene.cycles.volume_step_rate=1.66
    m=bpy.data.materials.new(label);m.use_nodes=True
    t=m.node_tree;t.nodes.clear()
    output=newnode(t,'ShaderNodeOutputMaterial',(2377,356))
    volume=newnode(t,'ShaderNodeVolumePrincipled',(2030,356))
    socket(volume,'Color',color(col));socket(volume,'Anisotropy',.083)
    socket(volume,'Density Attribute','');socket(volume,'Color Attribute','')
    t.links.new(volume.outputs[0],output.inputs['Volume'])
    g=newnode(t,'ShaderNodeTexCoord',(-1380,409)).outputs['Generated']
    loc=vectorop(t,'SUBTRACT',g,(.64,.5,.268),(-1178,416))
    s=newnode(t,'ShaderNodeVectorMath',(-969,379));s.operation='MULTIPLY'
    t.links.new(loc,s.inputs[0])
    flow=newnode(t,'ShaderNodeVectorMath',(-932,-362));flow.operation='SUBTRACT'
    t.links.new(g,flow.inputs[0])
    for f in Set.frames(20):
        u=timeat(f)/5
        s.inputs[1].default_value=(2.269-u*.721,.36,1.931-.437*u)
        key(s.inputs[1],f,'default_value')
        flow.inputs[1].default_value=(-.218*u,-.193*u,.851*u)
        key(flow.inputs[1],f,'default_value')
    pt=vectorop(t,'MULTIPLY',flow.outputs[0],(2.13,3.74,1.0),(-743,-385))
    no=newnode(t,'ShaderNodeTexNoise',(-506,-313))
    for k,value in [('Scale',2.47),('Detail',5.41),('Roughness',.583),('Distortion',.784)]:socket(no,k,value)
    t.links.new(pt,no.inputs[0])
    shift=vectorop(t,'SUBTRACT',no.outputs['Color'],(.519,.5,.54),(-251,37))
    curl=vectorop(t,'MULTIPLY',shift,(1.432,.646,1.45),(-68,26))
    r=newnode(t,'ShaderNodeVectorMath',(151,359));r.operation='ADD'
    t.links.new(s.outputs[0],r.inputs[0]);t.links.new(curl,r.inputs[1])
    rad=vectorop(t,'LENGTH',r.outputs[0],(0,0,0),(343,367))
    fade=ramp(t,rad,[(.08,(1,1,1)),(.237,(.768,)*3),(.412,(.037,)*3),(.509,(0,0,0))],(540,371),'EASE')
    f2=variation(t,pt,9.36,3.9,.527,(175,-391),.59)
    ww=mathop(t,'MULTIPLY',f2,.323,(541,-121))
    v=mathop(t,'ADD',ww,no.outputs[0],(779,-195))
    sw=ramp(t,v,[(.535,(0,0,0)),(.603,(.042,)*3),(.684,(.78,)*3),(.751,(1,1,1))],(987,-174),'EASE')
    rgb=ramp(t,v,[(.52,'74874b'),(.639,'91a66d'),(.759,col),(.857,'faf9c4')],(1305,-334))
    t.links.new(rgb,volume.inputs['Emission Color'])
    occ=mathop(t,'MULTIPLY',fade,sw,(1320,306))
    den=mathop(t,'MULTIPLY',occ,concentration,(1567,421))
    t.links.new(den,volume.inputs['Density'])
    t.links.new(mathop(t,'MULTIPLY',den,.388,(1764,137)),volume.inputs['Emission Strength'])
    m.cycles.volume_sampling='DISTANCE'
    return plume(label,centre,dims,m)


def beam_material():
    # A local scattering approximation with animated orientation, radial falloff and soft edges.
    Set.scene.cycles.volume_biased=True
    m=bpy.data.materials.new('Search beam | mist');m.use_nodes=True
    t=m.node_tree;t.nodes.clear()
    output=newnode(t,'ShaderNodeOutputMaterial',(1276,150))
    volume=newnode(t,'ShaderNodeVolumePrincipled',(890,150))
    socket(volume,'Color',color('b9d1d8'));socket(volume,'Anisotropy',.21)
    socket(volume,'Emission Color',color('e0f4ff'));socket(volume,'Density Attribute','');socket(volume,'Color Attribute','')
    t.links.new(volume.outputs[0],output.inputs['Volume'])
    axes=newnode(t,'ShaderNodeTexCoord',(-1230,284)).outputs['Generated']
    pt=vectorop(t,'SUBTRACT',axes,(.5,.5,.0),(-1017,277))
    xy=vectorop(t,'MULTIPLY',pt,(2,2,0),(-811,391))
    rad=vectorop(t,'LENGTH',xy,(0,0,0),(-606,371))
    z=newnode(t,'ShaderNodeSeparateXYZ',(-799,36));t.links.new(pt,z.inputs[0])
    scale=mathop(t,'MULTIPLY',z.outputs[2],.916,(-612,35))
    denom=mathop(t,'ADD',scale,.084,(-431,28))
    h=mathop(t,'DIVIDE',rad,denom,(-213,287))
    e=ramp(t,h,[(0,'ffffff'),(.461,'dce5ed'),(.711,'8692a3'),(.949,'242b34'),(1,'000000')],(-14,264),'EASE')
    if Set.shot==23:
        falloff=ramp(t,z.outputs[2],[(0,'ffffff'),(.575,'ffffff'),(.849,'434343'),(1,'000000')],(-106,-146),'EASE')
        e=mathop(t,'MULTIPLY',e,falloff,(136,236))
    den=mathop(t,'MULTIPLY',e,.225,(303,371))
    fall=mathop(t,'POWER',denom,1.296,(174,74))
    lum=mathop(t,'DIVIDE',e,fall,(312,132))
    flux=mathop(t,'MULTIPLY',lum,.823,(539,151))
    flux.node.name='Beam power'
    t.links.new(den,volume.inputs['Density']);t.links.new(flux,volume.inputs['Emission Strength'])
    t.links.new(volume.outputs[0],output.inputs['Volume'])
    m.cycles.volume_sampling='DISTANCE'
    return m
class Beam:
    def __init__(self):
        self.o=lathe('Cone of light',[(0,.084),(1,1)],beam_material(),n=48)
        self.o.display_type='WIRE'
        self.l=light('SPOT','Moving searchlight',(0,0,0),None,'d0e6ff',13244,.17,10.6)
        self.l.data.spot_blend=.643
        self.source=ball('Searchlight source',(0,0,0),.061,mat('White hot','d6fcff',.17,glow=16.5))
    def pose(self,f,p,q,r=.94,energy=8254):
        d=V(q)-V(p)
        extension=1.238 if Set.shot==23 else 1
        put(self.o,f,p,d.to_track_quat('Z','Y'),(r*extension,r*extension,d.length*extension))
        put(self.source,f,p)
        if Set.shot==23:
            m=self.o.data.materials[0].node_tree
            strength=m.nodes['Beam power']
            k=strength.inputs[1];k.default_value=.836-.517*ease(f,88,117);k.keyframe_insert('default_value',frame=f)
        put(self.l,f,p,d.to_track_quat('-Z','Y'))
        l=self.l.data;l.energy=energy;l.spot_size=atan(r*.823/d.length)*2
        key(l,f,'energy','spot_size')
