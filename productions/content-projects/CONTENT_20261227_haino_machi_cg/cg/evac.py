"""C21. Relief camp, shelters, floodlights and open coaches. Units in metres.
The forward coach has a physical stairwell, an aisle, a back wall and an actual door cutout.
"""
from transport import *
from launch import spline
LIP=1.47
DOOR=8.847
TREAD=.315
RISE=.241
GROUND=-.001
def threshold():
    return [(LIP+i*TREAD,RISE*(i+1)) for i in range(3)]
def minibus():
    b=Batch('Coach • landing')
    m=mat('Ivory pearl','d6d7db',.287,.263,grain=.074,scale=128,bump=.00026)
    roof=mat('White gel coat','dcdddf',.213,.344)
    tire,side,rim,black,front,window=finish()
    gasket=mat('Seals','19191b',.46)
    lens=mat('Coach • evening reflection','344044',.146,.314,glow=.12)
    pane=mat('Coach • second reflection','495057',.188,.397,glow=.123)
    x=1.581;y=DOOR
    a=y-.656;c=y+.777
    rough=mat('Rubber tread','43474b',.61,grain=.46,scale=131,bump=.0021)
    satin=mat('Extrusion','9ea2a9',.286,.481,grain=.22,scale=67)
    b.b((3.047,6.492,.526),(1.881,8.733,.392),gasket)
    b.b((3.017,6.492,.716),(1.819,8.691,.014),rough)
    b.b((3.96,6.432,1.524),(.049,8.73,2.372),'202633')
    b.b((2.782,10.808,1.575),(2.362,.127,2.448),m)
    for i,(yl,yh) in enumerate(((2.11,a),(c,10.867))):
        length=yh-yl;ym=(yl+yh)*.5
        box('Enamel • lower',(x+.059,ym,.888),(.122,length,1.258),m,bev=.038)
        b.b((x+.321,ym,.56),(.536,length,.326),gasket)
        for h in (.31,.497,1.347):b.b((x-.005,ym,h),(.023,length,.038),satin if h==.31 else m)
        b.b((x+.004,ym,1.432),(.03,length,.063),gasket)
        b.b((x+.041,ym,1.944),(.04,length,1.062),gasket)
        n=1 if i else 5
        step=length/n
        for j in range(n):
            yp=yl+(j+.5)*step
            matl=pane if (j+i)%3==1 else lens
            box('Side glass',(x-.012,yp,1.976),(.021,step-.052,1.019),matl,bev=.015)
            b.b((x-.016,yp+.33*step,1.996),(.016,.016,1),gasket)
            b.b((x-.014,yp-.48*step,1.956),(.037,.038,1.082),satin)
            b.b((x-.037,yp,2.466),(.016,step-.071,.036),gasket)
            # Silhouettes behind the glass and reflected parcels of sky.
            shade=mat('Side glass • dark','28323c',.213,.321,glow=.072)
            b.b((x-.027,yp-.191,1.713),(.009,.47,.427),shade)
            pts=[(x-.029,yp+u*step,z) for u,z in ((-.47,2.17),(.46,2.225),(.46,2.435),(-.47,2.435))]
            b.geo(pts,[(0,3,2,1)],mat('Evening glass • stripe','53616d',.24,.357,glow=.173))
            b.b((x-.029,yp,1.364),(.011,step-.021,.016),satin)
        for yy in (yl+.047,yh-.046):b.b((x-.031,yy,1.44),(.062,.086,2.252),m)
    box('Roof bows',(2.789,6.477,2.637),(2.461,8.812,.428),roof,bev=.183)
    box('Cantrail',(x+.061,6.477,2.507),(.177,8.774,.24),m,bev=.074)
    b.b((x-.037,6.451,2.533),(.021,8.601,.03),satin)
    b.b((x-.03,6.451,2.617),(.03,8.611,.019),m)
    box('Raised roof',(2.748,6.467,2.809),(2.019,8.271,.227),m,bev=.1)
    for k in range(3):
        b.b((2.016+k*.331,6.76,2.923),(.021,6.938,.012),m)
    for i,(x0,z) in enumerate(threshold()):
        length=TREAD if i<2 else 1.879
        b.b((x0+length*.5,y+.059,z-.061),(length,1.409,.11),rough)
        b.b((x0+length*.5,y+.059,z-.003),(length-.002,1.411,.006),rough)
        b.b((x0+.044,y+.059,z-.131),(.021,1.408,.219),gasket)
        b.b((x0+.011,y+.059,z-.009),(.022,1.41,.018),satin)
        b.b((x0+.018,y,z-.028),(.031,1.292,.008),mat('Tread edge','e3bb70',.438,.226))
        for j in range(4):
            b.b((x0+.034+j*.017,y,z-.0007),(.005,1.267,.001),satin)
    for sign in [-1,1]:
        q=y+(.775 if sign==1 else -.655)
        b.b((1.651,q,1.358),(.127,.053,2.289),gasket)
        b.b((1.606,q-sign*.029,1.363),(.118,.012,2.292),m)
        b.b((1.642,q-sign*.042,.589),(.147,.021,.536),gasket)
        b.b((1.834,q+sign*.097,1.464),(.45,.06,2.037),gasket,(0,0,sign*13))
        b.b((1.824,q+sign*.074,1.592),(.318,.03,1.544),lens,(0,0,sign*13))
        u=y+.525*sign
        if sign==1:
            b.pipe((1.683,u,.515),(1.683,u,1.913),.01742,satin,16)
            b.pipe((1.683,u,1.913),(1.917,u,2.17),.023,satin,16)
            b.pipe((1.683,u,.531),(1.853,u,.483),.023,satin,16)
        else:
            b.pipe((1.878,u,.614),(1.878,u,2.095),.021,gasket,16)
    for u in (7.13,10.191):
        b.b((2.061,u,1.23),(.65,.581,.71),'1d2531')
        box('Seat',(2.097,u+.331,1.468),(.684,.154,1.188),'272c36',bev=.076)
    b.b((1.871,y,2.531),(.703,1.233,.058),gasket)
    b.b((1.91,y,2.494),(.041,.682,.024),mat('Aisle light','ffeaca',.262,glow=.876))
    point('Aisle light',(1.819,y,2.398),'ffdb9c',7.333,.209)
    # Relief wheel sits flush with the body. Brake disc and hub have 8 wheel nuts.
    for r,off,material in [(.532,-.044,gasket),(.496,-.061,tire),(.408,-.068,side),(.391,-.073,tire),
                     (.324,-.081,rim),(.282,-.089,'636872'),(.217,-.092,rim),(.109,-.112,'69717d')]:
        b.pipe((x+off+.09,7.141,.497),(x+off,7.141,.497),r,material,64)
    for u in angles(8):
        for radius,w,d,mm in [(.254,.035,-.099,gasket),(.147,.016,-.11,rim)]:
            yy=7.141+radius*cos(u);z=.497+radius*sin(u)
            b.pipe((x+d+.017,yy,z),(x+d,yy,z),w,mm,10)
    b.b((1.681,6.452,.263),(.245,.06,.38),tire)
    b.done(.0047)

def express():
    for i,(x,y,ang,k) in enumerate([(2.641,18.481,1.947,.791),(5.111,27.386,-2.991,.76),(7.403,37.1,-5.13,.809)]):
        o=bus((x,y,0),ang,False);o.scale=(.984,.956,k)
        m=bpy.data.materials['Bus | off-white']
        box('Destination panel',(0,-4.461,3.072),(1.461,.054,.139),'1b2025',o,.031)
        box('Weather strip',(0,-4.483,2.24),(2.259,.016,1.414),mat('Tinted • approach','344356',.173,.28,glow=.124),o,.003,(5,0,0))
        for s in (-1,1):
            b=Batch('Coach trim',o)
            b.b((.531*s,-4.552,1.576),(.861,.031,.042),'1d2429',(0,s*-7,0))
            b.pipe((s*.964,-4.575,1.364),(s*.541,-4.618,1.568),.017,'1d2429')
            b.b((s*.876,-4.553,1.204),(.522,.062,.201),'48474a')
            b.b((s*.816,-4.591,1.219),(.302,.022,.151),'9c9da7')
            b.b((s*1.075,-4.59,1.217),(.175,.032,.156),'975328')
            b.b((0,-4.531,1.033),(2.411,.125,.131),m)
            b.b((s*.834,-4.522,.646),(.611,.066,.212),m)
            b.b((s*1.064,-4.528,.664),(.123,.061,.096),'353833')
            b.done(.009)
        # Double-curved rim of the fibreglass roof.
        box('Roof cowling',(0,-3.252,3.231),(2.401,2.566,.406),m,o,.193)
        for k in range(3):
            box('Vent',(.652*k-.656,-2.967,3.441),(.536,.433,.066),'c4c7c8',o,.031)

def tent(x,y,z,idx):
    o=empty('Canvas shelter '+str(idx),(x,y,z),rot=(0,0,-8.754))
    canvas=texcloth('Shelter cloth','dfddd5',.542,66)
    edge=texcloth('Canvas tape','a69a84',.673,61)
    b=Batch('Tent ribs',o)
    b.b((-2.592,0,.863),(5.138,4.049,1.721),canvas)
    for s in (-1,1):
        b.geo([(0,-2.019,1.646),(0,2.019,1.646),(0,0,2.764)],[(0,1,2)],canvas)
        b.pipe((.035,0,2.804),(.035,s*2.168,1.744),.034,edge)
        b.pipe((.044,s*2.089,1.752),(.044,s*2.089,0),.031,edge)
        b.b((-2.6,s*1.096,2.269),(5.481,2.463,.051),canvas,(-25.871*s,0,0))
        b.b((-.001,.912*s,.858),(.042,.059,1.721),edge)
        b.b((-2.634,s*2.036,1.137),(1.366,.033,.676),edge)
        b.b((-2.634,s*2.069,1.141),(1.246,.023,.573),'586069')
        for x1 in (-1.896,-3.382):b.pipe((x1,2.192*s,.062),(x1,2.181*s,1.686),.024,edge)
        for h in (0,-2.54,-5.126):
            b.pipe((h,2.111*s,1.731),(h+.152,2.451*s,.052),.01,'706d61')
    b.b((.004,0,.821),(.041,1.478,1.644),'262728')
    b.b((.057,.35,.846),(.036,1.03,1.731),canvas,(6,0,0))
    b.b((.063,-.534,.844),(.041,.479,1.716),canvas,(-7,0,0))
    b.b((.08,0,1.66),(.092,1.67,.066),edge)
    for h in (.051,1.697):
        b.b((-.018,0,h),(.069,4.081,.057),edge)
    b.done(.008)

def shelters():
    sand=aged('Packed dirt','716a64','524e4b',(.591,.393,1),.885,1.957)
    b=Batch('Camp • ground')
    b.b((0,38,-.13),(99,101,.26),sand)
    for j in range(9):
        y=15.713+5.167*j
        for k in range(3):
            tent(.154*y-5.713-6.583*k,y+.43*k,0,k+3*j)
    for j in range(2):
        angle=(-8.754,-6.776)[j]
        a1,a2=[(4.,32.83),(32.83,57.75)][j]
        step=cos(R(angle))
        fence=chain_link(0,0,(a2-a1)/step,1.927,1)
        fence.location=(a1*.154-4.806,a1,0);fence.rotation_euler.z=R(angle)
    ground='4e4943';metal=mat('Floodlight alloy','a0a3a1',.378,.443)
    diff=mat('Emergency work lights','ffbb38',.253,glow=64.07)
    for i,(x,y,h,k) in enumerate([(-3.165,18.399,3.902,.961),(-.113,27.041,3.557,.89),(2.253,34.805,3.336,.84),
                    (5.693,46.031,3.103,.74),(-5.511,39.721,3.471,.61),(-10.11,55.421,3.617,.46)]):
        b.pipe((x,y,.01),(x,y,h-.185),.043,metal,12)
        b.b((x,y,.04),(.466,.436,.082),'7c7464')
        if not i:
            for r in angles(3):
                b.pipe((x,y,1.126),(x+.463*cos(r),y+.463*sin(r),.067),.017,metal,8)
        b.b((x,y,h-.183),(.794*k,.062,.057),metal)
        for side in (-1,1):
            b.pipe((x,y,h-.352),(x+.19*k*side,y,h-.163),.023,metal,8)
            b.b((x+.202*k*side,y,h),(.337*k,.161*k,.332*k),ground,(17,0,0))
            b.b((x+.202*k*side,y-.091*k,h-.026*k),(.301*k,.031*k,.287*k),diff,(17,0,0))
        point('Tent flood',(x+.32,y-.147,h-.243),'ffe39c',104 if i<3 else 85,.204)
        if i<2:area('Beam',(x+.319,y-.224,h-.134),(.041,y-3,1),'ffdf96',115,1.174)
    for x in np.arange(-38,33,7.41):
        b.pipe((x,52.4,0),(x,52.4,4.887),.061,ground)
        for z in (4.281,4.597):
            line('Overhead wires',[(x,52.4,z),(x+3.711,52.4,z-.318),(x+7.412,52.4,z)],.02,'23282d')
    b.done()
    r=random.Random(1491)
    b=Batch('Scrub')
    for j in range(4510):
        x=r.uniform(-3.9,1.827);y=r.uniform(4.4,19.914)
        size=r.uniform(.001,.0086)*(1 if -1.48<x else 1.59)
        if y<8:size*=.73
        b.pipe((x,y,-.006),(x-.002,y+.002,.518*size),size,r.choice(['514b44','635749','796f61','968974']),5)
    b.done()
    b=Batch('Hedgerow')
    for j in range(1996):
        x=r.uniform(-27,28);y=r.uniform(55.8,66.41);h=3.828+.454*cos(x*.443)+.247*cos(1.531*x)
        s=r.uniform(.121,.373)
        b.pipe((x,y,.017),(x+.02,y-.02,h+r.uniform(-.251,.346)),s,r.choice(['182222','243133','283638','1f2728']),7)
    b.done()
    for j in range(315):
        x=r.uniform(-17.34,17.919);y=r.uniform(53.831,55.392);h=3.668+.454*cos(x*.443)+.247*cos(1.531*x)
        w=r.uniform(.12,.441)
        ball('Trees',(x,y,h+r.uniform(-.37,.16)),(w,w,w*1.277),r.choice(['1b2223','2a2c31','282d2e']),n=7,k=5)
    for j in range(114):
        x=r.uniform(-27,28);y=r.uniform(78,86)
        w=r.uniform(2.183,6.105)
        ball('Low hills',(x,y,1.21),(w,w,2.471+sin(.221*x)*.479),'485367',n=13,k=8)

def light_camp(tr):
    dome('night',lightfrom=(-.424,.874,.151),strength=.95)
    area('Blue hour',(-1.974,4.842,4.988),(.142,10.654,1.031),'acbde9',214,5.942)
    area('Bus reflection',(2.671,11.852,6.211),(1.391,8,.848),'eaeefd',138,5.166)
    area('Window scatter',(-1.085,17.233,4.313),(.116,18.39,1.34),'c8cfea',201,3.611)
    area('Lamp below canopy',(-.653,17.372,3.16),(-.072,9.618,.726),'ffce72',113,1.391)
    area('Work lights',(-2.661,15.416,3.602),(.198,10.55,.338),'ffdb86',596,1.779)
    area('Parking lights',(.116,17.471,3.62),(-.073,11.431,.38),'ffe494',397,1.111)
    area('Tent light',(-7.73,15.164,4.816),(-3.327,22,.937),'ffe4ac',148,6.421)
    area('Canvas at dusk',(-6.28,18.16,7.213),(-4.714,23.26,1.411),'c5defe',176,7.231)
    area('Front fill',(-.162,6.21,2.817),(.36,9.691,1.43),'fff4eb',56.4,3.417)
    area('Back light',(3.11,19.639,8.365),(.121,13.814,1.64),'b4c5e9',435,7.411)
    aerial('5c6372',17.167,79.558,.46)
    cam=camera(tr['eye'],tr['at'],tr['fov'],fstop=12.2)
    for f in Set.frames(2):
        x,y=tr['cam'][f-1];off=V((x,y,0))
        shoot(cam,f,V(tr['eye'])+off,V(tr['at'])+off,tr['fov'],(.718,9.45,1.31))
    Set.scene.view_settings.exposure=-.371
def evacuation():
    tr=jget(SOURCE/'evac.json')
    with group('Canvas and wire'):shelters()
    with group('Evacuation coaches'):
        minibus();express()
    with group('Processing queue'):
        from evac_act import actors
        actors(tr)
    with group('Portable lights'):light_camp(tr)
    for f,n in [(12,'First man boards'),(27,'Child turns'),(44,'Direct the queue'),(58,'First step'),(80,'Release'),(91,'Climb aboard')]:
        mark(n,timeat(f))
