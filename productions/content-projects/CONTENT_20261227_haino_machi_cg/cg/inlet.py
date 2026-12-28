"""C25 exterior. West gallery, steel fire stairs, blue road and rising spill."""
from report import *
from atmos import aerial
def edge(y):
    return -.811-.151*ease(y,2.19,6.217)+.306*ease(y,6.884,17.177)-.122*ease(y,22.15,27.98)

def hardstanding():
    rng=random.Random(9466)
    soil=aged('Ground • matted','454f4b','283032',(1,.618,1),scale=8.716)
    road=masonry('Asphalt • damp','2e363e',.784,.096,.51,154.2,.0046)
    stone=aged('Road • patched','25313b','253140',(1,.49,1),scale=7.166)
    b=Batch('Apron')
    b.b((0,14,-.119),(130,160,.237),soil)
    ys=np.linspace(-6.453,46.218,629)
    pts=[]
    for y in ys:
        x=edge(y)
        pts.extend([(-6.231,y,0),(x+rng.uniform(-.023,.021),y,0)])
    b.geo(pts,grid(2,len(ys)),road)
    b.done()
    chips=Batch('Sand, loose aggregate and expansion joints')
    for i in range(412):
        x=rng.uniform(-5.4,-1.406);y=rng.uniform(-2.671,26.91)
        rx,ry=rng.uniform(.015,.31),rng.uniform(.076,.31)
        if i%9==0:rx*=.37;ry*=3.721
        p=[(x+rx*cos(v)*rng.uniform(.419,1.56),y+ry*sin(v)*rng.uniform(.49,1.32),.00012+.0000002*i) for v in angles(15)]
        chips.geo(p,[tuple(range(15))],stone)
    for i in range(4116):
        x=rng.uniform(-1.348,.979);y=rng.uniform(-1.369,8.216)
        h=.002+rng.random()**2*.0097
        if (.381<x<.873 and y<.264) or (x<-.4 and y>1):h*=.341
        p=[(x+h*cos(t),y+.76*h*sin(t),-.001) for t in angles(5)]+[(x,y,.637*h)]
        chips.geo(p,[(j,(j+1)%5,5) for j in range(5)],rng.choice(['343733','5d6354','4f5547','615e52','2a3437','3d4036']))
    sand=mat('Last of the paint','9da099',.823,grain=.414,scale=216,bump=.00042)
    for v in [2.997,8.673,14.773,19.99,26.052]:
        for x in np.arange(edge(v)-.493,edge(v),.013):
            if rng.random()<.066:continue
            h=rng.uniform(.012,.023)
            chips.b((x,v-.089*(x-edge(v)),.00023),(.014,h*2,.0004),sand)
    chips.done()
    # Bent blades lie in clumps parallel to the matted, wind-scoured bank.
    b=Batch('Wet grass')
    palette=['475655','5c6766','6b7570','788582','444d48','415051','8f9190','acb0ad']
    for j in range(19978):
        y=rng.uniform(-2.623,6.719) if j<13903 else rng.uniform(5.1,17.623)
        x=rng.uniform(-.921,1.231) if j<9211 else edge(y)+rng.uniform(-.086,1.03)
        r=sin(2.415*x+sin(y*2.764))*cos(y*6.31-x*4.126)-.417*sin(17*x+y)
        h=rng.uniform(.0251,.084)*(.734+.392*r)
        if -.14<x<.128 or abs(edge(y)-x)<.087:h*=1.333
        if x<edge(y)-.039:h*=.011
        if -.61<x<.81 and -.13<y<.554:h*=.373
        if x<-.866 and abs(x+.996)<.332 and .904<y<2.93:h*=.086
        tone=rng.choice(palette[:6]+palette[2 if r<0 else 4:])
        for i in range(rng.randrange(4,9)):
            a=rng.gauss(1.105,1.596);dr=V((cos(a),sin(a),0))
            w=rng.uniform(.00115,.00351);cross=V((-dr.y*w,dr.x*w,0))
            root=V((x,y,-.0031))+dr*rng.uniform(-.021,.023)
            d=h*rng.uniform(.41,2.176);l=h*rng.uniform(.731,1.437)
            if j%17==0 and not (-.66<x<.95 and y<.52):l*=1.723
            knot=root+dr*d*.347+V((0,0,l*.544))
            tip=root+dr*d+V((0,0,l*rng.uniform(.174,.916)))
            b.geo([root-cross,root+cross,knot+cross*.667,knot-cross*.667,tip],[(0,1,2,3),(3,2,4)],tone)
    b.done()

def railing(b,xa,xb,h,m,height=.866):
    start=V((*xa,h));stop=V((*xb,h))
    for z in [.426*height,height]:
        rise=V((0,0,z))
        b.pipe(start+rise,stop+rise,.018 if z<height else .025,m)
    for v in np.linspace(0,1,1+ceil((start-stop).length/1.071)):
        p=start+(stop-start)*float(v)
        b.pipe(p,p+V((0,0,height)),.019,m)

def buildings():
    r=random.Random(95182)
    plaster=aged('Salt marks','adb8ba','54616a',(2.1,1.674,.266),scale=2.789)
    plinth=aged('Skirting','879599','414951',(1.2,1,.431),scale=6.48)
    tin=corroded('Steel angle','697b80','47332e',4.99)
    alloy=corroded('Service conduits','adb8c1','545042',7.36)
    wall=aged('Tankhouse','909ba2','5d6a6e',(1,.747,.258),scale=7.6)
    iron=corroded('Side rails','6f7b80','313436',4.21)
    door=mat('Blue paint','535f64',.76,grain=.273,scale=69)
    under=mat('Dark recess','131b20',.642)
    b=Batch('Inlet • intake works')
    x=-5.312
    # Blockwork, wet streaks, raised rim and rim railing.
    b.b((x-3.683,8.83,1.735),(7.366,18.49,3.47),plaster)
    b.b((x-3.67,8.836,3.556),(7.64,18.608,.312),plinth)
    b.b((x-3.668,8.842,3.893),(7.492,18.562,.392),wall)
    b.b((x-3.667,8.839,4.101),(7.564,18.633,.049),plinth)
    b.b((x+.002,8.836,.062),(.188,18.609,.121),plinth)
    railing(b,(x+.034,-.12),(x+.034,18.069),4.13,alloy,.728)
    railing(b,(x+.029,18.07),(x-7.2,18.07),4.13,alloy,.728)
    # Penthouse above the long gallery.
    b.b((-7.487,7.87,4.53),(3.78,5.63,1.213),wall)
    b.b((-7.483,7.87,5.169),(3.92,5.691,.08),plinth)
    for j in range(6):
        y=6.137+.707*j
        b.b((-5.584,y,4.513),(.051,.623,1.102),door)
        b.b((-5.553,y,4.513),(.028,.572,.979),under)
        for k in range(12):
            b.b((-5.523,y,4.096+.076*k),(.034,.57,.026),tin,(0,-31,0))
    for j in range(9):
        y=.048+j*2.123
        b.b((x+.029,y,1.697),(.125,.146,3.396),plinth)
        b.b((x+.025,y-.441,1.773),(.056,.019,3.192),'5a6668')
    for y,w,h,sill in [(5.72,1.04,1.96,.039),(7.817,.963,1.634,1.708),(13.193,.873,1.742,.039),(15.644,1.063,1.804,.049)]:
        b.b((x+.061,y,sill+h*.5),(.191,w+.196,h+.104),plinth)
        b.b((x+.162,y,sill+h*.5),(.017,w+.061,h+.036),under)
        b.b((x+.18,y,sill+h*.5),(.023,w-.031,h),door)
        b.b((x+.183,y,sill+h+.139),(.328,w+.234,.078),tin)
        b.b((x+.203,y-.327*w,sill+h*.47),(.064,.188,.03),tin)
        b.b((x+.225,y-.331*w,sill+h*.47),(.057,.036,.085),iron)
        if y>9:
            b.b((x+.202,y,sill+h*.752),(.019,w-.186,.44),under)
            for k in range(8):b.b((x+.222,y,sill+h*.662+.046*k),(.022,w-.158,.022),iron)
    for y in [3.062,6.888,9.946,12.757,16.646,17.956]:
        b.pipe((x+.169,y,.219),(x+.169,y,3.29),.042,alloy,12)
        b.pipe((x+.169,y,.058),(x+.169,y,.231),.061,tin,12)
        for z in [.472,1.731,2.842]:
            b.pipe((x+.169,y,z),(x+.169,y,z+.039),.054,tin,12)
            b.b((x+.071,y,z+.021),(.218,.043,.039),iron)
    for y1,y2 in [(.053,6.891),(9.95,16.638)]:
        for z in [2.948,3.109,3.218]:
            b.pipe((x+.171,y1,z),(x+.171,y2,z),.044 if z>3 else .024,alloy)
            for y in np.linspace(y1,y2,5):
                b.pipe((x+.171,y,z),(x+.171,y+.043,z),.056 if z>3 else .037,tin)
    # Scaffold and the descending metal stair. Visible all the way through the shot.
    a=x+1.122; b0=6.834; b1=8.682; z=1.692
    b.b(((x+a)/2,(b0+b1)/2,z-.082),(a-x+.072,b1-b0+.026,.164),tin)
    for y in [b0,b1]:
        for t in [x+.121,a-.051]:
            b.b((t,y,.792),(.082,.083,1.584),iron)
            b.b((t,y,.063),(.239,.223,.122),plinth)
            b.b((t,y,.155),(.125,.132,.054),tin)
            b.pipe((t,y,.164),(t,y+.376,1.52),.021,iron)
    railing(b,(a,b0),(a,b1),z,iron,.583)
    railing(b,(x,b0),(a,b0),z,iron,.583)
    for t in [a,x+.169]:
        for rise in [-.061,.297,.613]:
            b.pipe((t,b1,z+rise),(t,b1+2.282,.051+rise),.018 if rise>0 else .055,tin)
        for i in range(4):
            start=V((t,b1+.758*i,z-.543*i))
            b.pipe(start,start+V((0,0,.613)),.018,tin)
    for i in range(10):
        b.b((a-.469,b1+.104+.229*i,z-.138-.1642*i),(.948,.23,.042),iron)
        b.b((a-.466,b1+.22+.229*i,z-.151-.1642*i),(.941,.022,.024),alloy)
    # Projecting entrance beneath the main eaves of the tank block.
    x1=-3.451; ya=15.72; yb=19.861
    exterior=aged('Wing • chalked paint','b4c1c3','859499',(1,1,.3),scale=4.12)
    b.b((x1-1.439,(ya+yb)/2,1.518),(2.876,yb-ya,3.036),exterior)
    for top in (3.077,3.589):
        b.b((x1-1.436,(ya+yb)/2,top),(3.173,yb-ya+.246,.097),alloy)
        b.b((x1-1.439,(ya+yb)/2,top-.081),(3.052,yb-ya+.205,.088),iron)
    b.b((x1-1.495,(ya+yb)/2,3.291),(2.866,yb-ya-.14,.502),plinth)
    b.b((x1-1.233,ya+.014,1.186),(1.151,.233,2.372),plinth)
    b.b((x1-1.233,ya-.128,1.153),(.983,.101,2.307),door)
    for t in [ya+.211,ya+1.941,yb-.365]:
        b.b((x1+.065,t,1.515),(.147,.293,3.042),exterior)
        b.pipe((x1+.128,t+.213,.057),(x1+.128,t+.213,3.556),.053,alloy,12)
        b.b((x1+.128,t+.213,.152),(.156,.222,.273),tin)
        for j in range(4):
            z=.582+j*.748
            b.pipe((x1+.128,t+.213,z),(x1+.128,t+.213,z+.056),.067,tin)
    b.b((x1+.059,ya+1.122,1.137),(.134,1.158,2.359),plinth)
    b.b((x1+.135,ya+1.122,1.147),(.039,1.028,2.263),door)
    for i in range(2):
        b.b((x1+.149,ya+1.132,1.692+i*.173),(.029,.32,.086),tin)
    for t in (2.631,2.797):
        b.pipe((x1-2.492,ya-.121,t),(x1+.083,ya-.121,t),.032,tin,12)
    # Rooftop duct stack and lateral pump house.
    for j,(xf,y0,y1,h) in enumerate([(-4.666,18.13,22.306,3.192),(-3.976,22.3,34.62,5.958),
                                     (-3.432,34.684,40.771,3.694),(-.521,41.11,57.735,2.193)]):
        m=wall if j==1 else plaster
        b.b((xf-4,(y0+y1)/2,h/2),(8,y1-y0,h),m)
        b.b((xf-4,(y0+y1)/2,h),(8.191,y1-y0+.085,.177),plinth)
        for yy in np.linspace(y0+.121,y1-.113,max(2,int((y1-y0)/1.727))):
            b.b((xf+.027,yy,h/2),(.147,.206,h),plinth)
            b.pipe((xf+.139,yy+.167,.184),(xf+.139,yy+.167,h+.101),.068,alloy)
            for k in range(1,int(h*1.29)):b.pipe((xf+.139,yy+.167,k*.754),(xf+.139,yy+.167,k*.754+.072),.091,tin)
        if j==1:
            railing(b,(xf,22.35),(xf,34.53),h+.107,iron,.739)
            railing(b,(xf,22.35),(xf-7.653,22.35),h+.107,iron,.739)
            for t in [.321,.695,2.106,4.542,5.661]:
                b.pipe((xf+.31,y0,t),(xf+.31,y1,t),.064,tin)
            for t in [-5.072,-5.412]:
                b.pipe((t,22.07,.071),(t,22.07,6.651),.034,alloy)
            for k in range(22):
                b.pipe((-5.091,22.07,k*.287+.268),(-5.399,22.07,k*.287+.268),.022,alloy)
    for x1,y,h,radius in [(-4.668,25.127,7.018,.258),(-4.219,23.744,6.662,.129),(-4.129,29.761,6.831,.161)]:
        b.pipe((x1,y,5.921),(x1,y,h),radius,alloy,24)
        b.pipe((x1,y,h-.081),(x1,y,h),radius+.04,tin,24)
        b.pipe((x1+.098,y-.014,h-.061),(x1+.098,y-.014,h+.458),.013,iron)
    b.pipe((-4.12,30.19,6.36),(-4.12,34.441,6.36),.075,alloy,12)
    for i in range(9):
        b.b((-3.379,29.062,4.386+.402*i),(.166,.062,.032),tin)
    for t,y in [(-4.107,22.668),(-4.576,25.522),(-5.613,23.16)]:
        b.pipe((t,y,5.994),(t,y,6.984),.178,alloy,16)
        b.pipe((t,y,6.877),(t,y,7.031),.201,tin,16)
    for i in (0,1):
        y=22.707+i*1.753
        b.pipe((-3.871,y,3.542),(-3.871,y,6.819),.021,iron)
        b.b((-3.859,y,6.746),(.152,.813,.098),alloy)
    b.b((-3.818,23.941,5.115),(.542,3.601,.168),plinth)
    railing(b,(-3.564,22.168),(-3.564,25.707),5.21,iron,.629)
    for x1 in (-2.266,-.397,1.672,3.146,5.118):
        b.b((x1,47.12,1.247),(2.011,4.23,2.491),wall)
        b.b((x1,47.12,2.442),(2.23,4.41,.217),plinth)
    b.done(.0037)
    # Pipe visible behind the first stair landing.
    nozzle=V((-4.611,7.304,2.233))
    tube('Inlet leak',(x+.047,nozzle.y,nozzle.z),nozzle,.083,tin,n=18)
    return nozzle


def plume_column(nozzle):
    a=vapor_material('Inlet','b7c84d',5.893,.826,3.118,.362,(.228,.015,.312))
    b=vapor_material('Toxic haze','bacb50',5.743,.931,3.947,.372,(.174,.083,.317))
    c=vapor_material('Cloud on the roof','c0d661',1.642,.927,3.423,.418,(.034,.127,.242))
    plume('At the vent',nozzle+V((.13,.061,.083)),(.725,.55,.413),a,rot=(0,-25,0))
    for i,p in enumerate([(-4.235,7.32,2.426),(-4.09,7.53,2.743),(-3.944,8.05,3.136),
                          (-3.89,8.334,3.447),(-3.727,8.858,4.098),(-3.776,9.382,4.523),
                          (-3.694,9.745,4.513),(-3.221,10.4,5.206),(-2.688,10.959,4.852),
                          (-2.471,11.52,4.341),(-2.386,11.918,4.125)]):
        s=.718+i*.155
        plume('At the vent',p,(s,.871*s,1.492*s),a if i==0 else b if i<8 else c,rot=(0,-26+5*i,8*i))
    plume('Upward curl',(-3.884,8.649,3.321),(1.228,1.832,2.168),b,rot=(8,-39,13))
    plume('In the breeze',(-2.936,10.295,4.577),(2.351,1.937,2.263),c,rot=(7,-47,4))
    Set.scene.cycles.volume_step_rate=1.783
    Set.scene.cycles.volume_max_steps=124

def perimeter():
    with group('Waterworks enclosure'):
        hardstanding()
        nozzle=buildings()
        sky('80bdec',1.593,'daeffb','2978ce')
        sun((.164,-.547,1.731),'a0d6f9',1.476,25.34)
        aerial('8eacc8',10.64,61.729,.618)
    with group('Inlet'):
        plume_column(nozzle)
