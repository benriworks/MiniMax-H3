"""Correct the forehead colour measured after fitting the studio hairstyle."""
from on_air import *
from ocular import mixrgb,arithmetic,shades
from weight_of_news import regrade

def knit_forehead(s,d,layer):
    o=s.objects['Performance • skin']
    q=readco(o.data.vertices)
    x,y,z=q.T
    P=matrix(s,o)
    u,v=project(q,P).T
    # Colour at the frontal hairline is measured separately from the
    # top of the hairstyle. Only the small upper forehead is affected.
    with np.errstate(invalid='ignore'):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',RuntimeWarning)
            source=np.nanmedian(d['raw_fringe'],axis=0)+d['fringe']
    valid=(np.abs(np.arange(218,355)-284)<46)&(source>763)&(source<814)
    start=np.interp(u,np.arange(218,355)[valid],source[valid])
    screen=(v-start)
    projected=np.stack([np.clip(.5+screen/90.,-.75,1.91),
        cyc(-y,.023,.065)*cyc(u,222.,252.)*cyc(u,341.,313.)*cyc(z,.048,.082),
        cyc(z,.021,-.021)*cyc(z,-.067,-.041)*cyc(np.abs(x),.015,.047)],axis=-1)
    attr=o.data.attributes.new('Studio hairline','FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',np.float32(projected).ravel())
    b=principal(o.material_slots[0].material);t=b.id_data
    a=newnode(t,'ShaderNodeAttribute',(-2141,-3743));a.attribute_name='Studio hairline'
    ax=newnode(t,'ShaderNodeSeparateXYZ',(-1913,-3743))
    t.links.new(a.outputs['Vector'],ax.inputs[0])
    vert,side,cheek=ax.outputs
    # A natural transition to the cooler umbra directly under the roots.
    g=shades(t,vert,[(.252,'141012'),(.407,'52362c'),(.466,'99664c'),(.538,'dba88a'),
                       (.61,'efc6a6'),(.82,'ffdaba')],-1621,-3661)
    edge=arithmetic(t,'SUBTRACT',.695,vert,-1480,-4064)
    fade=arithmetic(t,'MULTIPLY',edge,5.63,-1249,-4113);fade.node.use_clamp=True
    blend=arithmetic(t,'MULTIPLY',fade,side,-1008,-4017)
    weight=arithmetic(t,'MULTIPLY',blend,min(.944,.79*layer),-816,-3876)
    for j,(name,mul) in enumerate([('Base Color',.68),('Emission Color',1.057)]):
        pin=b.inputs[name]
        prior=pin.links[0].from_socket
        c=mixrgb(t,g,(mul,mul*.989,mul*1.05,1.),1.,-621,-3724-j*526,'MULTIPLY')
        skin=mixrgb(t,prior,c,weight,-388,-3812-j*526)
        raised=mixrgb(t,skin,(1.006,.842,.85,1.),cheek,-147,-3784-j*526,'MULTIPLY')
        t.links.new(raised,pin)
    # Keep all eye, lip, ear and neck attachment locations unchanged.
    # Ease the angle between the cheekbones and the lower jaw.
    for target in [o.data.vertices,*[k.data for k in o.data.shape_keys.key_blocks]]:
        p=readco(target)
        xx,yy,zz=p.T
        line=cyc(zz,-.062,-.043)*cyc(zz,.018,-.009)*cyc(-yy,.019,.056)
        xx+=np.sign(xx)*.00233*line*cyc(abs(xx),.023,.046)
        writeco(target,p)
    o.data.update()
def milkglass(s,layer):
    # Light from the copy and shadow under the jaw. Both pieces of the
    # throat are modelled in chest coordinates and share the same shader.
    b=principal(s.objects['Neck'].material_slots[0].material)
    t=b.id_data
    pos=newnode(t,'ShaderNodeTexCoord',(-1914,-2014))
    vert=newnode(t,'ShaderNodeSeparateXYZ',(-1722,-2014))
    t.links.new(pos.outputs['Object'],vert.inputs[0])
    h=vert.outputs[2]
    q=arithmetic(t,'SUBTRACT',h,.459,-1457,-2016)
    q=arithmetic(t,'MULTIPLY',q,4.,-1192,-2046)
    curve=shades(t,q,[(0.,'d4a382'),(.299,'f5ded2'),(.419,'d4baac'),(.528,'b19284'),
                        (.583,'8d736a'),(.692,'503d36'),(.856,'463832')],-902,-2089)
    for i,n in enumerate(['Base Color','Emission Color']):
        pin=b.inputs[n];prev=pin.links[0].from_socket
        tint=mixrgb(t,prev,curve,.687,-517,-2034-i*338,'MULTIPLY')
        t.links.new(tint,pin)
    socket(b,'Roughness',.743)
    for side in 'RL':
        ob=s.objects['Sclera and cornea • '+side]
        b=principal(ob.material_slots[0].material);t=b.id_data
        for n in t.nodes:
            if n.type!='VALTORGB' or len(n.color_ramp.elements)<10:continue
            for i,col in [(6,'25201f'),(7,'584a47'),(8,'876b65'),(9,'ab8f82'),(10,'64504a')]:
                n.color_ramp.elements[i].color=color(col)
        regrade(t,b.inputs['Emission Color'],(.891,.892,.938),(188,-413))
    for name in ['Suit • marine serge','Tonal welt • jacket']:
        b=principal(bpy.data.materials[name])
        regrade(b.id_data,b.inputs['Base Color'],(1.12,.926,.842),(131,-1588))
def portrait(s,d,layer):
    knit_forehead(s,d,layer)
    milkglass(s,layer)


def balance(s,light):
    # The upper and lower surfaces meet below the mandible. Use the same
    # warm grey studio bounce on both, with a small hollow above the sternum.
    b=principal(s.objects['Neck'].material_slots[0].material)
    t=b.id_data
    pos=newnode(t,'ShaderNodeTexCoord',(-2926,-3726))
    vert=newnode(t,'ShaderNodeSeparateXYZ',(-2721,-3684))
    t.links.new(pos.outputs['Object'],vert.inputs[0])
    h=vert.outputs[2]
    q=arithmetic(t,'SUBTRACT',h,.459,-2513,-3687)
    q=arithmetic(t,'MULTIPLY',q,4.,-2332,-3696)
    skin=shades(t,q,[(.086,'ffe0ce'),(.202,'ffdac6'),(.276,'eec5aa'),(.323,'d8b194'),(.391,'debcaa'),
                        (.477,'c2a491'),(.558,'b29682'),(.638,'aa8c7e'),(.863,'a58072')],-2076,-3653)
    base=mixrgb(t,skin,(.582,.623,.682,1.),1.,-1753,-3712,'MULTIPLY')
    if light<1.1:
        w=mixrgb(t,b.inputs['Base Color'].links[0].from_socket,base,light*.739,-1451,-3621)
    else:
        # Paint a soft shadow around the curved throat. Coordinates are
        # attached to the vertices, so this small pool of light turns with her.
        for name in ('Neck','Neckline'):
            ob=s.objects[name]
            q=readco(ob.data.vertices)
            u,v=project(q,matrix(s,ob)).T
            v-=.122*np.abs(u-283.)+.6*np.cos(u*.16)
            attr=ob.data.attributes.new('Throat • angle','FLOAT_VECTOR','POINT')
            value=np.stack([(v-852.)/157.,cyc(abs(u-284.),15.,43.),cyc(abs(u-284.),11.,.0)],1)
            attr.data.foreach_set('vector',np.float32(value).ravel())
        a=newnode(t,'ShaderNodeAttribute',(-2706,-4657));a.attribute_name='Throat • angle'
        split=newnode(t,'ShaderNodeSeparateXYZ',(-2528,-4678))
        t.links.new(a.outputs['Vector'],split.inputs[0])
        window,rim,centre=split.outputs
        sheen=shades(t,window,[(.011,'a08270'),(.215,'b08a7a'),(.281,'946f61'),(.367,'b2917c'),(.446,'c29d8a'),
                               (.518,'cfad9b'),(.578,'f7c3a5'),(.721,'fbcba8'),(.881,'f8bea1')],-2236,-4703)
        mild=shades(t,window,[(.117,'96786e'),(.303,'614f49'),(.381,'65534b'),(.483,'9c8274'),
                              (.578,'fbb994'),(.641,'ffe2bc'),(.771,'ffdec7')],-2234,-5173)
        weight=arithmetic(t,'MULTIPLY',rim,.247,-1563,-5288)
        skin=mixrgb(t,sheen,(.437,.475,.468,1.),weight,-1305,-4917,'MULTIPLY')
        model=mixrgb(t,b.inputs['Base Color'].links[0].from_socket,mild,.724,-1394,-5741,'MULTIPLY')
        w=mixrgb(t,model,sheen,.267,-1025,-5604)
    t.links.new(w,b.inputs['Base Color'])
    t.links.new(skin,b.inputs['Emission Color'])
    socket(b,'Emission Strength',.539*light if light<1.1 else .313*light)
    socket(b,'Specular IOR Level',.092)
    # Avoid a hard join from the reflected image just under the jaw.
    ob=s.objects['Performance • skin']
    xyz=readco(ob.data.vertices)
    u,v=project(xyz,matrix(s,ob)).T
    inside=cyc(-xyz[:,1],.019,.063)
    weight=inside*(.091+.104*cyc(v,828.,849.)*cyc(v,875.,854.)+.121*cyc(v,889.,898.))
    lip=cyc(abs(u-290.),22.,13.)*cyc(v,853.,861.)*cyc(v,881.,866.)
    weight*=1.-.71*lip
    if light>=1.1:weight*=.731
    attr=ob.data.attributes.new('Warm fill','FLOAT','POINT')
    attr.data.foreach_set('value',np.asarray(weight*light,'f'))
    b=principal(ob.material_slots[0].material);t=b.id_data
    p=newnode(t,'ShaderNodeAttribute',(-1714,-4966));p.attribute_name='Warm fill'
    old=b.inputs['Emission Color'].links[0].from_socket
    g=mixrgb(t,old,color('b07868'),p.outputs['Fac'],-1283,-4874,'ADD')
    t.links.new(g,b.inputs['Emission Color'])
    for m in bpy.data.materials:
        if not m.name.startswith(('Chestnut •','Blow dry ')):continue
        b=principal(m)
        regrade(b.id_data,b.inputs['Base Color'],(1.129,1.069,1.100),(333,-1439))
        socket(b,'Roughness',.536)
        socket(b,'Specular IOR Level',.162)
    # Give the inner cuffs and lapels the lighter blue of the original.
    for name in ['Suit • marine serge','Tonal welt • jacket','Thin knit • cobalt']:
        b=principal(bpy.data.materials[name])
        socket(b,'Emission Strength',.271 if light<1.1 else .201)
        socket(b,'Emission Color',color('48435c'))
        socket(b,'Roughness',.83)
        socket(b,'Sheen Weight',.012)
    s.frame_set(1)


def complexion(s,light):
    # Local micro-shadows under the upper lid. Keep the opening between
    # the lids under the control of the actual character performance.
    neck=principal(s.objects['Neck'].material_slots[0].material)
    t=neck.id_data
    h=next(n for n in t.nodes if n.type=='ATTRIBUTE' and n.attribute_name=='Throat • angle')
    q=newnode(t,'ShaderNodeSeparateXYZ',(-2177,-6251))
    t.links.new(h.outputs['Vector'],q.inputs[0])
    color0=shades(t,q.outputs[0],[(0.,'8f746a'),(.154,'a48c83'),(.246,'b99c88'),(.345,'c3a491'),
        (.48,'a78878'),(.579,'936555'),(.701,'ffb592'),(.886,'ffbb93')],-1853,-6147)
    sheen=mixrgb(t,neck.inputs['Emission Color'].links[0].from_socket,color0,.457,-1271,-6371)
    t.links.new(sheen,neck.inputs['Emission Color'])
    socket(neck,'Emission Strength',.419*light)
    # Cool the dark portions of the warm studio background.
    ob=s.objects['Performance • skin']
    xyz=readco(ob.data.vertices)
    u,v=project(xyz,matrix(s,ob)).T
    a=cyc(-xyz[:,1],.019,.052)
    weight=cyc(v,834.,849.)*cyc(v,885.,861.)
    lip=cyc(abs(u-290.),25.,10.)*cyc(v,855.,863.)*cyc(v,882.,868.)
    value=np.stack([(.183*cyc(v,804.,775.)+.105*weight+.097*cyc(v,883.,898.))*a*(1.-.96*lip),lip*a,
                    a*cyc(v,834.,814.)*cyc(v,790.,805.)],axis=-1)
    attr=ob.data.attributes.new('Rose and taupe','FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',np.float32(value).ravel())
    b=principal(ob.material_slots[0].material);t=b.id_data
    p=newnode(t,'ShaderNodeAttribute',(-1911,-5375));p.attribute_name='Rose and taupe'
    v=newnode(t,'ShaderNodeSeparateXYZ',(-1687,-5399))
    t.links.new(p.outputs['Vector'],v.inputs[0])
    r,l,u=v.outputs
    old=b.inputs['Emission Color'].links[0].from_socket
    a=mixrgb(t,old,color('d67250'),r,-1394,-5312,'ADD')
    z=mixrgb(t,a,(.754,.698,.764,1.),l,-989,-5385,'MULTIPLY')
    x=mixrgb(t,z,(.955,.966,.973,1.),u,-696,-5115,'MULTIPLY')
    t.links.new(x,b.inputs['Emission Color'])
    # A little more diffuse separation from the buildings outside.
    s.camera.data.dof.aperture_fstop=7.67
    for m in bpy.data.materials:
        if not m.get('haze') or not m.node_tree:continue
        for n in m.node_tree.nodes:
            if n.type=='MAP_RANGE' and abs(n.inputs['From Max'].default_value-348.)<.01:
                n.inputs['From Min'].default_value=98.
                n.inputs['From Max'].default_value=297.
                n.inputs['To Max'].default_value=.884
