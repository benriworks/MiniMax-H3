"""Close-up after the last words. Tailoring, elastic braid, metal nose bridge and tears."""
from detail import face_surface
from mathutils.bvhtree import BVHTree
from skirmish import *

def gathered(a):
    # Thick folded cotton with a narrow opening at the front where the two sides cross.
    for child in a.hood.root.children:child.hide_render=True
    fabric=a.torso.data.materials[0]
    cuffs={}
    a.torso.scale=(1.077,1.025,.994)
    shadow=texcloth('Beneath the hood','222925',.757,239)
    thread=texcloth('Grey thread','4b5050',.668,201)
    welt=texcloth('Crosswise grain','34393c',.633,289)
    o=a.body
    def fold(d,t):
        v=sin(t);c=cos(t);u=max(0,c)
        upper=.554+.011*(1-c)-.063*(u**2.109)-.0134*exp(-(v/.091)**2)*u-.0073*v+.0027*cos(t*6.3)
        fall=.049-.027*c
        x=(.112+.107*d-.029*d*d)*v+.0118*u**3*(1-d)+.0071*sin(t*11.31+2.1*d)*sin(pi*d)
        z=upper-fall*d+.018*sin(6.75*d)*(.86+.17*v)-.00391*cos(2*t+10*d)*sin(pi*d)
        y=-c*(.116+.036*d)+.028*v*v+.008*sin(3.7*t+2.717*d)-.0057*cos(t*5.71)*c
        y-=c*(.0127*sin(15.67*d-min(1.,2*u)+.571*v)+.00754*cos(29.14*d-2.411*v))*sin(pi*d)
        # Body-facing portion of the cowl curves back inside the sweatshirt.
        y+=.0856*u*ease(d,.355,1)
        x*=1-.226*ease(d,.537,.959)
        z-=.013*ease(d,.481,.972)
        z+=.021*c*c*max(0,-c)
        return V((x,y,z))
    n=121;W=38
    v=[fold(d,t) for d in np.linspace(0,1,W) for t in angles(n)]
    q=mesh('Folds of a damp hood',v,grid(n,W,True),fabric,o,smooth=True)
    subdiv(q,1);thick(q,.0092)
    line('Bound edge',v[:n],.0056,fabric,o,roundness=3,loop=True,bz=False)
    for s in (-1,1):
        # Outside dart and double row of cover stitching curve away from the neck.
        angles0=np.linspace(.014,1.895,96)
        line('Yoke seam',[fold(.041,s*t)+V((0,-.0028*cos(t),.004)) for t in angles0],.0012,welt,o,roundness=2,bz=False)
        for u in (0,.134,.212):
            ps=[fold(u+.026,s*t)+V((.0031*s*sin(t),-.0048*cos(t),.002)) for t in angles0]
            line('Grey thread',ps,.00057,thread,o,roundness=1,bz=False)
        # Crease in the inside of the fold. It follows the neck down to the clavicle.
        v=[]
        for u in np.linspace(0,1,14):
            for t in np.linspace(.0,2.178,64):
                p=fold(.0,s*t)
                q=V((s*(.052+.015*cos(t))*sin(t),-.073*cos(t)-.018,.468+.054*(1-cos(t))-.009*s*sin(t)))
                v.append(p.lerp(q,u)+V((-.0047*s*sin(t),.009*sin(2*t),-.021))*sin(u*pi))
        inner=mesh('Hood • narrow facing',v,grid(64,14),shadow,o,smooth=True);subdiv(inner,1);thick(inner,.0026)
        line('Shoulder seam',[(s*.123,-.069,.48),(s*.157,-.067,.471),(s*.181,-.056,.443),
              (s*.189,-.058,.411)],.0022,welt,o,roundness=2)
        wrist=empty('Cuff follows forearm',parent=a.root)
        cuffs[s]=wrist
        # Follow the adjacent forearm at the wrist, with room for the elastic.
        lathe('Knitted cuff',[(-.054,.043,.043),(-.046,.042,.042),(-.043,.042,.041),(-.036,.041,.039),
             (-.031,.043,.039),(-.017,.04,.038),(-.006,.037,.036),(.003,.0375,.034),
             (.006,.038,.0358),(.009,.035,.032),(.008,.03,.027)],
             welt,wrist,n=56,rot=(90,0,0),soft=2,caps=False)
        for y in [-.006,.028]:
            line('Cuff seam',[(.0375*cos(t),y,.0345*sin(t)) for t in angles(41)],.00123,thread,wrist,loop=True,bz=False)
        for t in angles(62):
            line('Sleeve rib',[(x*cos(t),y,z*sin(t)) for (y,x,z) in [(-.004,.0378,.034),(.021,.041,.037),(.034,.041,.038),(.043,.04,.0384)]],
                 .000628,welt,wrist)
        wrist=a.hands[s].root
        # Padding, studs and a wraparound velcro strap on the back of the glove.
        m=texcloth('Reinforcing patch','10161e',.507,133)
        strap=texcloth('Velcro • dark','131a22',.673,258)
        pin=mat('Dull steel stud','364453',.351,.395)
        lathe('Wrist closure',[(.002,.032,.024),(.006,.033,.028),(.019,.035,.027),(.024,.035,.023)],
          m,wrist,n=32,rot=(90,0,0),soft=2)
        box('Velcro strip',(-.002*s,-.013,.024),(.053,.017,.0058),strap,wrist,.00236)
        cyl('Stud',(-s*.018,-.013,.027),.00453,.00271,pin,wrist,29,bev=.00083)
        for j in range(4):
            x=s*(-.029+j*.0193)
            pad=[(x*.85,-.049,.012),(x*.946,-.061,.0161),(x,-.077,.016),(x,-.085,.009)]
            line('Padded knuckle',pad,.0076,m,wrist,roundness=3,radii=[.4,.82,.95,.47])
            line('Seam',[V(p)+V((.0061*s,0,0)) for p in pad],.00084,'2b3035',wrist,roundness=1)
    # A joined yoke closes the gap between the sweater and the outside folds.
    def drape(i,t,v):
        x,y,z=v
        v.y-=.0082*max(0,-sin(t))*(1+sin(7*t+4.1*i))
        v.z+=.00733*cos(t*3+.517*i)-.036*max(0,-sin(t))**3.134
        v.y+=.0084*cos(8.311*t+3.647*i)
        return v
    lathe('Sweater • yoke',[(.325,.141,.111,-.01),(.371,.16,.126,-.01),(.414,.166,.125,-.012),
           (.437,.183,.128,-.01),(.466,.19,.115,-.009),(.486,.178,.106,-.01),
           (.503,.137,.092,-.026),(.517,.092,.078,-.032),(.52,.079,.067,-.039)],
           fabric,a.body,n=81,soft=2,fn=drape)
    lining=texcloth('Shaded knit','16191b',.711,217)
    def notch(i,a,v):
        v.z-=.119*ease(-sin(a),.014,.873)+.013*cos(a*3+.83*i)
        return v
    lathe('Hood • behind the neck',[(.413,.107,.122,.0),(.497,.097,.101,.0),(.556,.093,.086,.024),
           (.55,.088,.076,.018),(.512,.079,.071,.018)],lining,a.body,n=58,soft=2,caps=False,fn=notch)
    # Inside back of the hood catches only the dim indirect light behind the ears.
    rim=[]
    for y,w,z in [(.024,.111,.528),(.052,.091,.571),(.091,.11,.563),(.143,.141,.549),(.151,.138,.518)]:
        for x in np.linspace(-1,1,42):
            rim.append((x*w,y-.066*x*x,z-.047*x*x+.008*sin(4*x+y*17)))
    q=mesh('Inner hood • shaded',rim,grid(42,5),lining,a.body,smooth=True);thick(q,.006);subdiv(q,2)
    return cuffs

def clipped(a):
    """Thinner cheek seals and a flexible metal clip arched over the ridge of the nose."""
    m=a.head.mask
    m.scale=(.856,.934,.838)
    m.rotation_euler.y=R(-.5)
    for c in list(m.children):
        if c.name.startswith(('Metal bridge','Rivet','Mask elastic','Steel detail','Raised vent','Recess')):c.hide_render=True
        if c.name.startswith('Filter assembly'):
            c.location.z+=.0023;c.location.x*=1.029
            c.scale=(.923,.957,.967)
        if c.name.startswith('Harness clip'):
            c.location.x*=.996
            c.location.z-=.00173
            c.scale=(1.076,1.051,.953)
            c.rotation_euler.z*=1.641
            for d in c.children:
                if d.name.startswith('Harness'):d.hide_render=True
        if c.name=='Silicone nose':
            shell=c
            for v in c.data.vertices:
                x,y,z=v.co
                # taper the bottom, roll the sides of the face seal up the cheek
                v.co.z-=.0136*exp(-((z+.054)/.022)**2)*exp(-(x/.036)**2)
                v.co.y+=.00131*exp(-((z+.026)/.021)**2)*exp(-(x/.014)**2)
    silver=mat('Scratched bridge','aab6bc',.279,.671,.21,grain=.233,scale=459,bump=.000046)
    lighter=mat('Steel pin','bac8d3',.234,.718,.391)
    shade=mat('Bridge • underside','38474a',.462,.247)
    weave=texcloth('Elastic webbing','243132',.653,249)
    edge=texcloth('Braided edge','31454b',.639,407)
    def bvh(obj):
        bpy.context.view_layer.update()
        g=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        return BVHTree.FromPolygons([q.co for q in g.vertices],[p.vertices[:] for p in g.polygons])
    surface=bvh(shell)
    cheek=bvh(a.head.rig['o'])
    def arch(x,d):
        u=abs(x)/.02284
        z=.0337+.00319*d-.01083*u**1.491
        y=-.04424+.00151*d+.00361*u**1.473-.00186*cos(4.12*u)
        hit=surface.ray_cast((x,-.231,z),(0,1,0),.31)[0]
        if hit is not None:y=hit.y-.000915
        return V((x,y,z))
    pts=[]
    for x in np.linspace(-.02284,.02284,67):
        for k in (-1,-.691,0,.691,1):
            p=arch(x,k*(1-.266*ease(abs(x),.0215,.02284)))
            p.y+=.00025*k*k;pts.append(p)
    for i,ma in enumerate((shade,silver)):
        o=mesh('Tempered nose clip',[p+V((0,.00071*(1-i),-.00055*(1-i))) for p in pts],grid(5,67),ma,m,smooth=True)
        thick(o,.00108);subdiv(o,2)
    for s in (-1,1):
        p=arch(s*.01992,-.009)
        ball('Dimple',p+V((0,-.00162,.00062)),(.00127,.00133,.00103),lighter,m,n=18,k=12)
        for mode in (0,1):
            knots=[(.045,-.028,-.003),(.052,-.021,-.001),(.060,-.013,.004),
               (.067,.002,.015),(.07,.017,.026),(.074,.032,.042),(.077,.048,.058),
               (.081,.079,.081),(.079,.105,.086),(.071,.128,.088),(.045,.154,.087),(0,.177,.083)] if mode else [
               (.045,-.028,-.006),(.052,-.019,-.009),(.057,-.007,-.013),(.059,.012,-.017),(.059,.027,-.02),
               (.058,.058,-.019),(.056,.076,-.018),(.049,.096,-.017),(.044,.125,-.021),(.017,.142,-.019),(0,.142,-.019)]
            # Keep every sample on the outside of the face. The band at the far cheek
            # disappears around the head at a grazing angle.
            ps=[]
            for h in np.linspace(0,len(knots)-1,64):
                i=min(len(knots)-2,int(h))
                x,y,z=mix(knots[i],knots[i+1],h-i)
                if s>0:x*=1-(.142 if mode else .116)*ease(h,0,3.07)
                q=m.matrix_local@V((x*s,y,z))
                surface_pt=cheek.ray_cast((.128*s,q.y,q.z),(-s,0,0),.137)[0]
                if surface_pt is not None:x=max(x,(s*surface_pt.x+.0026)/m.scale.x)
                if s<0:x+=.0023*ease(h,1.811,2.97)*(1-ease(h,4.218,5.817))
                ps.append(V((x*s,y,z)))
            for _ in range(4):
                ps=[ps[0]]+[ps[h]*.56+.22*(ps[h-1]+ps[h+1]) for h in range(1,len(ps)-1)]+[ps[-1]]
            vs=[]
            for j,p in enumerate(ps):
                q=unit(ps[min(len(ps)-1,j+1)]-ps[max(0,j-1)])
                wide=unit(q.cross(V((s,0,0))) if j<len(ps)-16 else q.cross(V((0,1,0))))
                if wide.z<0:wide.negate()
                for w in (-1,-.816,-.25,.25,.816,1):
                    vs.append(p+wide*.0054*w+V((s*.0018*(1-w*w),0,0)))
            o=mesh('Woven elastic',vs,grid(6,len(ps)),weave,m,smooth=True);subdiv(o,2);thick(o,.0022)
            for k in (1,4):line('Band stitching',vs[k::6],.000513,edge,m,1,bz=False)
        for j in (0,1):
            line('Folded steel terminal',[(s*(.052+.00139*j),-.021+.002*j,.004),
                (s*(.054+.00139*j),-.021+.002*j,-.003),(s*(.052+.00139*j),-.016+.002*j,-.009)],
                 .00068,'5f6b72',m)
    # A single low-angle source sweeps the metal nose clip without bleaching the face.
    area('Reactor window',(-.206,-.335,1.504),(.028,-.121,1.499),'b3dae2',.067,.061)


def brow_mark(a):
    """One pale healed crease broken by a darker patch at the eyebrow."""
    from portrait import skey
    brow=a.head.rig['brow']
    neutral=face_surface(a,brow,0.)
    frown=face_surface(a,brow,1.)
    brow.value=0
    healed=mat('Healed brow','bd8a73',.391,grain=.351,scale=517,bump=.000133)
    rim=mat('Grazed skin','8e493a',.44,.001,grain=.337,scale=621,bump=.000163,alpha=.581)
    dark=mat('Brow crease','63342d',.497,grain=.516,scale=617,bump=.00037)
    marks=[]
    for j in range(4):
        rest=[];alt=[]
        N=39
        for i in range(N):
            t=i/(N-1)
            u=t if j<3 else t*.373+.543
            zz=.0519+.0214*u
            xx=-.03521-.00467*u+.000149*sin(u*11.737+.123)+.000074*sin(u*18.136)
            xx+=[.00046,-.00053,.0,-.00013][j]
            r=(sin(t*pi)**.735)*(.833+.181*cos(11*t)+.153*sin(14*t))
            for w in [-1,-.51,0,.51,1]:
                x=xx+w*r*[.00113,.00117,.000466,.000389][j]
                d=.000196+(.51-.473*w*w)*r*.000551+j*.000141
                rest.append(neutral(x,zz,d))
                alt.append(frown(x-.00063,zz-.00132,d))
        o=mesh('Old crease at the eyebrow',rest,grid(5,N),[rim,rim,healed,dark][j],a.face,smooth=True)
        marks.append(skey(o,'Brow',alt))
    return marks

def skin(a):
    """Fix the cheek albedo in a single UV layout. No image sequence or camera projection at playback."""
    from bpy_extras.object_utils import world_to_camera_view
    s=Set.scene;s.frame_set(1);bpy.context.view_layer.update()
    o=a.head.rig['o'];g=o.data
    uv=g.uv_layers.new(name='Flecks on the cheek')
    def screen(p):
        pos=world_to_camera_view(s,s.camera,p)
        return np.array([pos.x*405,(1-pos.y)*720])
    eyes=np.array([screen(c.matrix_world@V((0,-r-.00035,0))) for c,eye,r in a.head.rig['eyes']])
    eyes=eyes[eyes[:,0].argsort()]
    print('EYES C35',eyes.round(3),flush=True)
    coords=[]
    for v in g.vertices:
        x,y=screen(o.matrix_world@v.co)
        k=(x-eyes[0,0])/(eyes[1,0]-eyes[0,0])
        x=205.4+85.7*k
        y=267.6+1.85*k+.994*(y-eyes[0,1]-(eyes[1,1]-eyes[0,1])*np.clip(k,-.56,1.21))
        coords.append((x/405.,1-y/720.))
    for loop in g.loops:uv.data[loop.index].uv=coords[loop.vertex_index]
    g.uv_layers.active_index=0;g.uv_layers[0].active_render=True
    fields=[(167,301,39,23),(190,292,34,14),(153,278,29,33),(206,236,39,16),
            (284,234,32,15),(250,247,9,19),(289,288,17,9),(304,295,11,21),(228,224,43,15)]
    cheek_layer(g,uv,'skin-35-0001.png',fields)

def cheek_layer(g,uv,source,fields,gain=.287,light=1.413,grain=.000273):
    m=g.materials[0];t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    node=newnode(t,'ShaderNodeUVMap',(-3818,-2986));node.uv_map=uv.name
    p=node.outputs[0]
    im=newnode(t,'ShaderNodeTexImage',(-3463,-3311));im.extension='CLIP'
    im.image=bpy.data.images.load(str(SOURCE/source),check_existing=True)
    t.links.new(p,im.inputs[0])
    uv1=vectorop(t,'MULTIPLY',p,(405,-720,1),(-3663,-2718))
    pos=vectorop(t,'ADD',uv1,(0,720,0),(-3463,-2733))
    def zone(x,y,sx,sy,row):
        v=vectorop(t,'SUBTRACT',pos,(x,y,0),(-3191,row))
        v=vectorop(t,'MULTIPLY',v,(1/sx,1/sy,0),(-2981,row))
        length=vectorop(t,'LENGTH',v,(0,0,0),(-2792,row))
        u=mathop(t,'SUBTRACT',1.,length,(-2597,row))
        return mathop(t,'MULTIPLY',u,3.791,(-2408,row),True)
    areas=[zone(*row,-3904-259*i) for i,row in enumerate(fields)]
    z=areas[0]
    for i,b in enumerate(areas[1:]):z=mathop(t,'MAXIMUM',z,b,(-2116+204*i,-4325-i*179))
    amount=mathop(t,'MULTIPLY',z,gain,(-447,-3428))
    sat0=newnode(t,'ShaderNodeHueSaturation',(-1213,-3289))
    socket(sat0,'Saturation',.74);socket(sat0,'Value',light);t.links.new(im.outputs[0],sat0.inputs['Color'])
    src=sat0.outputs[0]
    if source.startswith(('skin-7-','skin-9-')):
        # Only the abrasion itself. Reconstruct the skin in linear light from the cast sheet.
        px=newnode(t,'ShaderNodeSeparateColor',(-1894,-6179));t.links.new(im.outputs[0],px.inputs[0])
        g0=px.outputs[1]
        m0=mathop(t,'SUBTRACT',.0521 if source.startswith('skin-9-') else .0558,g0,(-1721,-6219))
        m0=mathop(t,'MULTIPLY',m0,29.43,(-1532,-6419),True)
        amount=mathop(t,'MULTIPLY',amount,m0,(-1057,-5191))
        src=ramp(t,g0,[(0,'1c100e'),(.0121,'311918'),(.0254,'482822'),(.052,'68513e')],(-831,-6556)) if source.startswith('skin-9-') else ramp(t,g0,[(0,'351215'),(.0121,'65291e'),(.0254,'97422b'),(.052,'af8269')],(-831,-6556))
    final=blend(t,bs.inputs['Base Color'].links[0].from_socket,src,amount,(-15,-3442))
    t.links.new(final,bs.inputs['Base Color'])
    t.links.new(final,bs.inputs['Emission Color']);socket(bs,'Emission Strength',.026)
    socket(bs,'Coat Weight',.098);socket(bs,'Coat Roughness',.293)
    b=newnode(t,'ShaderNodeBump',(362,-3521))
    socket(b,'Distance',grain)
    t.links.new(bs.inputs['Normal'].links[0].from_socket,b.inputs['Normal'])
    t.links.new(im.outputs[0],b.inputs['Height']);t.links.new(amount,b.inputs['Strength'])
    t.links.new(b.outputs[0],bs.inputs['Normal'])

def tears(a):
    # The tear breaks up along the wet edge of the lower lid, falls under gravity
    # and stops just above the elastic. A pair of glints follow the changing contact angle.
    surf=face_surface(a)
    wet=mat('Lacrimal film','967b65',.09,.142,alpha=.187)
    shine=mat('Prismatic highlight','e5f1eb',.096,.59,.873,alpha=.891)
    secondary=mat('Refraction','dad6af',.195,.364,.163,alpha=.503)
    shadow=mat('Wet cheek','715044',.136,.247,alpha=.293)
    bs=next(n for n in wet.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    socket(bs,'Coat Weight',.974);socket(bs,'Coat Roughness',.061);socket(bs,'IOR',1.33)
    rng=random.Random(397)
    for side in (-1,1):
        def bead(u):
            x=(.0282+.0027*u+.00064*sin(9*u+side))*side
            return surf(x,.0393-.0263*u,.000463)
        ps=[bead(v) for v in np.linspace(0,1,55)]
        curve=line('Damped path',ps,.000433,shadow,a.face,2,bz=False,radii=[.786+.237*sin(j*1.207+.16) for j in range(len(ps))])
        curve1=line('Thin glistening edge',[v+V((.00032*side,-.000293,0)) for v in ps],.000118,secondary,a.face,2,bz=False,
                 radii=[.584+.397*sin(j*.816) for j in range(len(ps))])
        glints=[]
        for j in range(21):
            u=rng.uniform(.037,.796)
            p=bead(u)
            h=rng.uniform(.000096,.000336)
            o=ball('Light through the tear',p+V((rng.uniform(-.00058,.00058),-.00053,0)),h,secondary if j%4 else shine,a.face,n=11,k=6)
            glints.append((u,o,h))
        bead1=ball('Falling tear',ps[0],1,wet,a.face,n=27,k=17)
        bead2=ball('Liquid rim',ps[0],1,secondary,a.face,n=17,k=13)
        bead3=ball('Moving light',ps[0],1,shine,a.face,n=11,k=9)
        bead4=ball('Tear • internal reflection',ps[0],1,shine,a.face,n=9,k=8)
        for f in Set.frames(1):
            t=timeat(f)
            if side<0:u=path(t,(0,.327),(.911,.432),(1.811,.603),(2.33,.814),(3.66,.992),(5,1))
            else:u=path(t,(0,.052),(.911,.107),(1.316,.273),(2.616,.51),(4.677,.933),(5,.95))
            u+=.0094*sin(4.56*t+1.317*side)
            u=sat(u)
            for c in (curve,curve1):
                c.data.bevel_factor_end=u;key(c.data,f,'bevel_factor_end')
            for j,(x,m,h) in enumerate(glints):
                g=max(.00001,h*ease(u,x-.067,x+.026)*(.835+.271*sin(t*7.946+j)))
                put(m,f,sc=(g,.746*g,1.216*g))
            p=bead(u)
            h0=.871+.083*sin(4.671*t+side)+.076*sin(6.39*t)
            if side>0:h0*=.837
            put(bead1,f,p,sc=(.001227*h0,.001208*h0,.001935*h0))
            put(bead2,f,p+V((-.00031*side,-.00092,-.00149))*h0,sc=(.000651*h0,.00046*h0,.00044*h0))
            put(bead3,f,p+V((-.00053*side,-.00124,.0004))*h0,sc=(.000349*h0,.00021*h0,.000469*h0))
            put(bead4,f,p+V((.00076*side,-.00104,.000732))*h0,sc=(.000193*h0,.000113*h0,.000271*h0))


def brow_lashes(a):
    """Curled upper eyelashes with their roots locked to both lid shapes."""
    from portrait import EYES,skey
    rng=random.Random(171729)
    m=mat('Lashes • fine','140f11',.493,.073)
    face=a.head.rig['o']
    for side,(up,down) in enumerate(EYES):
        s=side*2-1
        rest=[];closed=[];fs=[]
        for j in range(61):
            k=(j+rng.uniform(.05,.96))/61
            f=.131+7.021*k
            i=int(f);u=f-i
            h=rng.uniform(.0033,.0061)*(.589+.411*sin(.671*pi+.599*k))
            w=rng.uniform(.000066,.000153)*(.980+.171*cos(16*k))
            lean=rng.uniform(.00011,.00259)*s
            base=len(rest)
            for buf,key0 in [(rest,face.data.shape_keys.key_blocks[0]),(closed,a.head.rig['lid'])]:
                shut=buf is closed
                p=key0.data[up[i]].co.lerp(key0.data[up[i+1]].co,u)
                for g in range(6):
                    t=g/5
                    l=sqrt(max(.0001,1-t*t))
                    q=p+V((lean*t,-.00107-h*t*(.623 if shut else .981),
                           (-.000367 if shut else .000131)+h*((-1.376*t+.452*t*t) if shut else (-.213*t+.682*t*t))))
                    for side1 in [-1,1]:buf.append(q+V((side1*w*l,0,.321*w*l*side1)))
                    if g and not shut:
                        n=base+2*g;fs.append((n-2,n,n+1,n-1))
        o=mesh('Lowered gaze',rest,fs,m,a.face,smooth=True)
        a.head.rig['lashes'].append(skey(o,'Eyes closed',closed))
    for o in a.face.children:
        if o.name.startswith('Concha'):o.hide_render=True
        elif o.name.startswith('Pinna'):o.scale.y*=1.18
    for s in (-1,1):
        sk=mat('Ear • rim','a9765e',.551,grain=.412,scale=243,bump=.000169)
        shade=mat('Ear • cavity','653c30',.597,grain=.591,scale=193,bump=.000119)
        hilite=mat('Ear • antihelix','986951',.612,grain=.431,scale=397,bump=.00034)
        p=V((s*.0733,.0014,.025))
        def pt(x,y,z):return p+V((s*x,y,z))
        ball('Ear • hollow',pt(.009,-.004,.002),(.0042,.0134,.0162),shade,a.face,(-13,-7*s,.0),n=36,k=24)
        ball('Behind the tragus',pt(.0109,-.006,.0),(.00252,.007,.0053),'37261f',a.face)
        line('Ear • outer helix',[pt(x,y,z) for x,y,z in [
                   (.0086,-.002,-.019),(.0104,.008,-.009),(.0108,.012,.003),(.0102,.011,.014),
                   (.0093,.004,.021),(.008,-.008,.02),(.0094,-.015,.012),(.0106,-.016,.007),
                   (.0121,-.011,.003),(.0137,-.007,.005)]],.00292,sk,a.face,3,radii=[.09,.84,.89,1.22,1.092,1,1.16,.81,.692,.056])
        line('Ear • fork',[pt(.0089,-.003,-.017),pt(.0122,.002,-.01),pt(.0142,.003,-.001),
               pt(.0136,-.001,.009),pt(.0112,-.008,.012)],.00217,hilite,a.face,3,radii=[.02,.846,1,.89,.037])
        line('Ear • crux',[pt(.0134,.004,.002),pt(.0133,.001,.009),pt(.0114,.002,.016)],
             .00196,sk,a.face,3,radii=[.312,.853,.021])
        ball('Ear • tragus',pt(.012,-.012,-.003),(.0026,.0041,.0047),sk,a.face,(2,5*s,0))
        ball('Ear • antitragus',pt(.012,.0,-.011),(.0024,.0036,.0051),hilite,a.face,(17,6*s,0))
