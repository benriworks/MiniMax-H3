"""A blink in the corridor. Correct the head after the camera push-in.
Make the far orbit, folded ear and a flying reflection readable on film.
"""
from cvplayer import *
from ocular import arithmetic,mixrgb,shades
from hall_wash import channel,adjust,set_value,bounce,dim
from atmos import variation,ramp,blend

def shift(s,source,take,level):
    # The splash and hands were corrected using the final lens. Retain that
    # lens and the rigid mask pose. The offset belongs to the head only.
    skull=s.objects['Reconstructed skull • OpenCV']
    seal=s.objects['Respirator']
    assert seal.parent==skull and not seal.constraints
    marker=[33,263,6,133,362]
    demand=source['uv'][:,marker].mean(1)-take['uv'][:,marker].mean(1)
    pulse=np.hanning(9);pulse/=pulse.sum()
    dx=np.column_stack([np.convolve(np.pad(x,(4,4),'edge'),pulse,'valid') for x in demand.T])
    pts=take['points'][:,marker].mean(1)
    m=take['camera']
    x=np.einsum('nij,nj->ni',m[:,:,:3],pts)+m[:,:,3]
    q=x.copy();q[:,:2]+=dx*x[:,3,None]/np.array([540.,-960.])
    d=np.einsum('nij,nj->ni',np.linalg.inv(m),q-x)[:,:3]
    d*=.921
    assert np.all(norm(d)<.0185)
    assert np.allclose(np.array(seal.matrix_parent_inverse),np.eye(4))
    # Re-express the exact opposing motion at the mask's parent. This
    # leaves the non-uniform parent scales untouched.
    old=[];plate=[]
    root=s.objects['Close-fitting shell']
    for f in range(1,121):
        s.frame_set(f)
        old.append([np.array(skull.matrix_basis),np.array(seal.matrix_basis)])
        plate.append(np.array(root.matrix_world))
    for f,((a,b),offset) in enumerate(zip(old,d),1):
        put(skull,f,a[:3,3]+a[:3,:3]@offset)
        put(seal,f,b[:3,3]-offset)
    diff=[]
    for f,u in enumerate(plate,1):
        s.frame_set(f);diff.append(abs(np.array(root.matrix_world)-u).max())
    print('MASK LOCK',max(diff),'OFFSET',np.percentile(norm(d)*1000,[0,50,100]))
    assert max(diff)<.000003
    s.frame_set(1)

def ear(s,level):
    o=s.objects['Pinna • modelled L']
    k=68
    v=np.empty((34,k,3),'f');o.data.vertices.foreach_get('co',v.ravel())
    angle=np.pi*2*np.arange(k)[None,:]/k
    r=np.linspace(.001,1.,31)[:,None]
    p=np.sin(angle)*r
    q=np.cos(angle)*r
    roll=np.exp(-((r-.888)/.132)**2)
    ridge=np.exp(-((r-.552)/.103)**2)
    bowl=np.exp(-((p+.15)/.329)**2-((q+.078)/.38)**2)
    scapha=np.exp(-((r-.717)/.093)**2)*cyc(q,-.63,.16)
    crus=np.exp(-((p-.17-.42*q)/.19)**2-((q-.377)/.286)**2)
    trunc=np.exp(-((p+.46)/.18)**2-((q+.158)/.216)**2)
    rim=np.exp(-((q-.241-.26*p)/.121)**2-((p+.027)/.411)**2)
    cleft=np.exp(-((q-.425-.2*p)/.143)**2-((p+.275)/.29)**2)
    lobule=np.exp(-((q+.856)/.213)**2)
    block=v[:31]
    x,y,z=block.transpose(2,0,1)
    x+=.0057+.0086*p+.00264*q+.00088*roll+.00139*crus-.00093*scapha+.00097*ridge
    x+=.00134*rim-.00113*bowl-.00124*cleft
    y-=.00387+.0056*cyc(-p,.417,.929)
    y+=.0023*q+.0016*lobule
    z+=.00106*roll-.0016*scapha+.0023-.00187*q
    if level>=10:
        x[:]=.07735+(x-.07735)*.753+.00369*q-.00136
        x+=.00193*ridge+.00184*trunc-.00271*bowl+.00112*rim
        z[:]=.0192+.902*(z-.0192)-.0043
        y-=.0026
        y+=.0019*q
    v[31:]=block[-1][None,:,:]
    for j in range(1,4):
        v[30+j,:,0]-=.0037*j
        v[30+j,:,1:]+=((.0,.021)-block[-1,:,1:])*.329*j
    o.data.vertices.foreach_set('co',v.ravel())
    w=np.full((34,k),.274,'f')
    w[:31]=np.clip(.258+.664*roll+.423*ridge+.147*crus+.274*trunc+.127*lobule-.257*scapha-.314*bowl+.203*rim-.18*cleft,.021,1.17)
    if level>=10:
        lip=cyc(q,-.501,.161)*cyc(-q,-.61,-.221)*cyc(-p,-.571,.036)
        w[:31]=np.clip(.103+.699*roll+.614*ridge+.217*crus+.552*trunc+.132*lobule-.372*scapha-.689*bowl+.543*rim-.351*cleft,.012,1.34)
        w[:31]*=.796+.127*cyc(q,-.49,.38)+.286*trunc-.377*lip*cyc(r,.497,.318)
        w[:31]+=np.cos(r*18.+q*43.)*.052+.153*cyc(-q,.693,.776)
    o.data.attributes['Concha falloff'].data.foreach_set('value',w.ravel())
    o.data.update()
    b=channel('Pinna • skin');t=b.id_data
    s0=next(x for x in t.nodes if x.type=='ATTRIBUTE' and x.attribute_name=='Concha falloff')
    glow=shades(t,s0.outputs['Fac'],[(0,'0b0c0b'),(.31,'403731'),(.66,'877c6b'),(.99,'cbb998')],-194,1393)
    t.links.new(glow,b.inputs['Emission Color'])
    socket(b,'Emission Strength',.237*2**-s.view_settings.exposure)
    socket(b,'Specular IOR Level',.089)
    if level>=10:
        dim(s,[('A warm edge on the ear',.713)])
        adjust('Pinna • skin',(.459,.831,.796),.66,.109,.342*2**-s.view_settings.exposure)
        glow=shades(t,s0.outputs['Fac'],[(.026,'090e0d'),(.31,'1e211c'),(.537,'514d40'),(.694,'707166'),(.966,'cec8ac')],-339,1802)
        t.links.new(glow,b.inputs['Emission Color'])

def eyelight(s,take,level):
    o=s.objects['Performance • skin']
    # Projected distances at the closed pose define a smooth fade over the
    # *moving* facial mesh. Keep lower cheek detail outside the reflected strip.
    xy=take['uv'][9]
    px,py=xy.T
    depth=take['points'][9,:,1]
    field=np.zeros_like(take['points'][9])
    fill=field.copy()
    for j,(u,v) in enumerate(EYES):
        rim=(xy[u]+xy[v])*.5
        if j:rim=rim[::-1]
        extent=rim[-1,0]-rim[0,0]
        along=(px-rim[0,0])/extent
        h=(py-np.interp(px,*rim.T))/extent
        pad=cyc(-depth,.043,.066)
        zone=(take['points'][9,:,0]>-.002)==bool(j)
        lateral=cyc(along,-.52,.19)*cyc(along,1.333,.911)*pad
        lid=cyc(h,-.52,-.26)*cyc(h,.062,-.024)*cyc(along,-.112,.163)*cyc(along,1.144,.84)*pad
        # Keep the slash of the eyebrow, especially over the near eye.
        above=cyc(h,-.81,-.369)*cyc(h,.067,-.03)
        below=cyc(h,-.153,.143)*cyc(h,1.172,.391)
        fringe=cyc(h,-.41,-.17)*cyc(h,.237,.114)
        if level>=10:
            lower_glow=cyc(h,.318,.46)*cyc(h,.866,.591)*pad*lateral
            below+=.271*lower_glow
        field[zone]=np.stack([lid,np.clip(.5-h*.831,.03,.97),fringe*lateral],1)[zone]
        envelope=lateral*cyc(h,-.95,-.573)*cyc(h,1.19,.519)
        if level>=10:
            envelope*=.117+.971*cyc(-h,.051,.143) if j==0 else .529+.719*cyc(-h,.072,.147)
        fill[zone]=np.stack([above*lateral,below*lateral,envelope],1)[zone]*([.71,.638,.77] if j else [1.,1.,1.])
    b=channel('Dermis • nagi');t=b.id_data
    def attr(name,data,x,y):
        k=o.data.attributes.new(name,'FLOAT_VECTOR','POINT')
        k.data.foreach_set('vector',np.float32(data.ravel()))
        a=newnode(t,'ShaderNodeAttribute',(x,y));a.attribute_name=name
        l=newnode(t,'ShaderNodeSeparateXYZ',(x+250,y))
        t.links.new(a.outputs['Vector'],l.inputs[0])
        return l.outputs
    cover,relief,margin=attr('Contact at lashes',field,-3081,-7288)
    upper,lower,arc=attr('Scattered by the wall',fill,-3084,-7918)
    def changing(name,keys,x,y):
        k=newnode(t,'ShaderNodeValue',(x,y))
        k.label=name
        for f,g in keys:
            k.outputs[0].default_value=g;key(k.outputs[0],f,'default_value')
        return k.outputs[0]
    closed=changing('Second blink',[(1,0.),(5,0.),(6,.031),(7,.347),(8,.941),(9,1.),(13,1.),(14,.29),(16,.0),(120,0.)],-2614,-7512)
    pulse=changing('One exposed frame',[(1,.279 if level<10 else .109),(2,0.),(120,0.)],-2608,-7720)
    amber=changing('Skylight reflected in the smoke',[(1,.897 if level<10 else .373),(2,.834),(7,.726),(9,1.006),(13,1.126),(21,1.261),(28,1.29),(41,.953),(78,.821),(120,.819)],-2576,-7944)
    a=arithmetic(t,'MULTIPLY',closed,cover,-2424,-7245)
    k=shades(t,relief,[(.21,'382e29'),(.501,'3e3029'),(.599,'584539'),(.693,'69584e'),(.805,'736253'),(.946,'72594a')],-2298,-6986)
    d=arithmetic(t,'MULTIPLY',pulse,arc,-2347,-7657)
    up=arithmetic(t,'MULTIPLY',upper,.082,-2265,-7852)
    lo=arithmetic(t,'MULTIPLY',lower,.071,-2265,-8027)
    fade=arithmetic(t,'ADD',up,lo,-1991,-7995)
    bounce=arithmetic(t,'MULTIPLY',fade,amber,-1771,-7873)
    edge=arithmetic(t,'MULTIPLY',margin,closed,-2074,-8242)
    edge=arithmetic(t,'MULTIPLY',edge,.414,-1848,-8242)
    if level>=10:
        edge=arithmetic(t,'MULTIPLY',edge,1.784,-1612,-8287)
        k=shades(t,relief,[(.21,'2e2522'),(.501,'30221c'),(.599,'463223'),(.693,'594230'),(.805,'7d6957'),(.946,'735c45')],-2253,-6421)
    for j,(name,ratio) in enumerate([('Emission Color',1.),('Base Color',.506)]):
        h=-7220-j*482
        slot=b.inputs[name]
        m=mixrgb(t,k,(ratio,ratio,ratio,1.),1.,-1496,h,'MULTIPLY')
        m=mixrgb(t,slot.links[0].from_socket,m,a,-1291,h)
        m=mixrgb(t,m,(ratio,.763*ratio,.647*ratio,1.),bounce,-1086,h,'ADD')
        m=mixrgb(t,m,(.072,.05,.07,1.),edge,-882,h,'MULTIPLY')
        m=mixrgb(t,m,(ratio,.473*ratio,.194*ratio,1.),d,-686,h,'ADD')
        t.links.new(m,slot)
    if level>=10:
        # Keep the eyebrow and the near side of the bridge legible during the flash.
        L=s.objects['A pulse on the cheek']
        for f,e in [(1,84.6),(2,0.),(120,0.)]:
            L.data.energy=e;key(L.data,f,'energy')
        for name in ['Brow • 151418','Brow • 211815','Brow • 3d3029']:
            b0=adjust(name,(.612,.582,.441),.633,.132)
            if not b0.inputs['Alpha'].is_linked:socket(b0,'Alpha',min(1.,b0.inputs['Alpha'].default_value*1.18))
        b0=adjust('Lower lid • wet tissue',(1.276,.786,.839),.228,.281)
        adjust('Lid • warm edge',(1.213,.896,.789),.417,.229)
    for side in ['R','L']:
        obj=s.objects['Eyelashes • '+side]
        co=np.empty((73,6,2,3),'f')
        for key0 in list(obj.data.shape_keys.key_blocks)[1:]:
            f=int(key0.name.split()[-1])
            w=cyc(f,5,9)*cyc(f,16,12)
            if w==0:continue
            key0.data.foreach_get('co',co.ravel())
            center=co.mean(2)
            t0=np.linspace(0.,1.,6)[None,:]
            roll=norm(center[:,-1]-center[:,0])[:,None]
            co[:,:,:,1]-=(.251*t0*w*roll)[:,:,None]
            co[:,:,:,2]-=(.937*t0*w*roll)[:,:,None]
            key0.data.foreach_set('co',co.ravel())
        obj.data.update()
    # The blue fog is already animated in the base scene. A glancing
    # reflection turns the inner cloud silvery where it passes in front.
    for j in range(8):
        m0=bpy.data.materials['Plume Eddies %02d'%j]
        volume=next(q for q in m0.node_tree.nodes if q.type=='PRINCIPLED_VOLUME')
        socket(volume,'Color',color('91c8d1'))
        socket(volume,'Emission Color',color('9dc5ca'))
        amp=volume.inputs['Emission Strength'].links[0].from_node.inputs[1]
        for f,mult in [(1,.399),(12,.319),(17,.582),(23,.682),(34,.493),(65,.414),(120,.434)]:
            amp.default_value=mult;key(amp,f,'default_value')
    s.frame_set(1)


def arc(s,points,level):
    obj=s.objects['Spent casing']
    assert obj.parent is None
    s.frame_set(1)
    for ch in obj.children:
        for f in (7,8):
            ch.hide_render=ch.hide_viewport=f<8;key(ch,f,'hide_render','hide_viewport')
    dg=bpy.context.evaluated_depsgraph_get()
    cam=s.camera
    old=[]
    for f in range(1,121):
        s.frame_set(f)
        old.append((obj.matrix_world.copy(),cam.matrix_world.copy(),cam.calc_matrix_camera(dg,x=1080,y=1920).copy()))
    frames=np.arange(8,24)
    def smooth(k,flt):
        h=np.interp(frames,points[:,0],points[:,k])
        return np.convolve(np.pad(h,(1,1),'edge'),[flt,1.-2*flt,flt],'valid')
    xx=smooth(1,.226)
    yy=smooth(2,.165)
    theta=smooth(3,.224)
    # The prop tumbles downwards in a shallow arc before the two smaller
    # rebounds in the existing animation. Retain continuous roll around it.
    end=None
    desired=[]
    prev=None
    for f,(m,view,P) in enumerate(old,1):
        pos,rot,sc=m.decompose()
        if 8<=f<=23:
            i=f-8
            q=view.inverted()@pos
            b=P@q.to_4d()
            b.x=(xx[i]/540.-1.)*b.w
            b.y=(1.-yy[i]/960.)*b.w
            v=P.inverted()@b
            # Preserve depth near the glove and arc out into clear space.
            q=v.to_3d()/v.w
            length=.228*ease(f,8,12)*ease(f,30,19)
            q=q*(1.-length/abs(q.z))
            pos=view@q
            h=np.deg2rad(theta[i])
            z=-.154-.193*sin(.817*i)
            d=view.to_quaternion()@V((cos(h),-sin(h),z)).normalized()
            up=V((0,0,1))
            rot=up.rotation_difference(d)@Quaternion(up,.541*i)
            minz=.0062+.02*abs(d.z)
            pos.z=max(pos.z,minz)
            end=pos-m.translation
            desired.append((f,*pos))
            last=rot.copy()
        if 24<=f<=120:
            pos+=end.copy()*ease(f,36,23)
            if f<=27:rot=last.slerp(rot,ease(f,23.,27.))
            pos.z=max(pos.z,.0062+.020*abs((rot@V((0,0,1))).z))
        if prev is not None:rot.make_compatible(prev)
        prev=rot.copy()
        put(obj,f,pos,rot,sc)
    obj['Reference samples']=len(points)
    for name,gain in [('Brass',1.),('Cut rim',1.43)]:
        b=channel(name)
        socket(b,'Emission Color',color('ffcf67' if name=='Brass' else 'fff2b4'))
        v=b.inputs['Emission Strength']
        for f,v0 in [(1,.09),(7,.1),(8,4.663),(9,3.167),(10,6.1),(11,5.19),(12,3.64),
            (13,.934),(14,.137),(15,1.688),(16,1.137),(17,1.21),(20,1.881),(22,.93),(23,.341),(26,.139),(120,.137)]:
            v.default_value=v0*gain;key(v,f,'default_value')
    s.frame_set(1)
    print('ARC',np.round(np.array(desired)[::2],4))

def apply(s,level):
    p=DATA/'eyelid_32_stand10.npz'
    take=np.load(p)
    assert take['scene']==sha(BUILD/'stand10'/'32.blend')
    spark=np.load(DATA/'spark_32.npz')
    assert spark['scene']==sha(p)
    source=np.load(DATA/'lucas_32.npz')
    shift(s,source,take,level)
    ear(s,level)
    eyelight(s,take,level)
    arc(s,spark['track'],level)
    if level>=10:polish(s,level)
    if level>=11:
        import smoke_light
        smoke_light.finish(s,level)
    if level>=13:
        import return_light
        return_light.apply(s,level)
    s['Eyelid and reflection']=sha(DATA/'spark_32.npz')
    s.frame_set(1)

def polish(s,level):
    # Break the long reflection into individual clumps of strands.
    rng=np.random.default_rng(47691)
    for ob in [s.objects['Swept crown • damp hairs']]+[s.objects[f'Fringe • {i:02d}'] for i in range(1,43)]:
        a=ob.data.attributes['Cold fibre']
        count=22 if ob.name.startswith('Swept crown') else 21
        z=np.empty((len(a.data)//(count*2),count,2),'f')
        a.data.foreach_get('value',z.ravel())
        g=rng.uniform(0.,1.,size=(len(z),1,1))
        group=rng.uniform(.633,1.262)
        z*=(.618+4.71*g**6)*group
        a.data.foreach_set('value',z.ravel())
    for label in ['Swept crown • damp hairs','Fringe • 01']:
        for m in s.objects[label].data.materials:
            b=channel(m.name)
            set_value(b,'Emission Color',(.01639,.0327,.0399,1.))
    # The bottom of the fabric webbing is almost in shadow.
    adjust('Running through the clasp',(.589,.552,.491),.749,.136,.0107)
    adjust('Latch • dark nickel',(.633,.644,.619),.587,.161,.328)
    adjust('Latch • graphite edge',(.56,.571,.562),.551,.147,.123)
    adjust('Latch • shaved edge',(.721,.713,.623),.412,.189,.185)
    b=adjust('Clip • satiny edge',(.766,.727,.694),.416,.153,.162)
    socket(b,'Metallic',.617);socket(b,'Coat Weight',.007)
    b=adjust('The worn seal • nitrile',(.837,.814,.847),.657,.132,.031)
    socket(b,'Coat Weight',.036)
    mask=s.objects['Mould • twin valves']
    points=np.empty((153,164,3),'f')
    mask.data.vertices.foreach_get('co',points.ravel())
    x,y,z=points.transpose(2,0,1)*1000.
    value=mask.data.attributes['Stamped finish']
    v=np.empty((153,164),'f');value.data.foreach_get('value',v.ravel())
    v+=.111*cyc(z,21.,-12.)*cyc(z,-64.,-36.)*cyc(x,1.,24.)*cyc(x,51.,29.)
    v-=.092*cyc(z,11.,39.)*cyc(z,49.,42.)
    v-=.131*np.exp(-((x-2.4)/6.13)**2-((z-2.67)/5.7)**2)*cyc(y,-39.,-51.)
    value.data.foreach_set('value',v.ravel())
    mask.data.update()
    s.frame_set(1)
