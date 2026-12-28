"""Practical models for the two emergency bulletin inserts."""
from crowd import *
from roof import *
from effects import *

def finish():
    return (mat('Tyre','161616',.668,grain=.24,scale=68,bump=.0023),mat('Sidewall','242324',.62),
          mat('Wheel alloy','9b9d9b',.36,.693),mat('Grille','222529',.4,.23),
          mat('Glass | windscreen','475060' if Set.shot==20 else '465b6d',.215 if Set.shot==20 else .218,.421 if Set.shot==20 else .428,glow=.094 if Set.shot==20 else .105),mat('Glass | tinted','394d59',.209,.527,glow=.047))
def wheels(b,L,x,y,h,r=.352,width=.241,detailed=True):
    tire,side,rim,black,*_=finish()
    for s in (-1,1):
        def cap(a,c,q,m,n=28):b.pipe((s*(x+a),y,h),(s*(x+c),y,h),q,m,n)
        cap(-width,.0,r,tire)
        cap(0,.006,r*.811,side)
        cap(.006,.021,r*.589,rim)
        cap(.021,.038,r*.168,black)
        if not detailed:continue
        for a in angles(8):
            for v,dr,m in [(.419,.084,black),(.235,.041,rim)]:
                pt=(s*(x+.021),y+r*v*sin(a),h+r*v*cos(a))
                b.pipe(pt,(pt[0]+s*.014,pt[1],pt[2]),r*dr,m,7)

def car(i,detail=False):
    colours=['526384','d2d2d4','737a84','999c9e','58616a','d9dcdf','3d465c','898b8f','96999a']
    m=mat('Car paint '+str(i),colours[i%len(colours)],.251,.42)
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');socket(p,'Coat Weight',.74);socket(p,'Coat Roughness',.203)
    tire,side,rim,black,front,window=finish()
    b=Batch('Hatchback '+str(i))
    lights=mat('Headlamps','ffb556',.23,glow=5.91)
    bulb=mat('Halogen','ffdfa3',.21,glow=17.64)
    daylight=mat('Bonnet rim','c9d3e0',.376,.463,glow=.21)
    strip=mat('Sky reflection','c0cad3',.16,.376,glow=.224)
    # Longitudinal cross-sections of a compact monocoque.
    def body(rings):
        pts=[];fs=[]
        for x1,y,x2,z0,z1 in rings:
            pts.extend([(-x1,y,z0),(-x1-.008,y,z1-.178),(-x2,y,z1-.067),(-x2+.045,y,z1-.016),
                (-x2*.736,y,z1),(0,y,z1+.013),(x2*.736,y,z1),(x2-.045,y,z1-.016),(x2,y,z1-.067),(x1+.008,y,z1-.178),(x1,y,z0)])
        b.geo(pts,walls(len(rings),11),m)
    body([(.741,-2.032,.799,.266,.686),(.89,-1.945,.862,.195,.779),(.879,-1.342,.874,.212,.874),
             (.877,-.816,.884,.226,.932),(.89,1.105,.871,.198,.962),(.826,1.982,.832,.219,.898)])
    body([(.839,-.997,.796,.802,.923),(.834,-.574,.706,.842,1.236),(.852,-.29,.668,.841,1.368),
          (.846,.018,.646,.838,1.425),(.837,.368,.676,.831,1.464),(.849,1.038,.683,.856,1.442),
          (.856,1.56,.761,.866,1.233),(.862,1.816,.83,.867,.993)])
    # Bow the glass out between the A pillars, tighten the radius toward the roof.
    def glasspoint(u,v):
        return (u*(.805-.166*v),-1.03+.681*v-(1-u*u)*.105-.052*sin(pi*v),
                 .944+v*.416+.033*(1-u*u))
    vs=[glasspoint(u,v) for v in (0,.22,.4,.73,.943,1) for u in np.linspace(-1,1,11)]
    b.geo(vs,grid(11,6)[:40],front)
    b.geo(vs,grid(11,6)[40:],mat('Windshield • edge','676d79',.25,.41,glow=.208))
    roof=mat('Reflected sky at dusk','f5dfc8',.245,.44,glow=.573)
    vs=[]
    for v in range(5):
        for u in np.linspace(-1,1,13):
            vv=v/4
            vs.append(((.623+.046*vv)*u,-.353+.756*vv+.032*u*u,
                       1.397+.091*vv+.027*sin(vv*pi)-.031*u*u))
    b.geo(vs,grid(13,5)[:36],roof)
    b.geo(vs,grid(13,5)[36:],m)
    for side1 in (-1,1):
        a=[glasspoint(side1,j*.1) for j in range(11)]
        for x,y in zip(a,a[1:]):b.pipe(x,y,.031,rim)
    b.geo([(-.55,-2.013,.794),(.55,-2.013,.794),(.704,-1.132,.951),(-.704,-1.132,.951)],
        [(0,1,2,3)],mat('Hood sheen '+str(i),colours[i%len(colours)],.236,.36,glow=.278))
    b.b((0,-.504,1.315),(.21,.046,.047),side)
    b.b((0,-2.075,.707),(.769,.024,.026),rim)
    b.b((0,-2.06,.751),(.952,.034,.077),m)
    b.b((0,-2.083,.759),(.242,.03,.031),rim)
    b.b((0,-2.137,.398),(.327,.022,.15),daylight)
    for j in range(5):
        b.b(((j-2)*.058,-2.152,.369),(.029,.006,.055),'2a343d')
    b.b((0,-2.064,.549),(.744,.059,.218),black)
    b.b((0,-2.072,.357),(1.367,.064,.119),black)
    for z in [.521,.581,.641]:b.b((0,-2.103,z),(.714,.018,.012),rim)
    b.b((0,-2.118,.385),(.334,.018,.169),'aeafa3')
    for s in (-1,1):
        b.b((s*.594,-2.039,.655),(.341,.044,.139),rim,(0,s*-6,-s*5))
        b.b((s*.589,-2.063,.657),(.228,.038,.138),lights,(0,-s*7,-s*5))
        b.pipe((s*.583,-2.075,.656),(s*.583,-2.117,.656),.088,bulb,24)
        b.pipe((s*.486,-2.081,.64),(s*.486,-2.119,.64),.044,bulb,15)
        b.pipe((s*.699,-1.973,.809),(s*.752,-1.037,.958),.012,daylight,8)
        b.pipe((s*.82,-1.015,.947),(s*.678,-.361,1.389),.027,m,10)
        b.pipe((s*.636,-.32,1.368),(s*.68,.916,1.438),.024,daylight)
        b.pipe((s*.637,-.312,1.379),(s*.673,.36,1.457),.013,strip)
        b.b((s*.554,-2.062,.382),(.241,.019,.086),black)
        b.b((s*.57,-2.075,.379),(.085,.013,.036),rim)
        b.b((s*.397,-1.057,.967),(.642,.052,.019),black,(0,-s*3,0))
        b.b((s*.776,-2.021,.626),(.056,.053,.126),'c7711f')
        b.b((s*.929,-.7,1.061),(.221,.143,.106),m)
        b.b((s*.909,-.77,1.047),(.203,.037,.042),black)
        b.b((s*.881,.335,.869),(.031,2.38,.035),rim)
        for y1,y2,t1,t2 in [(-.83,.218,-.234,.218),(.276,1.574,.276,1.122)]:
            q=[(s*.91,y1,.923),(s*.893,y2,.937),(s*.747,t2,1.364),(s*.747,t1,1.307)]
            b.geo(q,[(0,1,2,3)],window)
            b.b((s*.896,y2-.17,.795),(.025,.189,.029),rim)
        b.b((s*.671,1.986,.751),(.322,.035,.173),'b31208')
    if not detail:
        for y in (-1.301,1.29):wheels(b,0,.919,y,.329,.329,.195,detail)
    return b.done(.013 if detail else 0)

def truck(p,turn=0):
    o=empty('Transporter',p,rot=(0,0,turn));b=Batch('Canvas truck',o)
    tire,side,rim,black,front,window=finish()
    m=mat('Military paint','314038',.526,.182,grain=.32,scale=16,bump=.00053)
    canvas=texcloth('Canvas truck','45493f',.77,49);amber=mat('Marker lamps','c9662a',glow=.193)
    box('Cab',(0,-2.136,1.814),(2.38,2.477,1.964),m,o,.152)
    box('Canvas hood',(0,1.44,2.245),(2.39,5.087,2.046),canvas,o,.284)
    b.b((0,0,.782),(2.227,7.609,.539),black)
    b.b((0,1.446,1.334),(2.411,5.207,.461),m)
    b.b((0,-3.327,.718),(2.454,.426,.382),black)
    b.b((0,-3.296,2.143),(2.073,.269,.818),black,(7,0,0))
    b.b((0,-3.445,2.143),(1.984,.068,.74),mat('Cab window','465668',.19,.31,glow=.163),(7,0,0))
    b.b((0,-3.431,2.512),(2.113,.264,.047),m,(3,0,0))
    b.b((0,-3.483,1.698),(2.195,.097,.091),m)
    b.b((0,-3.542,.856),(2.374,.075,.029),rim)
    lane=mat('Service headlamps','73808c',.267,.38,glow=.042)
    daylight=mat('Reflection','49575b',.319,.426,glow=.047)
    for s in (-1,1):
        b.b((s*.531,-3.479,2.406),(.921,.036,.113),daylight,(7,0,0))
        b.b((s*.526,-3.496,1.963),(.872,.047,.039),black,(7,-s*6,0))
        b.pipe((s*.191,-3.542,1.822),(s*.672,-3.552,1.981),.019,black)
        b.pipe((s*1.111,-3.127,2.602),(s*1.394,-3.471,2.539),.032,m)
        b.pipe((s*1.394,-3.471,2.539),(s*1.394,-3.493,1.848),.028,m)
        box('Truck mirrors',(s*1.38,-3.518,2.124),(.152,.127,.311),side,o,.024)
        b.b((s*.91,-3.493,1.209),(.279,.056,.147),lane)
        b.b((s*.834,-3.513,1.482),(.418,.02,.032),m)
        b.b((s*.649,-3.578,.663),(.116,.083,.114),side)
        b.b((s*.691,-3.483,1.087),(.032,.08,.323),m)
        b.b((s*1.216,-2.118,1.151),(.04,2.04,.046),m)
        b.b((s*1.211,1.627,1.491),(.057,4.706,.104),m)
        for k in range(5):b.b((s*(.272+.123*k),-3.454,2.661),(.062,.063,.042),rim)
    b.b((0,-3.481,2.13),(.021,.034,.682),window,(7,0,0))
    b.b((0,-3.408,1.26),(1.337,.126,.609),black)
    for z in range(6):b.b((0,-3.476,1.061+.079*z),(1.251,.042,.023),daylight)
    b.b((0,-3.554,.721),(.42,.036,.204),'878573')
    for s in (-1,1):
        b.b((s*.96,-3.405,1.221),(.362,.124,.206),rim)
        b.b((s*1.198,-2.311,2.141),(.034,1.553,.693),window)
        b.b((s*1.212,-1.885,1.598),(.027,.246,.069),black)
        b.b((s*1.337,-3.158,2.1),(.106,.313,.393),black)
        b.b((s*1.132,-3.46,1.187),(.081,.047,.217),amber)
        for j in range(6):
            y=-.751+j*.871
            b.b((s*1.193,y,2.166),(.051,.044,1.734),m)
            b.b((0,y,3.251),(1.898,.048,.052),m)
    b.b((0,-3.558,.731),(.49,.033,.205),'1b262e')
    for j in range(5):b.b(((j-2)*.069,-3.581,.69),(.028,.012,.068),'b0b6a9')
    for s in (-1,1):
        for j in range(6):b.b((s*(.805+.039*j),-3.534,1.213),(.014,.021,.096),rim)
        b.b((s*1.084,-3.521,1.427),(.185,.089,.346),m)
        b.b((s*1.189,-3.216,2.119),(.041,.362,.986),black)
        b.b((s*.514,-3.509,2.445),(.97,.027,.06),daylight,(8,0,-1*s))
        b.b((s*.519,-3.444,2.246),(.881,.113,.241),mat('Driver silhouette','414e58',.24,glow=.12))
        b.b((s*.132,-3.496,2.39),(.201,.076,.154),'59626d')
        b.b((s*.723,-3.489,2.308),(.232,.089,.206),'343a3e')
        b.b((s*.218,-3.487,2.359),(.414,.053,.164),'4a5358')
        b.b((s*.896,-3.596,.692),(.146,.021,.074),rim)
        for z in (.573,.831):b.pipe((s*1.155,-1.418,z),(s*1.155,1.396,z),.057,rim)
    lathe('Draped tarpaulin',[(y,1.199+.024*cos(8*y),1.032+.016*cos(4*y)) for y in [-2.31+i*.122 for i in range(39)]],
          canvas,o,(0,1.44,2.245),n=32,rot=(90,0,0),soft=1)
    for i in range(13):
        y=-.898+i*.38
        for s in (-1,1):
            line('Tension folds',[(s*1.181,y+.082,1.323),(s*1.204,y,1.661),
                   (s*1.198,y-.078,2.496),(s*1.133,y-.091,2.953)],.021,canvas,o,radii=[.26,1,1.2,.13])
            b.pipe((s*1.215,y+.056,1.632),(s*1.216,y-.114,1.191),.012,black)
    b.done(.015)
    return o

def bus(p,turn=0,opened=True,middoor=False):
    o=empty('Shuttle bus',p,rot=(0,0,turn))
    b=Batch('Bus body',o)
    m=mat('Bus | off-white','dbdcd9',.33,.246,grain=.055,scale=35)
    tire,side,rim,black,front,window=finish()
    amber=mat('Indicator lamps','e2842f',.28,glow=.336)
    if opened and middoor:
        # There is a real cutout in the floor, window band and body for boarding.
        box('Chassis',(.412,.161,.838),(1.606,8.903,.993),m,o,.118)
        for y0,y1 in [(-4.284,-1.782),(-.555,4.524)]:
            box('Lower panel',(-.783,(y0+y1)*.5,.832),(.862,y1-y0,.986),m,o,.07)
            b.b((-1.22,(y0+y1)*.5,.454),(.031,y1-y0-.144,.055),rim)
        b.b((-.392,-1.179,1.644),(.066,1.224,2.61),side)
        b.b((-.978,-1.147,2.921),(.539,1.164,.186),black)
    else:box('Chassis',(0,.161,.838),(2.43,8.903,.993),m,o,.151)
    box('Canopy',(0,0,3.144),(2.383,8.78,.369),m,o,.151)
    box('AC',(0,.877,3.342),(1.781,3.913,.284),m,o,.125)
    box('Front',(0,-4.227,1.026),(2.447,.529,1.131),m,o,.095)
    box('Rear',(0,4.337,1.861),(2.422,.274,2.773),m,o,.131)
    box('Windscreen',(0,-4.378,2.298),(2.294,.1,1.547),front,o,.046,(5.3,0,0))
    box('Destination',(0,-4.343,2.937),(1.713,.04,.232),black,o,.02,(5.3,0,0))
    b.b((0,-4.513,.827),(1.369,.044,.431),black)
    b.b((0,-4.529,.704),(.432,.022,.207),'bfbdae')
    b.b((0,-4.49,.452),(2.416,.152,.202),side)
    b.b((0,-.416,2.967),(2.166,7.663,.113),side)
    for k in range(6):b.b((0,-4.531,.814+k*.041),(1.34,.011,.011),rim)
    for s in (-1,1):
        for j in range(2):b.pipe((s*(.922-j*.178),-4.479,.936),(s*(.922-j*.178),-4.531,.936),.081,rim,16)
        b.b((s*.929,-4.512,.769),(.173,.034,.087),amber)
        b.b((s*.536,-4.496,1.575),(.926,.022,.036),side,(0,-s*6,0))
        b.pipe((1.119*s,-4.317,2.753),(1.499*s,-4.662,2.614),.026,side)
        box('Bus mirror',(s*1.493,-4.693,2.448),(.159,.161,.432),black,o,.041)
        for k in range(7):
            y=k*1.218-3.605
            if opened and s<0 and k==(2 if middoor else 0):continue
            box('Pane',(s*1.142,y,2.182),(.08,1.189,1.668),window,o,.034)
            b.b((s*1.189,y,2.878),(.042,1.133,.059),rim)
            b.b((s*1.178,y-.561,2.143),(.051,.079,1.563),m)
            b.b((s*1.215,y+.491,1.014),(.041,.19,.068),rim)
            b.b((s*1.176,y,2.383),(.051,1.219,.035),black)
            b.b((s*1.198,y+.582,2.136),(.063,.064,1.861),side)
            b.b((s*1.219,y,1.346),(.038,1.239,.106),black)
            if k>0:
                for q in [-1,1]:
                    b.b((s*.678,y+.322*q,1.478),(.56,.226,1.166),'232b38')
            b.b((s*1.222,y,.688),(.023,1.163,.016),side)
        b.b((s*1.144,-4.226,2.197),(.136,.166,1.743),m,(5.3,0,0))
        b.b((s*1.15,4.244,2.198),(.12,.197,1.736),m)
        if s<0 and opened:
            dy=-1.17 if middoor else -3.606
            b.b((-.83,dy,.306),(.668,1.211,.605),black)
            for j in range(3):
                x1=-1.428+.233*j
                z=.266+.242*j
                b.b((x1,dy,z-.04),(.273,1.05,.067),side)
                b.b((x1-.111,dy,z-.083),(.033,1.056,.158),black)
                b.b((x1-.124,dy,z),(.039,1.038,.018),'e8be70')
            for q in [-1,1]:
                b.b((-1.138,dy+.551*q,1.604),(.412,.074,2.583),window,(0,0,11*q))
                b.b((-1.236,dy+.571*q,1.653),(.107,.048,2.677),black)
                b.pipe((-1.415,dy+.491*q,.583),(-1.415,dy+.491*q,2.113),.027,rim)
                b.pipe((-1.415,dy+.491*q,2.113),(-1.173,dy+.491*q,2.275),.024,rim)
            b.b((-1.317,dy,2.756),(.036,.421,.042),mat('Step beam','ffedb0',glow=2.226))
            point('Steplight',(-1.343,dy,2.649),'ffe5af',11,.411,parent=o)
    for y in ((-3.323,2.719) if middoor else (-2.319,2.719)):wheels(b,0,1.292,y,.511,.511,.287)
    b.done(.009)
    return o

def soldier(p,yaw,i,low=True):
    a=Actor('soldier',fine=False,armed=True) if not low else Walker(65+i,'guard','m',camo(),1.071,uniform=True)
    if low:
        for s in (-1,1):a.rig.objects['leg',s].material_slots[0].material=camo()
    for f in Set.frames(6):
        t=timeat(f);z=sin(2.37*t+1.413*i)
        a.pose(f,p,(0,0,yaw),hip=(.016*sin(1.431*t+2*i),.021,.844),feet=stance(.162),
               torso=(4.3+.95*z,2.14*cos(t*1.593+i),-8+sin(t*2.332+i)*1.96),
               head=(-4+1.63*z,-4+1.217*sin(t*2.671),8+(19 if i%3 else -28.8)*cos(1.196*t+i)),
               weapon=((-.041,-.291,1.135+.012*z),(33+3*z,3,36.21+2.724*cos(t*2.113+i))))
    return a


def chain_link(x,ya,yb,h=2.19,sgn=1):
    b=Batch('Fence posts and barbed overhang')
    pole=mat('Galvanized steel','838989',.341,.531)
    wire=mat('Fine wire','696962',.39,.56)
    for z in (.074,h):
        b.pipe((x,ya,z),(x,yb,z),.025,pole)
    for j,y in enumerate(np.linspace(ya,yb,ceil((yb-ya)/2.76)+1)):
        b.pipe((x,y,.016),(x,y,h+.016),.047,pole,10)
        b.pipe((x,y,h),(x+sgn*.282,y,h+.441),.039,pole)
        b.pipe((x,y,0),(x,y,.064),.104,pole)
        if j%4==1:b.pipe((x,y,1.689),(x,y+1.126,.066),.021,pole)
    for j in range(1,5):
        b.pipe((x+sgn*.063*j,ya,h+.102*j),(x+sgn*.063*j,yb,h+.102*j),.006,wire,4)
    for s in (-1,1):
        for y in np.arange(ya-h,yb,.113):
            p=max(y,ya);q=min(y+h,yb)
            if p+.002>q:continue
            b.pipe((x,p,p-y if s==1 else h-p+y),(x,q,q-y if s==1 else h-q+y),.0029,wire,4)
    return b.done()
def camp():
    b=Batch('Evacuation site')
    sand=masonry('Gravel','665f5a',.76,.069,.811,16,.00237)
    ground='393729';pole=mat('Aluminium struts','8a8c8d',.352,.677)
    b.b((0,13,-.131),(99,64,.26),sand)
    b.b((0,36,.236),(99,4.14,.451),ground)
    m=texcloth('Tent canvas','e2ded5',.435,41)
    binding=texcloth('Ties','928875')
    for k in range(2):
        for j in range(7):
            y=3.53+j*4.83+k*2.213
            x=-6.031-6.343*k
            b.b((x,y,.856),(5.321,4.327,1.713),m)
            for s in (-1,1):
                b.b((x,y+s*1.173,2.238),(5.546,2.673,.061),m,(-s*23.96,0,0))
                b.b((x+2.677,y+s*1.454,.916),(.051,.072,1.826),binding)
                b.pipe((x+2.794,y,2.818),(x+2.794,y+s*2.178,1.732),.027,pole)
                b.pipe((x+2.794,y+s*2.178,1.735),(x+2.794,y+s*2.178,.031),.027,pole)
                for h in (-2.771,.116,2.719):
                    b.pipe((x+h,y+s*2.08,1.806),(x+h+.33,y+s*2.487,.096),.011,binding)
                b.geo([(x+2.657*s,y-2.229,1.676),(x+2.657*s,y+2.229,1.676),(x+2.657*s,y,2.823)],[(0,1,2)],m)
            b.b((x+2.7,y,.911),(.046,1.441,1.831),'282422')
            b.b((x+2.731,y+.24,.926),(.035,1.172,1.891),m,(7,0,0))
            b.b((x+2.736,y-.575,.926),(.035,.281,1.85),binding,(-6,0,0))
    lamp=mat('Work lights','ffe7a2',.247,glow=35.613)
    for i,(x,y,h) in enumerate([(-2.492,5.511,3.647),(-.993,12.01,3.739),(1.106,17.89,3.776),
                                (3.717,25.616,3.713),(-5.51,16.861,3.582),(-2.811,26.289,3.771)]):
        b.pipe((x,y,0),(x,y,h),.039,pole,10)
        b.b((x,y,.07),(.47,.437,.142),'736a56')
        b.b((x,y,h-.22),(.846,.083,.056),pole)
        for s in (-1,1):
            b.b((x+.202*s,y,h),(.35,.146,.337),ground,(14,0,0))
            b.b((x+.202*s,y-.086,h-.026),(.295,.031,.296),lamp,(14,0,0))
        point('Warm floodlight',(x+.36,y-.16,h-.22),'ffdc8d',711 if i<4 else 273,.244)
        if i<2:
            area('Beam',(x+.32,y-.224,h-.164),(.041,y-3,1),'ffde91',459,1.304)
    for x in np.arange(-28,31,6.03):
        b.pipe((x,32,0),(x,32,6.14),.059,ground)
        line('Cable',[(x,32,5.763),(x+3,32,5.381),(x+6.03,32,5.763)],.021,'27262a')
    b.done()
    r=random.Random(285)
    for j in range(82):
        p=(r.uniform(-34,34),r.uniform(36,41),1.952)
        rad=r.uniform(1.142,2.153)
        ball('Trees',p,(rad,rad,r.uniform(1.873,2.976)),'1b2b2b',n=10,k=6)
    for k in range(30):
        x=r.uniform(-11,22)
        p=(x,r.uniform(36,38),3.317+r.uniform(-.631,.841));rr=r.uniform(.41,1.525)
        ball('Low canopy',p,(1.13*rr,rr,rr),'263435',n=12,k=7)
    for j in range(700):
        x=r.uniform(-20,19);y=r.uniform(31.4,34);h=3.692+.454*cos(x*1.331)+.349*cos(2.814*x)
        s=r.uniform(.163,.501)
        ball('Woodland line',(x,y,h+r.uniform(-.72,.42)),(s,s,.81*s),r.choice(['152023','252a2d','2c3431']),n=6,k=4)
    chain_link(-2.09,-4.3,31.362,1.913,-1)
    return b
def school_bag(a,colour='273040'):
    m=texcloth('Bag '+colour,colour,.46,143);o=a.body
    box('Daypack',(0,.172,.266),(.316,.174,.362),m,o,.068)
    box('Outer pocket',(0,.261,.218),(.284,.061,.202),m,o,.029)
    for s in (-1,1):
        line('Strap',[(s*.113,.117,.174),(s*.169,-.064,.168),(s*.119,-.148,.403),
                       (s*.109,0,.512),(s*.116,.192,.353)],.016,m,o)
        line('Zip pull',[(s*.084,.298,.263),(s*.104,.298,.214)],.006,'9f9d90',o)
    return m
def cap(a,c='edc1aa'):
    m=texcloth('Knit cap',c,.51,61)
    lathe('Knitted hat',[(.069,.102,.107),(.085,.111,.124),(.109,.109,.119),
               (.19,.08,.113),(.208,.042,.059),(.221,.009,.021)],m,a.face,n=34,soft=1)
    ball('Pom',(0,.032,.236),.052,m,a.face)
def trolley_bag(a):
    bag=carry(a.root,-1,True)
    m=texcloth('Army green bag','515239')
    box('Packed duffle',(0,0,-.205),(.237,.512,.268),m,bag,.084)
    for s in (-1,1):
        box('Binding',(0,.123*s,-.206),(.242,.033,.271),'24271e',bag,.011)
    return bag
