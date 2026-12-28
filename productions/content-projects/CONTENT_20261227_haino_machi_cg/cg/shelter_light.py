"""Pooled light over the handset, wet eyes and a heavy knitted sleeve. C22."""
from weight_of_news import *

def reflect(s):
    # Radii around the long face and the thickness are independent. Preserve
    # the centre, rigid transform, port and contact plane of the original phone.
    def fillet(name,a,r,w):
        ob=s.objects[name]
        sx,sy,sz=np.array(ob.dimensions)/2
        layers=[(yy,sh) for yy,sh in [(-sy,w),(-sy+.26*w,.31*w),(-sy+w,0),
            (sy-w,0),(sy-.26*w,.31*w),(sy,w)]]
        points=[]
        for y,offset in layers:
            for i in range(4):
                for t in np.linspace(.5*i*pi,.5*(i+1)*pi,a,endpoint=True):
                    x=(1 if i in (0,3) else -1)*(sx-r)+(r-offset)*cos(t)
                    z=(1 if i<2 else -1)*(sz-r)+(r-offset)*sin(t)
                    points.append((x,y,z))
        n=a*4
        faces=[]
        for j in range(len(layers)-1):
            for k in range(n):
                h=(k+1)%n
                faces.append((j*n+k,(j+1)*n+k,(j+1)*n+h,j*n+h))
        faces.append(tuple(range(n)))
        faces.append(tuple(reversed(range(n*(len(layers)-1),n*len(layers)))))
        m=bpy.data.meshes.new(name+' • radius')
        m.from_pydata(points,[],faces);m.update()
        for p in m.polygons:p.use_smooth=len(p.vertices)==4
        if m.validate():raise RuntimeError(name)
        for slot in ob.material_slots:m.materials.append(slot.material)
        ob.modifiers.clear()
        ob.data=m
    for args in [('Housing',15,.00783,.00215),('Backing',13,.00745,.00127),
                 ('Front glass',11,.00737,.00088),('Display',11,.00633,.00031),
                 ('Camera island',13,.00641,.001189)]:fillet(*args)
    # Dark anodised aluminium picks up a broad, soft strip from the ceiling.
    bs=channel('Graphite back');t=bs.id_data
    regrade(t,bs.inputs['Base Color'],(1.628,1.475,1.637),(-181,-825))
    socket(bs,'Metallic',.529);socket(bs,'Coat Weight',.173);socket(bs,'Roughness',.312)
    socket(bs,'Coat Roughness',.177)
    socket(channel('Lens seat'),'Base Color',color('0c1016'))
    socket(channel('Brushed case'),'Metallic',.768)
    socket(channel('Phone flash'),'Emission Color',color('aebbcd'))
    # Worn, dusty edges. The top arc reflects a cool slice of ceiling
    # which leaves the metal as the case turns face down.
    for name in ('Graphite back','Brushed case'):
        bs=channel(name);tree=bs.id_data
        pos=newnode(tree,'ShaderNodeTexCoord',(-1823,-1219))
        sep=newnode(tree,'ShaderNodeSeparateXYZ',(-1604,-1227))
        tree.links.new(pos.outputs['Generated'],sep.inputs['Vector'])
        roll=newnode(tree,'ShaderNodeValToRGB',(-1367,-1231))
        tree.links.new(sep.outputs['Z'],roll.inputs['Fac'])
        ramp=roll.color_ramp
        ramp.elements[0].position=.53;ramp.elements[0].color=(.65,.714,.742,1.)
        ramp.elements[1].position=.986;ramp.elements[1].color=(1.41,1.596,1.725,1.)
        regrade(tree,bs.inputs['Base Color'],roll.outputs[0],(484,-971),.924)

def cotton(s):
    # Across the crown of the upper arm the sleeve seam climbs outward.
    # Reorganise the clusters under the shoulder cap, in rig bind space.
    for i,side in enumerate('RL'):
        ob=s.objects['Sleeve • '+side]
        side0=1.-2.*i
        v=np.empty((123,76,3),'f')
        ob.data.vertices.foreach_get('co',v.ravel())
        theta=np.arange(76)[None,:]*pi2/76.
        u=np.arange(123)[:,None]
        xx,yy,zz=v.transpose(2,0,1)
        radius=np.sqrt(xx**2+yy**2)
        p=np.zeros_like(xx)
        # Multiple short ridges running diagonally over a flexed elbow.
        for j in range(4):
            h=theta+pi*i+.16*j
            z=.0948+j*.044+.0317*np.sin(h+.577+.42*j)+.0113*np.cos(h*2.13+1.3)
            d=(zz-z)/(.0064-.00056*(j%2))
            taper=.51+.306*np.sin(h+1.257)+.113*np.cos(h*2.16+1.54*i)
            p+=(.00361*np.exp(-((d-1.66)/2.28)**2)-.00746*np.exp(-(d**2)))*taper
        p*=cyc(u,22.,29.)*cyc(u,54.,47.)
        v[:,:,:2]*=(1.+p/np.maximum(.01,radius))[:,:,None]
        # A darker inset line falling into the armhole. Work at vertex
        # resolution and interpolate through the subdivided binding.
        ridge=.0547+.0718*side0*np.cos(theta)+.01151*np.cos(theta*2.1-1.11*i)
        edge=zz-ridge
        # Recess the seam itself and add a turned, slightly raised lip on
        # the shoulder side. A narrow line in the dye alone is too soft.
        settle=cyc(u,11.,18.)*cyc(u,45.,41.)
        lip=.00245*np.exp(-((edge-.0072)/.00493)**2)-.00402*np.exp(-(edge/.00593)**2)
        v[:,:,:2]*=(1.+lip*settle/np.maximum(.01,radius))[:,:,None]
        shade=1.-.804*np.exp(-(edge/.00512)**2)
        shade+=.242*np.exp(-((edge-.0072)/.00512)**2)
        shade+=.139*np.sin(zz*78.+3.61*np.sin(theta+zz*19.)+i)*cyc(zz,.09,.157)*cyc(zz,.462,.385)
        shade*=1.+.561*np.tanh(p/.0038)
        ob.data.vertices.foreach_set('co',v.ravel())
        ob.data.update()
        m=ob.data.materials[0].copy()
        ob.data.materials[0]=m
        m.name='Fleece • side seam '+side
        shade=np.clip(shade,.394,1.634)
        attr=ob.data.attributes.new('Compression in the weave','FLOAT','POINT')
        attr.data.foreach_set('value',np.float32(shade).ravel())
        bs=channel(m.name)
        node=newnode(bs.id_data,'ShaderNodeAttribute',(-844,-2574));node.attribute_name=attr.name
        regrade(bs.id_data,bs.inputs['Base Color'],node.outputs['Fac'],(723,-1062))
        for q in s.objects:
            if q.name.startswith('Inset seam • shoulder'):q.hide_render=True
    # Stack of sheets. Keep long, sloping creases and compress the short
    # scallops where a tight roll rests on another blanket.
    root=s.objects['Shelter supplies']
    root.scale=(1.07,1.016,.838)
    root.location=(-.0132,-.017,.127)
    for ob in root.children:
        if ob.name.startswith('Blanket • folded binding'):
            ob.hide_render=True
        elif ob.name.startswith(('Coarse cotton • exposed pleat','Quilt • turned edge')):
            layer=int(ob.name.rsplit('.',1)[1]) if ob.name[-3:].isdigit() else 0
            n=67 if ob.name.startswith('Coarse') else 128
            p=np.empty((len(ob.data.vertices)//n,n,3),'f')
            ob.data.vertices.foreach_get('co',p.ravel())
            x,y,z=p.transpose(2,0,1)
            smooth=z.copy()
            for _ in range(5):
                smooth[:,1:-1]=.27*smooth[:,:-2]+.46*smooth[:,1:-1]+.27*smooth[:,2:]
            h=smooth*.891+z*.109+.0021*np.cos(x*19.78+.772*layer)
            if n==67:
                if layer not in (0,1,3,4,5,8,9,11):
                    ob.hide_render=True
                    continue
                k=h.mean()
                h=k+.662*(h-k)
                h+=.0069*np.sin((x-.068)*21.49+layer*.312)
                for mod in ob.modifiers:
                    if mod.type=='SOLIDIFY':mod.thickness=.0177 if layer in (1,8) else .01263
                ang=layer*1.72
                y+=.0061*np.cos(ang)+.0051*np.sin(x*38.+ang)
            p[:,:,2]=h-.0196*np.exp(-((x-.211)/.074)**2)+.066*(x-.233)
            ob.data.vertices.foreach_set('co',p.ravel())
            ob.data.update()

def daylight(s):
    def softbox(name,location,look,brightness,size,tone,allowed):
        light0=area(name,location,look,tone,brightness,size)
        collection=bpy.data.collections.new(name+' • receivers')
        for ob in s.objects:
            if not ob.hide_render and (ob.name.startswith(allowed) or
                    (ob.parent and ob.parent.name.startswith(allowed))):collection.objects.link(ob)
        assert len(collection.objects)
        light0.light_linking.receiver_collection=collection
        return light0
    shirt=('Sweatshirt','Crossed hood •','Cotton sleeve','Sleeve •','Hood •','Kangaroo pocket','Drawstring',
        'Mastoid','Cargo trousers','Palm •','Seam •','Hood • rib','Fleece','Gaiter •')
    gear=('Phone |','Ankle','R • instep','L • instep','Rolled collar','White midsole','Hand •')
    slab=('Shelter supplies','Shipping carton','Bent flap','Locker floor','Tape','In shadow','Gummed seam','Paper hinge')
    softbox('Day • top strip',(-.14,-.552,1.354),(-.019,-.13,.417),3.664,.312,'dce2ec',shirt)
    softbox('Day • far shoulder',(.771,-.366,1.013),(.131,-.221,.453),3.821,.394,'f0eada',shirt)
    rim=softbox('Day • ceiling reflection',(-.351,-.685,1.193),(-.011,-.359,.376),1.448,.657,'e3f1ff',gear)
    rim.data.shape='RECTANGLE';rim.data.size_y=.197
    softbox('Day • frame',(-.573,-.527,1.33),(.086,.213,.801),6.64,.594,'e7efea',slab)
    softbox('Day • lower bounce',(.023,-.819,.282),(.021,-.286,.09),1.487,.651,'d3deef',slab+('Ankle','R • instep','L • instep'))
    s.camera.data.dof.aperture_fstop=12.15
    # The face changes colour as the display falls below the knees. Avoid
    # amplifying any outline at the lip seam or white of the eye.
    bs=channel('Dermis • nagi')
    for i,k in enumerate(('Base Color','Emission Color')):
        regrade(bs.id_data,bs.inputs[k],(1.041,.968,.934),(833,423-i*306))
    for name in ('Reflection in the drop','Tear • body'):
        bs=channel(name)
        if name=='Reflection in the drop':socket(bs,'Emission Strength',5.14)
        else:
            socket(bs,'Alpha',.447)
            socket(bs,'Emission Strength',.434)
    for item in s.objects:
        if item.name.startswith(('Lower window','Thin catchlight')):item.delta_scale*=1.17
        if item.name.startswith('Tear • rim'):item.delta_scale*=1.127

def jacket(s):
    # Pinch the soft folds at the throat, following the chest rig. Roll
    # the front facing low enough for the two laces to clear the edge.
    for o in s.objects:
        if o.name.startswith(('Crossed hood • fleece','Hood • rib')):
            for data in [o.data.vertices]+[k.data for k in o.data.shape_keys.key_blocks]:
                v=np.empty((len(data),3),'f')
                data.foreach_get('co',v.ravel())
                x,y,z=v.T
                m=cyc(-y,.02,.112)*cyc(abs(x),.156,.061)
                low=cyc(z,.582,.374)
                z+=m*(-.0267+.0683*low)
                x*=1.+m*(.082+.096*low)
                y+=m*(.00486+.0116*low)
                y+=m*(.0042*np.sin((z-.38)*153.-x*27.91)+.0017*np.cos(z*201.7+x*19.68))
                data.foreach_set('co',v.ravel())
            o.data.update()
    for i,n in enumerate(('Drawstring','Drawstring.001')):
        o=s.objects[n];side=-1.+i*2.
        o.data.bevel_depth=.00339
        for p,(x,y,z) in zip(o.data.splines[0].bezier_points,
             [(.0439,-.112,.512),(.0451,-.164,.48),(.046,-.18,.443),(.0468,-.194,.377),(.049,-.227,.321)]):
            p.co=(x*side,y-.0113*i,z)
            p.handle_left_type='AUTO'
            p.handle_right_type='AUTO'
        m=channel(o.data.materials[0].name)
        regrade(m.id_data,m.inputs['Base Color'],(.998,1.079,1.137),(217,-922))
        socket(m,'Sheen Weight',.056)
    for name in ('Indigo • woven jersey','Fleece • side seam L','Fleece • side seam R'):
        m=channel(name)
        regrade(m.id_data,m.inputs['Base Color'],(.932,.878,.797),(1256,-1052))
    # A meniscus on the face catches the screen, then fades as she looks down.
    for name in ('Tear • meniscus','Tear • body','Reflection in the drop'):
        bs=channel(name)
        alpha=bs.inputs['Alpha'];light=bs.inputs['Emission Strength']
        a0=alpha.default_value;w0=light.default_value
        for f,k in [(1,.81),(24,.89),(61,1.),(85,.89),(98,.846),(103,.656),(107,.398),(112,.238),(120,.209)]:
            k=.413+.587*k if name!='Tear • meniscus' else k
            alpha.default_value=a0*k
            light.default_value=w0*(.27+.73*k)
            for p in [alpha,light]:key(p,f,'default_value')

def glaze(s):
    with group('Light on the raised handset'):
        reflect(s)
        cotton(s)
        daylight(s)
        jacket(s)
