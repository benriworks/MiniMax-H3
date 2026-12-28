"""Cold light in the factory. Reflections of narrow lights and damp garments."""
from cvplayer import *
from hall_wash import bounce,adjust,channel,dim,set_value,regrade
from atmos import variation,vectorop,mathop,blend,ramp

def streak(s,ob,wet):
    bs=channel(ob.data.materials[0].name)
    t=bs.id_data
    geom=newnode(t,'ShaderNodeNewGeometry',(-4975,3912))
    pos=geom.outputs['Position']
    N=bs.inputs['Normal'].links[0].from_socket
    # A narrow practical light at the far end of the room. Intersect
    # the reflected view ray with the plane of the strip. Facets break up
    # the reflection, so that it responds to the animated water normals.
    def vector(op,a,b,x,y):
        v=newnode(t,'ShaderNodeVectorMath',(x,y))
        v.operation=op
        t.links.new(a,v.inputs[0])
        if op=='SCALE':t.links.new(b,v.inputs[3])
        else:t.links.new(b,v.inputs[1])
        return v.outputs[0]
    up=blend(t,geom.outputs['True Normal'],N,.274 if wet>=4 else .128,(-4628,4400))
    up=vectorop(t,'NORMALIZE',up,(1.,1.,1.),(-4372,4452))
    ray=vectorop(t,'MULTIPLY',geom.outputs['Incoming'],(-1.,-1.,-1.),(-4451,3928))
    direction=vector('REFLECT',ray,up,-4131,3995)
    dz=vectorop(t,'DOT_PRODUCT',direction,(0.,0.,1.),(-3893,3961))
    inv=mathop(t,'DIVIDE',1.102,mathop(t,'MAXIMUM',dz,.062,(-3682,3941)),(-3481,3933))
    hit=vector('ADD',pos,vector('SCALE',direction,inv,-3197,3944),-2995,4082)
    rel=vectorop(t,'SUBTRACT',hit,(.179,2.19,1.1),(-2784,4041))
    delta=vectorop(t,'MULTIPLY',rel,(6.719,.641,0.),(-2586,4077))
    if wet>=4:
        rel=vectorop(t,'SUBTRACT',hit,(.157,2.02,1.1),(-2711,4453))
        delta=vectorop(t,'MULTIPLY',rel,(8.643,.543,0.),(-2483,4453))
    r=vectorop(t,'LENGTH',delta,(0.,0.,0.),(-2363,4077))
    luminance=mathop(t,'SUBTRACT',1.,mathop(t,'MULTIPLY',r,.928,(-2127,4043)),(-1879,3997),True)
    crisp=mathop(t,'MULTIPLY',luminance,luminance,(-1671,3902))
    soft=mathop(t,'MULTIPLY',luminance,.17,(-1667,3688))
    total=mathop(t,'ADD',crisp,soft,(-1431,3804))
    scatter=variation(t,pos,195.,2.149,.565,(-3891,3504),.485)
    energy=mathop(t,'MULTIPLY',scatter,7.19 if wet>=4 else 4.95,(-2756,3558))
    gain=mathop(t,'MULTIPLY',total,energy,(-1218,3787))
    p=bs.inputs['Emission Color']
    source=p.links[0].from_socket if p.is_linked else tuple(p.default_value[:3])
    power=bs.inputs['Emission Strength']
    if power.is_linked:
        base=power.links[0].from_socket
        shade=blend(t,source,base,1.,(-1144,3421),'MULTIPLY')
    else:shade=blend(t,source,(power.default_value,)*3,1.,(-1144,3421),'MULTIPLY')
    colour=blend(t,'abcfe6',gain,1.,(-879,3749),'MULTIPLY')
    both=blend(t,shade,colour,1.,(-634,3623),'ADD')
    t.links.new(both,p)
    set_value(bs,'Emission Strength',1.)
    tube=bounce(s,'Practical reflected in the channel',(.179,2.19,1.1),(.407,-.673,.0),'b0dff7',4.478,.093,[ob],1.546,.931)
    tube.data.diffuse_factor=.007

def underpass(s,n,wet):
    c=s.objects
    if n==31:
        streak(s,c['Ripples in the shallow pool'],wet)
        # The thin sheet must read between the moving dark shin and puddle.
        adjust('Broken sheet • edge',(1.424,1.547,1.678),.087,.339,1.669)
        b=adjust('Broken sheet • body',(1.179,1.367,1.521),.103,.39,.611)
        set_value(b,'Alpha',.466)
        set_value(channel('Broken sheet • edge'),'Alpha',.669)
        adjust('Drops • reflection',(1.22,1.26,1.28),.071,.392,1.772)
        bounce(s,'Backlight across wet sleeve',(.489,.73,1.74),(-.035,-.281,.811),'8bf4ff',22.89,.107,(4,),1.217,.748)
        bounce(s,'The flash on wet shoes',(.443,.194,.216),(.156,-.301,.144),'7eb3ca',6.153,.185,(6,),.948,.932)
        bounce(s,'The left side of her shoe',(-.71,-.352,.17),(.027,-.247,.139),'97b7c4',4.64,.157,(6,),.594,.773)
        bounce(s,'Turn under the pipework',(-.207,-1.684,.706),(-.06,-.341,.626),'a2cfda',5.1,.583,(3,4),.711,.172)
        adjust('Ankle • wet',(1.37,1.449,1.398),.81,.153)
        adjust('Charcoal • brushed cotton',(.736,.843,.86),.812,.151,.0023,.009,.003)
    else:
        dim(s,[('Sky over the room',.79),('Hairline from the overhead strip',.754),('Vent spill • back of hall',.944),
               ('Thin light • coming through',.614),('Pipes above the shooting arm',.877),('Indigo cuffs',.876)])
        bounce(s,'Grey light in the eye sockets',(-.262,-1.21,1.129),(-.146,-.311,.915),'91c4ca',4.718,.421,(1,2),.372,.571)
        bounce(s,'The light under the raised arm',(-.786,-1.453,.684),(-.017,-.316,.696),'b0e7d7',8.49,.399,(4,5,8),.983,.646)
        bounce(s,'Green light behind the fingers',(-.601,.145,.914),(-.125,-.496,.755),'c7edce',12.742,.114,(8,),.663,.691)
        bounce(s,'Side seam at the knee',(.713,.074,.797),(.219,-.25,.356),'84c1d1',12.331,.122,(7,),.862,.516)
        bounce(s,'Valves and buckles',(.35,-.712,1.299),(.026,-.21,.937),'bcc9ce',4.03,.422,(9,),.264,.874)
        adjust('Lower lid • wet tissue',(.921,.954,1.41),.266,.271)
        adjust('Lid • warm edge',(.846,.969,1.189),.508,.196)
        b=channel('Dermis • nagi')
        for p in ['Base Color','Emission Color']:regrade(b.id_data,b.inputs[p],(.894,.948,1.041),(-162,2581 if p=='Base Color' else 2947))
        for k in 'LR':
            b=channel('Iris • '+k)
            regrade(b.id_data,b.inputs['Emission Color'],(.857,.959,1.218),(762,762))
        L=c['A pulse on the cheek']
        for f,energy in [(1,28.354),(2,0.),(120,0.)]:
            L.data.energy=energy;key(L.data,f,'energy')
        L.data.color=color('ffb877')[:3]
        adjust('Ankle • wet',(.338,.384,.421))
        adjust('Charcoal • brushed cotton',(.783,.817,.823),.81,.147,.0019,.009,.001)
    # Different roughness on each group of locks prevents a single plastic highlight.
    for i,m in enumerate(c['Swept crown • damp hairs'].data.materials):
        b=channel(m.name)
        socket(b,'Specular IOR Level',.071+.013*i)
        socket(b,'Roughness',.417-.093*np.sin(i*1.93))
        socket(b,'Coat Weight',.0057)
        socket(b,'Anisotropic IOR Level',.731)
    jersey=adjust('Indigo • woven jersey',(.931,.953,.926) if n==32 else (.836,.878,.929),.812,.115,.008,.011,.002)
    for item in jersey.id_data.nodes:
        if item.type=='MIX_RGB' and abs(item.location.y+1276)<.01:item.inputs[0].default_value=.186
        if item.type=='BUMP':item.inputs['Strength'].default_value*=.664
    adjust('Palm • cotton twill',(1.53,1.582,1.646),.634,.276,.003,.008)
    adjust('Edge • jersey',(1.264,1.354,1.383),.643,.249,.013,.013)
    adjust('Steel nose clip',(1.476,1.529,1.546),.403,.258,.084)
    if wet>=4:
        from factory_detail import finish
        finish(s,n,wet)
    s.frame_set(1)
