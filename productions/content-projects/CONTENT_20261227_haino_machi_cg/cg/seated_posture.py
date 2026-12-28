"""The scientist sitting against the panel, matching both camera angles."""
from cotton_light import *

def pivot(p,q,turn,rise):
    v=q-p
    qz=v.z+rise
    d=Matrix.Rotation(np.radians(turn),3,'Z')@V((v.x,v.y,0.))
    d.normalize()
    d*=np.sqrt(v.length_squared-qz*qz)
    d.z=qz
    return p+d,v.rotation_difference(d).to_matrix().to_4x4()

def raised_knee(s,n,phase,angle=22.31,swing=21.43,rise=.0264):
    # The legs have an independent eight-control rig. The ankle remains at
    # the same height, both segments retain their lengths. The sole bears
    # weight on the same heel, including the last frame of the other camera.
    root=s.objects['Motion • doctor']
    rig=next(o for o in root.children if o.type=='ARMATURE')
    thigh,shin=[rig.pose.bones[k+'.R'] for k in ('Thigh','Shin')]
    instep=s.objects['R • instep']
    s.frame_set(1)
    pose=[o.matrix.copy() for o in (thigh,shin)]
    shoe=instep.matrix_basis.copy()
    hip=thigh.head.copy();knee=thigh.tail.copy();foot=shoe.translation.copy()
    s.frame_set(s.frame_end)
    assert np.allclose(np.array(pose),np.stack([o.matrix for o in (thigh,shin)]),atol=1.e-5)
    assert np.allclose(shoe,instep.matrix_basis,atol=1.e-5)
    s.frame_set(1)
    k,A=pivot(hip,knee,angle,rise)
    p,B=pivot(knee,foot,swing,-rise)
    p+=k-knee
    A.translation=hip-A@hip
    B.translation=k-B@knee
    C=Matrix.Rotation(np.radians(swing),4,'Z')
    C.translation=p-C@foot
    for bone,T,m in zip([thigh,shin],[A,B],pose):
        frame=bone.bone.matrix_local.inverted()@T@m
        keypose(bone,np.tile(np.array(frame),(s.frame_end,1,1)))
    keypose(instep,np.tile(np.array(C@shoe),(s.frame_end,1,1)))
    # The tread remains planted. The flexible binding around the calf
    # gradually takes up the small pitch difference above the ankle.
    from oil_stains import move
    D=np.array((C@shoe).inverted()@B@shoe)
    def bend(a):
        h=norm(a)[:,None]
        return a+cyc(h,.058,.199)*(a@D[:3,:3].T+D[:3,3]-a)
    for o in list(instep.children):
        if o.name.startswith(('Rolled rubber','Top binding')):move(o,bend)
    s.frame_set(1)
    print('STANCE',n,[np.round(x,4) for x in (hip,knee,k,foot,p)],flush=True)
    # Draw the front of the garment with the redirected thigh. Reduce
    # displacement at the outside seam, where the right hand anchors it.
    def lift(co):
        x,y,z=co.T
        t=cyc(-y,.099,.338)*cyc(z,.342,.209)
        t*=cyc(x,-.222,-.091)
        rot=np.array(A)
        delta=co@rot[:3,:3].T+rot[:3,3]-co
        result=co+t[:,None]*(delta*[.941,.632,.958])
        result[:,2]=np.maximum(.00463,result[:,2])
        return result
    keys=['Coat • resting front','Braid • turned edge','Seam • over the knee','Folded side pocket',
          'Top of pocket','Pocket seam','Backstitch']
    for name in keys:
        o=s.objects[name]
        assert np.allclose(np.eye(4),o.matrix_basis,atol=1.e-5)
        shape(o,lift)
    buttons=[o for o in root.children if o.name.startswith('Button loop • column')]
    tracks={o:[] for o in buttons}
    for f in range(1,s.frame_end+1):
        s.frame_set(f)
        for o in buttons:tracks[o].append(np.asarray(o.matrix_basis))
    for o in buttons:
        ary=np.stack(tracks[o])
        d=ary[:,:3,3]
        # Reorient each fastener using a local differential of the warp.
        eps=.00011
        b=unitv(lift(d+eps*ary[:,:3,1])-lift(d-eps*ary[:,:3,1]))
        a=unitv(lift(d+eps*ary[:,:3,0])-lift(d-eps*ary[:,:3,0]))
        c=unitv(np.cross(a,b))
        ary[:,:3,0]=np.cross(b,c);ary[:,:3,1]=b;ary[:,:3,2]=c;ary[:,:3,3]=lift(d)
        keypose(o,ary)
    s.frame_set(1)


def weight(s,n,phase):
    # The toe of the far boot faces up and the near heel rolls toward
    # the camera. Preserve the measured contact with the concrete.
    from switch_probe import samples
    from mathutils import Matrix
    dg=bpy.context.evaluated_depsgraph_get()
    for k,angle,axis,tilt in [('L',-16.4,(-.888,-.468,.0),22.8),('R',-23.61,(-.601,.795,.0),1.04)]:
        instep=s.objects[k+' • instep']
        pivot=s.objects['Leather • ease at ankle '+k]
        root=pivot.parent.parent
        assert root.name=='Motion • doctor'
        child2parent=instep.matrix_basis.copy()
        rot=Matrix.Rotation(np.radians(tilt),4,V(axis).normalized())@Matrix.Rotation(np.radians(angle),4,'Z')
        rot.translation=child2parent.translation-rot@child2parent.translation
        child2parent=child2parent.inverted()@rot@child2parent
        pivot.matrix_basis=child2parent@pivot.matrix_basis
        dg.update()
        pts=np.concatenate([samples(o,dg,Matrix.Identity(4)) for o in pivot.children_recursive if o.type=='MESH' and not o.hide_render])
        dz=.86-float(np.min(pts[:,2]))
        pivot.location+=instep.matrix_world.inverted().to_3x3()@V((0.,0.,dz*.001))
        print('SOLE',n,k,len(pts),round(dz,3),flush=True)
        assert abs(dz)<10.5
    # Preserve the points where the fingers make contact. The raised back
    # of the hand is a little rounder under the reflection from the map.
    glove=s.objects['Hand • black latex R']
    M=np.asarray(glove.parent.matrix_basis)
    z=M[2,:3]
    def support(p):
        v=p@M[:3,:3].T+M[:3,3]
        y=v[:,1];h=v[:,2]
        d=cyc(y,-.286,-.221)*cyc(y,-.089,-.176)
        q=cyc(h,.002,.034)*d
        q*=.0094+.0054*cyc(h,.016,.043)+.00659*cyc(y,-.16,-.20)
        p+=q[:,None]*z
        return p
    shape(glove,support)
    # Avoid a circular highlight at the wrist. Follow the angle of the
    # glove onto the wider cuff, with finer, asymmetric folds.
    def latex(p):
        x,y,z=p.T
        t=cyc(z,.004,.051)*cyc(z,.175,.108)
        a=np.arctan2(x,y)
        scale=1.+(.048*np.sin(119.*z+1.169*np.cos(a*3.-z*14.3))+.033*np.sin(180.*z+3.*a))*t
        x*=scale;y*=scale
        return p
    shape(s.objects['Rubber gauntlet'],latex)
    adjust('Protective latex',(1.054,1.023,.986),spec=.245,sheen=.031,coat=.201)
    adjust('Charcoal roll neck',(.714,.748,.732),.91,.195,sheen=.084)
    adjust('Raised wool loop',(.661,.759,.733),.894,.188,sheen=.091)
    adjust('Slacks • silt',(.857,.829,.882),.804,.213,sheen=.029)
    # Add fine abrasion to the floor reflections and make the folded
    # bottom edge of the coat sit more heavily on the damp floor.
    b=channel('Oily floor')
    t=b.id_data
    co=newnode(t,'ShaderNodeNewGeometry',(-1884,4619)).outputs['Position']
    noise=variation(t,co,73.6,5.9,.697,(-1532,4562),.511)
    f=ramp(t,noise,[(.227,(.274,)*3),(.416,(.528,)*3),(.526,(1.132,)*3),(.581,(1.589,)*3),
                    (.717,(.638,)*3)],(-1212,4547))
    regrade(t,b.inputs['Base Color'],f,(-937,4558),.816)
    bump=newnode(t,'ShaderNodeBump',(-469,4784))
    socket(bump,'Distance',.00176);socket(bump,'Strength',.319)
    if b.inputs['Normal'].is_linked:t.links.new(b.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    t.links.new(noise,bump.inputs['Height'])
    t.links.new(bump.outputs[0],b.inputs['Normal'])
    for key in ['Coat • loose back vent','Coat • far hip']:
        o=s.objects[key]
        if o.active_material:
            m=material(o)
            adjust(m.name,(.548,.49,.483),spec=.207)
    dim(s,[('Skim on fingertips',2.334)])
    if n==33:
        s.camera.data.sensor_height/=1.042
        s.camera.data.shift_x-=.0121
        s.camera.data.dof.aperture_fstop=2.297
        dim(s,[('Skim on fingertips',2.431),('Pale hatch on gloves',.781),('Hair at the lower edge',1.064),
            ('Stray light across the back',.734),('Shadows on the concrete',1.091),('Rim on Nagi',.723)])
        adjust('Oily floor',(1.073,1.104,1.081),.508,.284,coat=.154)
        bounce(s,'Empty room under the map',(-1.27,.083,.687),(-1.85,-.243,.132),
               'd2f1ee',5.619,.542,[s.objects['Cotton • bent sleeve R'],glove,s.objects['Coat • resting front']],.601,.331)
    else:
        bounce(s,'Ceiling line on wrist',(-1.992,-.432,.473),(-2.136,-.233,.049),
               'c0dcee',1.172,.182,[glove,s.objects['Rubber gauntlet']],.534,.673)
        dim(s,[('Fading band on sleeve',1.162)])
