"""Use the motion of the leg controls and compress knit against the ground."""
from cvplayer import *

def soft_contact():
    # A smooth, monotone normal displacement. At 24 mm above the concrete the
    # garment is completely free. Nothing is projected onto a single plane.
    ng=bpy.data.node_groups.new('Bunched cotton • concrete','GeometryNodeTree')
    for name,kind in [('INPUT','Geometry'),('OUTPUT','Geometry')]:
        ng.interface.new_socket(name=kind,in_out=name,socket_type='NodeSocketGeometry')
    def make(t,x,y):
        ob=ng.nodes.new(t);ob.location=(x,y);return ob
    link=ng.links.new
    geo=make('NodeGroupInput',-884,436)
    sink=make('NodeGroupOutput',625,426)
    lift=make('GeometryNodeSetPosition',384,421)
    position=make('GeometryNodeInputPosition',-970,81)
    split=make('ShaderNodeSeparateXYZ',-783,81)
    channel=make('ShaderNodeCombineXYZ',169,95)
    link(position.outputs[0],split.inputs['Vector'])
    z=split.outputs['Z']
    def op(kind,left,right,x,y):
        ob=make('ShaderNodeMath',x,y);ob.operation=kind
        for j,parameter in enumerate((left,right)):
            if isinstance(parameter,float):ob.inputs[j].default_value=parameter
            else:link(parameter,ob.inputs[j])
        return ob.outputs[0]
    # offset = w²/(4(w-z)) below w/2, with an asymptotic gap to the floor.
    d=op('SUBTRACT',.02621,z,-590,44)
    div=op('MAXIMUM',d,.013,-405,106)
    val=op('DIVIDE',.000169,div,-397,-126)
    h=op('SUBTRACT',.00021,z,-386,-316)
    p=op('ADD',val,h,-186,-122)
    mask=op('LESS_THAN',z,.01321,-186,128)
    v=op('MULTIPLY',mask,p,2,54)
    link(v,channel.inputs['Z'])
    link(geo.outputs['Geometry'],lift.inputs['Geometry'])
    link(channel.outputs['Vector'],lift.inputs['Offset'])
    link(lift.outputs['Geometry'],sink.inputs['Geometry'])
    return ng

def set_pose(s,n,tag):
    src=DATA/f'balance_fit_{tag}.npz'
    d=np.load(src)
    assert d['baseline'][n-31]==s['Plant fit source']
    assert sha(MASTER)==str(d['source'])
    group=soft_contact()
    rig=s.objects['Rig • articulated cloth']
    inv=np.asarray(rig.matrix_world.inverted())
    ix=slice((n-31)*120,(n-30)*120)
    bones=d['bones'][ix];feet=d['feet'][ix]
    for j,c in enumerate('LR'):
        foot=s.objects[c+' • instep']
        assert np.allclose(np.array(foot.parent.matrix_world),np.eye(4))
        keypose(foot,feet[:,j])
        for k,part in enumerate(('Thigh','Shin')):
            b=rig.pose.bones[part+'.'+c]
            keypose(b,np.asarray(b.bone.matrix_local.inverted())@inv@bones[:,j,k])
        coat=s.objects['Cargo trousers • '+c]
        assert np.allclose(np.asarray(coat.matrix_world),np.eye(4))
        mod=coat.modifiers.new('Contact with wet floor','NODES')
        mod.node_group=group
    max_drift=[0.,0.,0.]
    for f in range(120):
        s.frame_set(f+1)
        for j,c in enumerate('LR'):
            thigh=rig.pose.bones['Thigh.'+c]
            shin=rig.pose.bones['Shin.'+c]
            knee=rig.matrix_world@thigh.tail
            f0=s.objects[c+' • instep'].matrix_world
            e=np.array([np.linalg.norm(np.array(knee)-d['knee'][ix][f,j]*.001),
                        np.abs(np.array(f0)-feet[f,j]).max(),
                        (rig.matrix_world@shin.matrix@V((0.,.807,0.))-f0.translation).length])
            max_drift=np.maximum(e,max_drift)
    print('FOOTFALL',n,tag,'drift',max_drift,flush=True)
    assert max(max_drift)<.000009
    s['Footfalls']=sha(src)
    s.frame_set(1)
