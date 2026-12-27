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
    mix=mathop(t,'POWER',rho,2.39 if tag=='sm04' else 1.103,(-577,437))
    density=mathop(t,'MULTIPLY',mix,thickness,(-171,493))
    t.links.new(density,vol.inputs['Density'])
    lightfield=newnode(t,'ShaderNodeAttribute',(-807,37));lightfield.attribute_name='skylight'
    illum=lightfield.outputs['Fac']
    col=ramp(t,illum,[(0,'454c1e'),(.087,'696f32'),(.271,'a5b057'),(.611,'d8dc89'),(.879,'fff6b5'),(1.,'fffed6')],(351,153))
    t.links.new(col,vol.inputs['Emission Color'])
    t.links.new(mathop(t,'MULTIPLY',density,light,(725,109)),vol.inputs['Emission Strength'])
    m.cycles.volume_sampling='DISTANCE'
    d.materials.append(m)
    o['grid']=tag
    return o
