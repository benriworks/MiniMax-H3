"""Build a second view of an animated head from the original character sheet.

The film shaders are designed for one lens and one set of lights. A freely
movable portrait camera needs unoccluded colour on the other cheek as well.
The front-on character reference and the same registered landmarks supply it.
No painting or pixel edits of the reference file.
"""
from cvplayer import *
from ocular import mixrgb,arithmetic,shades

def layout(geom,record):
    tri=np.asarray(record['faces'])
    assert len(tri)==852
    src={}
    for i,j,k in tri:
        for a,b in ((i,j),(j,k),(k,i)):
            src.setdefault(tuple(sorted((int(a),int(b)))),468+len(src))
    n=len(src)+468
    def interp(v):
        h=np.array(list(src.keys()))
        return np.concatenate([v,.5*(v[h[:,0]]+v[h[:,1]])])
    def chain(points):
        a=[]
        for i,j in zip(points,points[1:]+points[:1]):
            a.extend((i,src[tuple(sorted((i,j)))]))
        return a
    ring=chain(EDGE)
    aux=ring*7
    for a,b in [(TOP,BOTTOM),*EYES]:
        aux+=chain(a+b[-2:0:-1])*3
    assert n+len(aux)==len(geom.vertices) and len(ring)==72
    assert geom.polygons[0].vertices[1]==src[tuple(sorted(tri[0,:2]))]
    return interp,n,ring,aux

def read_co(data):
    v=np.empty(len(data)*3,np.float32)
    data.foreach_get('co',v)
    return v.reshape(-1,3)
def put_co(data,v):
    assert np.isfinite(v).all()
    data.foreach_set('co',np.ascontiguousarray(v,dtype='f').ravel())

def taper(g,idx,ring,older,phase=4):
    # Pull the submental arc back above the neck instead of carrying the
    # entire length of the jaw around the base of the occipital bone.
    def reshape(v):
        ref=v[ring,:]
        x,y,z=ref.T
        cheek=cyc(z,.032,-.036)*cyc(y,.019,-.033)
        under=cyc(z,.019,-.043)
        for j in range(1,8):
            t=j/8.
            a=v[idx+72*(j-1):idx+72*j,:]
            a[:,2]+=(.0375 if older else .036)*cheek*cyc(t,.0,.493)*cyc(t,1.086,.484)
            a[:,1]-=.0104*cheek*cyc(t,.0,.459)*cyc(t,.91,.462)
            a[:,0]*=1.-.169*under*cyc(t,.015,.566)
            if older and phase>=4:
                neck=cyc(t,.017,.384)*cyc(t,.898,.391)*cyc(z,.018,-.045)
                a[:,2]-=(.0097 if phase>=6 else .0128)*neck
                a[:,0]*=1.+.182*neck
                a[:,1]+=(.0069 if phase>=6 else .0093)*neck
        return v
    for key in g.shape_keys.key_blocks:put_co(key.data,reshape(read_co(key.data)))
    put_co(g.vertices,read_co(g.shape_keys.key_blocks[0].data))
    g.update()

def change(s,n,phase):
    older=n in (28,30,33,34)
    role='doctor' if older else 'nagi'
    record=jget(SOURCE/'faces.json')
    entry=record[role]
    p=MEDIA/entry['file']
    assert sha(p)==entry['sha']
    skin=s.objects['Performance • skin']
    g=skin.data
    interp,k,ring,aux=layout(g,record)
    taper(g,k,ring,older,phase)
    base=read_co(g.vertices)
    for pol in g.polygons[852*4:852*4+72*7+1]:pol.material_index=0
    uv=np.array(entry['pts'])[:468,:2]/np.array([entry['width'],entry['height']])
    uv[:,1]=1.-uv[:,1]
    q=interp(uv)
    uv=np.concatenate([q,q[aux]])
    assert len(uv)==len(g.vertices)
    loop=np.empty(len(g.loops),dtype=np.int32)
    g.loops.foreach_get('vertex_index',loop)
    layer=g.uv_layers.new(name='Original cast portrait')
    layer.data.foreach_set('uv',np.ascontiguousarray(uv[loop].ravel(),dtype='f'))
    mat=g.materials[0]
    t=mat.node_tree
    bs=next(v for v in t.nodes if v.type=='BSDF_PRINCIPLED')
    def field(name,values,x,y):
        a=g.attributes.new(name=name,type='FLOAT',domain='POINT')
        assert len(values)==len(base)
        a.data.foreach_set('value',np.ascontiguousarray(values,dtype='f'))
        ob=newnode(t,'ShaderNodeAttribute',(x,y));ob.attribute_name=a.name
        return ob.outputs['Fac']
    u=newnode(t,'ShaderNodeUVMap',(-1770,-1960));u.uv_map=layer.name
    plate=newnode(t,'ShaderNodeTexImage',(-1520,-1960))
    plate.image=bpy.data.images.load(str(p),check_existing=True)
    plate.interpolation='Linear';plate.extension='EXTEND'
    t.links.new(u.outputs[0],plate.inputs[0])
    sheet=plate.outputs['Color']

    # Fade behind the zygomatic arch. The sides need independent relief
    # since there is no useful detail beyond the face oval on the sheet.
    X,Y,Z=base.T
    m=cyc(-Y,.014,.058)*cyc(Z,.086,.057)
    if older:m*=cyc(abs(X),.065,.044)
    m[ring]=np.minimum(m[ring],.153)
    m*=cyc(Z,-.079,-.051)
    m[k:k+7*72]=0.
    coverage=field('Studio • portrait coverage',m,-1558,-1619)
    tint='926953' if older else 'a17a69'
    uvw=newnode(t,'ShaderNodeTexCoord',(-1723,-2590))
    grain=newnode(t,'ShaderNodeTexNoise',(-1463,-2496))
    socket(grain,'Scale',311.35);socket(grain,'Detail',6.21)
    t.links.new(uvw.outputs['Object'],grain.inputs[0])
    freckle=shades(t,grain.outputs[0],[(.213,'855f4b' if older else '956c60'),(.476,tint),(.813,'a0785d' if older else 'bd9182')],-1170,-2496)
    ref=mixrgb(t,sheet,(.453,.436,.426,1) if not older else (.644,.677,.687,1),1.,-1063,-1960,'MULTIPLY')
    face=mixrgb(t,freckle,ref,coverage,-804,-1759)
    film=bs.inputs['Base Color'].links[0].from_socket
    shot=np.zeros(len(base))
    if n==7:
        # The scar is on the actor's right. Keep the measured patch on
        # that side only, never duplicate it on the opposite cheek.
        shot=.969*cyc(X,-.01,-.022)*cyc(X,-.061,-.049)*cyc(Z,.017,.006)*cyc(Z,-.038,-.023)*cyc(-Y,.047,.058)
        shot+=.692*cyc(X,-.004,-.017)*cyc(X,-.052,-.038)*cyc(Z,.031,.044)*cyc(Z,.081,.066)
    if n in (22,35):shot=.313*cyc(-Y,.05,.066)*cyc(Z,.073,.044)
    if older:shot=.211*cyc(-Y,.045,.075)*cyc(Z,.067,.049)
    mix=field('Studio • performance detail',np.minimum(1.,shot),-516,-1947)
    full=mixrgb(t,face,film,mix,174,-1707)
    if phase>=3:
        full=settle(n,s,older,t,bs,face)
    if phase>=4:
        seam(s,n)
        if phase>=7:polish(older)
        if phase>=9 and n==7:
            # The old seam on the far sleeve hangs in the air in a frontal
            # shot after the shoulder was tailored to the rooftop pose.
            s.objects['Stitch • arm.003'].hide_render=True
        if older and phase>=5:
            from backcomb import grow
            grow(s,n,phase)
        if older:
            degree=cyc(X,.003,.056)*cyc(Z,-.037,-.021)*cyc(-Y,.014,.062)
            strength=field('Studio • cheek softness',degree,-615,-6272)
            shade=mixrgb(t,full,color('b18a72'),.12,79,-6368)
            full=mixrgb(t,full,shade,strength,331,-6324)
    t.links.new(full,bs.inputs['Base Color'])
    for name in ('Emission Strength','Emission Color'):
        for link in list(bs.inputs[name].links):t.links.remove(link)
    bs.inputs['Emission Strength'].default_value=0.
    bs.inputs['Specular IOR Level'].default_value=.247
    bump=newnode(t,'ShaderNodeBump',(-127,-2107))
    socket(bump,'Strength',.235);socket(bump,'Distance',.000087)
    t.links.new(grain.outputs[0],bump.inputs['Height'])
    detail=newnode(t,'ShaderNodeBump',(189,-2073))
    socket(detail,'Strength',.469 if older else .293)
    socket(detail,'Distance',.00194 if older else .00092)
    t.links.new(bump.outputs['Normal'],detail.inputs['Normal'])
    t.links.new(full,detail.inputs['Height'])
    t.links.new(detail.outputs['Normal'],bs.inputs['Normal'])
    skin['Character reference']=entry['sha']
    skin['Studio version']=phase
    print('HEAD',n,role,k,len(g.vertices),len(g.polygons),entry['sha'][:10],flush=True)


def settle(n,s,older,t,bs,face):
    # Local detail keyed to the original 7/9 swatch. The marks move with the
    # cheek. Use a separate incidence for the abrasion and the healed brow.
    if n==7:
        uv=newnode(t,'ShaderNodeUVMap',(-1251,-3261))
        uv.uv_map='Pigment • 009'
        axis=newnode(t,'ShaderNodeSeparateXYZ',(-1049,-3339))
        t.links.new(uv.outputs[0],axis.inputs[0])
        X=arithmetic(t,'MULTIPLY',axis.outputs[0],434.,-828,-3247)
        Y=arithmetic(t,'MULTIPLY_ADD',axis.outputs[1],-500.,-829,-3444)
        Y.node.inputs[2].default_value=500.
        def stroke(i,p0,p1,w):
            x,y=p0;u,v=p1;dx=u-x;dy=v-y
            root=-292-i*493
            a=arithmetic(t,'SUBTRACT',X,x,root,-3168)
            b=arithmetic(t,'SUBTRACT',Y,y,root,-3351)
            g=arithmetic(t,'MULTIPLY',a,dx,root,-3536)
            h=arithmetic(t,'MULTIPLY',b,dy,root,-3726)
            q=arithmetic(t,'DIVIDE',arithmetic(t,'ADD',g,h,root,-3932),dx*dx+dy*dy,root,-4137)
            q.node.use_clamp=True
            rx=arithmetic(t,'SUBTRACT',a,arithmetic(t,'MULTIPLY',q,dx,root,-4334),root,-4525)
            ry=arithmetic(t,'SUBTRACT',b,arithmetic(t,'MULTIPLY',q,dy,root,-4714),root,-4892)
            xx=arithmetic(t,'MULTIPLY',rx,rx,root,-5075)
            yy=arithmetic(t,'MULTIPLY',ry,ry,root,-5263)
            rr=arithmetic(t,'ADD',xx,yy,root,-5449)
            dist=arithmetic(t,'MULTIPLY_ADD',rr,-.5/(w*w),root,-5635)
            v=arithmetic(t,'EXPONENT',dist,0.,root,-5819)
            return v
        jaw=stroke(0,(120,263),(156,283),9.6)
        chin=stroke(1,(148,282),(156,359),8.9)
        brow=stroke(2,(177,59),(200,134),2.21)
        scar=arithmetic(t,'MAXIMUM',jaw,chin,56,-2812)
        raw=next(n for n in t.nodes if n.type=='TEX_IMAGE' and n.image and 'pigment-0009' in n.image.name)
        luma=newnode(t,'ShaderNodeRGBToBW',(205,-2804));t.links.new(raw.outputs[0],luma.inputs[0])
        f=arithmetic(t,'MULTIPLY_ADD',luma.outputs[0],-10.2,421,-2970)
        f.node.inputs[2].default_value=1.17;f.node.use_clamp=True
        frac=arithmetic(t,'MULTIPLY',scar,f,605,-2878)
        base=mixrgb(t,face,color('6f3322'),frac,824,-2564)
        laceration=mixrgb(t,base,raw.outputs[0],frac,1067,-2707)
        face=mixrgb(t,laceration,color('9d5047'),arithmetic(t,'MULTIPLY',brow,.52,864,-3040),1257,-2775)
        neck=s.objects['Mastoid and throat']
        g=neck.data
        def compress(data):
            pts=read_co(data)
            M=np.array(neck.matrix_basis)
            v=pts@M[:3,:3].T+M[:3,3]
            x,y,z=v.T
            y+=.026*cyc(z,.523,.488)*cyc(-y,.028,.061)*cyc(np.abs(x),.068,.022)
            put_co(data,(v-M[:3,3])@np.linalg.inv(M[:3,:3]).T)
        if g.shape_keys:
            for b in g.shape_keys.key_blocks:compress(b.data)
            put_co(g.vertices,read_co(g.shape_keys.key_blocks[0].data))
        else:compress(g.vertices)
        g.update()
    for name in ('Pinna • skin','Age • neck','Throat • skin','Iris • L','Iris • R'):
        m=bpy.data.materials.get(name)
        if m is None:continue
        d=m.node_tree
        b=next(z for z in d.nodes if z.type=='BSDF_PRINCIPLED')
        p=b.inputs['Base Color']
        src=p.links[0].from_socket if p.links else tuple(p.default_value)
        if name.startswith('Iris'):
            socket(b,'Roughness',.158);socket(b,'Specular IOR Level',.189)
            socket(b,'Coat Weight',.162);socket(b,'Coat Roughness',.093)
            continue
        if name=='Age • neck':tint=(1.39,1.035,1.061,1.)
        elif name.startswith('Pinna'):
            tint=(2.481,1.303,1.142,1.) if older else (1.117,1.21,1.245,1.)
        else:tint=(1.225,1.189,1.183,1)
        shade=mixrgb(d,src,tint,1.,97,-419,'MULTIPLY')
        if older and name!='Age • neck':
            shade=mixrgb(d,shade,color('ad7861'),.331,305,-481)
        d.links.new(shade,p)
        socket(b,'Subsurface Weight',.104)
        socket(b,'Subsurface Scale',.0025)
    socket(bs,'Subsurface Weight',.138)
    socket(bs,'Subsurface Scale',.0021 if older else .0026)
    return face


def seam(s,n):
    if n==7:
        hood=[s.objects['Hood • folded double layer'+e] for e in ('','.001')]
        a,b=[read_co(o.data.vertices).reshape(-1,195,3) for o in hood]
        # Both rolled edges join at the centre front. Move the closing
        # section of each panel onto a common folded section.
        midpoint=.5*(a[:,-1]+b[:,-1])
        w=cyc(np.linspace(0.,1.,195),.918,1.)
        for o,side in zip(hood,(a,b)):
            side+=(midpoint-side[:,-1])[:,None,:]*w[None,:,None]
            put_co(o.data.vertices,side.reshape(-1,3))
            o.data.update()
        assert abs(a[:,-1]-b[:,-1]).max()<1.e-6
    for m in bpy.data.materials:
        if not m.node_tree:continue
        b=next((h for h in m.node_tree.nodes if h.type=='BSDF_PRINCIPLED'),None)
        if b is None:continue
        if m.name.startswith(('Keratin','Groom')):
            socket(b,'Specular IOR Level',.136)
            socket(b,'Roughness',.529)


def polish(older):
    if older:
        m=bpy.data.materials['Age • neck']
        t=m.node_tree
        b=next(k for k in t.nodes if k.type=='BSDF_PRINCIPLED')
        p=b.inputs['Base Color']
        src=p.links[0].from_socket
        obj=newnode(t,'ShaderNodeTexCoord',(-1217,-1479))
        grain=newnode(t,'ShaderNodeTexNoise',(-995,-1533))
        t.links.new(obj.outputs['Object'],grain.inputs[0])
        socket(grain,'Scale',287.)
        socket(grain,'Detail',5.22)
        fresh=shades(t,grain.outputs[0],[(.184,'7c5542'),(.483,'97614b'),(.8,'a87562')],-719,-1418)
        shade=mixrgb(t,src,fresh,.506,38,-1171)
        t.links.new(shade,p)
        socket(b,'Emission Strength',0.)
        socket(b,'Subsurface Weight',.169)
    for m in bpy.data.materials:
        if not m.node_tree:continue
        if not m.name.startswith(('Keratin •','Filament + ','Groom ')):continue
        b=next((k for k in m.node_tree.nodes if k.type=='BSDF_PRINCIPLED'),None)
        if b is None:continue
        # The very bright back lights in the movie are replaced by actual
        # area lights. There is no need for the old set's glow term.
        socket(b,'Emission Strength',0.)
        if not older:
            socket(b,'Metallic',.004)
            socket(b,'Coat Weight',.0)
            socket(b,'Specular IOR Level',.084)
            socket(b,'Roughness',.562)
        else:
            socket(b,'Specular IOR Level',.167)
            socket(b,'Roughness',.477)
