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
            verts.append((x0,y0,max(.0073+.0037*sin(t*11+2*u),z0)))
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
            v.co=(x*size,y*size,z-.031*ease(z,.051,.193)+.0035*sin(4*t-17*z)*w)
        v=o.data.vertices
        for ring,r in [(16,.0023),(15,.00121)]:
            pts=[]
            for q in v[ring*42:(ring+1)*42]:
                x,y,z=q.co
                pts.append((x*1.016,y*1.016,z))
            line('Rolled latex',pts,r,m,o,bz=False,loop=True)
    # Indirect cool light glances off the fingers, exposing their curves.
    o=area('Reflection • pump cabinet',(.204,-.604,.821),(.112,-.227,.271),'a4c6d8',.977,.391,parent=body.parent)
    o.visible_camera=False
