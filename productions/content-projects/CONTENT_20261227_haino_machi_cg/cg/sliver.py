"""Reflect a distant fluorescent tube in the two layers of water in C31."""
from cvplayer import *
from hall_wash import channel,adjust,set_value,regrade
from atmos import blend,variation,ramp,mathop,vectorop

def wake(b,wet,level):
    # Project only the narrow high-frequency reflection. The moving surface,
    # the objects crossing it and the real drop shadows are still shaded in 3D.
    t=b.id_data
    g=newnode(t,'ShaderNodeNewGeometry',(-6681,11381))
    P=g.outputs['Position'];incoming=g.outputs['Incoming']
    u=vectorop(t,'DOT_PRODUCT',P,(1.,.068,0.),(-6421,11732))
    v=vectorop(t,'DOT_PRODUCT',P,(.0,1.,0.),(-6421,11477))
    a=vectorop(t,'DOT_PRODUCT',incoming,(1.,.068,0.),(-6382,11211))
    z=vectorop(t,'DOT_PRODUCT',incoming,(0.,0.,1.),(-6371,10942))
    axis=mathop(t,'DIVIDE',a,mathop(t,'MAXIMUM',z,.128,(-6138,10933)),(-5853,11138))
    x=mathop(t,'SUBTRACT',u,mathop(t,'MULTIPLY',axis,.421,(-5594,11115)),(-5348,11603))
    cx=mathop(t,'SUBTRACT',x,.347,(-5139,11546))
    # Broken pebbles cover the reflection at the edges. Their phase is spatial.
    pos=vectorop(t,'MULTIPLY',P,(.64,1.16,1.),(-5648,10583))
    speckle=variation(t,pos,194.3,1.557,.518,(-5037,10166),.626)
    crag=variation(t,pos,65.18,1.937,.482,(-4931,10618),.432)
    c=mathop(t,'SUBTRACT',crag,.5,(-4723,10972))
    offset=mathop(t,'MULTIPLY',c,.249 if wet else .311,(-4461,10973))
    move=vectorop(t,'DOT_PRODUCT',g.outputs['True Normal'],(1.539,-.832,.0),(-4811,11354))
    shift=mathop(t,'ADD',offset,move,(-4243,11151))
    spread=mathop(t,'ABSOLUTE',mathop(t,'ADD',cx,shift,(-3977,11309)),None,(-3731,11319))
    lum=mathop(t,'SUBTRACT',1.,mathop(t,'MULTIPLY',spread,11.42 if wet else 9.72,(-3498,11274)),(-3229,11228),True)
    dim=mathop(t,'SUBTRACT',1.,mathop(t,'MULTIPLY',spread,4.1,(-3498,10978)),(-3229,10931),True)
    strong=mathop(t,'MULTIPLY',lum,lum,(-2953,11204))
    lit=mathop(t,'ADD',strong,mathop(t,'MULTIPLY',dim,.092,(-2943,10938)),(-2694,11167))
    gap=mathop(t,'MULTIPLY',mathop(t,'SUBTRACT',speckle,.494,(-2917,10451)),12.76,(-2656,10428),True)
    fall=mathop(t,'MULTIPLY',mathop(t,'SUBTRACT',2.763,v,(-3697,11851)),.754,(-3462,11932),True)
    hot=mathop(t,'MULTIPLY',lit,gap,(-2379,10813))
    win=mathop(t,'MULTIPLY',hot,fall,(-2122,11157))
    beam=mathop(t,'MULTIPLY',win,4.11 if wet else 1.367,(-1804,11271))
    tint=blend(t,'bbe1fd',beam,1.,(-1527,10891),'MULTIPLY')
    t.links.new(tint,b.inputs['Emission Color']);set_value(b,'Emission Strength',1.)
    regrade(t,b.inputs['Coat Weight'],(.147,)*3 if wet else (.027,)*3,(-923,10381))
    set_value(b,'Metallic',.003)
    set_value(b,'Specular IOR Level',.021 if wet else .019)
    set_value(b,'Coat Roughness',.138)

def glimmer(s,level):
    for name,wet in [('Oily floor',False),('Flooded service hall',True)]:
        wake(channel(name),wet,level)
    # Reduce the diffuse strip from the temporary bounce and retain its colour.
    for name in ('Practical reflected in the channel','Reflected strip light','Overhead strip in the water'):
        ob=s.objects[name]
        ob.data.energy*=.41
    s.frame_set(1)
