"""Finish the skin under the strap and nest the buckle on the moving cheek."""
from cvplayer import *
from hall_wash import adjust,channel,regrade,dim,bounce,set_value
from atmos import blend,variation,ramp

def edge(s,n,level):
    skin=s.objects['Performance • skin']
    face=skin.parent
    # The face in the original is in deep shade and the old texture
    # includes a light fringe where the reference respirator met the skin.
    p=np.empty((len(skin.data.vertices),3),'f')
    skin.data.vertices.foreach_get('co',p.ravel())
    x,y,z=p.T
    temple=cyc(x,.048,.069)*cyc(y,-.057,-.021)*cyc(z,.0,.024)*cyc(z,.13,.084)
    hairline=cyc(z,.056,.098)*cyc(y,-.028,-.061)
    bridge=cyc(-y,.076,.089)*cyc(abs(x),.023,.009)*cyc(z,.048,.032)*cyc(z,-.007,.006)
    w=np.stack([temple,bridge,hairline],-1)
    attr=skin.data.attributes.new('Shade of wet hair','FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',np.float32(w.ravel()))
    for mat0 in list(skin.data.materials)[:2]:
        b=channel(mat0.name);t=b.id_data
        a=newnode(t,'ShaderNodeAttribute',(-2877,-6172));a.attribute_name='Shade of wet hair'
        q=newnode(t,'ShaderNodeSeparateXYZ',(-2639,-6159));t.links.new(a.outputs['Vector'],q.inputs[0])
        temple,ridge,root=q.outputs
        for j,name in enumerate(('Base Color','Emission Color')):
            prev=b.inputs[name]
            src=prev.links[0].from_socket if prev.is_linked else tuple(prev.default_value[:3])
            g=blend(t,src,(.17,.177,.133),temple,(-2376,-5853-387*j),'MULTIPLY')
            h=blend(t,g,('8b5f49' if j==0 else '794b39'),ridge,(-2016,-5853-387*j))
            u=blend(t,h,(.64,.61,.54),root,(-1733,-5853-387*j),'MULTIPLY')
            t.links.new(u,prev)
    # Follow the contour in front of her ear, retaining wisps under the band.
    rng=np.random.default_rng(5412)
    N=478;K=21
    def rand():return rng.standard_normal((N,1))
    u=np.linspace(0.,1.,K)[None]
    loose=rng.uniform(.0,1.,(N,1))
    phase=rng.normal(0.,2.483,(N,1))
    y=-.0444+.034*loose+.0051*np.sin(2.714*u+phase)+.0134*u+.00171*rand()
    z=.1035-.106*u+.00413*np.sin(3.74*u+phase)+.00964*rand()*u
    x=.0587+.00628*loose+.01641*np.sin(2.197*u)+.002187*np.sin(3.13*u+phase)+.00164*rand()-.0027*u**2
    s0=unitv(np.stack([x,y,z],2)-np.array([0.,.013,.04]))
    g=np.stack([x,y,z],-1)
    lateral=unitv(np.cross(s0,np.gradient(g,axis=1)))
    spread=rng.uniform(.000084,.00033,(N,1))*(1.-.986*u**1.94)
    spread[::17]*=2.08
    v=np.stack([g-lateral*spread[:,:,None],g+lateral*spread[:,:,None]],2)
    ix=np.arange(N*K*2).reshape(N,K,2)
    fs=np.stack([ix[:,:-1,0],ix[:,:-1,1],ix[:,1:,1],ix[:,1:,0]],-1).reshape(-1,4)
    inks=[mat('Wisps • '+c,c,.583,.081,luster=.012) for c in ['07090b','0e1415','161a1d','292e32']]
    obj=mesh('Temple locks • scattered ends',v.reshape(-1,3),fs,inks,face,smooth=True,
              mid=np.repeat(rng.choice(4,N,p=[.264,.526,.147,.063]),K-1))
    obj.visible_shadow=False

def plate(s,n,level):
    m=s.objects['Close-fitting shell']
    pivot=V(m['Mould landmarks'][12:15])
    axis=V((.731,-.682,0.)).normalized()
    transform=Matrix.Translation(pivot)@Matrix.Rotation(R(-25.17),4,axis)@Matrix.Translation(-pivot)
    s.frame_set(1)
    for ob in m.children:
        if not ob.name.startswith(('Slotted clasp','Latch •','High edge','Behind the slot','Buckle socket')):continue
        if ob.location.x<.001:continue
        ob.matrix_local=transform@ob.matrix_local
    for name,g,glow in [('Latch • dark nickel',(1.47,1.37,1.281),.72),
                          ('Latch • graphite edge',(.713,.746,.743),.193),
                          ('Latch • shaved edge',(.729,.746,.765),.249)]:
        b=adjust(name,g,.527,.231,glow)
        set_value(b,'Metallic',.183)
        if 'dark nickel' in name:set_value(b,'Emission Color',color('43535b'))
    bs=channel('The worn seal • nitrile')
    regrade(bs.id_data,bs.inputs['Base Color'],(1.184,1.052,.947),(-39,6715))
    set_value(bs,'Specular IOR Level',.087);set_value(bs,'Roughness',.734)
    set_value(bs,'Metallic',.071)
    b=channel('Clip • satiny edge')
    set_value(b,'Metallic',.717);set_value(b,'Emission Strength',.248)
    b=channel('Cartridge • graphite')
    set_value(b,'Metallic',.237);set_value(b,'Emission Strength',.753)
    for label in ['Hood • pull back','Rolled hood seam']:
        ob=s.objects.get(label)
        if not ob:continue
        for points in [ob.data.vertices]+([k.data for k in ob.data.shape_keys.key_blocks] if ob.data.shape_keys else []):
            v=np.empty((len(points),3),'f')
            points.foreach_get('co',v.ravel())
            if label.startswith('Rolled'):
                a=v.reshape(-1,8,3)
                a[:]=a.mean(axis=1,keepdims=True)*.461+.539*a
            v[:,0]-=.0084*cyc(v[:,0],.014,.13)
            points.foreach_set('co',v.ravel())
        ob.data.update()
    adjust('Hood seam',(.414,.439,.53),.831,.096,.003,.011)
    if n==32:
        dim(s,[('The corridor behind the raised hood',.467),('Top of the damp sleeve',.81),
               ('A warm edge on the ear',.714),('Grey light in the eye sockets',.847)])
        L=s.objects['A pulse on the cheek']
        for f,e in [(1,112.1),(2,0.),(120,0.)]:
            L.data.energy=e;key(L.data,f,'energy')
        # The shadow under the shoulders is broken by a soft blue reflection.
        bounce(s,'A thin fill behind the wrist',(-.254,-1.195,.468),(-.188,-.361,.71),'79b6c3',4.869,.361,(4,7,8),.478,.527)
    else:
        dim(s,[('Skylight on the far fabric',.824),('Sole • worn edges',.817),('The flash on wet shoes',.686)])
        adjust('Ankle • wet',(.643,.669,.594),.756,.136,.002)
    s.frame_set(1)
