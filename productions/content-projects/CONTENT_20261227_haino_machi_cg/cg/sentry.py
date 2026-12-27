"""The sentry in the foreground. Relax his fingers onto two separate surfaces."""
from cvplayer import *
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from anatomy import Q,Skeleton
from dexterity import sculpt,materials
from read_wardrobe import controls

def evaluated(dg,objects):
    points=[];faces=[];start=0
    for ob in objects:
        if ob.type!='MESH' or ob.hide_render:continue
        q=ob.evaluated_get(dg)
        v=np.empty(len(q.data.vertices)*3,dtype=np.float32)
        q.data.vertices.foreach_get('co',v)
        M=np.asarray(q.matrix_world)
        x=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        faces.extend([tuple(start+j for j in p.vertices) for p in q.data.polygons])
        points.append(x);start+=len(x)
    return np.concatenate(points,axis=0),faces

def landing(v,polys,stage):
    # Find the first obstacle below each point of the glove. Then check the
    # whole triangulated skin in case a thin edge falls between two vertices.
    shift=.00032-v[:,2].min()
    for p in v:
        q,_,_,_=stage.ray_cast(V((p[0],p[1],.35)),V((0.,0.,-1.)),.35)
        if q is not None:shift=max(shift,q.z-p[2]+.00038)
    for j in range(21):
        plus=shift+j*.00026
        if not stage.overlap(BVHTree.FromPolygons(v+[0,0,plus],polys)):return plus
    raise ValueError('Unexpected contact with prop')

def glove(w,side,mats):
    for ob in w.children_recursive:
        if ob.type in ('MESH','CURVE'):hide(ob)
    digits=np.asarray([[[o.matrix_basis[:] for o in chain] for chain in controls(w)]],float)
    angles=([[4.6,6.6,6.4],[4.6,6.3,5.2],[3.7,6.3,7.6],[4.8,9.9,8.6],[4.3,2.3,3.6]] if side<0 else
          [[5.2,10.3,4.4],[4.8,9.7,5.8],[4.9,10.1,5.3],[7.8,13.1,8.3],[4.1,3.45,3.7]])
    for f,row in enumerate(angles):
        for b,k in enumerate(row):
            e=Matrix(digits[0,f,b]).to_euler()
            e.x=R(k)
            if f==4 and b==0:e.z-=R((4.38 if side<0 else 6.11)*side)
            if f!=4:e.z*=.643
            digits[0,f,b,:3,:3]=np.array(e.to_matrix())
    v,fs,mid,tags=sculpt(26,side,digits,True)
    x,y,z=v[0].T
    x*=1.098;y*=1.044;z*=1.163
    glove=mesh('Sentry • relaxed fingers '+('R' if side<0 else 'L'),v[0],fs,mats,w,smooth=True,mid=mid)
    subdiv(glove,2)
    attribute=glove.data.attributes.new(name='Road dust',type='FLOAT',domain='POINT')
    attribute.data.foreach_set('value',np.float32(.247+.216*np.sin(x*183+y*46+z*387)))
    group=glove.data.attributes.new(name='Anatomical region',type='FLOAT',domain='POINT')
    group.data.foreach_set('value',np.float32(tags))
    # Curved leather reinforcements, separated at the knuckles.
    grip=mat('Glove • protective shell','1c292e',.511,.096,grain=.586,scale=335,bump=.00027)
    seam=mat('Cord thread','364143',.81,grain=.7,scale=561,bump=.00026)
    rubber=mat('Glove • protective ribbing','152124',.611,.049,grain=.676,scale=443,bump=.00026)
    for i in range(4):
        t=side*((i-1.5)*.0211)
        h=.0234-.00601*(t/.038)**2
        p=(t,-.062+.0047*float(i==3),h)
        box('Glove • articulated knuckle',p,(.0208,.025,.0081),grip,w,.00367,(8.,t*586,-t*117))
        for u in [-.0046,.0,.0046]:
            box('Raised rib',(p[0],p[1]+u,h+.0039+.14*u),(.0129,.00131,.00164),rubber,w,.00059,(8,t*586,-t*117))
        x=t+side*(i-1.073)*.00168
        h2=.0136-.00123*abs(i-1)
        box('Glove • leather finger pad',(x,-.084+float(i==3)*.007,h2),(.0148,.0231,.0057),grip,w,.00268,(13,t*133,t*181))
    for i in (-1,1):
        x=.024*i
        line('Glove • saddle stitch',[(x*.71,.002,.022),(x*.81,-.011,.02363),(x*1.234,-.036,.02148),
              (x*1.336,-.058,.0171)],.00082,seam,w)
    box('Raised back panel',(0,-.032,.02182),(.053,.026,.0084),rubber,w,.0038,(2,0,0))
    for i in [-1,0,1]:
        box('Grip strips',(0.,-.032+.005*i,.02635),(.046,.002,.0025),grip,w,.00092,(2,0,0))
    for i in [-1,1]:
        cyl('Snap fastener',(.023*i,-.032,.0264),.00247,.00182,grip,w,13)
    def band(title,t,rx,rz,b,m):
        steps=47
        sections=[(-b*.5,0.),(-b*.43,.0027),(-b*.32,.0036),(b*.32,.0036),(b*.43,.0027),(b*.5,0.)]
        verts=[((rx+d)*cos(phi),t+k,(rz+d)*sin(phi)) for k,d in sections for phi in angles0(steps)]
        ob=mesh(title,verts,grid(steps,len(sections),True),m,w,smooth=True)
        thick(ob,.0033)
    def angles0(n):return np.arange(n)*pi2/n
    band('Guard • watch band',.013,.0325,.025,.034,rubber)
    band('Guard • velcro cuff',.036,.035,.028,.023,mats[1])
    box('Guard • buckle',(.0,.016,.0284),(.052,.0292,.0082),grip,w,.0037)
    return glove

def reset_sleeve(a,root,side,contact,elbow):
    rig=object.__new__(Skeleton)
    rig.rig=next(q for q in root.children if q.type=='ARMATURE')
    rig.dims={'arm':(.285,.255),'leg':(.402,.405)}
    rig.prev={}
    rig.q={b.name:b.bone.matrix_local.to_quaternion() for b in rig.rig.pose.bones}
    T=root.matrix_world.inverted()
    shoulder=(.371,-1.373,.315) if side>0 else (.407,-.929,.098)
    rig.pose(1,'arm',side,T@V(shoulder),T@V(contact),(0,side,0),T@V(elbow))

def place(a):
    s=a.s;s.frame_set(1)
    root=s.objects['Motion • soldier'];prop=s.objects['Prop • rifle']
    # A closed combat helmet keeps the wind from lifting these fibres.
    for ob in root.children_recursive:
        if ob.name.startswith('Wind strands'):hide(ob)
    dg=bpy.context.evaluated_depsgraph_get()
    stage=BVHTree.FromPolygons(*evaluated(dg,prop.children_recursive))
    mats=materials(a)
    T=root.matrix_world.inverted()
    for j,side in enumerate((-1,1)):
        w=next(q for q in root.children if q.name.startswith('RL'[j]+' • wrist'))
        ob=glove(w,side,mats)
        p=V([(-.115,-1.131,.062),(-.006,-1.526,.105)][j])
        e=[(.164,-.879,.0792),(.236,-1.598,.0679)][j]
        rotation=T.to_quaternion()@Q([(3.36,-.41,-68.71),(6.81,-1.19,-77.96)][j])
        put(w,1,T@p,rotation)
        s.frame_set(1)
        pt,fs=evaluated(dg,[ob])
        p.z+=landing(pt,fs,stage)
        put(w,1,T@p,rotation)
        reset_sleeve(a,root,side,p,e)
        s.frame_set(1)
        def uv(x):
            v=world_to_camera_view(s,s.camera,V(x))
            return [round(405.*v.x,1),round(720.*(1.-v.y),1)]
        v,fs=evaluated(dg,[ob])
        print('FITTED',side,'wrist',np.round(p,4),uv(p),'tip',uv(v[v[:,0].argmin()]),'min z',round(1000*v[:,2].min(),2),flush=True)
    s.frame_set(1)
    press_sleeves(root,dg)

def press_sleeves(root,dg):
    """Bring the soft underside of the uniform flush with the slab.
    The contact shape stays in bind space. Each sleeve remains rigged.
    """
    clothes=[o for o in root.children if o.name.startswith(('Sleeve •','Stitch • arm'))]
    state=[]
    for o in clothes:
        for m in o.modifiers:
            if m.type=='ARMATURE':continue
            state.append((m,m.show_viewport));m.show_viewport=False
    dg.update()
    basis={o:np.array([v.co[:] for v in o.data.vertices]) for o in clothes}
    def evaluate(displacement):
        for o,p in basis.items():
            o.data.vertices.foreach_set('co',np.float32(p+displacement).ravel())
            o.data.update()
        dg.update()
        out={}
        for o,p in basis.items():
            q=o.evaluated_get(dg)
            M=np.array(q.matrix_world)
            assert len(q.data.vertices)==len(p)
            v=np.empty(len(p)*3,np.float32)
            q.data.vertices.foreach_get('co',v)
            out[o]=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        return out
    sample=[evaluate(shift*.0093) for shift in np.eye(3)]
    base=evaluate(0.)
    for m,b in state:m.show_viewport=b
    for ob,p in basis.items():
        co=base[ob]
        jac=np.stack([(r[ob]-co)/.0093 for r in sample],axis=2)
        # Shallow diagonal creases across the sleeve. The seam follows them.
        x,y,z=p.T
        phi=np.arctan2(y,x)
        ripple=.00413*np.cos(z*142.+phi*3.+.7*np.cos(phi*2-4*z))
        ripple+=.00337*np.sin(81.9*z+phi*4.1+.524*np.sin(11.*phi+z*52.))
        ripple+=.00237*np.cos(6.21*phi-39.*z)
        cuff=cyc(z,.487,.389)*cyc(z,.032,.198)
        ripple*=cuff*(.411+.62*np.exp(-((z-.282)/.149)**2))
        move=unitv(np.stack([x,y,z*0],1))*ripple[:,None]
        shift=np.einsum('fij,fj->fi',jac,move)
        target=co+shift
        extra=.00064 if 'Stitch' in ob.name else .0
        target[:,2]=.00039+extra+.0032*np.logaddexp(0.,(target[:,2]-.00039-extra)/.0032)
        # The cuff rests over the grip, clear of its upper face.
        if 'Forearm.L' in ob.vertex_groups:
            lift=cyc(target[:,0],.118,.071)*cyc(target[:,1],-1.408,-1.517)
            target[:,2]+=lift*np.maximum(.0618-target[:,2],0.)
        change=(np.linalg.inv(jac)@(target-co)[:,:,None])[:,:,0]
        ob.shape_key_add(name='Before contact')
        fit=ob.shape_key_add(name='Weight on the concrete')
        fit.data.foreach_set('co',np.float32(p+change).ravel())
        fit.value=1.
    dg.update()
