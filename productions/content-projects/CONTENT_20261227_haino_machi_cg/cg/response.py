"""The final choice. Floor-level action and the matching reverse close-up."""
from plant import *
from skirmish import sleeve_seams,water_surface,residue

def reservoir(r,wide=True):
    sky('4a656d',.128)
    ground=r.ground(10,20,(0,5.1),wet=wide)
    if wide:water_surface(ground)
    residue(ground,wide)
    b=Batch('Service hall')
    for s in (-1,1):
        x=-2.863 if s<0 else 3.756
        b.b((x,4.371,1.851),(.238,19.681,3.921),r.wall)
        for i in range(8):
            y=i*1.971-1.224
            b.b((x-.073*s,y,1.874),(.322,.266,3.749),r.dark)
            b.b((.44,y,3.371),(6.608,.1,.174),r.panel)
    b.b((.191,5.141,3.631),(6.563,19.721,.193),r.wall)
    b.b((.637,9.771,1.827),(7.867,.236,3.726),r.wall)
    for x in [-1.918,-1.468,-.991,-.305,.151,.684,1.916]:
        r.run(b,(x,-3.614,3.022),(x,9.67,3.022),.084 if x<.3 else .123,6)
    for x in [.947,1.209]:b.b((x,2.881,2.984),(.029,15.125,.083),r.dark)
    for y in np.arange(-2,10,.133):b.b((1.078,y,2.983),(.27,.028,.026),r.nickel)
    for j in range(4):
        y=1.073+3.064*j if wide else -.681+3.121*j
        x=-.167 if wide else .392
        r.strip(b,(x,y,2.358 if wide else 2.219),1.561,power=(55.17 if j>0 else 21.3) if wide else (34.36 if j>1 else 40.1))
        b.pipe((x,y,2.376),(x,y,3.615),.016,r.dark)
    if wide:
        b.b((-1.857,3.317,.118),(1.994,9.237,.238),r.fair)
        b.b((-2.171,.819,.413),(1.083,.341,.761),r.dark)
        b.pipe((-2.066,-.037,1.271),(-2.066,8.776,1.271),.776,r.fair,64)
        b.pipe((-2.066,-.182,1.271),(-2.066,.061,1.271),.809,r.ring,64)
        for y in [.023,1.264,3.572,6.261,8.264]:
            b.pipe((-2.066,y,1.271),(-2.066,y+.056,1.271),.803,r.nickel,64)
            b.pipe((-1.857,y,1.294),(-1.127,y,1.294),.081,r.ring,16)
            b.pipe((-1.127,y,.23),(-1.127,y,2.229),.065,r.panel,18)
            r.flange(b,(-1.127,y,.776),(0,0,1),.066)
            r.flange(b,(-1.127,y,1.073),(0,0,1),.066)
            r.flange(b,(-1.127,y,1.479),(0,0,1),.066)
            r.valve(b,(-1.127,y,1.248),(1,0,0),.092,.099)
            u,v=r.elbow(b,(-1.127,y,2.332),(0,0,1),(-1,0,0),.067,bend=1.63)
            b.pipe(v,(-2.312,y,2.333),.067,r.panel,16)
            b.b((-1.237,y,.266),(.51,.172,.056),r.dark)
        for y in [.863,5.774]:
            a=empty('Indicator cabinet',(-1.122,y,1.709),rot=(0,0,83.41))
            a.scale=(.874,.832,.894)
            b0=Batch('Indicators',a)
            b0.b((0,0,0),(.632,.322,.691),r.fair)
            for x in [-.211,.211]:b0.b((x,.087,-.691),(.043,.071,1.237),r.ring)
            for k in range(3):
                x=(k-1)*.169
                meter(b0,(x,-.162,.192),r,78-5.3*k,lit=k==2)
                for j in range(3):
                    b0.pipe((x,-.162,.012-j*.107),(x,-.193,.012-j*.107),.032,r.dark,16)
                    b0.pipe((x,-.191,.012-j*.107),(x,-.199,.012-j*.107),.021,r.lamp if j==k else r.nickel,16)
            b0.done(.0018)
        r.run(b,(-1.221,-1.13,.731),(-1.221,8.776,.731),.087,4,r.fair)
        r.run(b,(2.136,-1.831,.631),(2.136,9.721,.631),.171,5,r.ring)
        for y in np.arange(0,9,2.96):
            motor(r,(2.014,y,.0),yaw=0)
        b.b((-.094,8.836,.122),(5.892,1.121,.242),r.fair)
        switch_bank(r,(-.032,8.663,.272),yaw=0,count=6,desk=False)
        for y in [2.961,6.113,9.002]:
            b.b((.116,y,2.911),(3.516,.129,.146),r.fair)
            r.run(b,(-1.312,y*.711,2.717),(2.416,y*.711,2.717),.122,3)
    else:
        b.b((0,3.921,1.598),(5.943,.356,3.74),r.wall)
        for x in np.linspace(-2.482,2.536,6):
            b.b((x,3.682,1.519),(.17,.212,3.579),r.dark)
            b.b((x,3.677,1.511),(.246,.227,.146),r.panel)
        for x in [-2.16,-1.867,.753,1.816]:
            b.pipe((x,3.327,0),(x,3.327,3.543),.102,r.paint,24)
            r.flange(b,(x,3.327,.663),(0,0,1),.102)
        b.b((.231,3.656,.469),(3.517,.13,.203),r.tarnish)
        for x in [-1.214,-.277,.618,1.312]:b.b((x,3.557,.494),(.018,.038,.022),r.red)
    b.done()
    with group('Backlit vapours'):
        if wide:
            steam((-.067,3.794,1.955),t0=-.367,seed=29,speed=.361,flow=.827,power=.714)
            fog=vapor_material('Burst of steam','b1e3ff',2.316,.827,4.28,.41,(-.376,-.137,.411))
            plume('Boiler steam',(-.089,3.617,2.029),(1.373,1.879,1.163),fog)
            plume('Turbulence',(-.264,4.537,2.178),(.912,1.076,1.31),fog)
            point('Smoke shaft',(-.198,3.82,2.094),'9ad2f8',36,.27)
            area('Tank highlight',(-.466,1.922,2.268),(-1.613,2.623,1.32),'c7eaff',69.816,.552)
            area('Pool light',(-1.031,1.114,2.146),(-1.416,2.811,1.366),'82c4d9',42.318,.707)
            m=vapor_material('Hall mist','d9e68a',.713,.643,2.776,.463,(.22,-.21,.164))
            plume('Back of room',(-.238,6.818,.621),(3.329,4.937,2.779),m)
            point('Neon fog',(-.381,5.877,1.617),'d1de7c',74,.576)
            area('Fog reflector',(.452,6.612,1.721),(-.391,.313,1.01),'ccdf66',83,1.216)
        else:
            m=vapor_material('Flakes','d2df89',3.974,.666,4.716,.369,(-.149,-.053,.213))
            for j in range(6):
                plume('Trailing gas',(-.865+.157*j,1.637+.11*sin(j*6.19),.124+.069*j),(.736,.741,.487+.192*sin(j)+.043*j),m)
            point('Residue',(-.659,1.522,.283),'e1f16c',13.42,.287)
    with group('From the grating'):
        if wide:area('Door light',(.576,-1.767,1.132),(.056,-.099,.573),'9ccfea',28.418,1.631)
        area('Top left',(-.634,-.719,1.973),(.0,-.011,.641),'9aceee',26.597 if wide else 21.6,.907)
        area('Ceiling reflection',(-.231,.081,1.873),(.004,-.097,.833),'74dbf8',9.618 if wide else 6.138,.447)
        area('Edge right',(.794,.698,1.568),(.114,-.04,.798),'95dbfa',34.639,.715)
        area('Eye light',(.036,-1.646,1.042),(.014,-.138,.892),'decfbd',12.318 if wide else 9.26,.438)
        area('End of plant',(-.369,2.081,2.643),(-1.368,.622,.421),'749aab',51,1.118)
        if not wide:
            area('Ventilation',(-.718,1.346,1.856),(.14,3.318,1.048),'3b93bd',72,1.63)
            area('Gas bounce',(-.587,1.364,1.487),(-.612,1.722,.295),'dfef9a',33,.716)
            area('Cool bounce',(.614,-.319,1.771),(.113,.124,.097),'6fc6e6',26,1.212)
    aerial('638083',3.553 if wide else 3.391,18.267,.388 if wide else .337)


def prop_rot(pitch,bank,yaw):
    return ax(2,yaw)@ax(0,pitch)@ax(1,bank)
def prop_floor(q):
    pts=[]
    for y,z,w,h in [(-.649,.053,.019,.019),(-.395,.049,.032,.033),(-.416,.134,.008,.008),(-.072,.14,.028,.027),
           (-.143,-.161,.024,.004),(.046,-.097,.018,.007),(.321,.019,.032,.064),(.0,.055,.032,.044)]:
        for s in [-1,1]:
            for a in [-1,1]:pts.append((q@V((s*w,y,z+a*h))).z)
    return -min(pts)+.002
def prop_action(t):
    # In the cut before the shot the prop turns over from its side and pivots off its tip.
    px,py,pz,pitch,bank,yaw=path(t,
      (0,(-.213,-.239,.035,.0,90,34.17)),(.652,(-.213,-.239,.035,.0,90,34.17)),
      (1.092,(-.313,-.291,.073,4.671,70.83,34.575)),
      (1.461,(-.377,-.326,.245,21.45,39.117,33.151)),
      (1.768,(-.337,-.27,.313,27.31,19.202,32.818)),
      (2.215,(-.253,-.24,.406,41.94,9.4,22.41)),
      (2.695,(-.19,-.218,.521,49.671,5.782,13.341)),
      (3.138,(-.132,-.303,.779,11.86,-2.246,-1.128)),
      (3.587,(-.112,-.299,.764,1.435,-4.096,3.417)),
      (4.249,(-.091,-.303,.736,1.337,-3.678,4.451)),
      (5,(-.088,-.307,.748,1.272,-3.047,4.27)))
    q=prop_rot(pitch,bank,yaw)
    return V((px,py,max(prop_floor(q),pz))),q

@lru_cache(None)
def kneeling():
    return jget(SRC/'kneel.json')
def slide(t):
    a=kneeling()[min(120,max(0,round(24*t)))]
    hip=V(a[:3])
    feet={s:(V(a[i:i+3]),a[i+3:i+6],(s*.213,-1,0),V(a[i+6:i+9])) for s,i in [(-1,3),(1,12)]}
    torso=spin(t,(0,(24.116,6.734,3.238)),(.661,(11.402,4.321,-7.924)),
          (1.116,(10.543,-1.97,-14.11)),(1.684,(9.41,-4.071,-6.238)),
          (2.158,(27.186,-13.8,12.271)),(2.769,(22.027,-7.406,-2.184)),
          (3.144,(22.267,-2.184,-30.827)),(3.734,(20.336,-2.814,-32.812)),
          (4.364,(21.884,-2.068,-34.71)),(5,(21.413,-2.149,-34.627)))
    head=spin(t,(0,(-12.21,-9.617,-13.414)),(.646,(.427,-5.418,-6.31)),
        (1.264,(6.421,8.549,11.714)),(1.675,(1.221,3.762,4.85)),
        (2.121,(-21.498,6.351,-9.761)),(2.717,(-18.607,-1.785,1.226)),
        (3.365,(-16.28,-2.612,29.51)),(4.06,(-5.228,-4.679,30.361)),(5,(-5.044,-4.227,30.337)))
    head=ax(0,path(t,(0,8.27),(.786,8.41),(1.667,7.586),(2.193,11.73),(2.962,12.386),(3.391,8.96),(4.638,5.928)))@head
    return hip,torso,head,feet,prop_action(t)
def on_prop(p,q,t=5.):
    arms={}
    for s in [-1,1]:
        h=prop_hand(s,t)
        pole=(-.789,.569,-1) if s<0 else (.16,.39,-1.31)
        arms[s]=(p+q@(V(h[:3])*.001),q@Q(h[3:6]),.63,.083,pole)
    return arms
def grab(t,prop,hip,torso):
    p,q=prop;arms=on_prop(p,q,t)
    target=V(path(t,(0,(.212,.192,.184)),(.577,(.298,.079,.154)),
                    (1.161,(.301,-.085,.169)),(1.804,(.418,-.123,.364)),(2.054,(.336,-.278,.433)),
                    (2.453,(.086,-.461,.372)),(2.769,(-.167,-.48,.348))))
    rot=spin(t,(0,(26,-19,81)),(.887,(20,8,91)),(1.686,(22,-33,87)),(2.017,(32,14,59)),(2.511,(-6,96,-33)))
    reach_left=(target,rot,.243,.417,(.614,.793,-.831))
    arms[1]=blend_limb(reach_left,arms[1],ease(t,1.899,2.366))
    for s in [-1,1]:
        shoulder=hip+torso@V((.175*s,0,.431));d=V(arms[s][0])-shoulder
        if s>0 and d.length>.553 and t<2.073:arms[s]=(shoulder+d.normalized()*.55,*arms[s][1:])
    return arms

def floor_drops():
    """Shallow arcs kicked forward by heels, then the pressure ring and smaller drops at the tip."""
    rng=random.Random(29)
    water=mat('Spray','849eae',.074,.3,glow=.135,alpha=.484)
    white=mat('Sparks of water','e3f6ff',.084,.332,glow=1.24,alpha=.79)
    for i,(t0,p,amt) in enumerate([(-.126,(.224,-.475,.01),1.17),(-.172,(.389,-.498,.01),1.038),(-.092,(.133,-.424,.01),1.04),(-.233,(.241,-.473,.01),.971),(.095,(.186,-.534,.01),1.036),
             (.231,(.152,-.537,.01),1.057),(.413,(.226,-.619,.01),.926),(.681,(.122,-.614,.01),.847),(.602,(.024,-.318,.01),.7),(1.154,(-.057,-.132,.011),.521),
             (1.713,(-.246,-.352,.013),.57),(2.201,(-.026,-.719,.02),.707),(3.398,(.156,-.492,.017),.814)]):
        for j in range(round(213*amt)):
            r=rng.uniform(.000411,.00232)*amt**.44
            o=ball('Droplet',p,r,water if j%4 else white,n=7,k=5);o.visible_shadow=False
            az=rng.uniform(0,pi2)
            origin=V(p)+V((rng.gauss(0,.053),rng.gauss(0,.056),.0))
            vel=V((1.112*cos(az),1.188*sin(az)-.266,rng.uniform(.227,1.931)))*amt
            start=t0+rng.uniform(0,.22)
            for f in sorted(set([1,Set.N]+list(range(max(1,int(start*24)-1),min(Set.N+1,ceil((start+.61)*24)))))):
                u=timeat(f)-start;pos=origin+vel*u-V((0,0,4.905*u*u))
                sz=r if u>0 and pos.z>=0 else .000001
                put(o,f,pos if sz>.00001 else origin,(vel-V((0,0,9.81*u))).to_track_quat('Z','Y'),(sz,sz,sz*(1.252+abs(u)*4.81)))
        for j in range(2):
            g=rng.uniform(.72,1.06)
            ripple=line('Ripple',[(cos(a)*(.99+.038*sin(8*a+j)),sin(a)*g,0) for a in angles(63)],.00336,water,bz=False,loop=True,
                 radii=[max(.001,.223+.677*cos(7*a+i)+.43*sin(4*a)) for a in angles(63)])
            ripple.location=p
            for f in Set.frames(3):
                u=timeat(f)-t0-j*.207;size=.036+.487*u
                put(ripple,f,sc=(size,size, .134*ease(u,.511,.075)) if 0<u<.71 else (.0001,)*3)

def on_floor():
    with group('Waterworks • low angle'):reservoir(Piping())
    with group('Splash and impact'):floor_drops()
    with group('Slide and turn'):
        a=Actor(mask=True,wind=.632)
        dermis(a);sleeve_seams(a)
        a.head.mask.location.z-=.0034
        a.face.scale=(1.049,1.021,1.038)
        prop=rifle(a.root)
        cam=camera((.505,-2.441,.389),(0,0,.43),37.68,fstop=5.7)
        for f in Set.frames(1):
            t=timeat(f)
            hip,torso,head,feet,gun=slide(t)
            # The right hand is still on the floor when she twists her neck
            # towards the console. Move the shoulder girdle with the head.
            tilt=path(t,(0,1.28),(.398,3.54),(.88,6.48),(1.24,6.01),(1.672,2.43),(1.998,.0))
            roll=ax(1,tilt)
            torso=roll@torso
            head=torso.inverted()@roll.inverted()@torso@head
            arms=grab(t,gun,hip,torso)
            a.pose(f,hip=hip,torso=torso,head=head,feet=feet,arms=arms,brow=.816,neck=(.003+.0021*tilt+.038*ease(t,2.707,3.427),-.041-.008*ease(t,3.26,4.78),.595-.008*ease(t,3.26,4.78)),look=(-6.913+5.14*ease(t,1.882,3.448),2.47*cos(t*2.084)+2.268),blink=blinkat(t,.786,2.498))
            put(prop,f,*gun)
            w=ease(t,.958,4.498)
            p=V(path(t,(0,(.558,-1.936,.571)),(1.,(.591,-1.987,.587)),(2.4,(.713,-2.247,.648)),(3.46,(.617,-2.396,.668)),(5,(.529,-2.336,.739))))+sway(t,.698)
            tar=V(path(t,(0,(.034,-.134,.409)),(.861,(.0,-.149,.405)),
                       (1.678,(-.024,-.187,.419)),(2.5,(-.014,-.162,.531)),
                       (3.38,(-.013,-.136,.572)),(4.078,(-.017,-.169,.601)),(5,(-.058,-.157,.61))))
            shoot(cam,f,p,tar,54.226-9.342*ease(t,.887,4.57),a.wp(),.618*sin(2.433*t)+.51*ease(t,3.576,4.718))
    a.report()
    mark('Catches the prop',.547);mark('Turns',1.372);mark('Left hand',2.391);mark('Shoulder',3.614)
    Set.scene.view_settings.exposure=-.629


def timing(o,start,stop):
    for f in sorted(set([1,max(1,start-1),start,stop,min(Set.N,stop+1),Set.N])):
        o.hide_render=not (start<=f<=stop)
        key(o,f,'hide_render')
        o.hide_viewport=o.hide_render
        key(o,f,'hide_viewport')
    return o
def discharge(prop):
    # A single exposed frame as on the picture track. Illumination travels back over her cheek.
    rng=random.Random(552)
    hot=mat('White heat','ffe1a1',glow=25)
    warm=mat('Orange tips','ff8b25',glow=9)
    core=V((0,-.645,.053))
    flash=point('Burst',(.034,-.711,.063),'ff932f',187,.147,parent=prop)
    for f,k in [(1,154.45),(2,0),(Set.N,0)]:
        flash.data.energy=k;key(flash.data,f,'energy')
    veil=vapor_material('Flash haze','ffb853',30.3,7.07,6.238,.355)
    timing(plume('Flash',(.012,-.743,.056),(.193,.339,.154),veil,prop),1,1)
    for j in range(11):
        a=pi2*j/11.+rng.uniform(-.28,.28);r=rng.uniform(.045,.073)
        p=(r*cos(a),-.758+rng.uniform(-.063,.031),.049+r*sin(a))
        timing(plume('Flash • tongue',p,(.085,rng.uniform(.1,.241),rng.uniform(.072,.105)),veil,prop,(rng.uniform(-35,35),0,rng.uniform(-47,47))),1,1)
    for i in range(36):
        t=rng.uniform(0,pi2);l=rng.uniform(.013,.047)
        d=V((cos(t)*l,rng.uniform(-.158,-.041),sin(t)*l))
        ctr=core+d*.51
        o=lathe('Incandescent gas',[(-.51*d.length,.006),(-.17*d.length,.022),(.12*d.length,.012),(.51*d.length,.0004)],warm if i%4==1 else hot,prop,ctr,n=8)
        o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y')
        o.visible_shadow=False
        timing(o,1,1)
    for i in range(12):
        d=V((rng.gauss(0,.047),rng.uniform(-.179,-.059),rng.uniform(-.086,.093)))
        o=tube('Amber',core+d*.476,core+d,.00084,warm,prop,6)
        timing(o,1,1)
def smoke_wisp():
    # Each puff detaches and expands. Density falls faster than its projected area grows.
    rng=random.Random(48341)
    for j in range(8):
        k=j<5
        t0=.253+.053*j if k else .031+(j-5)*.134
        m=vapor_material('Eddies %02d'%j,'77b9de',4.621,.44,5.143,.413,
                         (rng.uniform(-.148,.027),.076,.297))
        vol=next(n for n in m.node_tree.nodes if n.type=='PRINCIPLED_VOLUME')
        amp=vol.inputs['Density'].links[0].from_node.inputs[1]
        p=V((-.043,-.475,.796)) if k else V((-.033,-1.081,.831))
        speed=V((rng.uniform(-.242,.049),rng.uniform(-.117,-.026),rng.uniform(.139,.253)))
        if not k:speed.x-=.097
        o=plume('Curl %02d'%j,p,(.084,)*3,m)
        timing(o,1+ceil(24*t0),1+floor(24*(t0+2.661)))
        for f in Set.frames(2):
            t=max(.001,timeat(f)-t0)
            size=.053+.218*t**.818
            c=p+t*speed+V((.024*sin(6*t+j),.032*cos(6*t),.005*sin(9*t)))
            put(o,f,c,(-18.6*t,19.4*t+j*64.6,32.18*t),
                (size*1.206,size*1.171,size*1.313))
            amp.default_value=(16.67 if k else 5.33)*ease(t,2.637,.26)*ease(t,0,.084)/(1+3.897*t)
            key(amp,f,'default_value')
def casing():
    brass=mat('Brass','c8954e',.208,.787,.21,grain=.275,scale=84,bump=.000031)
    rim=mat('Cut rim','ffe7a0',.264,.71,.32)
    p=empty('Spent casing')
    lathe('Shell',[(-.022,.006),(-.02,.006),(-.019,.005),(-.017,.006),(.011,.0057),
          (.014,.0043),(.021,.0043),(.0211,.0037),(.007,.0037)],brass,p,n=24)
    cyl('Primer',(0,0,-.022),.003,.001,rim,p,16)
    hoop('Rim',(0,0,.021),.004,.00052,rim,p,n=20)
    for item in p.children:timing(item,9,Set.N)
    for f in Set.frames(1):
        t=max(0,timeat(f)-.324)
        # The ejection in this cut is played in slow motion, with progressively smaller bounces.
        t0=.626
        u=t/t0
        if t<t0:
            z=.858+.074*u-.926*u*u
        elif t<t0+.241:
            v=(t-t0)/.241
            z=.006+.232*v*(1-v)
        else:
            v=min(1,(t-t0-.241)/.126)
            z=.006+.044*v*(1-v)
        dist=1.034*(1-exp(-2.812*t))
        x=-.018+.146*dist-.037*ease(t,.58,1.006)
        y=-.419-.081*dist-.015*ease(t,.612,1.112)
        rx=88*ease(t,-.10,.21)+368*min(1,t/.703)+174*ease(t,.702,.899)
        ry=10+401*min(t,1.041)
        rz=13+93*ease(t,.1,1.05)
        z=max(z,.006+.0195*abs((Q((rx,ry,rz))@V((0,0,1))).z))
        put(p,f,(x,y,z),(rx,ry,rz))
def shock():
    with group('Back wall and gas'):reservoir(Piping(),wide=False)
    with group('The shot'):
        a=Actor(mask=True,wind=.196)
        dermis(a);sleeve_seams(a)
        detail=eye_details(a)
        a.head.mask.location.z-=.0039
        a.face.scale=(1.049,1.021,1.038)
        prop=rifle(a.root)
        cam=camera((.947,-3.836,.878),(.02,-.186,.546),18.96,fstop=8.7)
        hip,tr,hr,feet,(p0,q0)=slide(5)
        for f in Set.frames(1):
            t=timeat(f)
            kick=path(t,(0,0),(.043,.023),(.208,1),(.432,.143),(.663,-.31),(.926,.067),(1.538,-.145),(3.318,.024),(5,-.095))
            sway0=path(t,(0,0),(.176,.28),(.454,1),(.79,.479),(1.21,.082),(1.98,.011),(2.977,.16),(5,.026))
            breath=sin(4.41*t-.48)
            h=hip+V((.00087*breath,.002*sway0,.001*breath))
            torso=Q((-4.782*sway0-.61*breath,.937*sway0,-.744*breath))@tr
            head=Q((2.351*sway0+.279*breath,-2.444*sway0,.414*breath))@hr
            aim_delta=-3.229*kick+.598*ease(t,1,2.435)-.234*breath
            q=Q((aim_delta,1.931*kick,.581*kick-.33*breath))@q0
            p=p0+V((.004*kick,.017*kick+.031*sway0,.018*kick-.003*sway0+.003*breath))
            put(prop,f,p,q)
            eyes=path(t,(0,.03),(.121,.043),(.22,.454),(.326,1),(.476,1),(.568,.318),(.656,.04),(1,.0))
            a.pose(f,hip=h,torso=torso,head=head,feet=feet,arms=on_prop(p,q),brow=.733+.142*ease(t,1.4,4.911),blink=eyes,
                   neck=(.042,-.047,.587+.009*sway0),
                   look=(-3.14+1.297*ease(t,2.322,3.4),4.626-.744*breath))
            for b in detail:b.value=.718+.125*ease(t,2.879,4.91);key(b,f,'value')
            w=.31*ease(t,.478,3.59)+.69*ease(t,3.334,5.073)
            cp=V(mix((1.032,-3.885,.982),(.738,-2.563,1.079),w))+sway(t,.138)
            tar=V(mix((-.047,-.132,.544),(-.029,-.153,.757),w))+V((.004*sway0,0,.002*kick))
            shoot(cam,f,cp,tar,20.667-4.098*w,a.wp(),.292*sin(2.71*t))
        a.report()
    with group('Afterglow'):
        discharge(prop)
        casing()
        smoke_wisp()
    mark('Single frame of light',0);mark('Recoil',.208);mark('Blink and casing',.343);mark('Holds her gaze',.841)
    Set.scene.view_settings.exposure=-.594
