"""Shape the sleeve edges, the iris catches and the reflected industrial lamps."""
from hall_wash import bounce,channel,adjust,set_value,dim,cyc,regrade
from cvplayer import *
def hem(s,n):
    c=s.objects
    cloth=c['Fleece • folds -1']
    # A narrow light to pick out the grazing folds, with less diffuse glare on
    # the front of the chest. Keep the torso in the shadow of the pipes.
    if n==26:
        dim(s,[('Crown • hair light',.651),('Glint on the hair',.64),('Overhead strip • shoulders',.748),
            ('Pale metal wall',.786),('Skylight in the corridor',.941),('Pale light on the valve',.972)])
        c['Cold slit across wet hair'].data.energy*=1.27
        c['Cold slit across wet hair'].data.size=.027
        bounce(s,'Thin light • across the upper sleeve',(.748,.013,1.873),(.07,-.236,.872),'bdd9de',36.79,.142,(4,5),.694,.734)
        bounce(s,'Thin light • from the other pipe',(-.642,-.043,1.636),(.061,-.251,.778),'afd8ea',27.4,.148,(4,5),.739,.768)
        bounce(s,'Wet cotton • edging the leg',(-.77,.162,.738),(.021,-.187,.458),'a1dced',18.61,.214,(7,),.532,.712)
        bounce(s,'Leather • broken edge',(.642,-1.153,.318),(-.071,-.271,.277),'abcbd5',7.827,.326,(6,8),.447,.74)
        b=channel('Pullover • diagonal knit')
        socket(b,'Specular IOR Level',.173);socket(b,'Roughness',.691)
        for m in c['Swept crown • damp hairs'].data.materials:
            b=channel(m.name)
            socket(b,'Coat Weight',.0091)
            socket(b,'Roughness',.27)
            socket(b,'Anisotropic IOR Level',.672)
        return

    from palm_turn import grip
    grip(s,n)
    adjust('Indigo • woven jersey',(.984,1.038,1.004),.683,.222,coat=.003)
    adjust('Steel nose clip',(.531,.568,.587),.517,.124,.027)
    adjust('Moulded silicone',(1.265,1.047,.99),.614,.143)
    adjust('Temperature • fingertips',(1.339,1.09,.961),.552,.227)
    adjust('Palm • cotton twill',(.562,.592,.578),.84,.114,.0,.004)
    adjust('Dark fleece • cuff',(.83,.828,.849),.852,.127)
    b=channel('Indigo • woven jersey')
    # Keep the weave and reduce the low-frequency cloud pattern.
    for node in b.id_data.nodes:
        if node.type=='MIX_RGB' and abs(node.location.y+1276)<.01:node.inputs[0].default_value=.319
    for name in ('Ankle • wet','Laces • woven','Tongue • woven','Nubuck • charcoal','Toe • woven panel','Quarter • stitched'):
        if name in bpy.data.materials:
            if name.startswith('Ankle'):
                adjust(name,(.829,.856,.927),.662,.151)
            else:adjust(name,(.751,.791,.793),.421,.31,coat=.117)
    for m in c['Swept crown • damp hairs'].data.materials:
        b=channel(m.name)
        socket(b,'Coat Roughness',.118)
        socket(b,'Roughness',.247)
        socket(b,'Anisotropic IOR Level',.631)
    c['Cold slit across wet hair'].data.energy*=1.33
    c['Cold slit across wet hair'].data.size=.027
    if n==31:
        c['Fog reflector'].data.specular_factor=.067
        c['Neon fog'].data.specular_factor=.026
        c['Edge right'].data.specular_factor=.176
        c['Reflected strip light'].data.energy*=.427
        bounce(s,'Thin light • lifted elbow',(.859,.427,1.164),(.162,-.096,.766),'d2e5eb',31.137,.142,(3,4,5),.791,.748)
        bounce(s,'Pipe glint • left knee',(.647,.132,.957),(-.005,-.166,.511),'98d5dc',21.49,.15,(7,6),.553,.568)
        bounce(s,'Splash glint • trailing knee',(-.729,.113,.726),(-.06,-.302,.29),'87b8d3',18.14,.296,(7,6),.673,.52)
        bounce(s,'High strip • crossed laces',(-.011,-1.282,.913),(.128,-.399,.049),'a9e5f6',4.47,.323,(6,),.128,.819)
        bounce(s,'Streak • far sleeve',(-.691,.148,1.314),(-.17,-.087,.612),'cee3ea',8.56,.217,(4,5),.478,.763)
        bounce(s,'Lift • moving hand',(.276,-1.063,.682),(-.047,-.331,.419),'ffd1b3',3.42,.471,(8,),.453,.811)
        bounce(s,'A strip reflected in water',(-.37,-.982,1.373),(.086,-.213,.357),'b0d5ea',9.36,.244,(7,),.472,.623)
    else:
        flash(s)
        c['Residue'].data.specular_factor=.083
        c['Gas bounce'].data.specular_factor=.054
        c['Ventilation'].data.energy*=1.38
        c['Gas bounce'].data.color=color('cbf4cc')[:3]
        c['Residue'].data.color=color('cbe499')[:3]
        ground=c['Polished concrete']
        puddle=c['Ripples in the shallow pool']
        L=bounce(s,'Vent spill • back of hall',(-.895,-.523,.921),(.071,.388,.0),'76cfda',13.611,.86,[ground,puddle],1.546,.01)
        L.data.specular_factor=.0
        L=bounce(s,'Vent spill • cheek',(-.777,-1.151,1.173),(.023,-.07,.813),'8ac8de',4.091,.527,(1,2),.374,.632)
        bounce(s,'Cotton • shadowed knee',(-.653,-1.469,.631),(0,-.183,.219),'9acada',3.69,.356,(7,),.533,.758)
        bounce(s,'Thin light • coming through',(.721,.297,1.273),(.092,-.263,.693),'a9dfea',18.713,.152,(4,5,3,7),.647,.696)
        bounce(s,'Rise of the left arm',(.641,-.983,.872),(.091,-.28,.656),'f1dede',3.74,.536,(4,5),.263,.814)
        bounce(s,'Faint reflection • hardware',(-.613,-.763,1.136),(.0,-.228,.786),'c9dcea',12.37,.278,(11,),.646,.763)
        bounce(s,'Thumb and binding',(.172,-1.167,.847),(.031,-.21,.744),'ffcebb',9.068,.545,(8,),.418,.689)
        bounce(s,'Two shoes',(.499,-.89,.466),(.0,-.221,.053),'78c2da',6.81,.341,(6,),.273,.578)
    s.frame_set(1)

def flash(s):
    # One exposed frame. Uncover the centre and retain an irregular luminous rim.
    c=s.objects
    lamp=c['Burst']
    for f,u in [(1,43.9),(2,0.),(120,0.)]:
        lamp.data.energy=u;key(lamp.data,f,'energy')
    lamp.data.color=color('ff9c5c')[:3]
    lamp.data.shadow_soft_size=.089
    L=bounce(s,'A pulse on the cheek',(-.313,-.714,1.276),(.01,-.168,.993),'ff8447',1.652,.462,(1,2),.196,.241)
    for f,k in [(1,16.818),(2,0.),(120,0.)]:
        L.data.energy=k;key(L.data,f,'energy')
    for o in c:
        if o.name.startswith('Volume • Flash'):
            mult=.829 if 'tongue' in o.name else 1.
            o.scale.x*=.634*mult
            o.scale.y*=.723*mult
            o.scale.z*=.674*mult
            if 'tongue' in o.name:
                o.location.x*=.728
                o.location.z=.049+(o.location.z-.049)*.837
        if o.name.startswith('Incandescent gas'):
            o.scale.z*=1.27
    for k in bpy.data.materials['Plume Flash haze'].node_tree.nodes:
        if k.type=='MATH' and abs(k.location.x-492)<.01:k.inputs[1].default_value=2.963
    s.frame_set(1)
