"""C22 hair beneath the locker light. Reflection timings from the local film.
The reflected highlight on the phone is driven on the material itself and
follows the orientation and occlusions of the handset.
"""
from weight_of_news import *

def reflection(s):
    for surface in ('Graphite back','Brushed case','Lens seat'):
        bs=channel(surface)
        tree=bs.id_data
        uv=newnode(tree,'ShaderNodeTexCoord',(-2115,1229))
        xyz=newnode(tree,'ShaderNodeSeparateXYZ',(-1898,1219))
        tree.links.new(uv.outputs['Generated'],xyz.inputs['Vector'])
        shade=newnode(tree,'ShaderNodeValToRGB',(-1629,1142))
        tree.links.new(xyz.outputs['Z'],shade.inputs['Fac'])
        cr=shade.color_ramp
        cr.elements[0].position=.041;cr.elements[0].color=(.066,.069,.078,1.)
        cr.elements[1].position=.851;cr.elements[1].color=(1.054,1.063,1.087,1.)
        z=cr.elements.new(.426);z.color=(.241,.247,.271,1.)
        regrade(tree,bs.inputs['Base Color'],shade.outputs['Color'],(928,-1272),.852)
        glow=newnode(tree,'ShaderNodeValToRGB',(-1637,1667))
        tree.links.new(xyz.outputs['Z'],glow.inputs['Fac'])
        cr=glow.color_ramp
        cr.elements[0].position=.475;cr.elements[0].color=(0.,0.,0.,1.)
        cr.elements[1].position=.941;cr.elements[1].color=(.66,.861,1.,1.)
        z=cr.elements.new(.773);z.color=(.156,.278,.349,1.)
        if surface=='Lens seat':socket(bs,'Emission Color',(.51,.64,.738,1.))
        else:tree.links.new(glow.outputs[0],bs.inputs['Emission Color'])
        strength=bs.inputs['Emission Strength']
        # Read in a rectified patch clear of the camera island and fingers.
        # A faint blue reflection precedes the white stripe on frames 107–108.
        for f,g in [(1,.014),(73,.023),(88,.004),(102,.012),(103,.512),(104,.094),
                    (105,.019),(106,.074),(107,4.11),(108,2.89),(109,.476),(110,.067),(111,.007),(114,.0),(120,.0)]:
            strength.default_value=g*(.247 if surface=='Lens seat' else .425 if surface=='Brushed case' else 1.)
            key(strength,f,'default_value')
    # A glint along the lens glass, and a soft white edge on the lower lip.
    for s0,h in [('Lens seat',.52),('Graphite back',.41),('Brushed case',.347)]:
        bs=channel(s0);socket(bs,'Specular IOR Level',h)

def soften(s):
    # The screen light is colder than the ceiling. Keep the eyelid and the
    # small crease under the lower lip warmer than the centre of the cheek.
    for n,c in [('Dermis • nagi',(1.018,.997,.946)),('Throat • skin',(1.09,1.072,1.028)),
               ('Mouth • recess',(1.401,1.129,1.187)),('Occluded mouth',(1.434,1.247,1.18))]:
        bs=channel(n)
        for j,slot in enumerate(('Base Color','Emission Color')):
            regrade(bs.id_data,bs.inputs[slot],c,(1438,-715-387*j))
        if n=='Dermis • nagi':
            socket(bs,'Specular IOR Level',.163)
            socket(bs,'Coat Weight',.048)
            socket(bs,'Coat Roughness',.416)
    for m in bpy.data.materials:
        if not m.name.startswith(('Brow • ','Lash • ')):continue
        brow=m.name.startswith('Brow')
        bs=channel(m.name)
        regrade(bs.id_data,bs.inputs['Base Color'],(1.521,1.472,1.39),(648,-1654))
        socket(bs,'Alpha',.88 if brow else .863)
        socket(bs,'Specular IOR Level',.241)
    for side in 'RL':
        eye=channel('Iris • '+side)
        regrade(eye.id_data,eye.inputs['Base Color'],(1.153,1.147,1.09),(611,-1542))
    # Lift the far hand with the pale card opposite. A softer reflection
    # on the near hand preserves the raised knuckles and valleys between.
    ob=s.objects['From the landing • reflected']
    ob.location=(.271,-.933,.818)
    ob.rotation_euler=(V((.13,-.388,.488))-ob.location).to_track_quat('-Z','Y').to_euler()
    for f,l in [(1,1.906),(79,2.211),(99,2.109),(105,1.793),(113,.816),(120,.801)]:
        ob.data.energy=l;key(ob.data,f,'energy')
    s.objects['Narrow • hands'].data.energy*=.767
    s.objects['Reflection on fingers'].data.energy*=.83
    for name,tint in [('Hand • R',(.963,.954,.957)),('Hand • L',(1.077,1.064,1.059))]:
        ob=s.objects[name];m=ob.data.materials[0].copy()
        ob.data.materials[0]=m;m.name='Soot • '+name
        bs=channel(m.name)
        socket(bs,'Roughness',.516)
        regrade(bs.id_data,bs.inputs['Base Color'],tint,(1289,-1271))
        # Tiny adhered particles in wrist space stay on the skin as the arms turn.
        tree=bs.id_data
        coord=newnode(tree,'ShaderNodeTexCoord',(-2212,-2928))
        noise=newnode(tree,'ShaderNodeTexVoronoi',(-1909,-2936))
        tree.links.new(coord.outputs['Generated'],noise.inputs['Vector'])
        socket(noise,'Scale',36.8)
        ramp=newnode(tree,'ShaderNodeValToRGB',(-1632,-2893))
        tree.links.new(noise.outputs['Distance'],ramp.inputs['Fac'])
        ramp.color_ramp.elements[0].position=.031
        ramp.color_ramp.elements[0].color=(.071,.048,.047,1.)
        ramp.color_ramp.elements[1].position=.097
        regrade(tree,bs.inputs['Base Color'],ramp.outputs[0],(1467,-1754),.664)

def locks(s):
    # Open a short parting. Move the ribbons in their own bind pose and
    # preserve every lock's original recorded rotation around the skull.
    rng=np.random.default_rng(220707)
    for k in range(42):
        o=s.objects[f'Fringe • {k+1:02d}']
        v=np.empty((128,21,2,3),'f')
        o.data.vertices.foreach_get('co',v.ravel())
        q=(k-20.31)/21.
        t=np.linspace(0.,1.,21)[None,:,None]
        x,y,z=v.transpose(3,0,1,2)
        delta=rng.normal(0.,1.,(128,1,1))
        middle=np.exp(-(q/.277)**2)
        lift=cyc(abs(q),.827,.472)
        swing=np.tanh((q+.052)*8.2)
        angle=1.93*sin(k*1.194)+2.93*t
        grouped=.00549*np.sin(8.12*q+angle)+.00261*np.cos(k*.733-6.723*t)
        x+=.00813*swing*(1.-t**3)*np.sin(pi*t*.89)+grouped*t*.691
        x+=.00093*delta*np.sin(2.381*t+q)*t
        y-=.00417*lift*np.sin(t*pi*.881)*(.57+np.sin(23.474*q+1.7*t))
        y-=.00228*np.sin(q*14.+t*2.11)*lift*np.sin(pi*t)
        z+=.00273*np.sin(k*1.344+t*5.13)*np.sin(pi*t)
        z+=(.00377+.00479*middle+.00264*np.sin(37.12*q)+.00191*delta)*lift*t**2
        # Gaps between locks reveal the scalp, long trails catch the light.
        center=v.mean(2,keepdims=True)
        v[:]=center+(v-center)*(.874+.213*np.sin(1.515*k))
        o.data.vertices.foreach_set('co',v.ravel())
        attr=o.data.attributes.new('Strand response','FLOAT','POINT')
        b=cyc(t,.13,.39)*cyc(t,.872,.645)
        response=(.7+(.56+.31*np.sin(q*25.+.617*k))*b)*np.exp(np.clip(delta*.304,-.73,.79))
        attr.data.foreach_set('value',np.repeat(response.astype('f'),2,axis=2).ravel())
        # Short cool glints where a few wet fibres bend through the
        # narrow reflection of the room light. Keep coherence along a
        # strand to avoid a glitter pattern as she lowers her head.
        spec=o.data.attributes.new('Wet keratin','FLOAT','POINT')
        band=.483+.088*np.sin(2.7*q+1.112)+.079*np.sin(k*2.671)+.026*delta
        flare=np.exp(-((t-band)/.146)**2)*(.881+.381*np.sin(k*2.437))
        flare*=np.clip(.753+delta*.727,.062,2.66)
        flare*=.65+.411*np.cos(q*4.381)
        spec.data.foreach_set('value',np.repeat(flare.astype('f'),2,axis=2).ravel())
        o.data.update()
    for m in bpy.data.materials:
        if not m.name.startswith('Keratin • '):continue
        bs=channel(m.name)
        tree=bs.id_data
        attr=newnode(tree,'ShaderNodeAttribute',(-785,-1882));attr.attribute_name='Strand response'
        regrade(tree,bs.inputs['Base Color'],attr.outputs['Fac'],(795,-1194),.584)
        socket(bs,'Roughness',.414)
        socket(bs,'Anisotropic IOR Level',.544)
        socket(bs,'Specular IOR Level',.182)
        socket(bs,'Coat Weight',.072);socket(bs,'Coat Roughness',.418)
        spec=newnode(tree,'ShaderNodeAttribute',(-792,-2268));spec.attribute_name='Wet keratin'
        socket(bs,'Emission Color',(.00879,.0167,.0176,1.))
        tree.links.new(spec.outputs['Fac'],bs.inputs['Emission Strength'])
    # Two bounces restricted to the fibres. Keep the upper contour dark.
    a=s.objects['Skylight • parting']
    a.location=(-.23,-.826,1.035)
    a.rotation_euler=(V((0.,-.13,.78))-a.location).to_track_quat('-Z','Y').to_euler()
    a.data.shape='RECTANGLE'
    a.data.size=.724;a.data.size_y=.156
    a.data.energy=3.287
    s.objects['Crown'].data.energy*=.287
    lam=area('Skylight • fine rim',(.714,-.506,1.151),(.027,-.178,.773),'dae5ea',2.672,.439)
    lam.data.shape='RECTANGLE';lam.data.size_y=.144
    lam.light_linking.receiver_collection=a.light_linking.receiver_collection

def plait(s):
    # Keep the bottom of the crossed hood gathered under the sternum. The
    # soft front edge is a fold in the clothing, independent of the skull.
    for o in s.objects:
        if not o.name.startswith(('Crossed hood • fleece','Hood • rib')):continue
        for data in [o.data.vertices]+[k.data for k in o.data.shape_keys.key_blocks]:
            p=np.empty((len(data),3),'f')
            data.foreach_get('co',p.ravel())
            x,y,z=p.T
            w=cyc(-y,.038,.127)*cyc(abs(x),.14,.072)
            low=cyc(z,.557,.426)
            z+=w*(.00217+.01452*low)
            y+=w*(.00234+.00485*low+.00541*np.sin(103.*z+17.*x))
            data.foreach_set('co',p.ravel())
        o.data.update()
    for name in ['Tear • body','Tear • refraction edge','Tear • rim']:
        if not bpy.data.materials.get(name):continue
        bs=channel(name)
        socket(bs,'Specular IOR Level',.347)
    for name in ('Throat • skin','Brushed cotton • warm grey'):
        bs=channel(name)
        gain=(.827,.825,.866) if name.startswith('Throat') else (1.216,1.171,1.139)
        regrade(bs.id_data,bs.inputs['Base Color'],gain,(1793,-2455))
    for side in 'RL':
        bs=channel('Soot • Hand • '+side)
        tree=bs.id_data
        amp=newnode(tree,'ShaderNodeAmbientOcclusion',(-728,-2329))
        amp.samples=2;socket(amp,'Distance',.0226)
        regrade(tree,bs.inputs['Base Color'],amp.outputs['Color'],(1813,-1928),.526)
        socket(bs,'Roughness',.502)
    needle=s.objects['Narrow • hands']
    needle.data.size*=1.097
    # A little reflected light on the inside of the ribbed seam.
    s.objects['Day • far shoulder'].data.energy*=1.141
    s.objects['Day • lower bounce'].data.energy*=.896

def underlap(s):
    # The edge of the collar rises slightly in the last eight frames.
    # Keep the lower neck inside the shirt and back the V with an inset
    # piece of the same knit. Work in the local frame of the chest.
    neck=s.objects['Mastoid and throat']
    for data in [neck.data.vertices]+[k.data for k in neck.data.shape_keys.key_blocks]:
        v=np.empty((len(data),3),'f')
        data.foreach_get('co',v.ravel())
        x,y,z=v.T
        w=cyc(z,.504,.428)
        y+=.021*w*cyc(-y,.02,.084)
        x*=1.-.111*w
        data.foreach_set('co',v.ravel())
    neck.data.update()
    m=s.objects['Sweatshirt'].data.materials[0].copy()
    m.name='Charcoal facing'
    bs=channel(m.name)
    regrade(bs.id_data,bs.inputs['Base Color'],(.774,.719,.681),(1771,-1984))
    t=np.linspace(0.,1.,24)[:,None]
    q=np.linspace(-1.,1.,76)[None,:]
    z=.4017+.0682*t+.0167*q*q+.0023*np.sin(4.*q)+.0015*np.cos(11.*q+2.3*t)
    x=.0787*q*(.911+.089*t)
    y=-.1037+.0392*q*q+.0174*(1.-t)**2+.00116*np.sin(17.*t-5.72*q)
    y+=.00487*cyc(t,.85,1.)
    p=np.stack((x,y,z),2)
    part=mesh('Inside the collar • inset',p.reshape(-1,3),grid(76,24),m,neck.parent,smooth=True)
    thick(part,.001831)
    subdiv(part)
    for lamp in ('Day • top strip','Day • far shoulder'):
        g=s.objects[lamp].light_linking.receiver_collection
        if part.name not in g.objects:g.objects.link(part)

def adjust(s):
    with group('Upper window • second pass'):
        reflection(s)
        soften(s)
        locks(s)
        plait(s)
