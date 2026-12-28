"""Shot 29 • glints, lower lid margin, face and the sculpted respirator."""
from atmos import *
from portrait import EYES,skey

def respirator(m,rubber,metal,black):
    steel=mat('Moulded rubber • worn edges','628192',.425,.211,grain=.117,scale=691,bump=.000067)
    soft=mat('Moulded silicone','62747c',.467,.143,grain=.113,scale=357,bump=.00016)
    strap=mat('Elastic band','111a23',.743,grain=.618,scale=237,bump=.000212)
    def profile(i,t,p):
        g=max(0,-sin(t));z=p.z
        p.y-=.0087*g**14*sin(pi*sat((z+.049)/.102))+.0044*g**4
        p.y+=.0071*g**37*exp(-((z-.001)/.0061)**2)
        return p
    lathe('Silicone nose',[(-.053,.025,.021,.003),(-.04,.044,.051,.002),(-.022,.051,.055,.002),(-.008,.053,.055,.002),
        (.004,.05,.052,.001),(.009,.05,.049,.001),(.018,.043,.042,-.001),(.026,.034,.033,-.003),(.033,.023,.028,-.007),
        (.043,.014,.021,-.011),(.046,.009,.018,-.013),(.047,.007,.014,-.013),(.0482,.0045,.012,-.013),
        (.0488,.0019,.008,-.013)],soft,m,n=122,soft=2,fn=profile)
    for s in [-1,1]:
        f=empty('Filter assembly',(s*.0241,-.043,-.022),m,(11,0,s*29))
        for i,(r,y,h,ma) in enumerate([(.0167,0,.025,soft),(.0163,-.012,.007,metal),(.0146,-.016,.005,black)]):
            cyl('Valve',(0,y,0),r,h,ma,f,60,(90,0,0),.0014)
        for r in (.0149,.0138):hoop('Seal',(0,-.0181,0),r,.00077,steel,f,(90,0,0),52)
        b=Batch('Honeycomb',f);g=.00239
        for j in range(-5,6):
            for i in range(-4,5):
                x=g*sqrt(3)*(i+.5*(j%2));z=g*1.5*j
                if x*x+z*z>.0146**2:continue
                p=[V((x+g*sin(t),-.01881,z+g*cos(t))) for t in angles(6)]
                for k in range(6):
                    if hypot(p[k].x+p[k-1].x,p[k].z+p[k-1].z)<.0291:
                        ps=[]
                        for a in (p[k],p[k-1]):
                            r=min(1.,.01405/max(1.e-6,hypot(a.x,a.z)))
                            ps.append(V((a.x*r,a.y,a.z*r)))
                        b.pipe(ps[0],ps[1],.000571,steel,6)
        b.done(smooth=True)
        clip=empty('Harness clip',(s*.045,-.025,-.002),m,rot=(6,0,s*41))
        box('Strap clamp',(0,0,0),(.014,.006,.026),soft,clip,.0028)
        box('Harness',(s*.018,0,0),(.038,.007,.019),strap,clip,.0024)
        cr=[(s*x,-.004,z) for x,z in [(-.006,-.008),(-.006,.009),(-.004,.011),(.002,.011),(.005,.009),(.005,-.009),(.002,-.011),(-.004,-.011)]]
        line('Retainer',cr,.00112,metal,clip,loop=True)
    for k in range(4):
        box('Embossed breathing slots',(0,-.0687,-.011-.0021*k),(.0043,.0012,.00078),steel,m,.000299)
    lathe('Raised vent',[(0, .0046),(.0007,.0063),(.002,.0073),(.0036,.0061),(.0043,.0055),(.00324,.0039),(.00311,.0036)],soft,m,loc=(0,-.0633,-.00011),n=56,rot=(91,0,0),soft=2)
    cyl('Recess',(0,-.06654,-.00011),.00249,.000261,rubber,m,n=44,rot=(91,0,0),bev=.000075)
    # Skim the bridge with an elongated rectangular catchlight.
    if Set.shot==29:area('Cold strip on mask',(-.027,-.413,1.471),(0,-.114,1.506),'b9e1fb',.192,.129)

def complexion(a):
    m=a.head.rig['o'].data.materials[0]
    t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    socket(bs,'Specular IOR Level',.421)
    p=newnode(t,'ShaderNodeTexCoord',(-1896,1034)).outputs['Object']
    freckles=variation(t,p,362,6.343,.711,(-1622,1012),.501)
    spots=ramp(t,freckles,[(.216,'624732'),(.413,'bc8776'),(.567,'dbd5c6'),(.686,'ffffff')],(-1382,1107))
    old=bs.inputs['Base Color'].links[0].from_socket
    clr=blend(t,old,spots,.354,(-973,1137),'MULTIPLY')
    t.links.new(clr,bs.inputs['Base Color'])
    src=bs.inputs['Normal'].links[0].from_socket if bs.inputs['Normal'].is_linked else None
    b=newnode(t,'ShaderNodeBump',(-394,-977))
    socket(b,'Strength',.412);socket(b,'Distance',.000297)
    t.links.new(freckles,b.inputs['Height'])
    if src is not None:t.links.new(src,b.inputs['Normal'])
    t.links.new(b.outputs[0],bs.inputs['Normal'])
    old=bs.inputs['Normal'].links[0].from_socket
    grains=variation(t,p,2428.,3.138,.624,(-1327,-761),.316)
    b=newnode(t,'ShaderNodeBump',(-92,-933))
    socket(b,'Strength',.453);socket(b,'Distance',.000158)
    t.links.new(grains,b.inputs['Height']);t.links.new(old,b.inputs['Normal'])
    t.links.new(b.outputs[0],bs.inputs['Normal'])

def waterline(a):
    """A fine wet strip, the tear duct and a few lashes on the lower lids."""
    o=a.head.rig['o']
    wet=mat('Tear meniscus','b26961' if Set.shot in (31,32,35) else 'b99884',.135,.177,grain=.196,scale=352)
    pink=mat('Inner canthus','ad7567',.299,.114,grain=.16,scale=464,bump=.000071)
    rim=mat('Rim • rose','945954',.382,.27,alpha=.368)
    lash=mat('Lower lashes','302229',.514,alpha=.683)
    rng=random.Random(77)
    for side,(up,dn) in enumerate(EYES):
        pos=[];cl=[]
        for idx,k in enumerate(dn):
            s=sin(pi*idx/(len(dn)-1))**.66
            for dy,dz in [(-.00042,.00031*s),(-.00051,0),(-.00028,-.00049*s)]:
                for out,src in [(pos,o.data.shape_keys.key_blocks[0]),(cl,a.head.rig['lid'])]:
                    out.append(src.data[k].co+V((0,dy,dz)))
        u=mesh('Wet lower lid',pos,grid(3,len(dn)),wet,a.face,smooth=True);subdiv(u,2)
        a.head.rig['lashes'].append(skey(u,'Lower lid',cl))
        i=dn[-1];p=o.data.vertices[i].co
        s=-1 if side==0 else 1
        ball('Lacrimal lake',p+V((s*.00119,-.00055,.00027)),(.00147,.00068,.000792),pink,a.face,rot=(0,-11*s,0))
        ps=[v+V((0,-.000137,-.00061)) for v in pos[1::3]]
        line('Waterline',ps,.000233 if Set.shot in (31,32,35) else .000167,rim,a.face)
        if Set.shot in (31,32,35):
            wetline=mat('Tear • highlight','ecc7b0',.088,.52,.247,alpha=.784)
            line('Moist edge',[v+V((0,-.00033,.00056)) for v in ps[2:7]],.000135,wetline,a.face,roundness=2,radii=[.061,.713,1,.792,.048])
        for j in range(15):
            u=rng.uniform(.33,4.47)
            p=ps[int(u)].lerp(ps[int(u)+1],u%1)
            x=rng.uniform(.00031,.00135)*s
            z=rng.uniform(-.0021,-.0012)
            line('Lash',[p,p+V((x*.318,-.00052,z*.68)),p+V((x,-.00135,z))],
                 rng.uniform(.000029,.000078),lash,a.face,0,radii=[1,.664,.066])


def illuminated_sclera():
    # Mesh generated as an unscaled unit sphere. Object space follows the eye.
    m=bpy.data.materials['Sclera'];t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    p=newnode(t,'ShaderNodeTexCoord',(-1481,821)).outputs['Object']
    v=vectorop(t,'MULTIPLY',p,(1,0,1),(-1241,834))
    r=vectorop(t,'LENGTH',v,(0,0,0),(-1016,812))
    whiteness=ramp(t,r,[(.171,'e4edab'),( .36,'e6ffa7'),(.425,'dfff85'),(.536,'b6bc67'),
        (.662,'a3927f'),(.78,'734336'),(1,'6c413b')],(-813,842),'EASE')
    grain=variation(t,p,37.1,4.716,.738,(-831,431),1.2)
    rim=ramp(t,grain,[(.03,'e39a78'),(.498,'f3ddd0'),(.831,'ffffff')],(-571,567))
    mat0=blend(t,whiteness,rim,.344,(-421,801),'MULTIPLY')
    t.links.new(mat0,bs.inputs['Base Color'])
    t.links.new(mat0,bs.inputs['Emission Color']);socket(bs,'Emission Strength',.051)
    socket(bs,'Coat Weight',.093);socket(bs,'Coat Roughness',.15)
    socket(bs,'Roughness',.331)
    for name in ['Iris | limbus','Iris | umber','Pupil | ebony']:
        n=next(k for k in bpy.data.materials[name].node_tree.nodes if k.type=='BSDF_PRINCIPLED')
        socket(n,'Specular IOR Level',.127 if name.startswith('Iris') else .073)
        socket(n,'Roughness',.295 if name.startswith('Iris') else .336)

def skin_reference(a):
    """UVs from the neutral pose stay on the moving face. Exclude hair, eyes and facepiece."""
    from bpy_extras.object_utils import world_to_camera_view
    s=Set.scene;s.frame_set(1);bpy.context.view_layer.update()
    o=a.head.rig['o'];geometry=o.data
    uv=geometry.uv_layers.new(name='Pores')
    coords=[]
    for v in geometry.vertices:
        pt=world_to_camera_view(s,s.camera,o.matrix_world@v.co)
        coords.append((pt.x,pt.y))
    for loop in geometry.loops:
        uv.data[loop.index].uv=coords[loop.vertex_index]
    geometry.uv_layers.active_index=0
    geometry.uv_layers[0].active_render=True
    m=geometry.materials[0];t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    uvnode=newnode(t,'ShaderNodeUVMap',(-2944,-2694));uvnode.uv_map=uv.name
    u=uvnode.outputs[0]
    im=newnode(t,'ShaderNodeTexImage',(-2427,-2462))
    im.image=bpy.data.images.load(str(SOURCE/'skin-29-0001.png'),check_existing=True)
    im.extension='CLIP'
    t.links.new(u,im.inputs[0])
    a=vectorop(t,'MULTIPLY',u,(405,-720,1),(-2671,-1311))
    pos=vectorop(t,'ADD',a,(0,720,0),(-2427,-1277))
    spl=newnode(t,'ShaderNodeSeparateXYZ',(-2158,-1241));t.links.new(pos,spl.inputs[0])
    x,y=spl.outputs[0],spl.outputs[1]
    def op(a,c,b,i,j,clamp=False):return mathop(t,c,a,b,(i,j),clamp)
    def falloff(v,k,r,i,j):
        return op(op(v,'SUBTRACT',k,i,j),'MULTIPLY',1/r,i+178,j,True)
    def outside_eye(q,j):
        loc=vectorop(t,'SUBTRACT',pos,(q,346,0),(-2128,j))
        loc=vectorop(t,'MULTIPLY',loc,(1/59,1/25.6,0),(-1931,j))
        d=vectorop(t,'LENGTH',loc,(0,0,0),(-1763,j))
        return falloff(d,1.011,.194,-1576,j)
    l=outside_eye(82,-1751);r=outside_eye(319,-2111)
    eyes=op(l,'MINIMUM',r,-1106,-1853)
    centre=op(x,'SUBTRACT',200.,-1920,-1196)
    absx=op(centre,'ABSOLUTE',None,-1725,-1124)
    sides=falloff(absx,201,-12,-1458,-1136)
    limit=op(op(absx,'MULTIPLY',.869,-1481,-1412),'ADD',385,-1289,-1381)
    top=falloff(y,211,37,-1117,-1008)
    below=falloff(op(limit,'SUBTRACT',y,-953,-1361),3,21,-782,-1293)
    chin=op(top,'MINIMUM',below,-467,-1086)
    skin=op(op(chin,'MINIMUM',sides,-264,-1148),'MINIMUM',eyes,-71,-1196)
    amount=op(skin,'MULTIPLY',.767,108,-1153)
    old=bs.inputs['Base Color'].links[0].from_socket
    grade=newnode(t,'ShaderNodeHueSaturation',(-1331,-2412))
    socket(grade,'Saturation',.524);socket(grade,'Value',1.806);t.links.new(im.outputs[0],grade.inputs['Color'])
    clr=blend(t,old,grade.outputs[0],amount,(297,-1322))
    t.links.new(clr,bs.inputs['Base Color'])
    t.links.new(clr,bs.inputs['Emission Color'])
    socket(bs,'Coat Weight',.121);socket(bs,'Coat Roughness',.322)
    bump=newnode(t,'ShaderNodeBump',(296,-1661))
    socket(bump,'Distance',.000314)
    t.links.new(op(amount,'MULTIPLY',.514,116,-1587),bump.inputs['Strength'])
    t.links.new(im.outputs[0],bump.inputs['Height'])
    t.links.new(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal']);t.links.new(bump.outputs[0],bs.inputs['Normal'])
    illuminated_sclera()
    brow_shadow(t,bs,x,y)


def fringe(head):
    # The photographed face ends below the hairline. Fill the short gap to the skull.
    temple=mat('Beneath the fringe','8f7665',.594,grain=.359,scale=376,bump=.00016)
    lathe('Brow and temples',[(.071,.056,.065,.004),(.088,.069,.074,.002),(.099,.07,.077,.002),
         (.114,.062,.075,.002),(.127,.057,.068,.006),(.145,.039,.052,.006),(.156,.021,.033,.01)],temple,head,soft=2,n=64)
    rng=random.Random(53)
    root=empty('Fine temples',(0,-.073,.13),head)
    shade=[mat('Silk glint '+c,c,.441,.107,grain=.251,scale=989,luster=.027)
           for c in ['060a0c','090f15','10141b','141b22','182329','203038']]
    vs=[];fs=[];ids=[]
    for k in range(35):
        x=-.068+k*.0041+rng.gauss(0,.001)
        x1=x+.0026*cos(102*x)+rng.gauss(0,.001)
        fall=.040+.005*sin(131*x+.891)+.009*(x/.055)**2+.0051*sin(x*571+.361)+rng.gauss(0,.001)
        if Set.shot==35:fall-=.0072+.0024*exp(-((x+.033)/.017)**2)-.0157*ease(abs(x),.031,.054)
        w=rng.uniform(.0017,.00421)
        for j in range(78):
            amt=rng.uniform(.000045,.000138)
            x0=x*.65+rng.uniform(-.008,.007)
            length=fall+rng.gauss(0,.0034)
            col=rng.choices([0,1,2,3,4,5],[4,4,6,4,2,1])[0]
            dx=rng.gauss(0,w*.783)
            y0=rng.uniform(0,.005)
            curve=rng.uniform(.006,.015)
            ph=rng.random()*pi2
            for i in range(13):
                t=i/12
                xx=x0+(x1+dx-x0)*t+.0013*sin(11*t+ph)*t
                yy=.002+y0-.019*t-curve*sin(t*2.71)+.364*x*x/.059
                zz=.013-(length+.013)*t+.0018*sin(t*7+ph)*t
                p=V((xx,yy,zz))
                off=V((1,.155*sin(ph),.211*sin(3*t+ph)))*amt*(1-.971*t**3)
                a=len(vs);vs.extend((p-off,p+off))
                if i:fs.append((a-2,a,a+1,a-1));ids.append(col)
    mesh('Soft fringe',vs,fs,shade,root,mid=ids,smooth=True)
    for f in Set.frames(4):
        t=timeat(f)
        put(root,f,rot=(.497*sin(2.11*t),.61*sin(1.72*t+.417),.29*cos(t*2.71)))


def brow_shadow(t,bs,x,y):
    # Broad, soft folds. Their colour and surface normal change with the brow pose.
    def op(a,c,b,i,j,clamp=False):return mathop(t,c,a,b,(i,j),clamp)
    cx=op(op(x,'SUBTRACT',200,-2251,-3521),'ABSOLUTE',None,-2048,-3521)
    h=op(y,'SUBTRACT',278,-2251,-3238)
    pos=op(cx,'ADD',op(h,'MULTIPLY',.234,-2039,-3175),-1825,-3344)
    curl=op(op(h,'MULTIPLY',.111,-1917,-3653),'SINE',None,-1715,-3587)
    pos=op(pos,'ADD',op(curl,'MULTIPLY',1.51,-1577,-3591),-1386,-3531)
    dx=op(op(pos,'SUBTRACT',24,-1646,-3327),'MULTIPLY',.1187,-1422,-3311)
    dy=op(h,'MULTIPLY',.0281,-1431,-3117)
    dd=op(op(dx,'MULTIPLY',dx,-1205,-3374),'ADD',op(dy,'MULTIPLY',dy,-1191,-3108),-977,-3269)
    fade=ramp(t,dd,[(.0,(.83,)*3),(.25,(.428,)*3),(.81,(.04,)*3),(.989,(0,)*3)],(-783,-3325),'EASE')
    k=newnode(t,'ShaderNodeValue',(-759,-3555));k.label='Resolve'
    for f in Set.frames(3):
        k.outputs[0].default_value=.537*(.55*ease(f,45,64)+.45*ease(f,65,99))
        k.outputs[0].keyframe_insert(data_path='default_value',frame=f)
    depth=op(fade,'MULTIPLY',k.outputs[0],-539,-3277)
    old=bs.inputs['Base Color'].links[0].from_socket
    result=blend(t,old,'5c3627',depth,(-163,-3146),'MULTIPLY')
    t.links.new(result,bs.inputs['Base Color'])
    n=newnode(t,'ShaderNodeBump',(113,-3094));n.invert=True
    socket(n,'Strength',.48);socket(n,'Distance',.00376)
    t.links.new(depth,n.inputs['Height'])
    t.links.new(bs.inputs['Normal'].links[0].from_socket,n.inputs['Normal'])
    t.links.new(n.outputs[0],bs.inputs['Normal'])
