"""C36. Match the low sun, spill off the jambs and moving volumetric light."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from renderlib import still
from gate import gateaperture
from hall_wash import adjust,bounce
from atmos import ramp,variation
from weight_of_news import regrade
from effects import vapor_material,plume

def multiple(data,specs):
    # Collect the original curves before changing any animated lamp data.
    exposures=[]
    for f in range(1,121):
        data.frame_set(f)
        exposures.append([data.objects[k].data.energy for k in specs])
    for f,row in enumerate(exposures,1):
        t=(f-1)/24.
        w=min(1.,gateaperture(t)/.385)
        for (k,v),power in zip(specs.items(),row):
            item=data.objects[k].data
            sc=v(t,w) if callable(v) else v
            item.energy=sc*power
            key(item,f,'energy')
    data.frame_set(1)
def power_socket(node,key):
    plug=node.inputs[key]
    assert plug.is_linked
    mul=plug.links[0].from_node
    assert mul.type=='MATH' and mul.operation=='MULTIPLY'
    return mul.inputs[1]
def footprint(dimming):
    bs=adjust('Oily floor',(dimming,dimming*.92,dimming*.88),.787,.063,coat=.0021)
    bs.inputs['Metallic'].default_value=.031
    tree=bs.id_data
    ao=tree.nodes.new('ShaderNodeAmbientOcclusion')
    ao.location=(-514,-1195)
    ao.samples=5
    ao.inputs['Distance'].default_value=.287
    ao.only_local=False
    p=tree.nodes.new('ShaderNodeMath');p.operation='POWER'
    p.location=(-303,-1191)
    tree.links.new(ao.outputs['AO'],p.inputs[0])
    p.inputs[1].default_value=2.16
    k=tree.nodes.new('ShaderNodeMixRGB');k.blend_type='MULTIPLY'
    k.location=(-84,-1211)
    k.inputs[0].default_value=.959
    tree.links.new(bs.inputs['Base Color'].links[0].from_socket,k.inputs[1])
    tree.links.new(p.outputs[0],k.inputs[2])
    tree.links.new(k.outputs[0],bs.inputs['Base Color'])
def mineral():
    # Dry, uneven concrete in the service hallway picks up the grazing sunlight.
    b=adjust('Industrial floor',(.433,.55,.732),.816,.091)
    tree=b.id_data
    pos=tree.nodes.new('ShaderNodeNewGeometry');pos.location=(-1150,-942)
    grain=variation(tree,pos.outputs['Position'],13.8,5.,.729,(-950,-1100),.161)
    chips=ramp(tree,grain,[(.266,'555e67'),(.412,'8b989c'),(.552,'e7e3df'),(.603,'fffcfa')],(-705,-1037))
    regrade(tree,b.inputs['Base Color'],chips,(-288,-1037),.694)
    bump=tree.nodes.new('ShaderNodeBump');bump.location=(-270,-1435)
    bump.inputs['Strength'].default_value=.823
    bump.inputs['Distance'].default_value=.0096
    normal=b.inputs['Normal']
    if normal.is_linked:tree.links.new(normal.links[0].from_socket,bump.inputs['Normal'])
    tree.links.new(grain,bump.inputs['Height'])
    tree.links.new(bump.outputs[0],normal)

def grade(s,power,warm,density,diff,direct,dim):
    q=s.objects
    if dim:footprint(dim)
    L=lambda name:q[name].data
    # Lose the flat fill on the vestibule step by step as the light narrows.
    multiple(s,{'Afterlight':lambda t,w:.652-.295*w,
           'Cold on the inner wall':lambda t,w:(1.246-.767*w**2)*(1.-.64*exp(-((t-1.597)/.682)**2))+.317*(1.-ease(t,.226,1.3)),
           'Warm on the inner wall':lambda t,w:(1.018-.378*w**2)*(1.-.59*exp(-((t-1.57)/.631)**2)),'Courtyard bounce':.671,
           'By the track':.818,'Rim on ironwork':.856,
           'Rim of the door':1.16,'Backlight':.789,
           'Shaft of late light':lambda t,w:.891-.536*exp(-((t-1.664)/.738)**2),'Floor bounce':.613,
           'Through the gap':2.37,'Light under door':1.48,'Pool at the door':lambda t,w:2.309+.747*ease(w,.011,.351),
           'Handle reflection':.63,'Hood rim':2.139,'Cool edge':2.114,
           'Spill on the back':lambda t,w:2.197-1.214*ease(t,1.46,2.37)})
    # Lower, less diffuse light makes the walking contact legible on the step.
    key0=q['Sun'];aim(key0,(.39,-.16,1.322))
    key0.data.color=color('ffda9b')[:3]
    key0.data.energy=power
    key0.data.angle=R(diff)
    mineral()
    adjust('Oxidized sheet',(.53,.635,.703),.711,.187)
    adjust('Sunk panel',(1.022,1.162,1.216),.802,.213)
    adjust('Pump casing',(.51,.498,.487),.652,.147)
    adjust('Scoured cast iron',(.44,.487,.507),.621,.192)
    cast=q['Motion • nagi'].children_recursive
    evening=bounce(s,'Through the arch',(.688,1.725,1.693),(.068,.322,1.241),
                   'ffe6af',1.,.154,cast,1.17,.874)
    pool=bounce(s,'On worn concrete',(-.498,.353,.726),(.1,-.611,.036),
                '77b7f3',1.,.766,[q['Dry interior']],None,.833)
    if direct>0.:
        # The distant sun sits behind the courtyard wall. Use a second source
        # just inside the courtyard to throw the edge and the actor's shadow
        # in the same direction as the sliver in the reference.
        amber=light('SPOT','Ray across the floor',(1.113,2.057,1.511),(-.447,-.772,.099),'ffd89a',direct,.057,37.)
        amber.data.spot_blend=.549
        amber.data.volume_factor=.221
        amber.data.specular_factor=.326
        L('Sun across the threshold').color=color('ffe4bf')[:3]
        L('Through the gap').color=color('9cd5ff')[:3]
        L('By the track').color=color('618da7')[:3]
        L('Light under door').color=color('e1f4ff')[:3]
        L('Light well').diffuse_factor=.871
    for n,c in [('Light well','ffe7a4'),('Front of the building','fff5c7'),
                ('Hood rim','ffeac4'),('Courtyard bounce','e2f2ff'),('Pool at the door','a1c4de')]:
        L(n).color=color(c)[:3]
    bs=adjust('Chalk wall',(.991,.944,.813),glow=2.678)
    bs.inputs['Emission Color'].default_value=color('ffe98d')
    well=adjust('Light well',glow=7.44)
    P=bpy.data.materials['Plume Day']
    scatter=next(x for x in P.node_tree.nodes if x.type=='PRINCIPLED_VOLUME')
    scatter.inputs['Color'].default_value=color('fff4cb')
    scatter.inputs['Emission Color'].default_value=color('ffdcab')
    power_socket(scatter,'Density').default_value=.214
    mist=bpy.data.materials['Plume Dust at the door']
    dust=next(x for x in mist.node_tree.nodes if x.type=='PRINCIPLED_VOLUME')
    dust.inputs['Color'].default_value=color('fff1d8')
    dust.inputs['Anisotropy'].default_value=.354
    # A volume entirely inside the set, moving independently of the camera.
    m=vapor_material('Sun shaft','ffdeb1',density,.08,2.117,.468,(.021,-.068,.054),3.51)
    plume('Low sun',(-.235,-.286,1.601),(2.532,1.684,4.91),m)
    haze=next(x for x in m.node_tree.nodes if x.type=='PRINCIPLED_VOLUME')
    haze.inputs['Anisotropy'].default_value=.328
    # The last visible light is the cool slit above the courtyard. A thin
    # indoor column of scattering dust catches it after the doors close.
    strand=vapor_material('Between panels','81bfee',.01,.011,1.92,.407,(.006,.002,.029),2.131)
    plume('Last clear light',(.025,-.384,1.842),(.649,.891,6.75),strand)
    rim=next(x for x in strand.node_tree.nodes if x.type=='PRINCIPLED_VOLUME')
    rim.inputs['Emission Color'].default_value=color('7ac8ff')
    for f in range(1,121):
        t=(f-1)/24.
        w=min(1.,gateaperture(t)/.385)
        dusk=ease(t,3.237,4.417)
        for plug,a,b in ((well.inputs['Emission Color'],'ffe489','9adaff'),
                          (bs.inputs['Emission Color'],'ffe98d','bae0fd')):
            plug.default_value=tuple(k*(1.-dusk)+h*dusk for k,h in zip(color(a),color(b)))
            key(plug,f,'default_value')
        for k,value in [('Density',.045*dusk),('Emission Strength',.262*dusk)]:
            plug=power_socket(rim,k)
            plug.default_value=value;key(plug,f,'default_value')
        if direct>0.:
            amber.data.energy=direct*(.873+.127*w)
            key(amber.data,f,'energy')
            hot=color('ffeace')
            cool=color('a5dbff')
            factor=ease(t,2.69,4.43)
            for socket0 in (haze.inputs['Emission Color'],scatter.inputs['Emission Color']):
                socket0.default_value=tuple(a*(1.-factor)+b*factor for a,b in zip(hot,cool))
                key(socket0,f,'default_value')
        peak=exp(-((t-1.745)/.721)**2)
        evening.data.energy=(8.+823.*exp(-((t-1.965)/.419)**2))*ease(t,.772,1.38)
        key(evening.data,f,'energy')
        pool.data.energy=22.17*w**.617+2.8
        key(pool.data,f,'energy')
        for plug,value in [(power_socket(haze,'Density'),density*max(.013,w)**.67),
          (power_socket(haze,'Emission Strength'),warm*(.761+.215*peak)*w**.81),
          (power_socket(dust,'Density'),(.489-.289*peak)*w**.817+.04),
          (power_socket(dust,'Emission Strength'),.027*w),
          (power_socket(scatter,'Emission Strength'),1.168+2.28*ease(t,1.24,3.573)+7.66*ease(t,3.043,4.097))]:
            plug.default_value=value;key(plug,f,'default_value')
    s.frame_set(1)

def work(tag,frames,width='270',samples='9',power='9.5',warm='.19',density='.15',diff='3.4',direct='0',dim='0'):
    path=BUILD/'ebb5'/'36.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    Set.N=120;Set.shot=36;Set.group=s.collection
    s.frame_set(1)
    grade(s,*map(float,(power,warm,density,diff,direct,dim)))
    s['version']=tag
    s['undergate']=sha(path)
    configure(s,1080,54,'cpu')
    save(s,BUILD/tag/'36.blend')
    if frames!='none':
        configure(s,int(width),int(samples),'cpu')
        still(s,list(map(int,frames.split(','))),DAILY/tag/'36')
if __name__=='__main__':work(*sys.argv[sys.argv.index('--')+1:])
