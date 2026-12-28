"""The last act. Each shot has a separate camera and a shared material vocabulary."""
from pumps import *
from detail import eye_details

def plant(n):
    if n==25:enter_yard()
    elif n==26:passage()
    elif n==27:overlook()
    elif n==28:experiment()
    elif n==29:eyes()
    elif n==30:controller()


def fallen_guard():
    from in_stillness import ground_guard
    ground_guard()

def passage():
    sky('4a616c',.083)
    with group('Service tunnel'):
        r=Piping()
        ductwork(r)
        debris=Batch('Grit • enamel, rust and lime chips')
        rng=random.Random(776)
        for j in range(3749):
            x=rng.uniform(-1.19,1.19);y=rng.uniform(-1.64,6.041)
            if abs(x)<.47 and rng.random()<.36:continue
            radius=(rng.random()**3*.0081+.0011)*(.919 if abs(x)<.47 else 1.269)
            dx=radius*sin(y*10);dy=radius*cos(11*x)
            z=radius*.26+.00017
            debris.geo([(x+radius,y+dy,.00018),(x+dx,y+radius,.00017),(x-radius,y-dy,.00022),(x-dx,y-radius,.00017),(x,y,z)],
                 [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],rng.choice(['2c2b22','1f2627','362219','515544','815739','909080','111816']))
        debris.done()
        area('Glint on the hair',(.684,.923,1.937),(.019,-.104,1.138),'c1e8fa',42.711,.394)
        area('Glint on the mask',(-.684,-1.416,1.521),(-.073,-.083,1.281),'d5eef3',3.011,.185)
        area('Relief across concrete',(-.63,-.845,.462),(-.05,-1.031,.012),'acbfba',3.462,.708)
        area('Corridor cross-light',(-.9,-1.68,1.914),(.58,-.13,.617),'aee2ea',16.871,.687)
        area('Ceiling spill',(-.553,.251,1.876),(.031,-.414,1.117),'bce8fe',29.571,.317)
        area('Valve light',(-.287,1.287,.788),(.074,.229,.086),'e4edb6',12.719,.623)
        area('Upper duct rim',(.421,2.503,2.179),(.085,.08,1.44),'bde1e7',73.114,.512)
        area('Wet floor',(.37,2.769,1.68),(.11,.22,.75),'83b6bb',51,.86)
        area('Crown • hair light',(-.138,.393,2.019),(.038,-.383,1.392),'cee7eb',28.687,.411)
        area('Edge down the passage',(-.23,5.792,1.883),(0,1,.06),'8ed1da',38,1.176)
        area('Catch in the eyes',(.138,-2.082,1.696),(.03,.061,1.139),'ffd8bf',6.264,.287)
        with group('Valve leak'):
            from fog_material import advection
            advection('sm09',(-.541,1.418,.674),22.907,.953,place=(-1.048,.97,.649),shape=(1.476,1.195,1.386))
            m=vapor_material('Fumes along pipes','b6ca56',3.541,.464,5.091,.347,(-.134,-.236,.234))
            edge=vapor_material('Fumes under pipes','adb866',2.421,.428,4.28,.411,(-.173,-.103,.276))
            for j in range(3):
                plume('Fumes',(0,1.729+1.501*j,.114),(2.269,1.861,.939+.264*j),m)
                point('Sour spill',(.538*cos(4.53*j),1.838+1.926*j,.293),'b6c863',8.173,.426)
            for s in [-1,1]:
                for j in range(3):
                    plume('Fumes',(s*.727,-.561+j*.859,.076),(.993,1.663,.668),edge,rot=(0,8*s,0))
            for x,y in [(-.312,.855),(.352,.674),(-.547,-.098),(.783,-.46)]:
                point('Yellow remnant',(x,y,.089),'e6eb54',1.612,.139)
        aerial('506d78',3.347,22.873,.486)
    fallen_guard()
    with group('Advance on the fallen guard'):
        a=Actor('nagi',mask=True,wind=.613)
        a.face.scale=(1.093,1.097,1.151)
        a.torso.scale=(1.046,1.014,1)
        a.head.mask.location.y-=.005
        a.head.mask.location.z-=.002
        from tunnel import shield
        shield(a)
        from tunnel import grime,raglan
        raglan(a)
        a.hood.root.scale=(1.014,1.036,.912)
        a.hood.root.location.z-=.035
        hood_laces(a,-42)
        dermis(a)
        detail=eye_details(a)
        from close_roof import scars,nape
        nape(a)
        detail+=list(scars(a))
        grime(a.head,False)
        cam=camera((0,-3.59,.934),(0,0,.554),40.32,fstop=8.31)
    from tunnel import advance
    advance(a,detail,cam)

def overseer_lights():
    area('Crosslight',(-1.354,-1.034,2.85),(-.793,.178,1.22),'c8eeff',36,.999)
    area('Low yellow',(-.293,-.44,.846),(-.786,-.053,1.56),'e7f473',3.135,.504)
    point('Fill from liquid',(.063,.067,1.242),'ecf970',.981,.18)

def overlook():
    sky('364f5c',.172)
    r=Piping()
    gallery(r,True)
    with group('Funnel and luminous line'):bright_line(r)
    clutter(r)
    with group('The scientist'):
        overseer_lights()
        from decant import perform
        perform(r)
        area('Reflected blue',(-2.292,-2.312,2.277),(-1.375,.051,.398),'71b7dc',24.813,.685)
        area('Edge on pipes',(3.071,.372,1.733),(1.911,-1.743,.107),'5dbbdb',62.741,1.046)
        area('On tank',(-1.417,2.337,2.481),(.312,3.119,2.321),'a5d8d1',69.228,.647)
        point('Seepage',(.426,-.538,.424),'eaf352',9.368,.413)
    with group('From the service gallery'):
        from pump_hall import crane
        crane()
    mark('Pour',.0)
    mark('Sight glass',1.396)
    Set.scene.view_settings.exposure=-.873


def experiment():
    sky('436373',.116)
    r=Piping();gallery(r,wide=False);clutter(r)
    origin=V((-1.384,-4.17,0))
    with group('The lit panel'):
        a=Actor('doctor',wind=.213)
        a.face.scale=(1.174,1.148,1.153)
        a.width=.982
        a.torso.scale.x=.956
        dermis(a)
        smile=villain_smile(a)
        cuffs=latex_cuffs(a)
        refl=lenses(a)
        def loc(v):return origin+V(v)*a.scale
        deck=console(r,loc((0,-.529,1.026)))
        deck.scale=(a.scale,)*3
        cap=box('Push switch',(.061,-.042,.018),(.022,.016,.014),r.ring,deck,.0021)
        b=box('Switch bezel',(.061,-.042,.006),(.028,.021,.012),r.gasket,deck,.0013)
        area('Soft rim',loc((-.332,.315,1.875)),loc((-.13,-.215,1.593)),'d6f2ff',67,.472)
        area('Cool hair',loc((-.234,-.441,1.891)),loc((0,-.277,1.684)),'d0ebff',5.248,.348)
        area('Sodium from below',loc((-.084,-.74,1.138)),loc((.018,-.224,1.584)),'d7e587',2.392,.446)
        area('Skylight',loc((.631,-.061,2.127)),loc((0,.0,1.161)),'a3c6d4',17.911,.717)
        area('Frontal window',loc((.212,-1.403,1.673)),loc((0,-.22,1.574)),'c4e6ea',3.67,.781)
        patient=point('Bounce at switch',loc((.036,-.527,1.171)),'e7f975',.32,.072)
        area('Cool line on glove',loc((-.588,-.632,1.355)),loc((-.19,-.491,1.11)),'c9e4ff',3.77,.137)
        area('Key light',loc((-.015,-.678,1.033)),loc((-.073,-.433,1.161)),'f2ffa6',1.118,.17)
        area('Fresnel strip',loc((-.03,-.526,1.081)),loc((-.092,-.486,1.155)),'eeffcd',1.197,.223)
        area('Port haze',(-1.23,.451,1.19),(-.36,2.37,1.785),'78b4ce',53.54,.761)
        area('Left meters',(-1.857,.272,1.622),(-2.371,1.269,1.224),'b9d5ec',68.331,.881)
        area('Steam light',(-1.18,-1.513,1.272),(-.418,.019,.611),'82b4ca',52.016,.814)
        shade=area('Chart on raised glove',loc((-.024,-.596,1.076)),loc((.03,-.574,1.164)),'dafa73',.97,.169)
        shade.data.shape='RECTANGLE';shade.data.size_y=.033
        cam=camera(loc((0,-1.653,1.526)),loc((0,-.226,1.327)),34.66,fstop=6.12)
    from switch_action import pose
    pose(a,cuffs,cam,cap,patient,refl,smile,origin)
    a.report()
    Set.scene.view_settings.exposure=-.836


def dermis(a):
    """Small highlights and pores in the surface normal for the extreme close-ups."""
    mat0=a.head.rig['o'].data.materials[0]
    t=mat0.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    xyz=newnode(t,'ShaderNodeTexCoord',(-933,-896)).outputs['Object']
    noise=variation(t,xyz,1337,3.786,.553,(-632,-904),.26)
    b=newnode(t,'ShaderNodeBump',(-314,-901))
    socket(b,'Strength',.379);socket(b,'Distance',.000123)
    t.links.new(noise,b.inputs['Height']);t.links.new(b.outputs[0],bs.inputs['Normal'])
    rough=ramp(t,noise,[(.168,(.377,)*3),(.682,(.594,)*3)],(-271,-1083))
    t.links.new(rough,bs.inputs['Roughness'])
    if a.who=='doctor' and Set.shot in (28,30,33,34):
        from silver import aged_face
        aged_face(a)
def eyes():
    sky('788886',.087)
    with group('Nagi • the decision'):
        a=Actor('nagi',mask=True,wind=.11)
        dermis(a)
        a.head.mask.location.z-=.00587
        detail=eye_details(a)
        from resolve import waterline,complexion
        waterline(a);complexion(a)
        cam=camera((0,-.841,1.542),(0,-.11,1.528),15.391,fstop=18.11)
        area('Overhead tube',(-.091,-.377,1.835),(0,-.084,1.513),'bdf1ff',1.711,.231)
        area('Half light',(-.31,-.382,1.427),(0,-.079,1.516),'c4cede',1.131,.237)
        area('Silver',(.345,-.32,1.587),(0,-.081,1.524),'b3cbc5',.977,.241)
        area('Blue from above',(.177,.173,1.849),(0,-.086,1.538),'5a9bab',1.214,.301)
        area('Glow',(0,-.55,1.427),(0,-.072,1.542),'afcce0',.519,.244)
        for s in (-1,1):
            light('SPOT','Reflection',(.069*s,-.251,1.547),(.032*s,-.09,1.532),'cef189',.573,.016,8.833)
    for f in Set.frames(1):
        t=timeat(f)
        look=path(f,(1,(0,-.211)),(5,(0,0)),(7,(9.157,.376)),(11,(13.772,2.77)),(15,(14.432,5.191)),(17,(12.84,8.69)),
                (19,(-.863,9.613)),(23,(-15.983,6.914)),(25,(-19.415,6.713)),(35,(-19.101,6.021)),
                (37,(-8.42,3.452)),(41,(-8.02,2.417)),(43,(-.37,.01)),(53,(-.94,.03)),(57,(.14,.131)),(72,(-2.461,1.12)),
                (86,(-.241,1.679)),(102,(-1.736,2.826)),(120,(-1.38,3.529)))
        converge=1.6*ease(f,5,9)*(1-ease(f,19,24))-1.52*ease(f,33,37)*(1-ease(f,41,44))
        settle=path(f,(1,-1.257),(7,-2.147),(13,-1.64),(17,-.517),(19,1.466),(24,-.42),
                    (33,2.471),(38,4.133),(42,1.493),(45,.21),(60,-3.924),(74,-.134),(86,3.067),(99,2.184),(116,.071))
        look=(look[0]+.67*converge,look[1]+settle*.764)
        tense=.55*ease(f,45,64)+.45*ease(f,65,99)
        pitch=.413*cos(1.67*t)-.223+1.09*tense+3.07*ease(f,97,120)
        a.pose(f,hip=(.0004*cos(t*2.83),.0,.866+.0011*sin(t*2.9)),head=(pitch,-.33*cos(t*1.3),.377*sin(t*4)),
            look=look,brow=.972*tense,blink=.128*tense+.089*ease(f,92,118))
        for k in detail:k.value=tense;key(k,f,'value')
        position=V((.0002,-.845+.009*tense,1.537))+sway(t,.009)
        shoot(cam,f,position,(.00029+.000582*ease(f,35,59),-.09,1.5283-.0005*tense+.000673*ease(f,97,120)-.000491*ease(f,10,19)*(1-ease(f,19,31))-.000671*ease(f,35,42)*(1-ease(f,43,58))),14.377,a.wp((0,-.084,.046)))
    from resolve import skin_reference
    skin_reference(a)
    mark('To the side',.323);mark('Up',.753);mark('Back to centre',1.75);mark('Resolve',3.51)
    a.report()
    Set.scene.view_settings.exposure=-.667


def controller():
    sky('344f59',.162)
    r=Piping();gallery(r);clutter(r)
    origin=V((-.526,-2.618,0))
    with group('Console, chair and pendant'):
        from silver import hand_off,finger_pose
        contact=jget(SRC/'pendant.json')
        a=Actor('doctor',wind=.117)
        a.face.scale=(1.153,1.111,1.146)
        a.head.specs.location=(0,-.081,.093)
        a.head.specs.rotation_euler.x=-.367
        a.width=1.011
        a.torso.scale.x=.978
        sc=a.scale
        def loc(u):return origin+sc*V(u)
        chair(r,origin,4.5).scale=(sc,)*3
        hanging_coat(a,.496)
        dermis(a)
        smile=villain_smile(a);smile.slider_min=-1
        cuffs=latex_cuffs(a)
        side=empty('Console • side',loc((-.547,-.571,-.054)),rot=(0,0,29.732))
        side.scale=(sc,)*3
        table=aged('Screened steel desk','6f8080','4d3630',stretch=(1.772,1.49,.871),rough=.515,scale=9.876)
        box('Console body',(.0,.0,.608),(.662,.785,.221),r.fair,side,.014)
        box('Metal panel',(.0,.0,.716),(.671,.796,.022),table,side,.0072)
        box('Stand',(0,.016,.283),(.614,.734,.584),r.dark,side,.019)
        for x in [-.302,.302]:
            for y in [-.349,.354]:
                cyl('Counterbore',(x,y,.7271),.008,.0013,r.gasket,side,22)
                cyl('Hex bolt',(x,y,.728),.006,.002,r.nickel,side,6,bev=.00042)
        panel=empty('Digital panel',(.053,.242,.757),side,rot=(14,0,0))
        b=Batch('Adjustments',panel)
        b.b((0,0,-.031),(.461,.272,.071),r.panel)
        for j in range(4):
            x=-.143+.092*j
            for k in range(3):
                y=.067*(k-1)
                b.b((x,y,.009),(.076,.042,.012),r.gasket)
                b.b((x,y,.017),(.062,.032,.005),r.nickel if j%2 else r.pale)
                if j%2==0:b.b((x-.013,y,.021),(.002,.027,.0016),r.dark,(0,0,15-j*12))
                else:b.pipe((x,y,.019),(x,y,.029),.012,r.gasket,10)
        b.done(.003)
        switch=held_trigger(r,a.root)
        cyl('Transparent inspection tube',(-.081,-1.082,.513),.166,2.718,fluids()[0],n=52,rot=(90,0,0))
        cyl('Pipe',(-.081,-3.803,.513),.161,2.926,r.paint,n=42,rot=(90,0,0))
        b=Batch('Collars')
        r.flange(b,(-.081,-2.419,.513),(0,1,0),.161)
        r.flange(b,(-.081,-3.517,.513),(0,1,0),.16)
        b.done()
    with group('Eye contact'):
        area('Backlit glass',loc((.489,.922,1.201)),loc((.297,.736,.617)),'c0e172',3.337,.417)
        area('Cool strip',loc((-.688,-.417,1.916)),loc((0,-.13,1.169)),'e2f5fc',44.465,.631)
        area('Back light',loc((.399,.399,1.756)),loc((0,-.041,1.231)),'96d4e8',33.772,.456)
        area('Catch',loc((.281,-1.018,1.417)),loc((0,-.03,1.086)),'fff2e4',6.414,.592)
        point('Panel wash',loc((-.416,-.511,.992)),'9bc6d3',1.225,.311)
        cam=camera(loc((.497,-2.085,1.218)),loc((0,-.157,1.026)),41.8,fstop=6.417)
    for f in Set.frames(1):
        t=timeat(f);look=ease(t,.316,1.384)
        lift=ease(t,3.278,4.762)
        yoke=ease(t,1.283,3.366)
        turn=-8.431+9.286*look-1.622*yoke+3.381*lift
        torso=Q((9.747+5.321*yoke-2.177*lift+.66*sin(t*2.135),-2.698+.986*look,turn))
        head=Q((-9.35+1.471*yoke-3.916*lift+1.586*sin(1.778*t),2.381-2.133*look-2.149*lift,
                -7.621+16.186*look-1.73*lift+.748*sin(2*t)))
        hip=V((-.001-.012*look+.003*sin(t*1.41),.0,.5+.006*sin(2*t)))
        feet={-1:((-.225,-.453,ANK),(0,0,-16),(-.226,-1,0),(-.131,-.39,.51)),
              1:((.214,-.476,ANK),(0,0,13),(.289,-1,0),(.168,-.388,.511))}
        p=V(path(t,(0,(-.321,-.567,.69)),(2.617,(-.321,-.567,.69)),(3.294,(-.271,-.552,.69)),
                   (3.744,(-.239,-.569,.734)),(4.241,(-.204,-.582,.816)),(4.771,(-.178,-.573,.943)),(5.116,(-.18,-.57,.948))))
        q=spin(t,(0,(0,0,-16.76)),(2.487,(0,0,-16.76)),(3.281,(0,0,2.511)),(3.68,(-11.85,0,7.164)),
               (4.211,(-42,4,12.18)),(4.86,(-67.18,-4.991,17.15)),(5.131,(-69,-5.71,18.162)))
        put(switch,f,p,q)
        palm,r0=hand_off(f,contact)
        wrist=p+q@palm
        arms={-1:(wrist,q@r0,.24,.181,(-.461,.271,-.618)),
              1:((.246,-.194-.041*yoke,.731-.021*lift),fingers_along((.322,-.161,-1),(.918,-.498,-.013)),[.252,.283,.326,.356,.901],.101,(.129,.891,-.718))}
        a.pose(f,origin,hip=hip,torso=torso,head=head,feet=feet,arms=arms,blink=blinkat(t,.732,2.945)+.067*look,
                jaw=.098-.077*look+.061*lift+.011*sin(3.8*t),closed=.801+.198*look-.728*ease(t,2.692,4.436),
                brow=.468*(1-look),look=(2.33+1.29*look,1.123+3.045*sin(t*1.351)))
        finger_pose(a,f,contact)
        smile.value=-1.0+1.496*ease(t,.72,1.992)+.241*lift;key(smile,f,'value')
        set_cuffs(a,cuffs,f)
        w=ease(t,-.54,5.482)
        pos=loc((.358-.052*w,-2.168+.302*w,1.439-.031*w))+sway(t,.545)
        tar=loc((-.178+.057*w+.0143*ease(t,.328,1.639),-.181,1.001+.027*w))
        shoot(cam,f,pos,tar,42.587-1.317*w,a.wp(),.317*cos(1.577*t))
    a.report()
    mark('Turns',.684);mark('Grasps',2.11);mark('Lifts',3.759);mark('Raises the switch',4.71)
    Set.scene.view_settings.exposure=-.649
