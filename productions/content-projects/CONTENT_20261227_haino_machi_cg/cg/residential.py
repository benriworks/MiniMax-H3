"""From the parapet to the electricity poles. All heights in metres."""
from roof import *

def cap(street):
    tarnish=aged('Concrete • reveals','938b84','393437',(1.67,3.11,.59),.829,6.49)
    skin=aged('Casting','aea29a','8b837e',(.456,1.128,.104),.841,3.11)
    zinc=masonry('Parapet • zinc','88919c',.336,.273,.298,51,.00046)
    box('Slab',(-3.56,4.904,-.244),(12.96,9.759,.243),tarnish,bev=.0055)
    box('Top cap',(-3.56,4.904,-.069),(13.,9.808,.138),zinc,bev=.0029)
    box('Folded lip',(-3.56,.006,-.135),(13.002,.024,.018),'3b3e45',bev=.002)
    b=Batch('Bolts • flashing')
    for k in range(10):
        x=2.746-1.31*k
        b.b((x,-.00044,-.066),(.0041,.00184,.129),'363634')
        for z in (-.014,-.113):
            b.pipe((x-.016,.001,z),(x-.016,-.0038,z),.0054,'323740',8)
            b.pipe((x-.016,-.0038,z),(x-.016,-.0047,z),.0033,'838995',6)
    b.b((-3.56,.061,-.36),(12.972,.053,.037),'504744')
    b.b((-3.56,.109,-.373),(12.941,.008,.016),'4d4640')
    b.b((-3.56,.18,-.364),(12.94,.029,.009),'312c25')
    b.done()
    b=Batch('Eleven floors • west block')
    x0=2.69
    b.b((x0-6.212,5.191,(street-.348)/2),(12.424,9.184,-street-.348),skin)
    for j in range(6):
        x=x0-.812-j*2.193
        b.b((x,.593,street/2-.237),(.012,.016,-street-.378),'48413f')
        b.b((x+.0061,.587,street/2-.237),(.004,.012,-street-.378),'6d6968')
    for j in range(11):
        z=-2.661-j*2.915
        b.b((x0-6.212,.595,z),(12.422,.015,.031),'564e48')
        b.b((x0+.005,5.184,z),(.024,9.109,.023),'514b45')
        for i in range(5):
            if not i and j<4:continue
            x=x0-1.799-i*2.202
            b.b((x,.577,z+.974),(1.872,.117,1.49),'272931')
            b.b((x,.508,z+1.),(1.744,.028,1.321),glass()[(j*5+i*3)%6])
            b.b((x,.479,z+.978),(.069,.037,1.356),'757575')
            b.b((x,.429,z+.243),(1.95,.39,.114),'948b80')
            b.b((x,.387,z+1.787),(2.,.436,.092),'958e86')
            for k in (-1,1):
                b.b((x+k*.925,.461,z+.986),(.056,.18,1.483),'9b9486')
            b.b((x+.237,.492,z+1.03),(.064,.029,1.298),'3b3f42')
            if i%2==0 and j>=5:
                b.b((x,.067,z+.226),(2.17,1.133,.129),'999493')
                b.b((x,-.482,z+.586),(2.168,.099,.807),'7b736c')
                b.b((x,-.48,z+1.074),(2.17,.098,.058),'c1bec2')
                b.b((x-1.,.041,z+.602),(.107,1.061,.851),'7b736c')
                b.b((x+1.,.041,z+.602),(.107,1.061,.851),'7b736c')
    b.done()

def tower_site(x,y):
    if x<20. or hypot(x,y)<40. or hypot(x,y)>100. or not -.72<atan2(y,x)<1.14:return False
    i=round((x-1.28)/11.48);j=round((y-.52)/10.84)
    return (i*3+j*7+i*j)%10 in (0,6)
def towards_station(g):
    rng=random.Random(239)
    b=Batch('Cream block • repeating landings')
    skin=aged('Dusk cement','bbb3ab','948879',(.451,.429,.077),.82,2.3)
    b.b((8.474,1.31,g+8.493),(6.405,7.5,16.986),skin)
    b.b((8.474,1.31,g+16.966),(6.552,7.74,.229),'716d69')
    for x in (5.312,11.616):
        b.b((x,1.31,g+17.205),(.141,7.65,.378),'a9a5a5')
    for y in (-2.439,4.98):
        b.b((8.467,y,g+17.217),(6.466,.153,.401),'b3a8a6')
    b.b((9.97,2.886,g+18.15),(2.481,2.03,2.17),'726d69')
    b.b((9.97,2.886,g+19.264),(2.594,2.179,.107),'989796')
    for x in [6.04,6.88,7.71]:
        b.b((x,.591,g+17.389),(.623,.924,.701),'b9b7b0')
        b.pipe((x,.547,g+17.65),(x,.547,g+17.751),.258,'454347',14)
    for j in range(6):
        z=g+2.775*j+.25
        b.b((8.47,-2.449,z),(6.392,.053,.031),'655c59')
        b.b((5.262,1.25,z),(.038,7.53,.042),'534d48')
        for i in (0,1,2):
            y=-1.33+i*2.18
            b.b((5.25,y,z+1.245),(.107,1.153,1.54),'8f8a84')
            b.b((5.18,y,z+1.245),(.063,1.04,1.447),rng.choice(glass()))
            b.b((5.145,y,z+1.245),(.047,.048,1.472),'645e5a')
        for x in [6.774,10.06]:
            b.b((x,-2.497,z+1.12),(1.96,.164,2.19),'918880')
            b.b((x,-2.582,z+1.12),(1.827,.039,2.033),rng.choice(glass()))
            b.b((x,-2.645,z+1.12),(.071,.049,2.047),'2d3138')
            b.b((x,-2.917,z+.061),(2.973,1.239,.123),'b4b2ad')
            b.b((x,-3.487,z+.591),(2.973,.101,1.107),'baac9d')
            b.b((x,-3.481,z+1.216),(2.99,.109,.065),'888b87')
            for s in [-1,1]:
                b.b((x+1.428*s,-2.907,z+.539),(.118,1.166,1.08),'a89c92')
                b.b((x+1.437*s,-2.907,z+1.126),(.111,1.166,.071),'ddd5c3')
    b.done()
    from horizon import flats
    for i,(x,y) in enumerate((11.48*u+1.28,10.84*v+.52) for u in range(2,10) for v in range(-6,9)):
        if not tower_site(x,y):continue
        o=flats(i%8,rng)
        sc=rng.uniform(.354,.714)
        top=rng.uniform(-20.,-11.173)+4.851*(i%6==0)
        o.location=(x,y,g)
        o.scale=(sc*1.023,sc*1.023,(top-g)/max(v.co.z for v in o.data.vertices))
        o.rotation_euler.z=R(90+rng.uniform(-4,6))

def detached(g):
    rng=random.Random(513)
    for j,(x,y,w,d,z,phi,c,tone) in enumerate([
          (6.912,-11.19,5.378,4.2,5.81,-3.12,'72403d','e2dfdc'),
          (.585,-11.68,3.916,7.113,5.21,-1.39,'36556e','d7ccbe'),
          (-5.433,-11.388,6.,6.973,5.343,.68,'3d4754','b5afa2'),
          (-11.803,-11.986,4.61,7.44,5.169,-.226,'344254','b4b8b3'),
          (16.54,-11.563,7.516,6.672,5.17,2.7,'343a42','d6c8ad'),
          (8.961,-18.78,8.174,6.554,5.97,1.68,'385773','aeafa7'),
          (-.163,-19.43,7.839,6.426,5.41,.89,'304762','c4bfb1')]):
        b=Batch('Sangen • %02d'%j)
        wall=masonry('Metal siding • '+tone,tone,.763,.066,.421,18,.002)
        tile=masonry('Ridge tile • '+c,c,.467,.176,.453,29,.0013)
        b.b((0,0,z*.5),(w,d,z),wall)
        hiproof(b,z,w,d,.296 if j else .224,tile,'434548',True,j!=0)
        for m in (-1,1):
            for i in range(2):
                uv=z*.5*(i+.493)
                for k in (-1,1):
                    size=w*.335
                    b.b((k*w*.24,m*(d*.5+.014),uv),(size,.059,1.16),'323136')
                    b.b((k*w*.24,m*(d*.5+.049),uv),(size-.129,.024,1.06),rng.choice(glass()))
                    b.b((k*w*.24,m*(d*.5+.082),uv),(.051,.073,1.1),'4b4d52')
                    b.b((k*w*.24,m*(d*.5+.133),uv+.611),(size+.21,.377,.09),'696967')
                b.b((m*(w*.5+.018),0,uv),(.062,1.131,.72),'333331')
                b.b((m*(w*.5+.059),0,uv),(.029,.967,.611),rng.choice(glass()))
            b.b((m*(w/2-.12),d*.5+.042,z*.5),(.122,.127,z),'82817e')
        if j in (0,1,4):
            b.b((0,d*.5+.663,2.69),(w+.299,1.416,.172),tile,(6.,0,0))
            for u in np.arange(-w*.5,w*.5,.248):
                b.b((u,d*.5+.663,2.78),(.026,1.419,.024),tile,(6.,0,0))
        o=b.done()
        o.location=(x,y,g)
        o.rotation_euler.z=R(phi)

def block(g):
    with group('Looking back at the parapet'):cap(g)
    town(g,seed=704,radius=6,lights=.048,lanes=False,waterworks=True,cutout=lambda x,y:(abs(x)<20. and -24.<y<11) or tower_site(x,y))
    with group('Across town'):
        towards_station(g)
        detached(g)


    with group('Narrow lane'):
        city_lights(g)
        street(g)
        distribution(g)
        stars()

def stars():
    rng=random.Random(8991)
    m=[mat('A star '+c,c,glow=s) for c,s in [('dcf4ff',3.81),('8dc4e1',1.143),('e4d4bd',2.411)]]
    b=Batch('Dusk • first stars')
    for i in range(122):
        x=rng.uniform(-.219,1.332)
        u=rng.uniform(.286,.985)
        P=V((cos(x)*cos(u),sin(x)*cos(u),sin(u)))*82
        r=rng.uniform(.022,.048)
        off=V((0,r,0));up=V((0,0,r))
        b.geo([P+off,P+up,P-off,P-up],[(0,1,2,3)],rng.choice(m))
    b.done()

def city_lights(g):
    rng=random.Random(10765)
    m=mat('Windows • mustard','ffad3f',glow=12.31)
    b=Batch('Dots in twilight')
    for i in range(77):
        x=rng.uniform(26.48,118.31)
        y=rng.uniform(-.584,.914)*x
        u=rng.uniform(4.35,21.86)
        b.b((x,y,g+u),(.163,.134,.282),m)
    b.done()

def street(g):
    rng=random.Random(5929)
    b=Batch('Faint tyre marks • shoulder')
    tarmac=masonry('Faded blacktop','282e34',.83,.079,.46,41,.00093)
    b.b((0,-5.02,g-.006),(64,3.131,.036),tarmac)
    b.b((-12.552,-2.164,g-.011),(33.6,3.551,.034),tarmac)
    b.b((-8.864,-2.099,g+.018),(23.,2.313,.069),'31363a')
    b.b((-3.51,-1.604,g+.072),(11.18,2.217,.071),'353e39')
    b.b((11.62,-6.941,g+.04),(47.,.716,.087),'424744')
    b.b((4.041,-1.37,g-.011),(2.238,5.32,.036),tarmac)
    b.b((-2.84,-2.541,g+.09),(10.0,1.11,.013),'232724')
    b.b((-6.621,-1.813,g+.148),(1.601,2.916,.044),'7f776e')
    for s in (-1,1):
        y=-5.02+s*1.683
        b.b((0,y,g+.018),(65.,.283,.063),'5e6162')
        b.b((0,y+.133*s,g+.071),(65.,.061,.074),'6a6965')
        b.b((1,y-.088*s,g+.043),(59.,.012,.033),'22262a')
        for k in range(-26,27):
            b.b((k*.951,y,g+.051),(.02,.286,.006),'242324')
            if k%5==3:
                b.b((k*.951,y,g+.058),(.375,.213,.021),'171b1e')
                for j in range(9):b.b((k*.951-.175+.044*j,y,g+.073),(.0172,.201,.014),'545a58')
    for x,y in [(-3.72,-4.13),(11.11,-5.091),(18.392,-4.06),(-12.44,-4.77),(1.376,-3.534)]:
        b.pipe((x,y,g-.041),(x,y,g+.022),.284,'383a3d',20)
        b.pipe((x,y,g+.021),(x,y,g+.023),.249,'3e4245',20)
        b.b((x-.541,y+.124,g+.022),(.355,.173,.009),'5a5c5d')
    b.b((1.037,-2.881,g+.371),(2.288,.144,.66),'686057')
    b.b((2.126,-1.641,g+.371),(.113,2.627,.66),'63645f')
    for j in range(9):
        m=rng.choice(['45534b','4b5346','6c725a'])
        x=-5.637+.909*j
        b.b((x,-3.123,g+.321),(.084,.097,.663),'979281')
        b.b((x,-3.123,g+.499),(.108,.108,.159),'dad2b2')
        b.pipe((x,-2.317,g),(x,-2.317,g+1.565),.063,'493d2e')
        foliage(b,rng,x,g)
    # Concrete curb returns align with the passage beside the apartment.
    b.b((-4.601,-3.364,g+.052),(12.83,.12,.12),'6d726d')
    b.b((2.141,-1.35,g+.071),(.122,3.88,.127),'818485')
    b.b((-4.283,-.724,g+.124),(9.09,.158,.173),'757479')
    for j in range(7):
        b.b((-7.228+j*.197,-2.,g+.173),(.022,2.933,.012),'5d6663')
    b.done()

def foliage(b,rng,x,g):
    tones=['3b543c','183422','344b2b','29412c','446533','2d4227','495735']
    for k in range(36):
        z=g+rng.uniform(.351,1.597)
        p=V((x+rng.uniform(-.422,.429),-2.291+rng.uniform(-.452,.452),z))
        b.pipe(p-V((0,0,.206)),p+V((0,0,.182)),.156,rng.choice(tones[:4]),7)
        for j in range(19):
            angle=rng.uniform(0,2*pi)
            radial=rng.uniform(.063,.221)
            side=V((-sin(angle),cos(angle),0))*rng.uniform(.032,.086)
            dr=V((cos(angle),sin(angle),rng.uniform(-.783,.993)))*radial
            o=p+V((0,0,rng.uniform(-.144,.199)))
            b.geo([o,o+dr+side,o+dr*1.48,o+dr-side,o+dr+V((0,0,.04))],
                  [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],rng.choice(tones))
def light_spot(p,q):
    return light('SPOT','Sodium • spill',p,q,'ff9225',2461,.634,spread=41,shadow=False)
def distribution(g):
    pole=aged('Concrete posts','89909a','5b5d5e',(.93,.57,.128),.84,2.93)
    steel=mat('Crossarms','9da6b1',.42,.49)
    china=mat('Insulators','dee9ed',.171,.033)
    light=mat('Low pressure sodium','ffcb7c',.22,glow=30.56)
    cable=mat('Street loop','343734',.659,.238)
    b=Batch('Distribution • insulators')
    prev=None
    for j,x in enumerate([-16.16,-7.11,1.015,14.176,27.047,38.84]):
        y=-6.89+.11*sin(.751*j)
        h=g+9.44+.13*cos(j*1.7)
        b.pipe((x,y,g),(x,y,h+.204),.135,pole,16)
        b.pipe((x,y,h+.211),(x,y,h+.228),.138,china,16)
        b.pipe((x,y,g+.127),(x,y,g+1.23),.153,'524740',12)
        for dz in (0,-.725,-1.58,-2.48):
            b.b((x,y,h+dz-.163),(.119,2.159,.101),steel)
            for s in (-1,1):
                b.pipe((x,y,h+dz-.537),(x,y+s*.652,h+dz-.139),.025,steel,8)
        for offset in (-.944,-.532,.466,.941):
            for z in (h,h-1.58):
                b.pipe((x,y+offset,z-.151),(x,y+offset,z+.185),.055,steel,9)
                for delta in (.018,.093,.134):
                    b.pipe((x,y+offset,z+delta),(x,y+offset,z+delta+.044),.092,china,8)
            if prev:
                px,py,ph=prev
                for delta in (.147,-1.433):
                    line('Low tension • slack',[(px,py+offset,ph+delta),
                      ((px+x)*.5,(py+y)*.5+offset,(ph+h)*.5+delta-.372),
                      (x,y+offset,h+delta)],.0124,cable,roundness=1)
        for off in (-.343,.343):
            b.pipe((x+.215,y+off,h-1.431),(x+.215,y+off,h-.842),.197,'8a989d',10)
            b.pipe((x+.215,y+off,h-.846),(x+.215,y+off,h-.811),.215,steel,10)
            b.pipe((x+.215,y+off,h-.821),(x+.215,y+off,h-.641),.053,china,8)
        prev=(x,y,h)
    for x,y,z in [(12.44,-6.88,6.427),(-3.38,-5.6,6.0),(25.311,-5.631,5.79),(-16.41,-6.14,6.1)]:
        p=(x,y,g+z)
        if x<=0:b.pipe((x,-6.861,g),(x,-6.861,g+z),.086,pole,12)
        b.pipe((x+1.736 if x>0 else x,-6.861,g+z-.267),p,.043,steel,8)
        b.b((x,y,g+z-.038),(.189,.281,.106),'a4a6a7')
        ball('Yellow pool',p,(.145,.171,.116),light,n=14,k=8)
        point('At the foot of the mast',(x,y+.37,g+z-.506),'ffab51',558,.266,shadow=True)
        light_spot((x,y+.681,g+z-.426),(x,y+.627,g+.081))
    b.done()
