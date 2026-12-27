"""Import the CFD as an ordinary material on a native, editable OpenVDB sequence."""
from atmos import *
def advection(tag,origin,thickness=83,light=.756,place=None,shape=(1,1,1),spin=0):
    src=CACHE/'plumes'/tag
    info=jget(src/'flow.json')
    assert len(info['files'])==120
    d=bpy.data.volumes.new('Vortex | '+tag)
    d.filepath=str(src/'fog_0001.vdb')
    d.is_sequence=True;d.frame_start=1;d.frame_duration=120;d.frame_offset=0
    d.sequence_mode='EXTEND'
    d.render.precision='HALF'
    d.render.clipping=.0027
    d.render.step_size=info['h']*.879
    d.display.density=10
    o=obj('Sulphur • CFD',d,V(origin)+V(info['origin']) if place is None else place)
    o.scale=shape;o.rotation_euler[2]=R(spin)
    m=bpy.data.materials.new('Sulphur • density and in-scattering');m.use_nodes=True
    t=m.node_tree;t.nodes.clear()
    output=newnode(t,'ShaderNodeOutputMaterial',(1573,513))
    vol=newnode(t,'ShaderNodeVolumePrincipled',(1284,485))
    socket(vol,'Density Attribute','');socket(vol,'Color Attribute','')
    socket(vol,'Color',color('555b37'));socket(vol,'Anisotropy',.042)
    t.links.new(vol.outputs[0],output.inputs['Volume'])
    data=newnode(t,'ShaderNodeVolumeInfo',(-879,617))
    rho=data.outputs['Density']
    mix=mathop(t,'POWER',rho,2.39 if tag=='sm04' else 1.765 if info['model']==3 else 1.103,(-577,437))
    if info['model']==3:
        tc=newnode(t,'ShaderNodeTexCoord',(-1284,-201))
        q=tc.outputs['Object']
        axis=newnode(t,'ShaderNodeVectorMath',(-1049,-286));axis.operation='ADD'
        t.links.new(q,axis.inputs[0]);u=axis.inputs[1]
        u.default_value=(0,0,0);u.keyframe_insert('default_value',frame=1)
        u.default_value=(-2.151,-.623,.283);u.keyframe_insert('default_value',frame=120)
        rough=variation(t,axis.outputs[0],1.763,4.1,.673,(-804,-322),.282)
        breakup=ramp(t,rough,[(.27,(.02,)*3),(.421,(.132,)*3),(.584,(1.146,)*3),(.652,(1.584,)*3)],(-519,-377))
        mix=mathop(t,'MULTIPLY',mix,breakup,(-331,479))
    if info['model']==5:
        tc=newnode(t,'ShaderNodeTexCoord',(-1297,-204))
        axis=newnode(t,'ShaderNodeVectorMath',(-1065,-251));axis.operation='ADD'
        t.links.new(tc.outputs['Object'],axis.inputs[0]);u=axis.inputs[1]
        u.default_value=(0,0,0);u.keyframe_insert('default_value',frame=1)
        u.default_value=(.116,-.64,-10.482);u.keyframe_insert('default_value',frame=120)
        rough=variation(t,axis.outputs[0],2.811,4.8,.634,(-797,-291),.417)
        breakup=ramp(t,rough,[(.242,(.027,)*3),(.432,(.297,)*3),(.543,(1.286,)*3),(.727,(2.476,)*3)],(-514,-363))
        mix=mathop(t,'MULTIPLY',mix,breakup,(-315,493))
    if info['model']==6:
        socket(vol,'Color',color('738a91'))
        # Keep the fine filaments where the rising cloud breaks apart.
        tc=newnode(t,'ShaderNodeTexCoord',(-1361,-391))
        xyz=newnode(t,'ShaderNodeSeparateXYZ',(-1160,-543))
        q=tc.outputs['Object'];t.links.new(q,xyz.inputs[0])
        rise=newnode(t,'ShaderNodeMapRange',(-944,-611))
        rise.interpolation_type='SMOOTHERSTEP'
        for slot,factor in [('From Min',.119),('From Max',.853),('To Min',.816),('To Max',1.776)]:
            rise.inputs[slot].default_value=factor
        t.links.new(xyz.outputs['Z'],rise.inputs[0])
        axis=newnode(t,'ShaderNodeVectorMath',(-1081,-287));axis.operation='ADD'
        t.links.new(q,axis.inputs[0]);u=axis.inputs[1]
        u.default_value=(0,0,0);u.keyframe_insert('default_value',frame=1)
        u.default_value=(-.321,.112,-1.073);u.keyframe_insert('default_value',frame=120)
        no=variation(t,axis.outputs[0],14.283,4.478,.573,(-703,-322),.392)
        breakup=ramp(t,no,[(.324,(.011,)*3),(.427,(.249,)*3),(.534,(1.139,)*3),(.681,(1.817,)*3)],(-486,-371))
        mix=mathop(t,'POWER',rho,.923,(-577,213))
        mix=mathop(t,'MULTIPLY',mix,breakup,(-325,624))
        mix=mathop(t,'MULTIPLY',mix,rise.outputs[0],(-213,803))
        on=newnode(t,'ShaderNodeValue',(-281,938))
        for f,v in [(1,0),(6,0),(8,.14),(10,.86),(14,1)]:
            on.outputs[0].default_value=v;key(on.outputs[0],f,'default_value')
        mix=mathop(t,'MULTIPLY',mix,on.outputs[0],(-43,685))
    density=mathop(t,'MULTIPLY',mix,thickness,(-171,493))
    t.links.new(density,vol.inputs['Density'])
    lightfield=newnode(t,'ShaderNodeAttribute',(-807,37));lightfield.attribute_name='skylight'
    illum=lightfield.outputs['Fac']
    grades=[(0,'454c1e'),(.087,'696f32'),(.271,'a5b057'),(.611,'d8dc89'),(.879,'fff6b5'),(1.,'fffed6')]
    if info['model']==3:
        grades=[(0,'484d39'),(.217,'686c4b'),(.57,'99a173'),(.791,'c6ce94'),(.917,'dee6af'),(1,'f5ffda')]
    if info['model'] in (4,5):
        grades=[(0,'8b9232'),(.173,'a3ac43'),(.424,'b4c142'),(.69,'c4ce5a'),(.892,'d0d771'),(1,'d5df86')]
    if info['model']==6:
        grades=[(0,'819eaa'),(.305,'8eb0b7'),(.718,'bddce4'),(.924,'d8f7fe'),(1,'f9ffff')]
        o.name='Steam • broken valve'
        m.name='White vapour • under fluorescent lights'
    col=ramp(t,illum,grades,(351,153))
    t.links.new(col,vol.inputs['Emission Color'])
    t.links.new(mathop(t,'MULTIPLY',density,light,(725,109)),vol.inputs['Emission Strength'])
    m.cycles.volume_sampling='DISTANCE'
    d.materials.append(m)
    o['grid']=tag
    return o
