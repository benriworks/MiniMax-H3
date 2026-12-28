"""One continuous coat front from the shoulder to the seated actor's supporting hand."""
from cvplayer import *
def refit(a,body):
    root=body.parent
    a.s.frame_set(1)
    origin=a.s.objects['Coat • forepart']
    x=np.array([v.co[:] for v in origin.data.vertices]).reshape(66,26,3)
    for o in root.children:
        if o.name.split('.')[0] in ('Hem over thighs','Seam over leg','Pressing • bottom edge','Under folded lapel'):
            hide(o)
    for o in body.children:
        if o in (origin,) or o.name.split('.')[0] in ('Front stitch','Front edge','Stitched edges'):
            hide(o)
        if o.name.startswith(('Bakelite button','Button','Eyelet')) and o.location.z<.255:hide(o)
    m=bpy.data.materials['Stained lab coat']
    thread=bpy.data.materials['Seam • washed ecru']
    bones=[]
    for f in a.age:
        a.s.frame_set(int(f));bones.append(np.array(body.matrix_basis))
    a.s.frame_set(1)
    Q=np.array(bones)
    source=transform(Q,x.reshape(1,-1,3)).reshape(len(bones),66,26,3)
    # Form a new front around the lateral profile of the trousers. The hem on
    # the floor is stationary, the shoulders sink as he breathes out.
    split=34
    edge=source[:,split:split+1]
    u=np.linspace(0.,1.,26)[None,None,:]
    v=np.linspace(0.,1.,65)[None,:,None]
    bend=.124+.056*np.cos(u*1.95)
    p=.208+.016*np.sin(np.pi*v)+.006*np.sin(7.*u+2.*v)
    X=-p+.108*(1.-u)**2*cyc(v,.556,.175)+.031*cyc(v,.78,.99)
    X+=.0062*np.cos(17.*u+14*v)+.00437*np.sin(8.08*u-14.65*v)*np.cos(6.*v)
    X-=.0081*np.exp(-((u-.11-.066*np.sin(3.*v))/.08)**2)
    Y=-.15-.164*v**1.73+(bend+.063+.072*v)*u**1.57
    Y+=.00864*np.sin(3*v+13*u)+.0035*np.cos(v*9-u)
    Y-=.043*np.sin(np.pi*v)*cyc(u,.53,.067)
    Z=.346-.293*v-.053*v**4-.048*u**3*cyc(v,.911,.741)
    Z+=.012*np.sin(v*18.42+7.07*u)*np.sin(pi*v)+.0047*np.cos(17*u+4.*v)
    Z=np.maximum(Z,.0093+.00361*np.sin(19.6*u+1.42))
    # Wrap the material outwards before it turns down over the thigh.
    X=np.minimum(X,-.206+.036*cyc(Z,.091,.034)+.133*cyc(Z,.19,.27)+.00297*np.cos(u*15+v*12))
    # Turn the floor-level hem inwards where his palm pins the coat down.
    pad=cyc(Z,.084,.034)*cyc(Y,-.107,-.176)*cyc(Y,-.271,-.205)
    X+=pad*(.051+.0027*np.cos(u*14.5))
    Z-=.00124*pad
    base=np.stack((X,Y,Z),-1)
    w=cyc(v,.0,.325)[...,None]
    free=edge+(source[:,split:split+1]-source[:,split+1:split+2])*(v*34)[...,None]
    p=free*(1.-w)+base*w
    p=np.concatenate((p[:,::-1],source[:,split+1:]),axis=1)
    o=surface('Coat • resting front',p,grid(26,p.shape[1]),m,root,level=1,step=5)
    thick(o,.00321)
    trace('Braid • turned edge',p[:,:,0],.00206,m,root,level=0)
    trace('Seam • over the knee',p[:,:,1],.000785,thread,root,level=0)
    line('Broken hem',p[0,0],.00249,m,root,bz=False)
    # A palm-sized rust smear sits in the weave by the open buttons.
    # Carry its weight on the vertices so it moves with the cloth.
    wear=o.data.attributes.new(name='Rust and grit',type='FLOAT',domain='POINT')
    j,u=np.meshgrid(np.arange(p.shape[1]),np.arange(26),indexing='ij')
    fleck=.773*np.exp(-((j-63.2)/7.56)**2-((u-6.91)/3.21)**2)
    fleck+=.891*np.exp(-((j-41.17)/6.12)**2-((u-5.14)/4.36)**2)
    fleck+=.417*np.exp(-((j-16.12)/12.47)**2-((u-7.51)/4.68)**2)
    fleck+=.77*np.exp(-((j-72.48)/5.12)**2-((u-8.41)/2.92)**2)
    wear.data.foreach_set('value',np.float32(fleck).ravel())
    t=m.node_tree
    pbr=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
    att=newnode(t,'ShaderNodeAttribute',(-1450,1865));att.attribute_name='Rust and grit'
    cloth=newnode(t,'ShaderNodeTexCoord',(-1490,1578))
    grain=newnode(t,'ShaderNodeTexNoise',(-1230,1580))
    for name,value in [('Scale',59.21),('Roughness',.691),('Detail',8.),('Distortion',.177)]:socket(grain,name,value)
    t.links.new(cloth.outputs['Object'],grain.inputs['Vector'])
    out=newnode(t,'ShaderNodeMapRange',(-881,1600))
    out.clamp=True
    socket(out,'From Min',.284);socket(out,'From Max',.613);socket(out,'To Max',1.782)
    t.links.new(grain.outputs[0],out.inputs['Value'])
    amount=newnode(t,'ShaderNodeMath',(-631,1648));amount.operation='MULTIPLY';amount.use_clamp=True
    t.links.new(att.outputs['Fac'],amount.inputs[0]);t.links.new(out.outputs[0],amount.inputs[1])
    flake=newnode(t,'ShaderNodeMixRGB',(-322,1393));flake.blend_type='MULTIPLY';flake.inputs[2].default_value=color('79472c')
    t.links.new(amount.outputs[0],flake.inputs[0])
    t.links.new(pbr.inputs['Base Color'].links[0].from_socket,flake.inputs[1])
    t.links.new(flake.outputs[0],pbr.inputs['Base Color'])
    # A fine seam on the opposite lapel.
    second=a.s.objects.get('Front edge.001')
    if second:
        second.hide_render=False
        second.hide_set(False)
    for j in [45,59,75]:
        # Each button is carried by the instantaneous tangent and normal.
        q=p[:,j,3];q0=unitv(p[:,j,4]-p[:,j,2]);q1=unitv(p[:,j+1,3]-p[:,j-1,3])
        axis=unitv(np.cross(q1,q0));axis*=np.sign(np.sum(axis*[1.,1.,.2],axis=1))[:,None]*-1.;row=unitv(np.cross(axis,q1))
        M=np.tile(np.eye(4),(len(q),1,1));M[:,:3,0]=q1;M[:,:3,1]=row;M[:,:3,2]=axis;M[:,:3,3]=q+.0039*axis
        bn=empty('Coat • worn button',parent=root);keypose(bn,M)
        cyl('Yellowed horn',(0,0,0),.0096,.004,thread,bn,24,bev=.0011)
        cyl('Shallow recess',(0,0,.0017),.0074,.002,m,bn,24,bev=.0007)
        for a0 in (-1,1):
            cyl('Slot',(.0021*a0,0,.0028),.00113,.0004,'3c3933',bn,10)
    # The far coat flap along the camera-right thigh hangs on its outer seam.
    verts=[]
    for j in range(35):
        t=j/34
        for i in range(26):
            u=i/25
            d=.045+.341*t+.035*u+.0026*cos(t*8+u*12)
            x0=.149+.377*d+.051*sin(u*pi)+.008*cos(13*u+7*t)
            y0=-d+.163*u+.0041*sin(11*u-4*t)
            z0=.163+.139*d-.261*u+.007*sin(13.7*u+8*t)
            verts.append((x0,y0,max(.0096+.0037*sin(t*11+2*u),z0)))
    o=mesh('Coat • far hip',verts,grid(26,35),m,root,smooth=True)
    subdiv(o,1);thick(o,.0041)


def cuffs(a,body):
    m=bpy.data.materials['Protective latex']
    bs=next(p for p in m.node_tree.nodes if p.type=='BSDF_PRINCIPLED')
    socket(bs,'Base Color',color('121a21'));socket(bs,'Roughness',.328)
    socket(bs,'Coat Weight',.199);socket(bs,'Coat Roughness',.231)
    socket(bs,'Specular IOR Level',.196)
    # A slim, rolled edge finishes the gauntlet. Reduce the long bell so
    # that the soft cuff is visible between it and the crook of the elbow.
    for o in list(body.parent.children):
        if not o.name.startswith('Rubber gauntlet'):continue
        for v in o.data.vertices:
            x,y,z=v.co
            t=atan2(y,x)
            w=ease(z,.031,.072)
            size=1.-.158*w+.047*cos(4.1*t+43*z)*w+.036*sin(141*z+sin(t*2.))*w
            v.co=(x*size,y*size,z-.056*ease(z,.02,.193)+.0027*sin(4*t-17*z)*w)
        v=o.data.vertices
        for ring,r in [(16,.0023),(15,.00121)]:
            pts=[]
            for q in v[ring*42:(ring+1)*42]:
                x,y,z=q.co
                pts.append((x*1.016,y*1.016,z))
            line('Rolled latex',pts,r,m,o,bz=False,loop=True)
    # Indirect cool light glances off the fingers, exposing their curves.
    o=area('Reflection • pump cabinet',(.204,-.604,.821),(.112,-.227,.271),'b5cfdb',1.977,.391,parent=body.parent)
    o.visible_camera=False
