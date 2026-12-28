"""The moment Nagi loses composure. A new C22 take, with the phone solve intact."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *

def channel(name):
    m=bpy.data.materials[name]
    return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def read_uv(m,guide):
    count=len(m.data.vertices)
    co=np.zeros((count,2),'f')
    co[:468]=guide['face']
    for ix,(a,b,c) in enumerate(jget(SOURCE/'faces.json')['faces']):
        for midpoint,i,j in zip(m.data.polygons[4*ix+3].vertices,(a,b,c),(b,c,a)):
            co[midpoint]=(co[i]+co[j])*.5
    idx=int(m['reconstructed_vertices'])
    assert (co[:idx]>0.).all() and (co[:idx]<1.).all()
    for poly in m.data.polygons[3408:]:
        for k in poly.vertices:
            if k>=idx and co[k,0]==0.:
                ids=[j for j in poly.vertices if co[j,0]>0.]
                if ids:co[k]=co[ids].mean(0)
    layer=m.data.uv_layers.new(name='Strain in the skin')
    indices=np.empty(len(m.data.loops),np.int32)
    m.data.loops.foreach_get('vertex_index',indices)
    layer.data.foreach_set('uv',co[indices].astype('f').ravel())
    return layer,idx

def image(path):
    tex=bpy.data.images.load(str(path),check_existing=True)
    tex.colorspace_settings.name='Non-Color'
    tex.pack()
    return tex
def regrade(tree,pin,gain,xy,opacity=1.):
    shade=newnode(tree,'ShaderNodeMixRGB',xy)
    shade.blend_type='MULTIPLY'
    shade.inputs[0].default_value=opacity
    if pin.is_linked:tree.links.new(pin.links[0].from_socket,shade.inputs[1])
    else:shade.inputs[1].default_value=pin.default_value[:]
    if isinstance(gain,tuple):shade.inputs[2].default_value=(*gain[:3],1.)
    else:tree.links.new(gain,shade.inputs[2])
    tree.links.new(shade.outputs[0],pin)
    return shade
def pressure(s,guide,folder,amount=1.,contrast=.96):
    m=s.objects['Performance • skin']
    layer,idx=read_uv(m,guide)
    sub=m.modifiers['Silhouette']
    sub.levels=sub.render_levels=3
    tex=bpy.data.textures.new('Gathering the brow and chin',type='IMAGE')
    tex.image=image(folder/'press.png');tex.extension='EXTEND'
    group=m.vertex_groups.new(name='Brow and chin')
    group.add(list(range(idx)),1.,'REPLACE')
    deform=m.modifiers.new('Holding back the tears','DISPLACE')
    deform.texture=tex;deform.texture_coords='UV';deform.uv_layer=layer.name
    deform.mid_level=.5
    deform.vertex_group=group.name
    for f,v in [(1,.04),(22,.068),(34,.24),(50,.627),(64,.735),(75,.912),(92,.961),(99,1.),(113,1.),(120,.982)]:
        deform.strength=.00438*v*amount;key(deform,f,'strength')
    m['max_compression_mm']=2.19*amount
    bs=channel(m.material_slots[0].name)
    tree=bs.id_data
    uv=newnode(tree,'ShaderNodeUVMap',(-2646,-1926))
    uv.uv_map=layer.name
    values=[]
    for i,name in enumerate(['First words','The realisation','Look down']):
        tx=newnode(tree,'ShaderNodeTexImage',(-2396,-1370-i*425))
        tx.image=image(folder/f'pigment{i}.png');tx.label=name;tx.extension='EXTEND'
        tree.links.new(uv.outputs[0],tx.inputs[0])
        values.append(tx.outputs[0])
    prior=values[0]
    for j,schedule in enumerate([[(1,0.),(25,.013),(39,.315),(54,.821),(74,1.),(120,1.)],
                            [(1,0.),(100,0.),(105,.161),(109,.592),(116,1.),(120,1.)]]):
        mixup=newnode(tree,'ShaderNodeMixRGB',(-1805+254*j,-1476-256*j))
        tree.links.new(prior,mixup.inputs[1]);tree.links.new(values[j+1],mixup.inputs[2])
        for f,w in schedule:
            mixup.inputs[0].default_value=w;key(mixup.inputs[0],f,'default_value')
        prior=mixup.outputs[0]
    strength=newnode(tree,'ShaderNodeVectorMath',(-1217,-1474))
    strength.operation='SCALE';strength.inputs['Scale'].default_value=2.
    tree.links.new(prior,strength.inputs[0])
    for i,name in enumerate(('Base Color','Emission Color')):
        regrade(tree,bs.inputs[name],strength.outputs[0],(412,787-437*i),contrast)
    # Deepening creases in the lower cheeks. Keep the eyes and teeth independent.
    for i in range(4):
        enamel=channel('Enamel • '+str(i))
        gain=(.603,.512,.441,.339)[i]
        for j,name in enumerate(('Base Color','Emission Color')):
            regrade(enamel.id_data,enamel.inputs[name],(gain,gain*.883,gain*.833),(89,-425*j))
        socket(enamel,'Roughness',.519)
    for side in 'RL':
        brow=s.objects['Supercilium • '+side]
        for q,shape in enumerate(brow.data.shape_keys.key_blocks):
            points=np.empty((len(shape.data),3),'f')
            shape.data.foreach_get('co',points.ravel())
            t=2*q+1;u=cyc(t,22,84)
            inner=cyc(abs(points[:,0]),.038,.014)
            points[:,0]*=1.-.068*u*inner
            points[:,2]+=(.00317*inner-.00072)*u
            points[:,1]-=.00156*inner*u
            shape.data.foreach_set('co',points.ravel())
    # Expose the irregular ends of individual locks and the eyebrow scar.
    for j in range(42):
        o=s.objects[f'Fringe • {j+1:02d}']
        arr=np.empty((len(o.data.vertices),3),'f')
        o.data.vertices.foreach_get('co',arr.ravel())
        v=arr.reshape(128,21,2,3)
        t=np.linspace(0.,1.,21)[None,:,None]**2
        r=cyc(abs(j-20.6),16.,10.)
        dx=(.00332*sin(j*1.643)+.0044*cos(j*.63)+.0018)
        v[:,:,:,0]+=t*(dx+.00281*np.sin(t*2.516+j*.87))*r
        v[:,:,:,2]+=r*t*(.00364+.00386*sin(j*2.118)+.00295*sin(j*.81+1.114))
        o.data.vertices.foreach_set('co',arr.ravel())
    print('Brow and chin',amount,'pigment response',contrast,flush=True)

def beads(s):
    for n,col,glow,alpha in [('Tear • meniscus','abb8c9',.376,.301),('Tear • body','879499',.442,.419),
              ('Reflection in the drop','f4f9ff',3.496,.894),('Tear • refraction edge','242136',.0,.57)]:
        p=channel(n)
        for pin in ('Base Color','Emission Color'):socket(p,pin,color(col))
        socket(p,'Emission Strength',glow);socket(p,'Alpha',alpha)
    for ob in s.objects:
        if ob.name.startswith(('Tear • rim','Rounded tear','Lower window','Thin catchlight')):
            q=1.71 if ob.name.startswith(('Lower window','Thin catchlight')) else 1.317
            ob.delta_scale=(q,q,q)
            ob.delta_location.y=-.000457
        if not ob.name.startswith(('Track • edge light','Track of moisture')):continue
        g=1.621 if ob.name.startswith('Track •') else 1.371
        for shape in ob.data.shape_keys.key_blocks:
            xyz=np.empty((len(shape.data),3),'f')
            shape.data.foreach_get('co',xyz.ravel())
            p=xyz.reshape(46,-1,3)
            x=p.mean(1,keepdims=True)
            p[:]=x+(p-x)*g
            p[:,:,1]-=.00042*np.sin(pi*np.linspace(.012,.904,46))[:,None]
            shape.data.foreach_set('co',p.ravel())

def gather(s,guide):
    field=guide['shape'];grain=guide['gain']
    for j,label in enumerate('RL'):
        cloth=s.objects['Sleeve • '+label]
        pos=np.empty((123,76,3),'f')
        cloth.data.vertices.foreach_get('co',pos.ravel())
        ring=np.arange(123)[:,None]
        t=np.arange(76)[None,:]*pi2/76.
        x,y,z=pos.transpose(2,0,1)
        rad=np.sqrt(x*x+y*y)
        # Diagonal tension from elbow to shoulder and puckering over the
        # flexor group. Taper the adjustment at both the cuff and the yoke.
        bias=cyc(ring,22.,31.)*cyc(ring,96.,86.)
        scale=(.00796*field[j]-.00121*grain[j]*bias)
        for a,b,lift,w,off in [(33.6,7.6,.00421,1.91,.823),(41.,-4.2,.00395,1.273,1.89),(49.7,6.3,.00531,1.831,.496),
                               (71.,-6.242,.004525,1.711,.386),(81.24,4.7,.00273,1.276,1.056)]:
            cam=t+2.591*j+off
            m0=(ring-a-b*np.cos(cam)-.831*np.sin(3.6*cam))/w
            scale+=bias*lift*(.479+.474*np.sin(cam-.62))*(.79*np.exp(-((m0-1.331)/1.311)**2)-np.exp(-(m0**2)))
        r=1.+np.clip(scale,-.008,.007)/np.maximum(.011,rad)
        pos[:,:,:2]*=r[:,:,None]
        cloth.data.vertices.foreach_set('co',pos.ravel())
        cloth.modifiers['Relax at the knee'].offset=.00333
        cloth.data.update()
    yarn=channel('Indigo • woven jersey')
    tree=yarn.id_data
    # Lodged grey lint and graphite dye. Bands stay in the yarn as elbows turn.
    loc=newnode(tree,'ShaderNodeTexCoord',(-2011,-2125))
    nib=newnode(tree,'ShaderNodeTexNoise',(-1767,-2029))
    tree.links.new(loc.outputs['Generated'],nib.inputs['Vector'])
    socket(nib,'Scale',78.31);socket(nib,'Detail',3.08);socket(nib,'Roughness',.637)
    grey=newnode(tree,'ShaderNodeValToRGB',(-1448,-2018))
    tree.links.new(nib.outputs[0],grey.inputs[0])
    k=grey.color_ramp.elements
    k[0].position=.242;k[0].color=(.546,.564,.553,1.)
    k[1].position=.751;k[1].color=(1.546,1.528,1.431,1.)
    regrade(tree,yarn.inputs['Base Color'],grey.outputs[0],(124,-1283),.758)
    socket(yarn,'Sheen Weight',.019)
    socket(yarn,'Roughness',.792)
    socket(yarn,'Emission Strength',.00891)
    for n,c in [('Temperature • fingertips',(1.014,.961,.93)),('Brushed cotton • warm grey',(.789,.824,.918)),
                ('Quilted canvas • frayed',(1.296,1.36,1.394)),('Quilted canvas • bias tape',(1.458,1.473,1.538)),
                ('Quilted canvas • inner fold',(1.296,1.296,1.39)),('Fine rib knit',(.883,.848,.831))]:
        h=channel(n)
        regrade(h.id_data,h.inputs['Base Color'],c,(119,-984))
    # Keep the key and edge, trim the frontal fill so the knit casts a shadow.
    for name,g in [('From the doorway',1.23),('Narrow • hands',1.794),('Open door • lower frame',.439),
                   ('Reflection on fingers',1.14),('Edge light',1.527),('Overhead bounce',1.257),
                   ('Cloth • left edge',.696),('Crown',.785),('Shelf light',.73)]:
        ob=s.objects[name]
        assert not ob.data.animation_data or not ob.data.animation_data.action,name
        ob.data.energy*=g
    cam=s.camera
    cam.data.dof.aperture_fstop=5.59

def cushion(v,space,tags,faces):
    from dexterity import offset_surface,device_boxes
    # Spread the pressure over nearby pads and the webbing. Subdivision
    # rounds the inside of the curve on the edge of the handset, so leave
    # a little more space for the cage than for the final skin surface.
    p=transform(space,v)
    table=[set() for _ in tags]
    for a,b in zip(faces.ravel(),np.roll(faces,1,axis=1).ravel()):
        table[a].add(b);table[b].add(a)
    dim=max(map(len,table))
    nbr=np.array([sorted(v)+[k]*(dim-len(v)) for k,v in enumerate(table)])
    for _ in range(2):
        wanted=np.zeros_like(p)
        for centre,box in device_boxes(22):
            delta=p-centre
            d=np.abs(delta)-box
            r=norm(np.maximum(.0,d))
            i,j=np.where((r<.002169)&(np.max(d,axis=-1)<.002169))
            if not len(i):continue
            gradient=unitv(np.maximum(d[i,j],.0))
            missing=r[i,j]<1.e-8
            gradient[missing]=np.eye(3)[d[i,j][missing].argmax(1)]
            length=np.where(missing,d[i,j].max(1),r[i,j])
            x=gradient*np.sign(delta[i,j])*(.002182-length)[:,None]
            k=norm(wanted[i,j])<norm(x)
            wanted[i[k],j[k]]=x[k]
        mask=np.flatnonzero((norm(wanted)>.000007).any(0))
        if not len(mask):break
        for j in range(3):mask=np.unique(np.r_[mask,nbr[mask].ravel()])
        soft=wanted.copy()
        for n in range(6):
            soft[:,mask]=.264*wanted[:,mask]+.736*soft[:,nbr[mask]].mean(2)
        p+=soft*.971
    xy,_=offset_surface(transform(np.linalg.inv(space),p),space,22,tags,staged=True)
    return xy,norm(xy-v)

def lean(s,token,diffuse=False):
    from dexterity import offset_surface
    folder=CACHE/'cast'
    fit=np.load(folder/f'strain_{token}.npz')
    assert str(fit['source'])==sha(folder/'cradle_pivot2.npz')
    assert str(fit['prior'])==sha(BUILD/'stay7'/'22.blend')
    h=np.load(folder/'cradle_pivot2.npz')
    for j,side in enumerate('RL'):
        obj=s.objects['Hand • '+side]
        ns=len(obj.data.vertices)
        tags=np.empty(ns,'f')
        obj.data.attributes['Anatomical region'].data.foreach_get('value',tags)
        tags=np.rint(tags).astype(int)
        space=np.linalg.inv(h['pose'][:,0])@h['pose'][:,1+j]
        prev,_=offset_surface(h[side],space,22,tags,staged=True)
        if diffuse:
            faces=np.load(folder/'controls_22_vfx14.npz')[side+'faces']
            v,dev=cushion(fit['skin'][:,j],space,tags,faces)
        else:
            v,dev=offset_surface(fit['skin'][:,j],space,22,tags,staged=True)
        data=obj.data.shape_keys.key_blocks
        assert len(data)==120 and v.shape==(120,ns,3)
        xyz=np.empty_like(v,dtype='f')
        for q,k in enumerate(data):
            k.data.foreach_get('co',xyz[q].ravel())
        if np.max(np.abs(prev-xyz))>1.e-6:raise ValueError(('Different basis',np.max(np.abs(prev-xyz))))
        v=np.float32(v)
        obj.data.vertices.foreach_set('co',v[0].ravel())
        for q,k in enumerate(data):k.data.foreach_set('co',v[q].ravel())
        obj.data.update()
        print('Reshape',side,'tactile adjustment',np.round(np.percentile(dev*1000.,[95,99.5,100.]),3),flush=True)
    s['hand_trajectory']=sha(folder/f'strain_{token}.npz')

def make(tag,sample,morph_level=1.,pigment=.96,grip=None):
    base=BUILD/'stay7'/'22.blend'
    folder=ACTOR/'sculpt'/sample
    checksum=jget(folder/'calibration.json')
    assert checksum['shot']==sha(base)
    for name,code in checksum['outputs'].items():assert sha(folder/name)==code
    guide=np.load(folder/'darts.npz')
    bpy.ops.wm.open_mainfile(filepath=str(base),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    s.frame_set(1);Set.N=120;Set.shot=22;Set.group=s.collection
    pressure(s,guide,folder,float(morph_level),float(pigment))
    beads(s)
    gather(s,guide)
    if tag!="press1":
        from shelter_light import glaze
        glaze(s)
    if grip:lean(s,grip,tag not in ('press4','press5'))
    if grip and grip.startswith('flow'):
        from shelter_finish import execute
        execute(s)
        if tag not in ('press5','press6'):
            from half_light import adjust
            adjust(s)
            if tag not in ("press7","press8"):
                from half_light import underlap
                underlap(s)
    s.frame_set(1)
    s['version']=tag
    s['pressure_reference']=sha(folder/'calibration.json')
    configure(s,1080,54,'cpu')
    save(s,BUILD/tag/'22.blend')
if __name__=='__main__':make(*sys.argv[sys.argv.index('--')+1:])
