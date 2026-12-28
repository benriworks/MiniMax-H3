"""Nagi in the plant. Use the original camera, performance and volume sequences."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from atmos import variation,blend,ramp,vectorop,mathop
from plant_masks import group as classify
from weight_of_news import channel,regrade

def set_value(bs,name,v):
    p=bs.inputs[name]
    for link in list(p.links):bs.id_data.links.remove(link)
    p.default_value=v
def adjust(name,gain=None,rough=None,spec=None,glow=None,sheen=None,coat=None):
    b=channel(name)
    if gain:regrade(b.id_data,b.inputs['Base Color'],gain,(196,1956))
    for k,v in [('Roughness',rough),('Specular IOR Level',spec),('Emission Strength',glow),('Sheen Weight',sheen),('Coat Weight',coat)]:
        if v is not None:set_value(b,k,v)
    return b
def bounce(s,name,where,at,c,power,w,members,h=None,specular=.48):
    L=area(name,where,at,c,power,w)
    if h:
        L.data.shape='RECTANGLE';L.data.size_y=h
    L.visible_camera=False
    L.data.specular_factor=specular
    L.data.volume_factor=.0
    if isinstance(members,tuple):
        members=[o for o in s.objects['Motion • nagi'].children_recursive if classify(o) in members]
    receivers=bpy.data.collections.new(name+' • receiving surfaces')
    for o in members:
        if o.type in ('MESH','CURVE') and not o.hide_render:receivers.objects.link(o)
    assert len(receivers.objects)>0
    L.light_linking.receiver_collection=receivers
    return L
def dim(s,values):
    for name,g in values:
        ob=s.objects[name]
        assert not ob.data.animation_data or not ob.data.animation_data.action
        ob.data.energy*=g

def corridor(s):
    # Maintain the shadow across the mask as she passes the strip light.
    for name,g,r in [('Graphite • rubber',(2.61,2.28,2.349),.658),('Breathing valve',(1.729,1.684,1.732),.592),
                 ('Edge of the seal',(1.621,1.643,1.739),.641),('C • 273030',(1.443,1.534,1.637),.671)]:
        adjust(name,g,r,.257)
    for name in ('Worn glove','Hand seams','Palm • cotton twill','Dark fleece • cuff','Sneaker • water-resistant'):
        if name in bpy.data.materials:adjust(name,(1.294,1.401,1.38),.84,.211,sheen=.05)
    dim(s,[('Glint on the hair',1.102),('Crown • hair light',1.064),('Catch in the eyes',1.382),
           ('Glint on the mask',.62),('Across the uniform',1.247),('Skin under the visor',1.39),
           ('Cold path lights',.842),('Upper duct rim',.913)])
    L=bounce(s,'Tube caught in the eyes',(-.41,-1.17,1.45),(.11,-.361,1.12),'ffe3d4',2.97,.682,(1,2),.387,.712)
    M=bounce(s,'Pale light on the valve',(.733,-1.173,1.124),(.113,-.461,1.106),'b9d8e5',3.596,.628,(9,10),.814)
    # Project the soft bounce in camera space, without parenting to the face.
    for f in [1,18,42,54,72,86,104,120]:
        s.frame_set(f)
        v=s.objects['Reconstructed skull • OpenCV'].matrix_world.translation.copy()
        for b,off in ((L,(-.489,-.759,.199)),(M,(.581,-.719,-.138))):
            b.location=v+V(off);aim(b,v);key(b,f,'location','rotation_quaternion')
    s.frame_set(1)
    bounce(s,'Light beyond the leaking pipe',(-.827,-.497,1.495),(.035,-.169,.68),'b8daec',22.94,.365,(4,5,6,8),1.36)
    bounce(s,'Pale metal wall',(.824,-1.216,.917),(.118,-.371,.614),'bbd5e6',16.841,.79,(4,5,6,8),1.293)
    bounce(s,'Skylight in the corridor',(.096,-2.082,1.381),(.072,-.198,.81),'c1dbea',5.458,.946,(4,5,6,8,9),.783)
    crew=s.objects['Motion • soldier']
    bounce(s,'Light from above the fallen man',(.142,-2.291,.93),(.298,-1.394,.217),'c0dfed',12.725,.81,list(crew.children_recursive),.642)
    adjust('Field cloth',(1.241,1.229,1.297),spec=.226)
    for name in ['Army enamel','Sentry • filter','Sentry • rubber','Tactical glove']:
        adjust(name,(1.314,1.298,1.372))
    adjust('Pullover • diagonal knit',(1.023,1.054,1.157),.855,.146,.0,.048,.0)
    L=bounce(s,'Overhead strip • shoulders',(-.523,.201,1.911),(.023,-.347,1.012),'bfdede',18.173,.216,(3,4,10),.721,.714)
    s.camera.data.dof.aperture_fstop=5.656

def concrete(s,n):
    # The drier stones scatter the reflected tubes. Leave very small pools
    # between the grains where the overhead light is sharp.
    for ob in s.objects:
        if ob.name.startswith('Expansion joints'):ob.hide_render=True
    b=channel('Oily floor');t=b.id_data
    geo=newnode(t,'ShaderNodeNewGeometry',(-2938,-2460)).outputs['Position']
    broad=variation(t,geo,2.62,5.1,.716,(-2538,-1742),.437)
    grains=variation(t,geo,52.31,6.193,.725,(-2524,-2196),.769)
    pits=variation(t,geo,131.41,5.048,.732,(-2524,-2606),.646)
    trickles=variation(t,geo,13.782,5.141,.534,(-2569,-3089),.545)
    edge=blend(t,broad,trickles,.329,(-2113,-1762))
    color1=ramp(t,edge,[(.212,'273132'),(.426,'343634'),(.476,'535553'),(.579,'5e625a'),(.678,'3e4945'),(.793,'282b25')],(-1844,-1993))
    color2=ramp(t,grains,[(.246,'171713'),(.398,'31372d'),(.477,'6f6b60'),(.526,'373f41'),(.679,'7a7f77')],(-1844,-2390))
    mix=blend(t,color1,color2,.273,(-1364,-2267))
    gain=(.575,.621,.531) if n==31 else (.459,.549,.578)
    t.links.new(blend(t,mix,gain,1.,(-968,-2092),'MULTIPLY'),b.inputs['Base Color'])
    roughness=ramp(t,edge,[(.221,(.397,)*3),(.45,(.626,)*3),(.487,(.448,)*3),(.512,(.367,)*3),
                          (.612,(.485,)*3),(.764,(.648,)*3)],(-1687,-1627))
    t.links.new(roughness,b.inputs['Roughness'])
    pools=ramp(t,edge,[(.264,(.0,)*3),(.489,(.019,)*3),(.529,(.076,)*3),(.57,(.436,)*3),
                         (.653,(.615,)*3),(.81,(.078,)*3)],(-1343,-1417))
    t.links.new(pools,b.inputs['Coat Weight'])
    socket(b,'Coat Roughness',.075)
    socket(b,'Specular IOR Level',.254 if n==31 else .164)
    socket(b,'Metallic',.017)
    normal=None
    for j,(val,d,k) in enumerate([(trickles,.0261,.56),(grains,.0148,.44),(pits,.00376,.387)]):
        a=newnode(t,'ShaderNodeBump',(-1276+j*247,-2682-j*198))
        socket(a,'Distance',d);socket(a,'Strength',k)
        t.links.new(val,a.inputs['Height'])
        if normal:t.links.new(normal,a.inputs['Normal'])
        normal=a.outputs['Normal']
        if j==1:t.links.new(normal,b.inputs['Coat Normal'])
    t.links.new(normal,b.inputs['Normal'])
    if n==31:
        dim(s,[('Reflected strip light',.489),('Fog reflector',.731),('Door light',.81),('Tank highlight',.867),
               ('Ceiling tube',.856),('Pool light',.891),('Ceiling tube.001',.703),('End of plant',.829)])
        L=s.objects['Reflected strip light']
        L.data.size=.091;L.data.size_y=1.118;L.location.x=.463;aim(L,(.389,-.229,.004))
    else:
        dim(s,[('Residue',.566),('Gas bounce',.55),('Ventilation',1.395),('Cool bounce',.715),('Ceiling tube',.627),
            ('Ceiling tube.001',.512),('End of plant',.789)])
        for q in s.objects:
            if q.name.startswith('Volume • Trailing gas'):
                q.location.z-=.125
                q.scale.z*=.802
                q.location.x-=.194

def recover_knit(s,n):
    jersey=adjust('Indigo • woven jersey',(1.589,1.312,1.193) if n==31 else (1.265,1.136,1.069),
                  .847,.119,.024 if n==31 else .015,.029,.001)
    t=jersey.id_data
    tc=newnode(t,'ShaderNodeTexCoord',(-2468,-2488))
    x=vectorop(t,'MULTIPLY',tc.outputs['Generated'],(1.,1.,2.719),(-2107,-2496))
    fibres=variation(t,x,62.94,2.575,.576,(-1878,-2231),.076)
    wool=ramp(t,fibres,[(.228,(.394,.408,.451)),(.409,(.693,.705,.742)),(.549,(1.27,1.294,1.352)),(.714,(1.928,1.877,1.814))],(-1523,-2232))
    regrade(t,jersey.inputs['Base Color'],wool,(181,-1276),.714)
    for item in t.nodes:
        if item.type=='BUMP':item.inputs['Strength'].default_value*=.72
    adjust('Charcoal • brushed cotton',(1.376,1.435,1.384) if n==31 else (.96,.938,.962),.883,.116,.013,.012,.012)
    for name in ('Hood seam','Dark fleece • cuff','Raised seam • hem','Cotton stitches','Hoodie cuff'):
        if name in bpy.data.materials:adjust(name,(1.41,1.38,1.339),.812,.129,.012,.016)
    for name in ('Quarter • stitched','Nubuck • charcoal','Toe • woven panel','Laces • woven','Midsole • fine ash'):
        if name in bpy.data.materials:adjust(name,(1.35,1.358,1.377) if n==31 else (.72,.72,.761),.623,.211)
    for name in ('Worn glove','Palm • cotton twill','Edge • jersey','Hand seams'):
        if name in bpy.data.materials:adjust(name,(.675,.684,.746),.876,.107,.001,.014,.0)

def pool(s,n):
    concrete(s,n)
    recover_knit(s,n)
    for name in ('Moulded silicone','Moulded rubber • worn edges','Vent rim'):
        b=adjust(name,(1.277,1.131,1.051) if n==31 else (1.164,1.088,.983),.647,.172)
        socket(b,'Metallic',.109 if n==31 else .066)
    adjust('Steel nose clip',(.79,.829,.829),.353,.189,.106)
    for k in ('R','L'):
        b=adjust('Iris • '+k,(1.29,1.097,1.09),.205,.102)
        b.inputs['Emission Strength'].default_value*=1.176
    for m in list(bpy.data.materials):
        if m.name.startswith(('Groom ','Soaked lock','Keratin ','Damp sideburn')):
            adjust(m.name,(.827,.784,.746),.452,.153,sheen=.0127,coat=.018)
    adjust('Lower lid • wet tissue',(1.47,.784,.725),.226,.291)
    adjust('Lid • warm edge',(1.485,.824,.788),.473,.235)
    dim(s,[('Edge right',.776 if n==31 else .652),('Opening in the pipe deck',.738),
           ('Eye light',1.158),('Top left',.924)])
    if n==31:
        bounce(s,'The pipes • arm above the water',(-.846,-.788,1.2),(.069,-.081,.416),'b7e1f4',36.137,.418,(4,5,6,7),1.284)
        bounce(s,'Reflection along the shoe',(.65,-1.027,.561),(.184,-.362,.086),'adccdc',14.82,.314,(4,5,6,7),.994)
        bounce(s,'Skylight across the collar',(.416,-.93,1.512),(.016,-.174,.639),'c5dceb',17.412,.712,(3,4),.656)
        bounce(s,'Light along the upper edge',(-.546,-.653,1.198),(-.125,-.224,.612),'81b5cc',17.36,.371,(11,),.981,.947)
        bounce(s,'Pale bounce under the brow',(.016,-.981,.813),(.076,-.117,.845),'ffebde',5.716,.648,(1,2),.441,.763)
        s.camera.data.dof.aperture_fstop=4.614
    else:
        bounce(s,'Diffuse bounce under the brow',(.354,-1.083,.841),(-.031,-.182,.917),'ffe9de',3.136,.711,(1,2),.547,.719)
        bounce(s,'Pipes above the shooting arm',(.967,-.814,1.124),(.134,-.136,.642),'dfd5ce',7.598,.814,(3,4,5),.683)
        s.camera.data.dof.aperture_fstop=6.433
        bounce(s,'Light from the vent over the pool',(-.854,-1.282,1.064),(.021,-.371,.727),'aacdd9',5.942,.693,(4,5,8,9),.726)
    adjust('Ankle • wet',(1.203,1.472,1.667),.681,.217)
    bounce(s,'A trace of water in the hair',(-.493,.287,1.54),(.018,-.112,1.011),'92c7db',5.28,.151,(10,),.39,.699)

def open_shot(n):
    base='sideH' if n==26 else 'joint6'
    p=BUILD/base/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    Set.N=120;Set.shot=n;Set.group=s.collection
    s.frame_set(1)
    assert sha(p)==str(np.load(CACHE/'cast'/f'plant_id_{n:02d}_{base}.npz')['scene'])
    s['Plant fit source']=sha(p)
    for v in bpy.data.volumes:
        if not v.is_sequence:continue
        v.filepath=str(Path(bpy.path.abspath(v.filepath)).resolve(strict=True))
    return s

def main(args):
    tag,*shots=args
    for cut in shots:
        shot,quality,*fit=cut.split(':')
        n,spp=int(shot),int(quality)
        s=open_shot(n)
        with group('The last turn • bounce and reflection'):
            from rain_fleece import tailor
            tailor(s,n)
            if n==26:corridor(s)
            else:
                pool(s,n)
                if fit:
                    from lean_forward import apply
                    apply(s,n,fit[0])
                    for mode in fit[1:]:
                        if mode.startswith('step'):
                            from balance_set import set_pose
                            set_pose(s,n,mode)
                        elif mode.startswith('cuff'):
                            from wet_cotton import garment
                            garment(s,n,mode)
                        elif mode.startswith('knit'):
                            from wet_cotton import shoulder
                            shoulder(s,n,mode)
            from rain_hair import comb,glass
            comb(s,n)
            if n==26:glass(s)
            elif fit and len(fit)>1 and fit[1]=='water':
                from shallow import after_rain
                after_rain(s,n,next((int(v[4:]) for v in fit if v.startswith('pool')),0))
            if 'edge' in fit:
                from sunbreak import hem
                hem(s,n)
            if any(v.startswith('pool') for v in fit):
                from amber_pool import lift
                lift(s,n,int(next(v[4:] for v in fit if v.startswith('pool'))))
        configure(s,1080,spp,'cpu')
        s['version']=tag
        save(s,BUILD/tag/f'{n:02d}.blend')
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:])
