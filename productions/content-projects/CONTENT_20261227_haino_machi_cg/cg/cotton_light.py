"""Project measured soil and wear onto the actual moving panels of the lab coat."""
from hall_wash import *
from white_slots import section

def material(o,slot=0):
    p=o.data.materials
    m=p[slot].copy()
    m.name='Weave • '+o.name
    p[slot]=m
    return m

def point_colour(o,m,amount):
    a=np.float32(amount).reshape(-1,3)
    assert len(a)==len(o.data.vertices) and np.isfinite(a).all()
    att=o.data.color_attributes.new(name='Mottling and wear',type='FLOAT_COLOR',domain='POINT')
    att.data.foreach_set('color',np.float32(np.c_[a,np.ones(len(a))]).ravel())
    b=channel(m.name);tree=m.node_tree
    inp=newnode(tree,'ShaderNodeAttribute',(-342,2131))
    inp.attribute_name=att.name
    regrade(tree,b.inputs['Base Color'],inp.outputs['Color'],(-13,2011))
    print('FABRIC',o.name,np.round(a.mean(0),3),round(float(a.min()),2),round(float(a.max()),2))

def shape(o,op):
    mesh=o.data
    def act(coll):
        p=np.empty((len(coll),3),'f')
        coll.foreach_get('co',p.ravel())
        q=op(np.float64(p))
        if not np.isfinite(q).all():raise ValueError(o.name)
        coll.foreach_set('co',np.float32(q).ravel())
    act(mesh.vertices)
    if mesh.shape_keys:
        for block in mesh.shape_keys.key_blocks:act(block.data)
    mesh.update()

def ripple(o,cloth,rest,side,amount):
    # Continuous ring coordinates, with loft and seams from canvas_sleeves.
    # Keep the attachment, underside of the elbow and cuff hem stationary.
    h,w=cloth.shape[:2]
    assert (h,w)==(107,48)
    t=np.linspace(-.249,1.,h)[:,None]
    a=np.arange(w)[None,:]*2*pi/w
    arm=cyc(t,-.056,.251)*cyc(t,.956,.773)
    elbow=cyc(t,.304,.651)*cyc(t,.936,.838)
    # Flatter, narrow weave along the biceps, diagonally gathered at the bend.
    line1=t-.046*np.sin(a*2+9.*t+.237*side)-.0105*np.cos(a+11.41*t)
    line2=t+.052*np.cos(a*3.0+7.7*t+.43)-.021*np.sin(a*2-9.4*t)
    ridge=.7*np.sin(69.4*line1+11.59*side)+.54*np.sin(41.*line2+9.17*side)
    peak=np.exp(-((ridge-.776)/.292)**2)
    crease=cloth[:,:,4]
    elbow_weight=1. if side<0 and rest else .49
    # Correlated asymmetric peaks on the visible side, much smaller folds at
    # the back. Scrunch the raised elbow on the reverse shot less.
    relief=.00752*crease*arm*elbow_weight+.00492*(ridge+.536*peak)*elbow*elbow_weight
    relief+=.00227*np.cos(6*a+16.09*t+1.18*np.cos(a*2+13.*t))*arm
    relief+=.00273*np.sin(4*a-3.97*t)*cyc(t,-.182,.072)*cyc(t,.371,.143)
    def apply(p):
        q=p.reshape(h,w,3)
        c=q.mean(1,keepdims=True)
        radial=q-c
        length=norm(radial)
        gradient=length-length.mean(axis=1,keepdims=True)
        d=amount*(relief-gradient*(.682 if rest else .354)*elbow)
        return (q+unitv(radial)*d[:,:,None]).reshape(-1,3)
    shape(o,apply)
    return crease+.14*ridge*elbow

def fit_coat(s,n,data,phase):
    rest=n in (33,34)
    doc=s.objects['Motion • doctor']
    b=adjust('Stained lab coat',(1.09,.949,1.064) if rest else (1.11,1.109,1.22),
             .855,.174,None,.042,.0)
    # Mute the old procedural patch before applying the location of the true
    # stain. The colour ramp is procedural and follows the object.
    obs=[o for o in doc.children_recursive if not o.hide_render and o.type in ('MESH','CURVE')]
    if rest:
        p=s.objects['Coat • resting front'].data.attributes['Rust and grit']
        a=np.empty(len(p.data),'f')
        p.data.foreach_get('value',a)
        y,x=np.mgrid[:96,:26]
        v=.383*a.reshape(96,26)+.942*np.exp(-((y-51.)/6.7)**2-((x-7.11)/3.65)**2)
        v+=.412*np.exp(-((y-29.)/6.26)**2-((x-5.91)/4.74)**2)
        if phase>=2:
            v=.14*a.reshape(96,26)+.519*np.exp(-((y-52.)/6.15)**2-((x-6.78)/3.72)**2)
            v+=.584*np.exp(-((y-54.)/2.81)**2-((x-7.34)/1.08)**2)
            v+=.671*np.exp(-((y-50.93)/2.17)**2-((x-6.56)/1.01)**2)
            v+=.572*np.exp(-((y-48.)/1.83)**2-((x-3.72)/.967)**2)
        if phase>=3:v*=.647
        p.data.foreach_set('value',np.float32(v).ravel())
    keys=['Cotton • bent sleeve L','Cotton • bent sleeve R','Coat • forepart.001',
          'Coat • resting front' if rest else 'Coat • forepart']
    sources=('COTTON_L','COTTON_R','LEFT_SKIRT','RIGHT_SKIRT')
    for i,(key,source) in enumerate(zip(keys,sources)):
        o=s.objects[key]
        cloth=data[source]
        fg=cloth[:,:,6]
        x=cloth[:,:,0]
        chroma=cloth[:,:,1:4]
        value=cloth[:,:,4]
        wet=cloth[:,:,5]
        sleeve=i<2
        if sleeve:
            value=ripple(o,cloth,rest,1 if i==0 else -1,1. if i==1 else .63)
        # Avoid darkening the already shaded areas on the underside and keep
        # diffuse compression separate from the sharper reflected highlights.
        alpha=[.781,.802,.781,.746][i] if rest else [.982,1.019,.982,1.057][i]
        lum=alpha*np.exp((1.361 if rest else 1.122)*x)
        edge=(.923 if rest and i==1 else .483 if rest else .536)*value
        lum*=np.exp(edge)
        rust=np.clip(wet+.021*fg,0.,.45)[:,:,None]
        rgb=np.exp(np.clip(chroma*1.377,-.324,.352))*lum[:,:,None]
        rgb*=1.+rust*[.143,-.047,-.38]
        if i==1 and rest:
            rgb*=np.exp(-(.181 if phase==1 else .11)*cyc(np.arange(len(value))[:,None,None],37,76))
        if rest and i==3:
            # Damp hem, slight shine worn off the leading edge.
            y,x=np.mgrid[:96,:26]
            salt=np.exp(-((x-1.22)/1.12)**2)
            rgb*=(.474+.537*cyc(y,1.,41.)+.159*salt)[:,:,None]
        if phase>=2:
            if i==1 and rest:
                rgb*=np.exp(.859*value[:,:,None])
            if i==3 and rest:rgb*=1.215
        point_colour(o,material(o),np.clip(rgb,.127,2.43))
    # The reverse camera shares this pattern, but uses its own exposure.
    for o in obs:
        if section(o) not in (13,14):continue
        if o.active_material and o.active_material.name=='Stained lab coat':
            p=material(o)
            if rest:
                factor=(.732,.657,.664) if section(o)==13 else (.577,.528,.579)
                if o.name=='Tunic':factor=(.35,.339,.352)
            else:
                factor=(.927,.968,1.034) if section(o)==13 else (.836,.88,.991)
                if o.name.startswith(('Hem over','Slit over')):factor=(.53,.54,.573)
            adjust(p.name,factor,.807,.132,None,.028)
    for material_name,scale in [('Raised wool loop',2.364),('Charcoal roll neck',2.113),
             ('Rolled wool • green grey',1.079),('Vertical rib • yarn',1.186),('Knitted waistband',1.315)]:
        if phase>=2:
            scale={'Raised wool loop':1.496,'Charcoal roll neck':1.192,'Knitted waistband':1.61,
                  'Rolled wool • green grey':1.09,'Vertical rib • yarn':1.129}[material_name]
        if material_name in bpy.data.materials:
            if phase>=3 and material_name in ("Raised wool loop","Charcoal roll neck"):scale*=.877 if rest else 1.263
            adjust(material_name,(1.161*scale,1.001*scale,1.042*scale),.896,.229,None,.131)
    if rest:
        adjust('Slacks • silt',(1.847,1.569,1.302),.853,.192,sheen=.038)
        adjust('Boot • rubberised leather',(1.171,1.131,1.107),.637,.189,sheen=.042)
        for side in 'LR':
            ob=s.objects['Rolled rubber • '+side]
            def even(p):
                t=np.linspace(0.,1.,72)[:,None]
                v=p.reshape(72,40,3)
                c=v.mean(1,keepdims=True)
                w=cyc(t,.045,.202)*cyc(t,.95,.774)
                r=norm(v-c)
                rr=r.copy()
                for _ in range(14):rr[1:-1]+=.236*(rr[2:]+rr[:-2]-2.*rr[1:-1])
                smooth=v+(w*(rr-r))[:,:,None]*unitv(v-c)
                # Do not change the low points of the boot on the concrete.
                ref=np.asarray(ob.matrix_world)
                z=v@ref[2,:3]+ref[2,3]
                return (v+cyc(z,.018,.068)[:,:,None]*(smooth-v)).reshape(-1,3)
            shape(ob,even)
    # The rubber gloves retain a narrow bright window reflection and wider
    # diffuse response. The skin underneath must not show on the gloves.
    b=adjust('Protective latex',(1.898,1.939,1.754),.434,.262,None,.037,.098)
    t=b.id_data
    co=newnode(t,'ShaderNodeTexCoord',(-1753,2065)).outputs['Object']
    grime=variation(t,co,47.1,7.13,.644,(-1348,2111),.473)
    val=ramp(t,grime,[(.22,(.412,)*3),(.446,(.783,)*3),(.622,(1.393,)*3),(.861,(1.873,)*3)],(-978,2141))
    regrade(t,b.inputs['Base Color'],val,(-625,2082))
    t.links.new(ramp(t,grime,[(.194,(.284,)*3),(.429,(.517,)*3),(.573,(.371,)*3),(.738,(.545,)*3)],(-814,2464)),b.inputs['Roughness'])
    if phase>=2:
        fine=variation(t,co,113.4,6.28,.614,(-1491,2976),.351)
        pin=b.inputs['Roughness']
        orig=pin.links[0].from_socket
        t.links.new(blend(t,orig,ramp(t,fine,[(.297,(.207,)*3),(.479,(.491,)*3),(.664,(.239,)*3)],(-1175,3106)),.595,(-512,2741)),pin)
        wet=newnode(t,'ShaderNodeBump',(-372,3091))
        socket(wet,'Strength',.427);socket(wet,'Distance',.00073)
        t.links.new(fine,wet.inputs['Height']);t.links.new(wet.outputs[0],b.inputs['Normal'])
        if rest:
            from tailor_lining import detail
            detail(s,n,phase)
    return obs
