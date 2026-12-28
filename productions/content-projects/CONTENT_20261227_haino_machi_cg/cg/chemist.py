"""Fit the scientist's skin, neck, eyewear and clothing to his measured posture."""
from cvplayer import *
def shoulder(a,body,amount):
    """Set each sleeve head into the armscye without moving the wrist or elbow."""
    root=body.parent
    rig=next(o for o in root.children if o.type=='ARMATURE')
    a.s.frame_set(1)
    for o in list(root.children):
        if o.hide_render or not o.name.startswith(('Sleeve •','Stitch • arm')):continue
        side=o.vertex_groups[0].name
        b=rig.pose.bones[side]
        m=body.matrix_world.inverted()@rig.matrix_world@b.matrix@b.bone.matrix_local.inverted()
        shift=V((.0095 if side.endswith('.R') else -.0095,.001,-(.0053+(.271 if a.n in (33,34) else .429)*amount)))
        if a.n==28:shift.z+=.0541
        if a.n==30:shift.z+=.0327
        d=np.array(m.to_3x3().inverted()@shift)
        v=o.data.vertices
        value=np.empty(len(v)*3,np.float32)
        v.foreach_get('co',value)
        pos=value.reshape(-1,3)
        z=pos[:,2].copy()
        # Taper the first open ring and bury it in the body.
        pos[:,:2]*=(1.-.471*cyc(z,-.019,-.055))[:,None]
        pos+=d*cyc(z,.189,-.008)[:,None]
        if a.n==28 and side.endswith('.L'):
            pos[:,:2]*=(1.-.446*cyc(z,.294,.394)-.283*cyc(z,.442,.505))[:,None]
        v.foreach_set('co',value)
        o.data.update()

def trim(a,body):
    # Shorten the garment at the neckline. The lapel, front stitching and
    # turned-up collar remain coherent because they share the same deformation.
    amount={28:.0328,30:.029,33:.022,34:.049}[a.n]
    def hem(p):
        x,y,z=p
        weight=ease(z,.283,.562)
        left=1.-ease(abs(x),.080,.205)*.62
        return V((x,y+.0054*left*weight,z-amount*weight*left))
    for o in list(body.children):
        if o.name.startswith(('Neck','Seated collar')):
            hide(o)
            continue
        if o.hide_render or o.type not in ('CURVE','MESH'):continue
        if o.name.startswith(('Respirator','Filter','Mask','Flask')):continue
        if o.data.users>1:o.data=o.data.copy()
        H=o.matrix_basis;inv=H.inverted()
        if o.type=='MESH':
            if o.data.shape_keys:continue
            co=np.empty(len(o.data.vertices)*3,np.float32)
            o.data.vertices.foreach_get('co',co)
            p=co.reshape(-1,3)@np.array(H)[:3,:3].T+np.array(H)[:3,3]
            if o.name.startswith(('Stockinette','Wool front')):
                p[:,2]-=.0171*cyc(p[:,2],.477,.555)
            left=1.-cyc(np.abs(p[:,0]),.08,.205)*.62
            adjust=left*cyc(p[:,2],.283,.562)
            p[:,2]-=amount*adjust
            p[:,1]+=.0054*adjust
            out=p@np.array(inv)[:3,:3].T+np.array(inv)[:3,3]
            o.data.vertices.foreach_set('co',np.float32(out).ravel())
        else:
            for s in o.data.splines:
                for p in s.points:
                    q=inv@hem(H@p.co.xyz)
                    p.co=(q.x,q.y,q.z,p.co.w)
                for p in s.bezier_points:
                    h=inv@hem(H@p.co)
                    p.co=h
    shoulder(a,body,amount)
    return amount

def sternum(a,body,amount):
    top=[]
    for f in a.age:
        a.s.frame_set(int(f))
        top.append(np.array(a.head.matrix_basis)@a.data['trans'][f-1])
    a.s.frame_set(1)
    top=np.array(top)
    # Under-jaw soft tissue and the adams apple. The skin rolls under the
    # knitted edge while the head sinks; never an open end at the chin.
    t=np.linspace(0.,1.,47)[None,:,None]
    u=np.arange(115)[None,None,:]*pi2/115
    tr=np.arctan2(-top[:,0,1],top[:,1,1])[:,None,None]
    phase=u+tr*cyc(t,.26,.923)
    cs=np.cos(phase); sn=np.sin(phase)
    blend=cyc(t,.097,.962)
    offset=top[:,:3,3][:,None,None,:]
    lo=.468-amount*.986
    if a.n in (33,34):lo-=.031
    X=offset[:,:,:,0]*blend
    Y=-.039+(offset[:,:,:,1]-.002+.039)*blend
    if a.n==34:Y-=.025*cyc(t,.213,.558)
    if a.n==33:Y+=.015*cyc(t,.21,.763)
    Z=lo+t*(offset[:,:,:,2]+.018-lo)
    # Ridges flex with the direction of his gaze.
    narrow=cyc(t,.184,.637)
    width=.06-.012*narrow+.0063*cyc(t,.757,1.)
    depth=.061-.006*narrow+.0057*cyc(t,.77,.981)
    if a.n in (33,34):
        width+=.0079*cyc(t,.74,.49)+.0063*cyc(t,.56,.864)
        depth+=.0134*cyc(t,.83,.38)+.0061*cyc(t,.57,.872)
        width+=.0066*cyc(t,.496,.216)
        if a.n==33:
            width+=.0034;depth+=.0046
            Y-=.0089*cyc(t,.077,.436)
    sinew=.00463*np.exp(-((np.abs(sn)-(.233+.595*t))/.13)**2)+.00245*np.cos(9*u+t*2.61)
    bump=.00252*np.sin(7*phase+.474)*np.cos(3*phase-.726*t)
    wrinkle=.00198*np.cos(39*t+1.632*np.sin(3.*phase)+1.196*np.cos(2*u))*cyc(t,.22,.452)
    relief=np.sin(pi*t)**1.26*(sinew+bump+wrinkle)
    base=np.stack([X+(width+relief)*sn,Y-(depth+relief)*cs,Z+.00171*np.sin(7*phase)*np.sin(t*pi)],axis=-1)
    if a.n in (28,34):
        # Register the top of the moving neck inside the mandible in head
        # space. Without this taper the outer ring might enter the far cheek
        # as the head droops towards the end of the last line.
        upper=transform(np.linalg.inv(top),base.reshape(a.N,-1,3))
        x,y,z=upper.transpose(2,0,1)
        radius=np.hypot(x,y-.006)
        ant=cyc(.006-y,-.012,.017)
        jaw=cyc(z,-.112,-.070)
        edge=.0604 if a.n==34 else .0624
        ease_width=.00379
        amount0=ease_width*np.logaddexp(0.,(radius-edge)/ease_width)
        factor=1.-ant*jaw*amount0/np.maximum(.00001,radius)
        upper[:,:,0]*=factor
        upper[:,:,1]=.006+(upper[:,:,1]-.006)*factor
        base=transform(top,upper).reshape(base.shape)
    pigment='6d5744' if a.n==30 else '745f42' if a.n==28 else '625844'
    if a.n in (33,34):pigment='79664c'
    sk=mat('Age • neck',pigment,.686,.0,.114*a.gain,grain=.196,scale=218,bump=.000622)
    socket(next(x for x in sk.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),'Specular IOR Level',.172)
    t0=sk.node_tree
    bs=next(y for y in t0.nodes if y.type=='BSDF_PRINCIPLED')
    src=bs.inputs['Base Color'].links[0].from_socket
    arg=newnode(t0,'ShaderNodeAttribute',(-595,863));arg.attribute_name='Submental shadow'
    combine=newnode(t0,'ShaderNodeMixRGB',(-181,662));combine.blend_type='MULTIPLY'
    combine.inputs[0].default_value=1.
    t0.links.new(src,combine.inputs[1]);t0.links.new(arg.outputs['Fac'],combine.inputs[2])
    if a.n in (33,34):
        tex=newnode(t0,'ShaderNodeTexCoord',(-1187,1193))
        note=newnode(t0,'ShaderNodeTexNoise',(-958,1263));socket(note,'Scale',119.1)
        socket(note,'Roughness',.581);socket(note,'Detail',4.7)
        t0.links.new(tex.outputs['Object'],note.inputs['Vector'])
        mul=newnode(t0,'ShaderNodeMixRGB',(-409,1062));mul.blend_type='MULTIPLY'
        mul.inputs[0].default_value=.571
        t0.links.new(src,mul.inputs[1]);t0.links.new(note.outputs[0],mul.inputs[2])
        t0.links.new(mul.outputs[0],combine.inputs[1])
    t0.links.new(combine.outputs[0],bs.inputs['Base Color'])
    t0.links.new(combine.outputs[0],bs.inputs['Emission Color'])
    neck=surface('Neck • sternomastoid',base,grid(115,47,True),sk,body,level=1,step=3)
    v=neck.data.attributes.new(name='Submental shadow',type='FLOAT',domain='POINT')
    shade=(.893+.087*np.sin(u*8))*cyc(t,1.,.539)+.153
    if a.n in (33,34):
        # Shadows from the jaw cross the softer folds under the chin.
        shade+=.119*cyc(t,.74,.404)
        shade*=1.+.087*np.sin(10.1*u+3.19*t)+.064*np.cos(51.*t-3.71*np.cos(u*2.))
    v.data.foreach_set('value',np.float32(shade.ravel()))

def specs(a):
    frame=next(h for h in a.skull.children if h.name.startswith('Goggles'))
    for p in frame.children_recursive:
        if p.name.startswith('Rear seal'):
            if p.type=='CURVE':p.data.bevel_depth*=.761
        elif p.name.startswith('Shield rim'):
            if p.type=='CURVE':p.data.bevel_depth*=.769
            edge=p.active_material
            bs=next(g for g in edge.node_tree.nodes if g.type=='BSDF_PRINCIPLED')
            socket(bs,'Base Color',color('819394' if a.n!=28 else '667475'))
            socket(bs,'Metallic',.126)
            socket(bs,'Roughness',.208)
        elif p.name.startswith('Wraparound lens'):
            bs=next(g for g in p.active_material.node_tree.nodes if g.type=='BSDF_PRINCIPLED')
            socket(bs,'Alpha',.125 if a.n==28 else .183)
            socket(bs,'Base Color',color('c5ccce'))
            socket(bs,'Roughness',.153)
    # The shield is moulded. The earpiece catches light around the hinge.
    mount=mat('Polished temple • hinge','aec3c6',.234,.574)
    rubber=mat('Shield strap • worn','262a27',.653,grain=.342,scale=674,bump=.000616)
    smoke=mat('Acetal • translucent grey','87938c',.23,.09,alpha=.492)
    for s in (-1,1):
        hinge=ball('Shield hinge',(s*.0567,-.014,.020),
               (.0106,.00372,.0061),smoke,frame,n=27,k=12)
        cyl('Hinge rivet',(s*.0681,-.008,.0071),.00364,.0047,mount,frame,n=22,rot=(79.,0.,s*47.),bev=.00053)
        ps=[]
        for r in np.linspace(0.,1.,33):
            p=V((s*.073,.0,.0064))
            q=V((s*.0792,.088,.0191))
            c=p.lerp(q,r)
            c.x+=.00681*sin(pi*r)*s
            c.z+=.00351*cos(r*4.38)
            for edge in (-1.,-.72,.72,1.):ps.append((c.x,c.y,c.z+edge*.00761))
        g=mesh('Goggles • fabric band',ps,grid(4,33),rubber,frame,smooth=True)
        subdiv(g,1);thick(g,.0016)
        box('Clip over the band',(s*.0769,.012,.013),(.009,.013,.018),smoke,frame,.0022,rot=(0,0,17*-s))
    if a.n==28:
        # Reflected sliver of the luminous desk travels over the acetate.
        rays=mat('Moving glint • visor','f0ffdc',.137,.01,glow=.62*a.gain,alpha=.318)
        bs=next(h for h in rays.node_tree.nodes if h.type=='BSDF_PRINCIPLED')
        t=a.silver['highlight']
        h=np.exp(-.5*(np.subtract.outer(a.age,a.age)/1.476)**2)
        falloff=h/h.sum(1,keepdims=True)@t
        for f,value in enumerate(falloff,1):
            p=bs.inputs['Alpha'];p.default_value=.012+min(.433,value*1.7);key(p,f,'default_value')
            p=bs.inputs['Emission Strength'];p.default_value=a.gain*(.19+min(.643,value*2.72));key(p,f,'default_value')
        for slope in (-1,1):
            curve=[]
            for x in np.linspace(.013,.061,24):
                curve.append((x*slope,-.0231+.014*(x/.071)**2,.0191-.026*(x/.053)**5*.0933))
            line('Acrylic • reflected edge',curve,.00126,rays,frame,bz=False)

def outfit(a):
    from crownhair import brush
    body=a.head.parent
    brush(a)
    amount=trim(a,body)
    from lapels import tailor
    tailor(a,body)
    if a.n==28:a.s.objects['Rubber gauntlet.001'].scale.z*=.811
    sternum(a,body,amount)
    specs(a)
    if a.n in (28,30):
        from counterlight import lit
        lit(a,body)
        from canvas_sleeves import bend_fabric
        bend_fabric(a,body)
    if a.n in (33,34):
        from restcoat import cuffs
        cuffs(a,body)
        from last_breath import settle
        settle(a,body)
