"""Study the silhouette of the right thumb under the work light in C30."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hall_wash import *
from neckline import readco,writeco

def apply(s,seed):
    glove=s.objects['Hand • black latex R']
    before=CACHE/'cast'/'glove_pad17.npz'
    after=CACHE/'cast'/f'glove_{seed}.npz'
    saved=np.load(before)
    now=np.load(after)
    assert sha(before)==str(now['before_web'])==s['Hand model']
    assert np.array_equal(saved['wrist_change'],now['wrist_change'])
    assert str(now['pose'])==str(saved['pose'])==s['Case trajectory']
    keys=glove.data.shape_keys.key_blocks
    assert len(keys)==len(now['hand'])==120
    for k,x,y in zip(keys,saved['hand'],now['hand']):
        assert np.array_equal(readco(k.data),x)
        writeco(k.data,y)
    writeco(glove.data.vertices,now['hand'][0])
    glove.data.update()
    s['Hand model']=sha(after)
    return glove
def stretched(glove,pressure,rough):
    # Map on the unbent hand once, so even small variations in the
    # material stay in the same place when the fingers curl.
    g=glove.data
    material=g.materials[0].copy()
    material.name='Protective latex • gathered over hand'
    g.materials[0]=material
    uv=g.attributes.new('Rubber before flexing','FLOAT_VECTOR','POINT')
    uv.data.foreach_set('vector',readco(g.shape_keys.key_blocks[0].data).ravel())
    b=channel(material.name)
    t=b.id_data
    read=newnode(t,'ShaderNodeAttribute',(-2124,2511))
    read.attribute_name=uv.name
    u=read.outputs['Vector']
    low=variation(t,u,35.,2.4,.623,(-1810,2790),.497)
    high=variation(t,u,246.,2.2,.538,(-1680,2439),.315)
    mix=blend(t,low,high,.285,(-1230,2642))
    base=mathop(t,'MULTIPLY',mix,.317,(-971,2654))
    gloss=mathop(t,'ADD',base,rough-.154,(-714,2681))
    t.links.new(gloss,b.inputs['Roughness'])
    # Wrinkles running across the back of the hand and the raised joints.
    lines=vectorop(t,'MULTIPLY',u,(.452,2.263,.914),(-1774,2030))
    ridge=variation(t,lines,51.,2.63,.427,(-1537,2146),.387)
    height=blend(t,ridge,high,.174,(-1214,2136))
    n=newnode(t,'ShaderNodeBump',(-821,2149))
    n.inputs['Distance'].default_value=.00197
    n.inputs['Strength'].default_value=pressure
    t.links.new(height,n.inputs['Height'])
    port=b.inputs['Normal']
    if port.is_linked:t.links.new(port.links[0].from_socket,n.inputs['Normal'])
    t.links.new(n.outputs[0],port)
    dark=ramp(t,mix,[(.29,'acafaa'),(.72,'ffffff')],(-853,2959))
    regrade(t,b.inputs['Base Color'],dark,(-437,2918))
    set_value(b,'Coat Roughness',.396)
def light(s,glove,amount,spec,rough,previous,pressure=0):
    # A narrow soft source grazing the rubber. Preserve the actor's facial light.
    cuff=s.objects['Rubber gauntlet']
    with group('Glove • reflected strip'):
        bounce(s,'Glove • over the radial joint',(-1.238,-3.566,1.473),(-.81,-3.13,.827),
               'c6e0e5',amount,.278,[glove,cuff],.871,.823)
    dim(s,[('Window falling across the fingertips',previous),
           ('Arm light on curled fingertips',previous),
           ('Fill over the steel worktop',previous)])
    b=adjust('Protective latex',(1.168,1.125,1.115),rough,spec,sheen=.034,coat=.102)
    set_value(b,'Coat Roughness',.319)
    if pressure:stretched(glove,pressure,rough)
def make(tag,label,*args):
    source=BUILD/'oil12'/'30.blend'
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene;Set.N=120;Set.shot=30;Set.group=s.collection
    s.frame_set(1)
    assert s['version']=='oil12'
    glove=apply(s,label)
    if len(args)>=8:
        from continuity30 import arm
        arm(s,glove,*args[5:])
    if args:light(s,glove,*args[:5])
    s['version']=tag;s['Before the web']=sha(source)
    configure(s,1080,54,'cpu')
    save(s,BUILD/tag/'30.blend')
if __name__=='__main__':
    tag,label,*args=sys.argv[sys.argv.index('--')+1:]
    make(tag,label,*map(float,args))
