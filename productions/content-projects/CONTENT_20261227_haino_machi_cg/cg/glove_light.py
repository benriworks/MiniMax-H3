"""Narrow the spill of the door lamp as the raised glove crosses it."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from counterlight import principal

def drape(m):
    from neckline import readco,writeco
    region=np.empty(len(m.data.vertices),np.float32)
    m.data.attributes['Anatomical region'].data.foreach_get('value',region)
    cuff=np.flatnonzero(region==6).reshape(-1,36)
    assert len(cuff)==12
    t=np.arange(36)[None,:,None]*(2.*pi/36.)
    u=np.arange(len(cuff))[:,None,None]
    d=u+.78*np.sin(2.*t+.34*u)+.32*np.cos(t-.31*u)
    wave=.282*np.exp(-((d-6.11)/.798)**2)-.23*np.exp(-((d-7.31)/.801)**2)
    wave+=.251*np.exp(-((d-8.67)/.892)**2)-.173*np.exp(-((d-10.21)/1.)**2)
    ripple=wave*cyc(u,2.,4.)*cyc(u,12.,10.)
    # As the hand enters, the index finger is tucked. The middle phalanges
    # of all four fingers round over before the index reaches the switch.
    palm=np.flatnonzero(region==5).reshape(-1,36)
    assert len(palm)==14
    station=np.arange(14)[:,None,None]
    c=station+.621*np.sin(t*2.+.31*station)+.311*np.sin(t*.99-.29*station)
    reflex=.172*np.exp(-((c-1.47)/.631)**2)-.146*np.exp(-((c-2.74)/.691)**2)
    reflex+=.133*np.exp(-((c-3.926)/.784)**2)-.074*np.exp(-((c-5.05)/.822)**2)
    digits=[np.flatnonzero(region==j).reshape(-1,12) for j in range(4)]
    a=np.arange(38)[:,None]
    for f,verts in enumerate([m.data.vertices,*[k.data for k in m.data.shape_keys.key_blocks]]):
        v=readco(verts)
        p=v[cuff]
        v[cuff]+=(p-p.mean(1,keepdims=True))*ripple
        palm0=v[palm]
        v[palm]+=(palm0-palm0.mean(1,keepdims=True))*reflex*cyc(station,-.3,1.68)*cyc(station,6.4,4.37)
        close=ease(f,46.,60.)*ease(f,79.,66.)
        for j,ii in enumerate(digits):
            q=v[ii]
            if j==0:
                # Parallel transport the rings along a flexing centreline to
                # protect the inside of the second knuckle from self overlap.
                w=v[ii]
                p=w.mean(1,keepdims=True)
                angle=.941*close*cyc(a,4.,29.)
                da=.5*(angle[1:]+angle[:-1])
                shift=np.diff(p,axis=0)
                dy=shift[:,:,1]
                dz=shift[:,:,2]
                mid=p.copy()
                mid[1:,:,1]=p[0,:,1]+np.cumsum(dy*np.cos(da)-dz*np.sin(da),axis=0)
                mid[1:,:,2]=p[0,:,2]+np.cumsum(dy*np.sin(da)+dz*np.cos(da),axis=0)
                y=w[:,:,1]-p[:,:,1]
                z=w[:,:,2]-p[:,:,2]
                q[:,:,1]=mid[:,:,1]+y*np.cos(angle)-z*np.sin(angle)
                q[:,:,2]=mid[:,:,2]+z*np.cos(angle)+y*np.sin(angle)
            else:
                pivot=q[12].mean(0)
                y=q[:,:,1]-pivot[1]
                z=q[:,:,2]-pivot[2]
                r=[.276+.026*close,.232+.028*close,.179][j-1]*cyc(a,8.,16.)
                q[:,:,1]=pivot[1]+y*np.cos(r)-z*np.sin(r)
                q[:,:,2]=pivot[2]+y*np.sin(r)+z*np.cos(r)
                # Cushion of the curled finger catches the panel light.
                q[:,:,1]-=.0047*cyc(a,2.,15.)*cyc(a,34.,19.)
                q[:,:,2]-=.0049*cyc(a,7.,17.)*cyc(a,33.,20.)
            v[ii]=q
        writeco(verts,v)
    m.data.update()

def diffuse_pad(s,m,bs):
    # A broad green bounce from the luminous panel fades at the dorsal
    # knuckles. The switch edge stays legible as the index finger extends.
    attr=m.data.attributes.new('Panel return','FLOAT','POINT')
    region=np.empty(len(m.data.vertices),np.float32)
    m.data.attributes['Anatomical region'].data.foreach_get('value',region)
    w=np.zeros_like(region)
    for i in range(5):
        fingers=np.flatnonzero(region==i).reshape(-1,12)
        h=np.arange(len(fingers))[:,None]
        w[fingers]=(.314 if i==0 else .193 if i==4 else 1.)*cyc(h,3. if i else 11.,14. if i else 31.)
    attr.data.foreach_set('value',w)
    tree=m.active_material.node_tree
    loc=newnode(tree,'ShaderNodeAttribute',(-1647,-994))
    loc.attribute_name=attr.name
    normal=newnode(tree,'ShaderNodeNewGeometry',(-1656,-1455))
    dot=newnode(tree,'ShaderNodeVectorMath',(-1323,-1351))
    dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=(-.058,-.694,-.716)
    tree.links.new(normal.outputs['Normal'],dot.inputs[0])
    ramp=newnode(tree,'ShaderNodeMapRange',(-1097,-1347))
    ramp.interpolation_type='SMOOTHSTEP'
    ramp.inputs[1].default_value=.271
    ramp.inputs[2].default_value=.921
    tree.links.new(dot.outputs['Value'],ramp.inputs[0])
    lumen=newnode(tree,'ShaderNodeMath',(-806,-1064))
    lumen.operation='MULTIPLY'
    tree.links.new(loc.outputs['Fac'],lumen.inputs[0])
    tree.links.new(ramp.outputs[0],lumen.inputs[1])
    gain=newnode(tree,'ShaderNodeMath',(-515,-1043))
    gain.operation='MULTIPLY'
    tree.links.new(lumen.outputs[0],gain.inputs[0])
    strength=gain.inputs[1]
    socket(bs,'Emission Color',color('dcfc9a'))
    tree.links.new(gain.outputs[0],bs.inputs['Emission Strength'])
    print('Glove exposure',s.view_settings.exposure,flush=True)
    for f,a in [(1,.012),(46,.02),(54,.081),(60,.38),(65,.765),(68,1.05),(74,.991),
                (84,.941),(89,.964),(97,.886),(109,.822),(120,.61)]:
        strength.default_value=a*2.**(-s.view_settings.exposure)
        strength.keyframe_insert(data_path='default_value',frame=f)

def light(tag):
    path=BUILD/'lens6'/'28.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    s.frame_set(1)
    m=s.objects['Gauntlet • continuous']
    bs=principal(m.active_material)
    lamp=s.objects['Cool line on glove'].data
    assert not lamp.animation_data
    drape(m)
    diffuse_pad(s,m,bs)
    power=lamp.energy
    s.frame_set(75)
    # Position the glow on the floor-facing side of the hand. The
    # instrument panel lights the distal fingers just before contact.
    glove=bpy.data.collections.new('Display light on the fingers')
    glove.objects.link(m)
    local=s.objects['Push switch']
    mat=local.matrix_world
    scale=mat.to_scale().x
    target=mat.translation
    world=s.objects['Fresnel strip'].matrix_world.translation
    Set.scene=s;Set.N=120;Set.group=s.collection;Set.shot=28
    with group('Light from the instrument'):
        pads=area('Halo • approaching fingers',target+V((-.108,-.093,.019))*scale,
          target+V((-.096,-.034,.146))*scale,'fcffa1',2.371,.493)
        pads.light_linking.receiver_collection=glove
        pads.data.shape='RECTANGLE'
        pads.data.size_y=.146
    print('Scale',scale,'Switch',target,'Lamp',pads.location,'Pair',world,flush=True)
    for f,v in [(1,.17),(52,.83),(59,8.38),(63,17.39),(69,28.93),(79,22.304),
                (88,18.134),(99,21.63),(108,25.618),(120,18.817)]:
        pads.data.energy=v*(.876+1.717*ease(f,53.,61.)*ease(f,81.,73.))
        pads.data.keyframe_insert(data_path='energy',frame=f)
    socket(bs,'Metallic',.019)
    # An overhead flag reduces the highlight when the glove comes closest.
    for f,g in [(1,1.),(47,1.),(54,.759),(58,.079),(61,.009),
                (64,.019),(68,.048),(72,.302),(76,.657),(81,.919),
                (91,.836),(101,.894),(111,.789),(120,.648)]:
        lamp.energy=g*power
        lamp.keyframe_insert(data_path='energy',frame=f)
        for name,d,lo in [('Coat Weight',.049,.008),('Specular IOR Level',.073,.014),
                          ('Coat Roughness',.319,.358),('Roughness',.381,.406)]:
            inlet=bs.inputs[name]
            inlet.default_value=d*g+lo*(1.-g)
            inlet.keyframe_insert(data_path='default_value',frame=f)
    s['version']=tag
    s['lighting_source']=sha(path)
    configure(s,1080,54,'cpu')
    save(s,BUILD/tag/'28.blend')
if __name__=='__main__':light(sys.argv[-1])
