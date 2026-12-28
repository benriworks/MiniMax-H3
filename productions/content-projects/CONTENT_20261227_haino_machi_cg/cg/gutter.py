"""C14 | Gullies. The lens stays at a child's step above the floor."""
from arcade import *
X=2.226
def patina(name,colors,roughness,size,metal,amp):
    m=mat(name,colors[1],.58,metal)
    if m.get('pitted'):return m
    m['pitted']=True
    t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    tc=newnode(t,'ShaderNodeTexCoord',(-1746,425)).outputs['Object']
    n=variation(t,tc,size,6.813,.668,(-1482,606),.419)
    f=variation(t,tc,size*14.556,4.167,.625,(-1445,91),.176)
    w=variation(t,tc,4.153,7.13,.681,(-1437,-381),.284)
    n1=mathop(t,'MULTIPLY',n,.729,(-1216,525))
    n2=mathop(t,'MULTIPLY',f,.439,(-1227,173))
    a=mathop(t,'ADD',n1,n2,(-1009,442))
    base=ramp(t,a,[(p,c) for p,c in zip((.391,.521,.613,.76),colors)],(-792,586))
    sc=ramp(t,w,[(.286,(.65,)*3),(.421,(.398,)*3),(.563,(0,0,0)),(.71,(.021,)*3)],(-1012,-304))
    t.links.new(blend(t,base,'151b11',sc,(-313,511)),bs.inputs['Base Color'])
    # Fine pitting, with a thin film of water sitting in the hollows.
    b=newnode(t,'ShaderNodeBump',(-603,92));socket(b,'Strength',.78);socket(b,'Distance',amp)
    t.links.new(a,b.inputs['Height']);t.links.new(b.outputs[0],bs.inputs['Normal'])
    r=ramp(t,n,[(.32,(.13,)*3),(.428,(.255,)*3),(.59,(roughness,)*3),(.749,(.742,)*3)],(-782,-127))
    t.links.new(r,bs.inputs['Roughness'])
    socket(bs,'Coat Weight',.283 if not metal else .127);socket(bs,'Coat Roughness',.212)
    return m

def paving():
    r=random.Random(233)
    m=patina('Rain • worn granite',['262a27','55584d','7d8178','ccc4b1'],.552,73.166,.0,.0051)
    m2=patina('Darker paving',['1d211d','494d48','656963','b2aa9c'],.499,67.783,.0,.0054)
    pitch=.259
    b=Batch('Rain • granite')
    box('Grout',(X-.062,1.319,.0025),(3.486,3.437,.006),'252825')
    for j in range(-2,13):
        for i in range(-6,4):
            p=(X-.11+(i+.5)*pitch,.493+(j+.5)*pitch,.00791+r.uniform(-.00064,.00065))
            if i in (0,1) and j in (-1,-2):continue
            b.b(p,(pitch-r.uniform(.0031,.0052),pitch-r.uniform(.0031,.0052),.006),r.choice([m,m,m,m2]))
    b.done(.00127)
    wet=mat('Pooled rain','454d4c',.191,.206,grain=.63,scale=64,bump=.00021)
    for k in range(31):
        x=r.uniform(X-.754,X+.506);y=r.uniform(.536,1.825)
        if (x-(X-.384))**2+(y-.906)**2<.105:continue
        w=r.uniform(.023,.143)
        verts=[(x,y,.01134)]
        for a in angles(26):
            z=w*r.uniform(.61,1)
            verts.append((x+z*cos(a),y+.644*z*sin(a),.01131))
        mesh('Puddle',verts,[(0,1+i,1+(i+1)%26) for i in range(26)],wet)
    # Spalled joint and broken pebbles.
    colors=['37352b','878479','6f6651','c3baa1','2c2822']
    for k in range(123):
        x=(X-.117+r.gauss(0,.011)) if k<64 else r.uniform(X-.32,X+.304)
        y=r.uniform(.198,.56) if k<64 else r.uniform(.492,.905)
        rad=r.uniform(.00117,.00572)
        if k==0:x=X-.045;y=.495;rad=.0092
        if k==1:x=X+.037;y=.731;rad=.011
        v=ball('Aggregate',(x,y,.0126+rad*.43),(rad,rad*r.uniform(.5,1.36),rad*.778),r.choice(colors),rot=(r.uniform(0,70),31,r.uniform(-19,11)),n=9,k=5)
        v.data=v.data.copy()
        for vert in v.data.vertices:vert.co*=r.uniform(.84,1.21)
        for p in v.data.polygons:p.use_smooth=False

def casting():
    rust=patina('Iron • pitted edges',['121313','39281b','653519','965526'],.536,29.46,.59,.0036)
    top=patina('Iron • worn down',['101011','232520','473931','8f7764'],.361,62.81,.653,.00311)
    edge=patina('Iron • rim',['111112','232524','353634','706457'],.32,22.217,.774,.00177)
    x=X+.074
    box('Dark trench',(x,.198,.005),(.385,.593,.007),'09090a')
    b=Batch('Worn steel surround')
    for s in (-1,1):
        b.b((x+s*.179,.19,.011),(.011,.589,.012),edge)
    b.b((x,.486,.011),(.369,.011,.012),edge)
    b.done(.00121)
    # Rounded cast openings, with an inset black cavity underneath.
    pitch=.0394;half=.01051
    b=Batch('Cast drain')
    for k in range(15):
        y=.475-k*pitch
        b.b((x,y,.013),(.338,pitch-2*half,.012),rust)
        b.b((x,y,.019),(.337,pitch-2*half-.00126,.002),top)
    for i in (-1,1):
        b.b((x+i*.157,.199,.013),(.025,.55,.014),top)
        b.b((x+i*.157,.199,.021),(.024,.55,.002),rust)
    b.b((x,.199,.013),(.02,.55,.014),rust)
    for k in range(14):
        y=.475-(k+.5)*pitch
        for s in (-1,1):
            for sign in (-1,1):
                xc=x+s*.077+sign*.056
                for j in range(10):
                    vv=[]
                    for z in (.007,.02):
                        for side in (j,j+1):
                            a=-pi/2+side*pi/10
                            vv.append((xc+sign*half*cos(a),y+half*sin(a),z))
                            vv.append((xc+sign*.01215,y+half*sin(a),z))
                    b.geo(vv,[(0,2,6,4),(4,6,7,5)] if sign==1 else [(0,4,6,2),(4,5,7,6)],top)
    b.done(.00074)
    b=Batch('Manhole • traction')
    x=X-.376;y=.87
    cyl('Sewer flange',(x,y,.015),.306,.009,rust,n=132,bev=.0016)
    cyl('Sewer lid',(x,y,.017),.297,.011,top,n=132,bev=.00175)
    for rad in (.299,.284,.248,.234,.177,.141,.107,.057):
        hoop('Cast lip',(x,y,.0218),rad,.00216,edge,n=128)
    for i,rad in enumerate([.035,.075,.095,.125,.157,.191,.219]):
        count=round(pi2*rad/.039)
        for j,a in enumerate(angles(count)):
            b.b((x+rad*cos(a),y+rad*sin(a),.0225),(.0147,.028,.0074),edge,(0,0,degrees(a)+21*(-1)**(i+j)))
    for a in angles(6):
        b.b((x+.266*cos(a),y+.266*sin(a),.0227),(.019,.025,.005),'121314',(0,0,degrees(a)))
    b.done(.00082)


def stopped():
    m=texcloth('Coat • black','111419',.714,77)
    man=Walker(228,gender='m',coat=m,scale=1.038)
    bags={}
    black=mat('Dark pleather','0f1214',.348,.119,grain=.746,scale=26,bump=.0031)
    hem=texcloth('Leather edging','161513',.519,54)
    for s in (-1,1):
        man.rig.objects['leg',s].material_slots[0].material=m
        heel=man.shoes[s].root.children[0]
        heel.data.materials[1]=asmat('151718');heel.data.materials[0]=black
        box('Raised heel',(0,.022,-.075),(.075,.073,.018),black,man.shoes[s].root,.0063)
        for k in (1,-1):
            line('Stitch',[(k*.029,-.167,-.047),(k*.044,-.134,-.041),(k*.043,-.03,-.045),
                    (k*.043,.02,-.038),(k*.024,.052,-.046)],.0021,hem,man.shoes[s].root)
        bags[s]=o=empty('Purchases '+str(s),parent=man.root)
        o.scale=(.817,1.013,1.213)
        lathe('Bag',[(-.419,.074,.151),(-.415,.101,.202),(-.38,.114,.209),(-.294,.108,.187),
           (-.212,.086,.173),(-.146,.071,.142),(-.125,.047,.135),(-.119,.032,.126)],
           black,o,n=32,soft=1,fn=lambda i,u,v:v+V((.009*cos(7*u+i),.007*sin(5*u+.6*i),.008*cos(4*u+.114*i))))
        for k in (-1,1):
            line('Handle',[(k*.062,-.091,-.169),(k*.045,-.079,-.044),(k*.014,-.024,-.009),
                    (k*.013,.023,-.006),(k*.044,.084,-.05),(k*.064,.103,-.163)],.011,black,o)
            line('Edge seam',[(.061,.131*k,-.182),(.086,.135*k,-.313),(.075,.132*k,-.407),(-.064,.144*k,-.402)],.00341,hem,o)
    from switch_probe import samples
    dg=bpy.context.evaluated_depsgraph_get()
    dg.update()
    runners={}
    for s in (-1,1):
        boot=man.shoes[s].root
        runners[s]=np.concatenate([samples(v,dg,boot.matrix_world.inverted()) for v in boot.children_recursive if v.type=='MESH'])*.001
    # The passer-by checks his stride, then keeps both soles down and watches.
    for f in Set.frames(1):
        t=timeat(f)
        y=path(f,(1,2.871),(14,2.652),(28,2.403),(44,2.187),(59,1.979),(73,1.805),(86,1.69),(103,1.621),(116,1.576),(120,1.579),linear=True)
        x=path(f,(1,-.369),(16,-.318),(29,-.263),(44,-.265),(53,-.269),(78,-.229),(97,-.239),(112,-.284),(120,-.274))
        hold=ease(f,89,118)
        sway=sin(2*pi*(f+15)/72)
        hip=V((.0,0,.851+.013*sin((f-3)*pi/17.4)*(1-hold)))
        torso=Q((2.48+4.131*hold,1.481*sway,3.261*sway))
        pose=dict(hip=hip,torso=torso,feet={},arms={})
        for s in (-1,1):
            wrist=V((s*(.257+.013*sin(t*6.16)),.035+.119*sway*s+.027*sin(t*5.125),.789+.014*abs(sway)))
            pose['arms'][s]=(wrist,fingers_along((.157*s,-.079,-1),(.963*s,-.182,0)),.81,.024,(.412*s,.82,-.34))
            put(bags[s],f,wrist+V((.028*s,0,-.073)),(-4+14.36*sin((f+4)*pi/34.5)*s+3*cos(6*t)*hold,-3.5*s+2.3*sway,s*11.273+5.228*cos(3*t)))
            # Manual world-space contacts. First the front foot, then a long step,
            # and two much shorter closing steps as he slows down.
            if s>0:
                fx,fy,lift,tilt=path(f,(1,(-.279,2.61,0,-9)),(5,(-.279,2.61,0,0)),(33,(-.279,2.61,0,0)),
                    (45,(-.259,2.58,0,22)),(51,(-.191,2.491,.034,44)),(60,(-.136,2.147,.04,24)),
                    (69,(-.14,1.735,.016,-3)),(76,(-.172,1.564,0,-13)),(81,(-.172,1.564,0,0)),(120,(-.172,1.564,0,0)))
            else:
                fx,fy,lift,tilt=path(f,(1,(-.463,3.037,0,0)),(11,(-.46,3.035,0,14)),(18,(-.442,2.981,.044,37)),
                   (27,(-.379,2.473,.062,19)),(38,(-.334,1.912,.026,-12)),(42,(-.343,1.85,0,-9)),
                   (47,(-.343,1.85,0,0)),(83,(-.343,1.85,0,0)),(92,(-.34,1.838,0,16)),
                   (101,(-.352,1.758,.033,5)),(109,(-.336,1.587,0,-7)),(113,(-.336,1.587,0,0)))
            q=Q((tilt,0,s*(6+7*hold)))
            support=-np.min(runners[s]@np.asarray(q.to_matrix()[2]))+.01176/man.scale
            p=V(((fx-x)/man.scale,(fy-y)/man.scale,support+lift))
            pose['feet'][s]=(p,q,(.084*s,-1,0))
        man.pose(f,(X+x-.031,y,0),head=(13*hold,3*hold,21*hold),**pose)
    man.report()
    for i,(x,y,yaw,v) in enumerate([(1.384,2.789,1,.453),(.821,3.441,179,.654),(1.472,10.514,.8,.516),
                                   (.941,8.712,2,.717),(.064,12.73,179,.914),(1.147,14.824,-2,.876),
                                   (.32,7.319,-5,.827)]):
        a=Walker(i+163,gender='m' if i!=3 else 'f',bag='business' if i in (0,1,2) else False,coat=m if i<2 else None)
        walk(a,x,y,yaw,.713+.17*i,v,step=3,seed=i+31)

def leak():
    sky('adc5d3',.268)
    with group('Commerce • shutters and pillars'):
        arcade(1)
        b=Batch('Upper promenade • lamps and banners')
        neon=mat('Cool neon','e2f7ff',.31,glow=11.617)
        shade=mat('Counter light','ffcb97',.51,glow=2.32)
        b.b((1.534,20.119,5.19),(.225,53,.197),neon)
        b.b((1.534,19.613,3.177),(.094,36,.171),neon)
        for i in range(9):
            y=7.71+i*4.02
            b.b((2.458,y,3.302),(.616,.102,1.281),'70332a')
            b.b((2.42,y-.058,3.135),(.399,.059,.423),neon)
            if i%2:
                lantern(b,2.554,y-.901,1.626,'ffc06c')
            b.b((1.627,y+.2,2.314),(.437,.066,.48),shade)
            b.b((1.627,y+.136,2.367),(.381,.063,.163),'a35864')
            if i%3==0:b.b((2.643,y-.26,1.77),(.183,.211,.236),neon)
            b.b((2.661,y-.202,2.27),(.144,.041,.161),shade)
        b.done()
        truss=aged('Cracked pier','5d6058','282b29',(.811,.676,.231),.77,9.)
        for i in range(4):
            yy=3.151+3.711*i
            box('Footing',(2.87,yy,.297),(.251,.351,.602),truss,bev=.004)
            box('Sign pillar',(2.872,yy,2.186),(.233,.199,4.372),truss,bev=.004)
            box('Wiring plate',(2.718,yy-.065,.637),(.086,.119,.121),'4d483c',bev=.006)
            for i1 in range(3):
                cyl('Conduit',(2.81+.029*i1,yy-.111,1.749),.013,3.498,'333233',n=12)
    with group('Underfoot'):
        paving();casting()
    with group('A moment before the alarm'):stopped()
    with group('Seepage | sulphur'):
        hiss=vapor_material('Lingering traces','e0e8a6',8.193,.517,2.971,.431,(-.068,.072,.085))
        mist=vapor_material('Fine drift','e7e7ac',3.392,.476,3.621,.416,(.053,.171,.069))
        plume('Spill',(X+.079,1.517,.109),(1.437,1.599,.381),hiss)
        plume('Along the shutter',(X+.263,.922,.105),(1.019,1.14,.377),mist)
        from fog_material import advection
        sleeve=advection('sm04',(X-.021,0,0),244,.986)
        # A secondary drift develops towards the lens as he stops.
        water=vapor_material('Cold floor','f0f3ae',15.813,.555,11.237,.423,(-.101,-.131,.042))
        v=plume('Cold front',(X+.045,.63,.094),(.463,.518,.132),water)
        for f in Set.frames(4):
            t=timeat(f);u=ease(t,.155,2.47);j=ease(t,3.091,4.86)
            put(sleeve,f,(X-.19-.017-.011*u-.022*j,.094-.036*u-.041*j,.004),
                (0,0,2.94*j+.5*sin(4*t)),(1.037,.989,.729+.272*u-.056*j))
            put(v,f,(X+.117-.077*u-.069*j,.608-.161*u-.173*j,.044-.021*j),
                (0,0,14*t),(.317+.139*u+.363*j,.486+.135*u,.079+.055*u))
        Set.scene.cycles.volume_max_steps=186
        Set.scene.cycles.volume_step_rate=1.097
        area('Lime bounce',(2.554,.697,.336),(2.276,.452,.03),'eff4c1',.704,.413)
    basis=Q((-13.29,0,1.97))
    c=V((X,0,.205))
    cam=camera(c,c+basis@V((0,1,0)),53.67,(X+.039,.491,.041),31.41)
    area('Soft north strip',(2.21,2.487,4.038),(2.25,.825,0),'e0f4fa',102,2.13)
    area('Open arcade',(.318,8.717,3.573),(1.633,3.684,1.61),'edfbff',784,3.653)
    area('A cold rim',(.681,.849,1.492),(X,.412,.013),'dcebf3',15.327,1.12)
    area('Down the street',(1.278,7.18,2.593),(2.158,1.045,.41),'fff4ec',166,1.89)
    aerial('becac3',9,40,.536)
    mark('In the drain',.01);mark('The last step',3.611)
    Set.scene.view_settings.exposure=-.428
