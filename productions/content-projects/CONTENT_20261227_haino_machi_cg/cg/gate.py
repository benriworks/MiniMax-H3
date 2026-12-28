"""C36, exit through opposing steel doors. All positions are in the camera's space in metres."""
from response import *
from threshold import advance,dressing

def leaf(r,side):
    g=empty('Door leaf '+('L' if side<0 else 'R'))
    b=Batch('Pressed panels',g)
    light=aged('Oxidized sheet','737e7d','464746',(.61,1.871,.682),.466,6.83)
    outer=corroded('Door steel','485554','783912',4.69)
    centre=aged('Sunk panel','485556','27383c',(.732,2.146,.618),.769,7.612)
    b.b((side*.47,.007,1.624),(.939,.076,3.229),centre)
    b.b((side*.069,-.04,1.629),(.138,.061,3.236),light)
    b.b((side*.016,-.055,1.638),(.023,.068,3.25),r.ring)
    b.b((side*.889,-.033,1.632),(.103,.067,3.231),outer)
    for z,h in [(.066,.105),(1.058,.119),(2.059,.108),(3.147,.213)]:
        b.b((.492*side,-.032,z),(.729,.078,h),light)
    for j,(z0,z1) in enumerate([(.106,1.007),(1.109,2.009),(2.109,3.042)]):
        pts=[(.14,z0),(.285,z0),(.14,z0+.17)] if j==0 else [(.14,z1),(.14,z1-.169),(.31,z1)]
        b.geo([(side*x,-.071,z) for x,z in pts]+[(side*x,-.029,z) for x,z in pts],
              [(0,1,2),(5,4,3),(0,3,4,1),(0,2,5,3),(1,4,5,2)],light)
        for i in range(6):
            for x in (.112,.859):
                z=z0+(z1-z0)*(i+.26)/5.531
                b.pipe((side*x,-.067,z),(side*x,-.079,z),.0076,r.dark,8)
        b.b((.832*side,-.051,(z1+z0)/2),(.014,.016,z1-z0),r.ring)
    # A welded pull and a second latch lower on the right leaf.
    x=.078*side
    for z in [1.227,1.444]:
        b.b((x,-.078,z),(.044,.012,.056),r.ring)
        b.pipe((x,-.101,z),(x,-.156,z),.011,r.nickel,16)
    b.pipe((x,-.155,1.224),(x,-.155,1.446),.014,r.nickel,18)
    if side>0:
        for z in [.317,.459]:
            b.pipe((x,-.076,z),(x,-.126,z),.012,r.dark,12)
        b.pipe((x,-.126,.317),(x,-.126,.459),.013,r.ring,16)
    for x in [.118,.696]:b.b((side*x,.0,.016),(.112,.121,.032),r.dark)
    b.done(.0021)
    rng=random.Random(1673+side)
    rust=mat('Loss of paint','543a2b',.873,grain=.511,scale=57,bump=.000617)
    chips=Batch('Edge scuffs',g)
    for _ in range(15):
        x=rng.uniform(.049,.123);z=rng.choice([rng.uniform(.062,.243),rng.uniform(.928,1.746),rng.uniform(2.734,3.047)])
        for i in range(rng.randint(3,22)):
            dx=rng.gauss(x,.013);dz=rng.gauss(z,.046)
            if not .037<dx<.131:continue
            rad=rng.uniform(.0014,.0088)
            chips.geo([(side*(dx+rad*cos(t)),-.0711,dz+1.341*rad*sin(t)) for t in angles(6)],[(0,1,2,3,4,5)],rust)
    chips.done()
    return g
def lower_plant(r,b,s):
    x=.963*s
    b.b((s*.979,-3.188,.071),(.52,.742,.179),r.dark)
    b.b((s*.972,-3.348,.153),(.48,.393,.085),r.ring)
    lining=mat('Soot on brick','0c1216',.913,.0,grain=.619,scale=49,bump=.0016)
    socket(next(g for g in lining.node_tree.nodes if g.type=='BSDF_PRINCIPLED'),'Specular IOR Level',.013)
    b.b((s*1.096,-2.114,1.697),(.171,3.777,3.434),lining)
    for k in range(5):
        b.b((s*1.011,-2.093-.211*k,1.741),(.043,.024,3.432),lining)
    r.run(b,(s*1.013,-7.21,.483),(s*1.013,-2.293,.483),.218,2,lining)
    b.b((s*1.263,-4.127,1.881),(.328,8.963,3.781),r.wall)
    for y in (-.253,-2.11,-3.331,-5.491,-7.349):
        b.b((s*1.115,y,1.771),(.131,.148,3.612),r.dark)
        b.b((0,y,3.561),(2.181,.136,.137),r.dark)
    # Side headers, access clamps, foundation and valves crossing the silhouette of the walls.
    for z,rad in ((.491,.166),(3.295,.119)):
        r.run(b,(x,-5.14,z),(x,-.129,z),rad,3,r.panel)
    for y in [-.572,-1.993,-3.36]:
        b.b((x,y,.142),(.317,.083,.29),r.ring)
        b.b((x,y,.286),(.334,.088,.076),r.ring)
        for c in (-1,1):
            b.pipe((x+.146*c,y,.278),(x+.146*c,y,.607),.009,r.nickel)
    b.b((s*.972,-2.439,.034),(.432,.864,.096),r.dark)
    b.pipe((x,-1.69,.515),(x,-2.171,.515),.238,r.ring,56)
    b.pipe((x,-2.015,.515),(x,-2.108,.515),.279,r.dark,56)
    r.flange(b,(x,-2.194,.515),(0,1,0),.192)
    b.b((x,-2.18,.219),(.271,.147,.311),r.dark)
    b.b((x,-2.171,.106),(.349,.309,.078),r.ring)
    for v in np.arange(0,pi2,.171):
        x0=x+.238*cos(v);z0=.515+.238*sin(v)
        b.pipe((x0,-1.833,z0),(x0,-2.098,z0),.0061,r.dark,6)
    if s<0:
        r.run(b,(x,-1.643,.647),(x,-1.643,2.779),.062,2,r.dark)
        r.valve(b,(x,-1.643,1.103),(1,0,0),.041,.09)
        r.run(b,(-.526,-6.91,.063),(-.526,-1.321,.063),.046,1,r.dark)
        b.b((-.888,-1.815,1.116),(.248,.084,.164),r.dark)
        line('Cable',[(-.81,-1.71,1.168),(-.777,-1.818,.927),(-.833,-1.832,.801),(-.9,-1.736,.912),(-.926,-1.49,1.199)],.009,r.gasket)
        line('Cable',[(-.957,-1.751,2.091),(-.878,-1.747,1.953),(-.886,-1.767,1.552),(-.858,-1.867,1.223)],.008,r.gasket)
    else:
        r.run(b,(x,-.726,.513),(x,-.726,2.964),.091,4,r.panel)
        r.valve(b,(x,-.726,1.842),(-1,0,0),.058,.143)
        r.gauge(b,(x,-.726,2.068),(-.49,-.872,0),.073)
        b.pipe((x,-.776,.527),(x,-1.497,.527),.184,r.ring,36)
def hall(r):
    r.panel=corroded('Scoured cast iron','3a464c','392418',4.276)
    r.ring=corroded('Pump casing','36494e','453224',8.19)
    r.wall=aged('Soot','212b32','0d1719',(.66,1,.161),.871,3.85)
    r.ground(4.62,18,(0,-2.172))
    grit=masonry('Industrial floor','444b4a',.831,.047,.741,32,.0032)
    box('Dry interior',(0,-4.167,-.017),(4.12,8.265,.037),grit)
    b=Batch('Exit hall')
    b.b((0,-3.951,3.778),(4.751,8.447,.231),r.wall)
    for s in [-1,1]:
        lower_plant(r,b,s)
        b.b((s*1.34,-.087,1.688),(.938,.268,3.44),r.wall)
        b.b((s*.865,-.166,1.644),(.062,.184,3.281),r.ring)
        b.b((s*.841,-.221,1.622),(.032,.092,3.247),r.panel)
        b.b((s*1.284,.212,1.656),(.867,.218,3.316),r.fair)
        b.b((s*.873,.087,1.663),(.036,.073,3.317),r.nickel)
    b.b((0,-.197,3.408),(3.172,.361,.47),r.dark)
    b.b((0,.136,3.266),(3.157,.342,.218),r.ring)
    b.b((0,-.134,3.156),(1.723,.231,.054),r.nickel)
    for y in [-.107,.107]:
        b.b((0,y,-.002),(2.432,.018,.0071 if y<0 else .00416),r.nickel)
    b.done(.0032)
    # Sunlit projecting lintel and converging lines of the next courtyard.
    wall=aged('Chalk wall','e5d7c3','b09c7c',(.752,.248,.485),.937,8.177)
    plaster=next(g for g in wall.node_tree.nodes if g.type=='BSDF_PRINCIPLED')
    socket(plaster,'Emission Color',color('ffebca'));socket(plaster,'Emission Strength',1.117)
    bright=mat('Light well','ffeacd',.711,glow=8.16)
    b=Batch('Dusty courtyard')
    b.b((0,5.943,1.461),(9.713,.32,2.967),wall)
    b.b((0,5.749,2.951),(9.314,.439,.187),wall)
    b.b((0,6.24,4.241),(13.22,.197,6.777),bright)
    for i in range(-4,5):
        b.b((.883*i,5.691,1.44),(.139,.11,2.817),wall)
        b.b((.843*i,5.676,2.239),(.063,.094,.041),r.fair)
    for y in [1.47,3.624]:
        for s in (-1,1):
            b.b((s*1.831,y,1.741),(.304,1.029,3.641),wall)
    b.done()
    dressing(r)
    return [leaf(r,s) for s in (-1,1)]


def gateaperture(t):
    # Full width of daylight in the reference, in screen fractions at 270 px.
    d=[(1,77),(39,77),(41,76.8),(49,71.5),(53,68),(58,62.5),(63,55.2),
       (68,48.0),(73,39.5),(78,31.5),(83,24.8),(88,19),(93,13.2),(98,8.8),
       (103,5.2),(108,2.5),(112,1.5),(117,1.25),(120,1.25)]
    f=round(t*24)+1
    lo=float(np.interp(f,[a for a,b in d],[b for a,b in d]))
    return .005*(lo-.271-.347*sat(lo/60))
def exit_gate():
    with group('Hallway and steel doors'):
        doors=hall(Piping())
        sky('95bbcd',.019)
        sun((1.317,2.777,3.36),'fff0d1',7.184,8.7)
        area('Light well',(0,2.286,4.382),(.093,4.885,1.271),'fff2d4',1733,3.66)
        area('Front of the building',(-.679,4.679,2.737),(-.069,0,1.352),'ffebcc',286.81,1.215)
        area('Afterlight',(.166,-2.441,3.295),(0,.0,.826),'91c6dc',15.018,1.541)
        area('By the track',(.213,-1.073,1.045),(-.519,-2.851,.533),'6aa6c7',8.211,1.274)
        area('Cool edge',(-.736,-.746,2.614),(-.841,-3.109,.785),'a8d3e9',1.913,.803)
        bounce=area('Floor bounce',(-.448,-.295,.407),(-.84,-2.591,1.182),'ffe2b8',18,.551)
        back=area('Backlight',(.542,1.684,2.691),(.04,-2.481,.717),'ffebc7',414,.828)
        lift=area('Courtyard bounce',(-.281,.137,1.966),(.14,2.316,1.432),'fff0d7',183,.643)
        shaft=point('Shaft of late light',(.027,-.173,2.239),'ffebc7',15,.372)
        m=vapor_material('Dust at the door','ffe8bc',.485,.002,4.141,.365,(-.051,-.077,.061))
        flood=vapor_material('Day','ffe7bb',.188,1.571,2.349,.445,(-.01,.036,.007))
        plume('Daylight',(0,1.863,1.124),(2.714,4.717,6.041),flood)
        cloud=plume('Faint dust at left',(-.393,-.223,1.746),(1.604,1.837,3.537),m)
        plume('Particles in sun',(-.832,-.611,1.871),(.983,1.426,2.883),m)
        rng=random.Random(3383)
        dust=mat('Lit dust','fff4d2',.68,.15,glow=.573,alpha=.508)
        blade=area('Through the gap',(.013,-.176,1.53),(.015,.038,1.53),'bfdfff',2.43,.014)
        blade.data.shape='RECTANGLE';blade.data.size_y=2.862
        toe=point('Light under door',(.013,-.053,.055),'e0eeff',1.11,.064)
        near=area('Handle reflection',(.571,-1.287,2.219),(.592,-.077,1.161),'90bfd3',3.02,.417)
        aisle=area('Rim on ironwork',(.066,-.619,2.896),(.244,-1.942,1.347),'c3e2f1',9.762,1.448)
        floor=area('Pool at the door',(.101,-.544,.714),(.081,-1.169,-.034),'c3e1ff',1.663,.11)
        floor.data.shape='RECTANGLE';floor.data.size_y=.961;floor.data.size=.437
        floor.data.spread=R(118)
        keyL=area('Warm on the inner wall',(-.398,-.487,1.346),(-.703,-.081,1.611),'ffe7c5',14,.594)
        keyR=area('Cold on the inner wall',(.461,-.638,1.364),(.614,-.061,1.526),'c7d9e9',13,.562)
        keyL.data.spread=R(117);keyL.data.size=.181;keyL.data.shape='RECTANGLE';keyL.data.size_y=1.061
        keyR.data.spread=R(129)
        glint=light('SPOT','Sun across the threshold',(.191,.091,.751),(-.478,-.539,-.03),'ffe4b8',2,.023,28)
        glint.data.spot_blend=.819
        blue=area('Spill on the back',(-.273,-2.762,2.17),(.069,-.231,.953),'b8d9ec',3.237,1.168)
        shoulder=area('Hood rim',(-.46,-1.445,1.954),(.151,-.122,1.343),'ffdfb8',3.47,.915)
        edge=area('Rim of the door',(-.516,-.563,.942),(-.851,-1.737,.839),'ffefd3',2.817,.213)
        edge.data.shape='RECTANGLE';edge.data.size_y=1.369
        grains=empty('Updraught')
        for i in range(162):
            p=(rng.uniform(-.966,.667),rng.uniform(-1.762,-.208),rng.uniform(.133,2.861))
            o=ball('Speck',p,rng.uniform(.00091,.0033),dust,grains,n=6,k=4)
            o.visible_shadow=False
        cam=camera((0,-9.633,.761),(0,.041,.761),27.998,fstop=10.61,focus=9.574)
        cam.data.shift_y=.1556
    with group('Into the light'):
        a=Actor(mask=True,wind=.236)
        hood_laces(a,-10)
        back_silhouette(a)
        for f in Set.frames(1):
            t=timeat(f)
            half=gateaperture(t);w=sat(half/.385)
            for s,g in zip((-1,1),doors):
                put(g,f,(.0374-.0225*ease(t,2.471,4.46)+s*half,0,0))
            # The dark hall receives only the spill coming through the shrinking aperture.
            for lamp,power in [(bounce,2.942*w**1.046),(back,129*(.376+.624*w)),(shaft,5.714*w**1.227),
                              (keyL,(8.991-1.976*ease(t,1.095,1.644))*w**1.396),(keyR,3.683*w**1.13+.426),
                              (shoulder,22.999*exp(-((t-1.509)/.461)**2)+3.11*w),(glint,14.71*w**.724),(blue,4.116+8.718*ease(t,.679,1.58)*w),(edge,2.619*w+.196),(near,1.133*w+.281),
                              (floor,(11.84+15*w)*(1-w)**1.19+.092),(aisle,5.167*w+1.807),
                              (lift,194*ease(t,1.398,2.673)+77*ease(t,2.543,3.365)),(blade,.426*ease(t,3.44,4.622)),(toe,.356*ease(t,3.42,4.663))]:
                lamp.data.energy=power;key(lamp.data,f,'energy')
            put(grains,f,(-.029*t,.013*t,.066*t),sc=.847+.127*w)
            put(cloud,f,(-.736-.019*t,-.462,1.227+.112*t),sc=(.992,1.312,4.07))
            y,phase,travel=advance(t)
            a.pose(f,(.032,y,0),(0,0,180),**travel,
                    head=(3.241+.852*sin(2*pi2*phase),-1.417*sin(pi2*phase),-.777*cos(phase*pi2)),
                    blink=blinkat(t,2.134),brow=.171)
    a.report()
    mark('Crosses the threshold',1.589);mark('Doors close in',1.667)
    mark('The last sliver of sun',4.246);mark('At the stops',4.625)
    Set.scene.view_settings.exposure=-.47


def back_silhouette(a):
    a.face.scale=(1.188,1.181,1.182)
    a.width=.894
    a.hood.root.scale=(1.065,1.058,1.17)
    a.hood.root.location.z+=.0184
    a.torso.scale=(.947,1.058,.984)
    jacket,lining,jeans=fabric('nagi')
    def bag(i,angle,v):
        v.x+=.00458*sin(4*angle+37*v.z)
        v.y+=.00467*sin(6*angle+31*v.z)
        v.z+=.006*cos(4*angle+14*v.z)
        return v
    lathe('Gathered waist',[(-.057,.147,.124),(-.044,.168,.128),(-.024,.176,.138),
             (.014,.176,.139),(.036,.179,.136),(.052,.187,.15),(.081,.191,.15),
             (.118,.175,.128),(.146,.181,.133),(.229,.153,.112),(.311,.156,.116)],
             jacket,a.body,n=48,soft=1,fn=bag)
    lathe('Neck opening',[(-.166,.071,.054),(-.141,.121,.086),(-.106,.141,.103),
             (-.089,.14,.11),(-.060,.118,.108),(-.052,.097,.095)],jacket,a.hood.root,n=48,soft=1,fn=bag)
    for s in (-1,1):
        # Add volume through the lower leg and gather the hems above the boots.
        for o in a.root.children:
            if o.type!='MESH' or o!=a.rig.objects['leg',s]:continue
            for v in o.data.vertices:
                h=v.co.z
                scale=1+.096*ease(h,.014,.159)+.165*ease(h,.411,.622)+.179*ease(h,.639,.714)*(1-ease(h,.739,.8))+.039*cos(96*h+1.1*s)
                v.co.x*=scale;v.co.y*=scale
                if .42<h<.61:v.co.x+=.004*sin(82*h)
        a.hands[s].root.scale=(1.084,.917,1.111)
    hair=mat('Nape','0f171b',.544,grain=.431,scale=86,bump=.00039)
    rng=random.Random(933)
    vs=[];fs=[]
    for i in range(372):
        t=rng.uniform(-1.704,1.704)
        radius=rng.uniform(.066,.088)
        size=rng.uniform(.00041,.0042)
        length=rng.uniform(.041,.078)-.011*sin(t*7)+.017*cos(t)
        offset=rng.uniform(-.019,.019)
        for k in range(9):
            u=k/8
            x=(radius+.018*u)*sin(t)+offset*u*u
            y=(.104+.009*u)*cos(t)+.007+.009*sin(k*.8+t*11)*u
            z=.056-u*(.054+length)
            w=size*max(.019,cos(pi*u*.5))
            a1=len(vs)
            for side in [-1,1]:
                vs.append((x+w*side*cos(t),y-w*side*sin(t),z))
            if k:fs.append((a1-2,a1,a1+1,a1-1))
    mesh('Strands along the nape',vs,fs,hair,a.face,smooth=True)
    for s in [-1,1]:
        for j in range(89):
            m=j%5;t=rng.random()
            start=.063+.016*t
            tip=.092+.0082*t+.0036*m+.0019*sin(52*t)
            y=.069-.073*t
            line('Fringe of hair',[(s*start,y,.066),((start+.006)*s,y+.015,.037),
                 (s*(.081+.0121*t),y+.028,.009),(s*(tip-.009),y+.037,-.009+m*.003),
                 (s*tip,y+.041,-.039+.009*m-.009*cos(27*t))],
                 rng.uniform(.000337,.001927),hair,a.face,1,True,False,[1,.961,.71,.412,.024])
        for j in range(57):
            x=rng.uniform(.059,.078)*s
            y=rng.uniform(-.043,.062)
            end=rng.uniform(.072,.093)*s
            line('Side lock',[(x,y,.101),(x*1.13,y-.014,.057),(x*1.24,y+.008,.001),
                (end,y+.021,-.031+rng.uniform(-.013,.021)),(end+rng.uniform(-.011,.012)*s,y+.021,-.055+rng.uniform(-.019,.016))],
                rng.uniform(.00064,.00242),hair,a.face,1,True,False,[.81,1,.92,.44,.03])
        for j in range(27):
            y=rng.uniform(-.023,.079)
            x=rng.uniform(.073,.104)*s
            l=rng.uniform(.005,.032)
            line('Frayed nape',[(x*.87,y,.076),(x,y,.034),(x*1.03,y+.014,-.011),(x+s*l,y+.036,-.024+rng.uniform(-.032,.029))],
                 rng.uniform(.00046,.00116),hair,a.face,1,True,False,[1,.8,.66,.018])
        for j in range(13):
            y=rng.uniform(-.047,.045)
            line('Untidy crown',[(.019*s,y,.149),(.06*s,y,.132),(.082*s,y,.101),(.101*s,y,.071+rng.uniform(-.026,.021))],
                 .00179,hair,a.face,1,True,False,[1,.9,.7,.03])
