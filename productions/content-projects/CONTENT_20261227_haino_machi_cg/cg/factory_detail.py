"""Dress the reverse set and match the scale of the spray to the kneecap."""
from cvplayer import *
from hall_wash import bounce,adjust,channel,dim,regrade,set_value
from atmos import variation,blend,ramp,mathop,vectorop

def reverse(s,wet):
    # Two tall conduits, with cracked inspection paint, seen behind her ear.
    b=Batch('Service • conduit return')
    metal=mat('Grit on pipe wall','4d5c61',.671,.369,.017,grain=.61,scale=57.11,bump=.00273)
    dark=mat('Black rubber stops','181e21',.62,.13,.009,grain=.312,scale=248,bump=.00113)
    edge=mat('Duct • edge','728087',.512,.489,.009,grain=.446,scale=107,bump=.00147)
    paint=mat('Scraped steel','3f484d',.718,.187,.013,grain=.537,scale=73,bump=.00183)
    fleck=mat('Panel • orange diode','eb713c',.39,.277,.741)
    for x,y,r in [(-1.543,2.944,.124),(-1.332,2.979,.042),(-1.131,3.25,.054),(-.09,3.215,.076)]:
        b.pipe((x,y,.0),(x,y,3.492),r,metal,32)
        for z in [.37,1.727,2.84]:
            for a,c,sz,m in [(-.08,-.053,1.33,paint),(-.053,-.03,1.21,dark),(-.029,.033,1.33,edge),(.031,.048,1.07,paint)]:
                b.pipe((x,y,z+a),(x,y,z+c),r*sz,m,32)
    b.b((-.19,3.57,1.13),(1.19,.278,1.543),paint)
    b.b((-.19,3.405,1.13),(1.103,.051,1.414),dark)
    b.b((-.19,3.358,1.13),(1.021,.049,1.37),metal)
    for j in range(7):
        z=1.143+.064*j
        b.b((-.205,3.287,z),(.872,.093,.026),paint)
        b.b((-.205,3.305,z-.023),(.857,.021,.019),dark)
    b.b((-.12,3.247,.943),(1.364,.283,.078),edge)
    b.pipe((-1.41,3.266,.47),(.364,3.266,.47),.059,paint,26)
    for j in range(5):
        x=-.49+.134*j
        b.b((x,3.305,1.022),(.088,.081,.043),dark)
        b.b((x,3.24,1.022),(.036,.071,.019),fleck if j in [1,4] else edge)
    ob=b.done(.0033)
    lb=bounce(s,'Window on the service panel',(-1.561,1.163,1.773),(-.819,3.122,.929),'70c2d3',21.461,.493,[ob],1.262,.77)
    lb.data.specular_factor=.973
    dim(s,[('Ventilation',.679),('Vent spill • cheek',1.289),('Cotton • shadowed knee',.773),('Lateral light along the hem',.887)])
    s.camera.data.dof.aperture_fstop=5.68
    # Place the steam lower along the floor, while the billow behind her
    # shoulder occupies the upper left of the cut.
    for v in s.objects:
        if v.name.startswith('Trailing gas'):
            v.scale.z*=.805
            v.location.z*=.848
    L=s.objects['A pulse on the cheek']
    L.location=(-.182,-.893,1.253)
    for f,u in [(1,56.35),(2,0.),(120,0.)]:
        L.data.energy=u;key(L.data,f,'energy')
    L.data.color=color('ffa35c')[:3]
    L.data.size=.568;L.data.size_y=.39

def markings(m,power):
    b=channel(m.name)
    t=b.id_data
    x=newnode(t,'ShaderNodeNewGeometry',(-4269,7773)).outputs['Position']
    # Stencilled paint survives on raised patches of concrete near the raised walkway.
    xy=vectorop(t,'SUBTRACT',x,(-.593,-.242,0.),(-3863,7772))
    u=vectorop(t,'DOT_PRODUCT',xy,(1.,0.,0.),(-3627,7721))
    inside=mathop(t,'ABSOLUTE',u,None,(-3429,7784))
    band=mathop(t,'LESS_THAN',inside,.118,(-3232,7682))
    phase=vectorop(t,'DOT_PRODUCT',xy,(2.13,2.39,0.),(-3627,7363))
    repeat=mathop(t,'FRACT',phase,None,(-3429,7382))
    signs=mathop(t,'LESS_THAN',repeat,.641,(-3232,7442))
    shape=mathop(t,'MULTIPLY',band,signs,(-2980,7537))
    wear=variation(t,x,35.897,4.971,.741,(-3907,7034),.429)
    broad=variation(t,x,7.38,4.14,.673,(-3909,6597),.342)
    dirt=blend(t,wear,broad,.227,(-3367,6931))
    worn=ramp(t,dirt,[(.318,'000000'),(.415,'585858'),(.549,'bcbcbc'),(.706,'fafafa')],(-3021,6873))
    fac=mathop(t,'MULTIPLY',shape,worn,(-2646,7155))
    factor=mathop(t,'MULTIPLY',fac,power,(-2413,7071))
    paint=blend(t,b.inputs['Base Color'].links[0].from_socket,'ae9b37',factor,(-1934,7281))
    t.links.new(paint,b.inputs['Base Color'])
def scatter(s,wet):
    for name,power in [('Oily floor',.792),('Flooded service hall',.62)]:
        markings(bpy.data.materials[name],power)
    # A nearly transparent lower sheet with a bright broken lip.
    for name,factor,alpha,tone in [('Broken sheet • body',.175,.164,'718988'),('Broken sheet • edge',.731,.374,'aabdc8')]:
        b=channel(name);t=b.id_data
        p=newnode(t,'ShaderNodeNewGeometry',(-2023,-1438)).outputs['Position']
        foam=variation(t,p,116.2,2.14,.581,(-1712,-1544),.731)
        weight=mathop(t,'SUBTRACT',foam,.261,(-1346,-1513))
        w=mathop(t,'MULTIPLY',weight,alpha*4.64,(-1119,-1594),True)
        t.links.new(w,b.inputs['Alpha'])
        set_value(b,'Emission Strength',factor)
        set_value(b,'Emission Color',color(tone))
        set_value(b,'Roughness',.169)
    adjust('Drops • reflection',(.937,.954,.976),.099,.278,1.284)
    adjust('Spray • pinpricks',(.918,.921,.941),.097,.292,1.513)
    dim(s,[('The flash on wet shoes',1.21),('Turn under the pipework',1.6),('Blue shadow on the sock',1.176)])
    bounce(s,'Overhead glimmer in her eyes',(.068,-1.072,1.372),(-.152,-.184,1.045),'ace2e8',5.72,.216,(1,2,9),.795,.639)
def finish(s,n,wet):
    if wet>=5:
        from rim_cast import dress
        dress(s,n,wet)
    if n==32:reverse(s,wet)
    else:scatter(s,wet)
    # Soft cotton at the elbow and the gathering towards the wrists.
    b=adjust('Indigo • woven jersey',(1.218,1.193,1.178) if n==32 else (1.173,1.212,1.205),.869,.091,.0084,.013,.002)
    for item in b.id_data.nodes:
        if item.type=='BUMP':item.inputs['Strength'].default_value*=.642
    adjust('Grey piping • sleeve head',(.659,.683,.752),.793,.133)
    adjust('Twin needle • faded cotton',(.77,.813,.846),.82,.098)
    adjust('Rib • cuff tape',(.674,.704,.743),.817,.116)
    adjust('Dark fleece • cuff',(.793,.817,.86),.872,.102)
    adjust('Steel nose clip',(.758,.745,.737),.362,.276,.042)
    adjust('Moulded silicone',(.774,.831,.906),.581,.166)
    for n0,o in enumerate(s.objects['Swept crown • damp hairs'].data.materials):
        b=channel(o.name)
        socket(b,'Roughness',.347+.046*np.sin(1.818*n0+.1))
        socket(b,'Specular IOR Level',.087+.0171*n0)
    s.frame_set(1)
