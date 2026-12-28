"""Facial shell, multi-view UV complexion, micro-relief and muscle creases."""
from cvplayer import *

def portrait(a,g,idx,refine):
    # The texture complement is a handful of still swatches, not a movie stream.
    n=a.n
    turn=n in (9,13)
    swatches=jget(ACTOR/('turn' if turn else 'forehead' if n==28 else 'pigment')/f'{n:02d}'/'selected.json')
    old=g.materials[0]
    m=mat('Dermis • '+a.person,'a87b6d',.528)
    g.materials[0]=m
    t=m.node_tree;bs=next(b for b in t.nodes if b.type=='BSDF_PRINCIPLED')
    bs.location=(562,166)
    next(b for b in t.nodes if b.type=='OUTPUT_MATERIAL').location=(911,160)
    front=None
    s=1.
    keys=[]
    verts=np.empty(len(g.loops),np.int32)
    g.loops.foreach_get('vertex_index',verts)
    uv=np.zeros((len(g.vertices),2),np.float32)
    channels=[]
    for i,sw in enumerate(swatches):
        f=sw['frame']
        image=ACTOR/sw['path']
        assert sha(image)==sw['sha256']
        co=a.uv[f-1,:468].copy()
        if n==28:
            # The tracker sees some of the reflection in the visor as a brow.
            # Resample the exposed forehead at the projected mesh coordinates.
            fg=cyc(a.base[:468,2],.034,.079)
            measured=a.data['newproj'][f-1,:468]-np.array([0.,17.8])
            co+=(measured-co)*fg[:,None]
        q=refine(co)
        uv[:len(q)]=(q-[sw['x'],sw['y']])/[sw['width'],sw['height']]
        uv[len(q):]=uv[a.aux]
        uv[:,1]=1.-uv[:,1]
        layer=g.uv_layers.new(name=f'Pigment • {f:03}')
        layer.data.foreach_set('uv',np.ascontiguousarray(uv[verts].ravel()))
        tx=newnode(t,'ShaderNodeUVMap',(-1980,761-354*i));tx.uv_map=layer.name
        plate=newnode(t,'ShaderNodeTexImage',(-1775,761-354*i))
        plate.image=bpy.data.images.load(str(image),check_existing=True)
        plate.interpolation='Linear';plate.extension='EXTEND'
        t.links.new(tx.outputs[0],plate.inputs[0])
        channels.append(plate.outputs['Color'])
    for i,sw in enumerate(swatches):
        f=sw['frame']
        pigment=channels[i]
        if turn:
            # In profile a large triangle at the far temple can project onto
            # the condenser or behind the nose. Fill from the frontal colour
            # plate using a continuous, vertex-based visibility weight.
            fallback=1 if n==9 else 0
            if i!=fallback:
                x,y,z=a.base[:468].T
                M=a.proj[f-1,:3,:3]
                direction=-unitv(a.proj[f-1,:3,3]@M)
                normal=unitv(np.stack([x/.064,-np.maximum(.04,cyc(-y,.0,.079)),(z-.033)/.093],axis=1))
                incidence=normal@direction
                gate=cyc(incidence,.148,.511)
                # Blend to the frontal capture on the occluded side of the
                # nose before the silhouette moves across the far cheek.
                if abs(direction[0])>.391:
                    gate*=cyc(x*np.sign(direction[0]),-.039,-.008)
                if n==13 and f in (42,60,75):
                    gate*=cyc(x*np.sign(direction[0]),-.012,.009)
                factor=g.attributes.new(name=f'Source visibility {f:03}',type='FLOAT',domain='POINT')
                face=np.zeros(len(g.vertices),dtype='f')
                face[:idx]=refine(gate);face[idx:]=face[a.aux]
                factor.data.foreach_set('value',face)
                group=newnode(t,'ShaderNodeAttribute',(-1713,868-344*i));group.attribute_name=factor.name
                mixer=newnode(t,'ShaderNodeMixRGB',(-1339,659-327*i))
                t.links.new(group.outputs['Fac'],mixer.inputs[0]);t.links.new(channels[fallback],mixer.inputs[1])
                t.links.new(pigment,mixer.inputs[2]);pigment=mixer.outputs[0]
        if front is not None:
            w=newnode(t,'ShaderNodeMixRGB',(-1573+216*i,879-205*i))
            t.links.new(front,w.inputs[1]);t.links.new(pigment,w.inputs[2])
            left=swatches[i-1]['frame']
            # Vary the basis with pose or the presence of the phone light.
            t0,t1=left,f
            if n==22:
                t0,t1=[(36,69),(77,87),(99,110)][i-1]
            if n==7:t0,t1=[(13,52),(78,112)][i-1]
            if n==29:t0,t1=46,97
            if n==9:t0,t1=[(10,16),(18,30),(54,67),(91,97),(106,114)][i-1]
            if n==13:t0,t1=[(27,44),(45,58),(67,78),(78,95)][i-1]
            if n==35:t0,t1=[(24,64),(84,119)][i-1]
            for frame in range(1,a.N+1):
                w.inputs[0].default_value=ease(frame,t0,t1)
                key(w.inputs[0],frame,'default_value')
            pigment=w.outputs[0]
        front=pigment
    # Fade to local skin under the hair and beyond the last measured cheek ring.
    x,y,z=a.base[:468].T
    fade=(.085+.915*cyc(-y,.008,.044))*(1.-.617*cyc(z,.071,.105))
    fade[EDGE]=.267 if a.n in (22,35) else .165
    if n==18:
        fade=np.maximum(fade,.765*cyc(z,.057,.088)*cyc(-y,.016,.073))
        fade*=1.-.363*np.exp(-((abs(x)-.029)/.017)**2-((z-.038)/.012)**2)
    if a.masked:fade*=cyc(z+.739*abs(x),.034,.048)
    if n in (24,25):
        # The near cheek is observed at nearly 90 degrees. Projecting the
        # same colour onto the far side would duplicate her scar.
        fade*=cyc(x,-.021,.006)
        fade=np.maximum(fade,.981*cyc(x,-.014,.003)*cyc(-y,.009,.049)*cyc(z,.105,.071)*cyc(z,-.064,-.044))
        if n==25:fade*=cyc(z+.479*abs(x),.026,.045)
        fade[EDGE]*=.389
    if n in (8,13):
        fade*=1.-.21*cyc(z,.058,.086)
        fade*=1.-.24*cyc(abs(x),.033,.071)
    if n==16:
        # The raised sleeve and fingers hide the lower face in the measured
        # frame. Use the base skin underneath this occlusion.
        fade*=cyc(z,.004,.036)
    if n==35:fade*=1.-cyc(.044-.762*abs(x)-z,-.001,.008)
    if n==22:fade*=.988-.225*cyc(-z,.039,.067)
    if n==35:
        fade=np.where((x<-.021)&(y<-.044)&(z<.064)&(z>-.009),np.maximum(fade,.954),fade)
        fade*=cyc(z-.694*(-x-.043),-.004,.011)
    if n in (31,32):
        high=cyc(z,.006,.027)*cyc(z,.08,.062)*cyc(-y,.012,.036)
        fade=np.maximum(fade,.952*high)
        # Keep the rubber edge out of the pigment on the cheek.
        fade*=1.-.933*cyc(np.abs(x),.066,.079)*cyc(z,.058,.024)
    if n==29:
        fade=.998*cyc(z,-.018,.003)
    if n==28:
        fade*=.991-.954*cyc(z,.005,.027)*(1.-cyc(z,.066,.083))
        fade=np.maximum(fade,.88*cyc(z,.068,.082)*cyc(z,.104,.092)*cyc(-y,.032,.073)*cyc(abs(x),.054,.027))
    weight=g.attributes.new(name='Captured pigment',type='FLOAT',domain='POINT')
    v=np.zeros(len(g.vertices),dtype=np.float32)
    v[:idx]=refine(fade)
    v[idx:]=v[a.aux]*a.aux_gain
    weight.data.foreach_set('value',v)
    mask=newnode(t,'ShaderNodeAttribute',(-1297,971));mask.attribute_name=weight.name
    blend=newnode(t,'ShaderNodeMixRGB',(-763,481))
    t.links.new(mask.outputs['Fac'],blend.inputs[0])
    blend.inputs[1].default_value=color('503c32' if a.doctor else '493731' if n in (7,9,35) else '37343a' if n==22 else '483a3f' if n==18 else '7e5e55')
    if n==29:blend.inputs[1].default_value=color('484339')
    if n in (24,25,26):
        blend.inputs[1].default_value=color({24:'695453',25:'574849',26:'685344'}[n])
    if n==35:
        u=newnode(t,'ShaderNodeTexCoord',(-1674,224))
        ngr=newnode(t,'ShaderNodeTexNoise',(-1467,145));socket(ngr,'Scale',367)
        socket(ngr,'Roughness',.617);socket(ngr,'Detail',4.26)
        t.links.new(u.outputs['Object'],ngr.inputs[0])
        from ocular import shades,arithmetic,mixrgb
        freckles=shades(t,ngr.outputs[0],[(.213,'44322b'),(.443,'504033'),(.762,'605341')],-1181,39)
        sep=newnode(t,'ShaderNodeSeparateXYZ',(-1461,-313));t.links.new(u.outputs['Object'],sep.inputs[0])
        z=arithmetic(t,'MULTIPLY',sep.outputs[2],9.687,-1168,-321)
        h=arithmetic(t,'ADD',z,.632,-961,-261);h.node.use_clamp=True
        shade=mixrgb(t,freckles,h,.871,-733,-115,'MULTIPLY')
        t.links.new(shade,blend.inputs[1])
    if n in (7,8,9,13,35,22,29,31,32,18,19) or a.doctor:
        from ocular import arithmetic,mixrgb
        # An unbroken shader from forehead to roots. The first hidden ring
        # continues the boundary UV to prevent pinched texture seams.
        co0=newnode(t,'ShaderNodeTexCoord',(-2166,-1122))
        split=newnode(t,'ShaderNodeSeparateXYZ',(-1983,-1124))
        t.links.new(co0.outputs['Object'],split.inputs[0])
        hz=arithmetic(t,'SUBTRACT',split.outputs[2],.1138 if n==18 else .077 if n in (8,13) else .0938,-1804,-1104)
        shade=arithmetic(t,'MULTIPLY',hz,46.38,-1592,-1156);shade.node.use_clamp=True
        base=blend.inputs[1].links[0].from_socket if blend.inputs[1].links else color(('624a2f' if n==28 else '675244' if n==30 else '485246') if a.doctor else '493731' if n in (7,9,35) else '37343a' if n==22 else '483a3f' if n==18 else '7e5e55')
        dark=mixrgb(t,base,color('110f14'),shade,-997,-473)
        t.links.new(dark,blend.inputs[1])
    if 181<=n<=184:blend.inputs[1].default_value=color('1a1b26')
    t.links.new(front,blend.inputs[2])
    grade=newnode(t,'ShaderNodeHueSaturation',(-554,448))
    socket(grade,'Saturation',.839 if n==22 else .881 if n in (7,35) else .79 if n==28 else .911 if a.doctor else .931)
    socket(grade,'Value',1.098 if n==22 else 1.117 if n==7 else .91 if n==28 else 1.008 if a.doctor else 1.069)
    t.links.new(blend.outputs[0],grade.inputs['Color'])
    corrected=newnode(t,'ShaderNodeGamma',(-352,400))
    corrected.inputs[1].default_value=.986 if n in (7,22,35,29) else .969
    t.links.new(grade.outputs[0],corrected.inputs[0])
    rgb=corrected.outputs[0]
    if 181<=n<=184:
        socket(grade,'Value',1.309);socket(grade,'Saturation',.926)
        corrected.inputs[1].default_value=.918
    if n==19:
        socket(grade,'Saturation',1.042);socket(grade,'Value',.914)
        corrected.inputs[1].default_value=1.021
    if n==18:
        # The man's complexion is seen against bright backlit vapour.
        # Lift middle grey without re-exposing his white shirt or the mist.
        socket(grade,'Value',.982)
        socket(grade,'Saturation',.812)
        corrected.inputs[1].default_value=.893
    diffuse=newnode(t,'ShaderNodeMixRGB',(126,357));diffuse.blend_type='MULTIPLY'
    diffuse.inputs[0].default_value=1.
    diffuse.inputs[2].default_value=(.517,.556,.578,1) if n in (22,7,29) else (.594,.604,.621,1)
    t.links.new(rgb,diffuse.inputs[1])
    t.links.new(diffuse.outputs[0],bs.inputs['Base Color'])
    t.links.new(rgb,bs.inputs['Emission Color'])
    socket(bs,'Emission Strength',a.gain*(.572 if n==9 else .621 if n in (7,35,29) else .732 if a.doctor and n!=28 else .672))
    if n in (24,25):
        socket(bs,'Emission Strength',.541*a.gain)
        diffuse.inputs[2].default_value=(.397,.379,.397,1.)
    if n==13:
        socket(bs,'Emission Strength',.549*a.gain)
        socket(grade,'Value',.944)
        diffuse.inputs[2].default_value=(.513,.493,.484,1)
    if n==19:
        socket(bs,'Emission Strength',.477*a.gain)
        diffuse.inputs[2].default_value=(.478,.458,.417,1.)
    if n==18:
        socket(bs,'Emission Strength',.846*a.gain)
        diffuse.inputs[2].default_value=(.171,.171,.181,1.)
    if 181<=n<=184:
        socket(bs,'Emission Strength',.681*a.gain)
        diffuse.inputs[2].default_value=(.193,.201,.221,1.)
    socket(bs,'Specular IOR Level',.018 if n==18 or 181<=n<=184 else .099 if not a.doctor else .103)
    socket(bs,'Roughness',.524 if n in (7,35,29) else .573)
    # Corneum: shallow pores and pigmentation relief. Bump scale is physical.
    co=newnode(t,'ShaderNodeTexCoord',(-878,-801))
    noise=newnode(t,'ShaderNodeTexNoise',(-636,-779))
    socket(noise,'Scale',1366);socket(noise,'Detail',4.67);socket(noise,'Roughness',.622)
    t.links.new(co.outputs['Object'],noise.inputs[0])
    pores=newnode(t,'ShaderNodeBump',(-376,-594))
    socket(pores,'Strength',.41);socket(pores,'Distance',.000136)
    t.links.new(noise.outputs[0],pores.inputs['Height'])
    bump=newnode(t,'ShaderNodeBump',(-14,-427))
    socket(bump,'Strength',.414 if not a.doctor else .587)
    socket(bump,'Distance',.000581 if n==18 else .00109 if not a.doctor else .00278)
    t.links.new(pores.outputs['Normal'],bump.inputs['Normal']);t.links.new(front,bump.inputs['Height'])
    t.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    age=newnode(t,'ShaderNodeValToRGB',(-99,-125));rr=age.color_ramp
    rr.elements[0].position=.163;rr.elements[0].color=(.316,.316,.316,1)
    rr.elements[1].position=.723;rr.elements[1].color=(.657,.657,.657,1)
    t.links.new(noise.outputs[0],age.inputs[0]);t.links.new(age.outputs[0],bs.inputs['Roughness'])
    return m

def shape_crease(a,v,base):
    # Features are sculpted in the common head frame. They move with the skin,
    # including the lower edge of the lip and the contracting muscles between brows.
    x,y,z=base.T
    x=np.abs(x)
    def line(x0,y0,s1,s2):
        return np.exp(-((x-x0)/s1)**2-((z-y0)/s2)**2)
    d=.00091*line(.0106,.0008,.00425,.0045)-.00097*line(.0132,.0053,.0039,.0063)
    d-=.00083*line(.0028,-.0124,.00194,.00564)
    d+=.000723*line(.0024,-.0356,.0142,.0031)
    d-=.000521*line(.011,-.029,.0094,.0041)
    d+=.000866*line(.022,-.02,.0032,.00433)
    d+=.000581*line(.0086,.0601,.0021,.0109)
    d-=.000652*line(.0145,.0624,.00412,.012)
    d-=.000707*line(.03,.0361,.0142,.00261)
    d+=.000662*line(.0303,.0322,.0132,.00196)
    if a.n==18:
        d+=.00093*line(.029,.085,.028,.004)-.00077*line(.031,.08,.031,.0026)
        d+=.00129*line(.023-.294*z,-.016,.0044,.022)-.00186*line(.026-.346*z,-.019,.0049,.025)
        d+=.00114*line(.035,.026,.015,.0048)-.00211*line(.04,.019,.016,.0086)
        d+=.00153*line(.0073,.065,.0026,.011)
    if a.n==29:
        d+=.00023*line(.013,.047,.008,.009)
    if a.doctor:
        d+=.00179*line(.018-.421*z,-.015,.0034,.021)
        d-=.00101*line(.025-.373*z,-.019,.0049,.021)
        d+=.00106*line(.031,.0296,.0124,.00231)
    scale=cyc(-y,.047,.068)
    v[:,:,1]+=scale*d
    if a.n==29:
        s=cyc(a.age,44,86)[:,None];v[:,:,1]+=s*scale*(.00273*line(.0056,.064,.0022,.009)-.00187*line(.0116,.064,.004,.012))
    if a.n==22:
        u=cyc(a.age,38,79)
        v[:,:,1]+=u[:,None]*scale*(.00214*line(.0089,.063,.00198,.013)-.00326*line(.015,.066,.00341,.012))
        v[:,:,1]+=cyc(a.age,77,86)[:,None]*scale*(.00242*line(.012,.0386-.076,.007,.00445)-.00281*line(.007,.043-.089,.017,.00536))
    return v

def facial_shell(a):
    m=a.old.data
    fs=[];edge={};src=[]
    tri=np.array([tuple(p.vertices) for p in m.polygons[:852]],dtype=np.int32)
    def at(i,j):
        k=tuple(sorted((int(i),int(j))))
        if k not in edge:
            edge[k]=468+len(edge)
            src.append(k)
        return edge[k]
    for i,j,k in tri:
        l,r,b=at(i,j),at(j,k),at(k,i)
        fs.extend([(i,l,b),(l,j,r),(b,r,k),(l,r,b)])
    ids=np.array(src)
    def refine(c):return np.concatenate([c,.5*(c[ids[:,0]]+c[ids[:,1]])],axis=0)
    v=a.xyz.copy()
    from viseme import direct
    direct(a,v)
    from expression import fit_lids
    fit_lids(a,v)
    t=np.concatenate([v,.5*(v[:,ids[:,0]]+v[:,ids[:,1]])],axis=1)
    idx=t.shape[1]
    t=shape_crease(a,t,refine(a.base[:468]))
    a.live=t[:,:468].copy()
    a.midpoint=edge
    a.tess=t
    mid=[0]*len(fs)
    # The ears and cranial vault lie behind this continuous jaw edge.
    ring=[]
    for i,j in zip(EDGE,EDGE[1:]+EDGE[:1]):ring.extend((i,at(i,j)))
    prev=ring
    aux=[];gain=[]
    ref=t[:,ring].copy()
    for j in range(1,8):
        aux.extend(ring);gain.extend([.016 if j>1 else .2]*len(ring))
        u=j/8;w=cos(u*pi/2)**.72
        head=np.stack([ref[:,:,0]*w,ref[:,:,1]*(1-u)**2+.101*sin(u*pi/2),.033+(ref[:,:,2]-.033)*w],axis=2)
        # Rise smoothly from the forehead to the crown. Keep the jaw contour.
        height=cyc(ref[:,:,2],.048,.088)
        crown=np.where(ref[:,:,1]<-.031,height,.0)
        head[:,:,2]+=(.0617*sin(pi*u)+.012*(1.-u)**4)*crown
        if a.doctor:head[:,:,2]-=.0128*sin(pi*u)*crown
        if a.n==26:head[:,:,2]-=.0279*sin(pi*u)*crown
        if a.n in (24,25,26):
            # The chin edge on a profile should flow upwards under the
            # mandible, with the occiput centred behind the ear canal.
            under=cyc(ref[:,:,2],.021,-.045)*cyc(ref[:,:,1],-.005,-.046)
            step=cyc(u,.094,.673)
            head[:,:,2]+=.0494*under*step*cyc(u,1.,.71)
            head[:,:,1]-=.0217*under*cyc(u,.0,.467)*cyc(u,.922,.511)
            head[:,:,0]*=1.-.357*cyc(ref[:,:,2],.004,-.021)*cyc(u,.077,.613)
            head[:,:,1]-=.00335*crown*cyc(u,.36,.0)
        head[:,:,1]-=.067*sin(pi*u)*(1.-u)**1.2*crown
        cur=list(range(t.shape[1],t.shape[1]+len(prev)))
        for k in range(len(prev)):
            h=(k+1)%len(prev)
            fs.append((prev[k],prev[h],cur[h],cur[k]));mid.append(1)
        t=np.concatenate([t,head],1)
        prev=cur
    fs.append(tuple(reversed(prev)));mid.append(1)
    for lo in (TOP+BOTTOM[-2:0:-1],*[q+r[-2:0:-1] for q,r in EYES]):
        # Inner face of the curved lip or lid. The edges are connected to the socket.
        border=[]
        for i,j in zip(lo,lo[1:]+lo[:1]):border.extend((i,at(i,j)))
        lip=lo[0]==78
        prev=border
        for dep in ([.00069,.00284,.00973] if lip else [.00058,.00231,.00454]):
            aux.extend(border);gain.extend([1.]*len(border))
            b=t[:,border].copy()
            b[:,:,1]+=dep
            off=b-b.mean(1,keepdims=True)
            b+=off*(np.array([.003,.0,.157]) if lip else np.array([.048,.0,.155]))
            cur=list(range(t.shape[1],t.shape[1]+len(prev)))
            for k in range(len(prev)):
                h=(k+1)%len(prev);fs.append((prev[k],prev[h],cur[h],cur[k]));mid.append(2 if lip else 3)
            prev=cur
            t=np.concatenate([t,b],axis=1)
        fs.append(tuple(reversed(prev)));mid.append(2 if lip else 3)
    a.aux=np.asarray(aux,dtype=np.int32);a.aux_gain=np.asarray(gain)
    assert len(a.aux)==t.shape[1]-idx
    inside=mat('Mouth • recess','240f15',.735)
    orbit=mat('Lid • warm edge','492021',.533)
    o=surface('Performance • skin',t,fs,[m.materials[0],m.materials[1],inside,orbit],a.skull,mid=mid,level=2 if a.n in (7,29,35,28) else 1)
    a.skin=o
    if a.doctor or a.n in (18,19,24,25,26,181,182,183,184):
        for poly in o.data.polygons[852*4:852*4+72*7+1]:
            poly.material_index=0
    if a.n in (7,35,22,29):
        for poly in o.data.polygons[852*4:852*4+72*5]:
            if np.mean(t[0,list(poly.vertices),2])>.079 or (a.n==35 and poly.index<852*4+72*2):poly.material_index=0
    if a.n==22:
        p=next(n for n in o.data.materials[1].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        socket(p,'Base Color',color('66514e'))
        throat=a.s.objects['Neck'];throat.scale=(.966,1.,.963)
        mt=throat.data.materials[0]
        skin_tree=mt.node_tree;bs=next(n for n in skin_tree.nodes if n.type=='BSDF_PRINCIPLED')
        if bs.inputs['Base Color'].links:skin_tree.links.remove(bs.inputs['Base Color'].links[0])
        socket(bs,'Base Color',color('6a6360'))
    portrait(a,o.data,idx,refine)
    o.modifiers[-1].uv_smooth='PRESERVE_BOUNDARIES'
    o['reconstructed_vertices']=idx
    o['recorded_frames']=len(t)
    print('Shell',len(t),idx,t.shape,len(fs),flush=True)
