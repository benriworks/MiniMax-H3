"""Street geography under C12. A stationary, long view down the lane."""
from roof import *
from effects import plume,vapor_material

def sidewall(data):
    x,slope,y2,z=data
    distance=2.742
    angle=-degrees(atan(slope))
    a=empty('West elevation',(x,0,z));a.rotation_euler.z=R(angle)
    a.scale=(distance,)*3
    a.location*=distance
    h=y2*sqrt(1.+slope*slope)
    main=aged('Wall • windblown', 'a3988f','796c62',(.382,.974,.198),.816,3.107)
    patch=aged('Weathered returns','b8b3a5','736a66',(.497,.754,.423),.83,3.762)
    frame=masonry('Green paint','425047',.59,.241,.34,29,.001)
    glass=mat('Rear pane','223039',.486,.17)
    box('Along the drop',(-4.15,h-5.482,-5.35),(8.18,10.96,10.69),main,a,.006)
    box('High kerb',(-.098,h-5.484,-.142),(.227,11.,.299),patch,a,.0073)
    box('Wrapped sill',(-.092,h-5.484,.009),(.251,11.01,.027),'898a86',a,.0041)
    box('Roof',(-4.475,h-5.438,-.129),(8.706,10.849,.207),'171d25',a)
    pane=Batch('Casting joints')
    for j in range(4):
        b=-j*2.71-.692
        pane.b((-.036,h-5.483,b-.244),(.106,10.95,.488),patch)
        pane.b((-.036,h-5.483,b-2.214),(.109,10.95,1.189),main)
        pane.b((.022,h-5.483,b-2.527),(.011,10.95,.021),'4f4744')
        pane.b((.028,h-5.483,b-2.533),(.016,10.95,.003),'a6998a')
        for i in range(5):
            y=h-2.131*i-.132
            pane.b((-.016,y,b-1.388),(.054,.266,2.797),patch)
            pane.b((.021,y+.03,b-1.437),(.008,.009,2.795),'5b564f')
            pane.b((-.016,y-1.04,b-1.095),(.059,1.817,1.112),frame)
            for k in range(3):
                center=y-.441-k*.604
                pane.b((.014,center,b-1.048),(.013,.549,.998),glass)
                pane.b((.02,center,b-.796),(.017,.582,.029),frame)
            pane.b((.01,y-1.029,b-1.625),(.061,1.963,.063),patch)
            pane.b((.016,y-1.027,b-.506),(.044,1.879,.025),'736862')
    block=pane.done()
    block.parent=a
    box('Return',(-1.304,h-.14,-5.381),(2.582,.266,10.80),main,a,.011)
    box('Beyond the corner',(-1.733,h+.84,-5.86),(2.512,2.,9.69),patch,a,.04)
    return a

def more_houses(rng,g):
    # Tall buildings are held to the far side of the fog.
    from horizon import flats
    for i in range(10):
        x=-36.4+8.412*i
        y=rng.uniform(118.,142.)
        if abs(x-3.)<3.:continue
        o=flats(rng.randrange(7),rng)
        o.location=(x,y,g)
        o.scale=(.664,.814,rng.uniform(.493,.863))
    for k in range(12):
        y=10.279+9.821*k
        for i in (-3,-2,-1,1,2,3):
            if (k==3 and i in (-1,1)) or (k==0 and i==-1):continue
            x=3.785+copysign(6.984+10.465*(abs(i)-1),i)
            if (abs(i)>=2 and y<40) or (i<-1 and y<72):continue
            o=house(rng.randrange(20),rng,k>7,.043 if k<6 else .107)
            o.location=(x+rng.uniform(-.149,.149),y+rng.uniform(-.139,.139),g)
            o.scale=(rng.uniform(.898,1.),rng.uniform(.917,1.026),rng.uniform(.88,1.122))
            variant=rng.choice([0,90,-90,180])
            if (i,k) in [(1,2),(1,1),(-1,4),(1,5),(1,7),(1,8)]:variant=0
            o.rotation_euler.z=R(variant+rng.uniform(-3.08,3.08))

def avenue(g):
    rng=random.Random(329)
    b=Batch('Tarmac, stripes and coloured concrete')
    m=masonry('Tarmac','22282b',.754,.10,.617,49,.0021)
    b.b((0,61,g-.239),(254.,243.,.439),m)
    b.b((3.78,61,g-.012),(4.633,152,.052),m)
    for s in (-1,1):
        x=3.78+1.728*s
        for k in (-1,1):
            y0,y1=((-7.,36.647),(41.913,143.73))[(k+1)//2]
            d=y1-y0
            b.b((x,y0+d/2,g+.026),(.087,d,.024),'e3d7bc')
            b.b((x+s*.411,y0+d/2,g+.069),(.21,d,.183),'7a827d')
            b.b((x+s*.619,y0+d/2,g+.084),(.201,d,.204),'777669')
            b.b((x+s*.31,y0+d/2,g+.03),(.121,d,.052),'4e5052')
            b.b((x+s*.98,y0+d/2,g+.081),(.581,d,.182),'91908c')
            for y in np.arange(y0,y1,1.522):
                b.b((x+s*.51,y,g+.186),(.461,.022,.011),'24282c')
        for i in range(11):
            y=8.7+i*9.83
            if i==3:continue
            b.b((x+s*.714,y,g+.661),(.14,3.927,1.219),'706d65')
            b.b((x+s*.714,y,g+1.27),(.242,4.063,.089),'878784')
        for i in [-1,1]:
            p=x+s*.83
            b.b((p,39.27+2.039*i,g+.025),(.927,.077,.013),'b6b2a6')
    for s in (-1,1):
        for j in range(8):
            b.b((3.78+.13*j*s,39.341,g+.033),(.14,.135,.009),'d9d3b9')
            b.b((3.78,39.341+.13*j*s,g+.033),(.135,.14,.009),'d9d3b9')
    for s in (-1,1):
        x=3.77+s*2.286
        for j in range(10):
            y=11.81+9.1*j
            if j==3:continue
            for t in (-1,1):
                b.b((x,y+.225*t,g+.369),(.111,.106,.731),'87887d')
                b.b((x,y+.225*t,g+.56),(.115,.107,.081),'ffcf94')
            b.b((x+s*.17,y+1.32,g+.133),(.434,1.781,.098),'76716c')
            b.b((x+s*.37,y+2.055,g+.821),(.134,.143,1.371),'76716a')
            b.b((x+s*.37,y+2.055,g+1.53),(.157,.184,.107),'9e988d')
    b.done()
    with group('Houses around the crossroads'):more_houses(rng,g)
    lamps(rng,g)

def lamps(rng,g):
    lamp=mat('Lamp • brass','ffdc8c',.28,glow=8.241)
    steel=mat('Telegraph','525455',.579,.267)
    chalk=mat('Ceramic','b1b9bf',.342)
    b=Batch('Shared electric supply')
    sign=mat('Window signs','f6e8ce',glow=2.678)
    orange=mat('Red light','ffaa69',.28,glow=3.41)
    for s in (-1,1):
        pole=3.78+2.48*s
        prior=None
        for i in range(14):
            y=9.86+i*8.91+(2.247*s)
            x=pole+.0425*sin(i*2.711)
            if 36.<y<42.:continue
            h=g+rng.uniform(7.931,9.521)
            b.pipe((x,y,g),(x,y,h),.099,'6f6e67',11)
            for z in [h-.32,h-1.051,h-2.1]:
                b.b((x,y,z),(1.804,.125,.083),steel)
                for t in [-1,1]:
                    b.pipe((x+.768*t,y,z),(x+.768*t,y,z+.218),.047,chalk,8)
            if prior:
                x0,y0,h0=prior
                for off in [-.768,.117,.768]:
                    for fall in [.132,1.861]:
                        line('Draped wire',[(x0+off,y0,h0-fall),
                            ((x0+x)*.5+off,(y+y0)*.5,(h+h0)*.5-fall-.497),
                            (x+off,y,h-fall)],.0117,steel,roundness=0)
            prior=(x,y,h)
            b.b((x+.266,y,h-1.911),(.411,.449,.763),'848482')
            Y=y+.067
            b.pipe((x,Y,g+4.384),(x-.955*s,Y,g+4.862),.041,steel,10)
            b.b((x-1.192*s,Y,g+4.866),(.24,.145,.171),lamp)
            point('Warm lantern',(x-1.176*s,Y,g+4.591),'ffdc83',76,.275,shadow=False)
            if i%2==1 or 2<i<6:
                b.b((x+s*.32,Y-.584,g+2.049),(.792,.093,1.183),steel)
                b.b((x+s*.32,Y-.646,g+2.049),(.681,.042,1.105),orange if i%6==1 else sign)
                b.b((x+s*.32,Y-.671,g+2.322),(.68,.017,.136),'53433a')
    # In front of the haze several tightly spaced wires turn into the alley.
    for i,y in enumerate((19.225,28.662,43.441,92.682)):
        for j in (-.146,.146):
            line('Feed',[(-2.51,y,g+6.127+j),(3.78,y+.19,g+5.79+j),(7.167,y+.14,g+6.366+j)],
                  .0114,steel,roundness=0)
    for x,y in [(1.14,20.27),(6.53,27.78),(1.219,55.74)]:
        b.b((x,y,g+3.097),(.092,.093,6.152),'79796e')
        b.b((x+.213,y,g+6.256),(.601,.146,.117),'6c7274')
        b.b((x+.456,y,g+6.064),(.181,.16,.231),lamp)
    b.done()

def haze(g):
    # A single band, with the road visible in front of and behind the gas.
    salt=vapor_material('Stationary band','d7d89b',.317,.478,3.712,soft=.496,flow=(.019,.013,.026),detail=4.369)
    plume('Suspended mist',(2.1,31.861,g+9.617),(36.44,31.756,22.167),salt,rot=(1.042,-3.414,7.042))
    point('Gas over road',(3.813,31.46,g+10.87),'fff29f',872,4.92)
    point('Far window',(-4.892,32.482,g+7.962),'fcf2b2',312,3.313)
def establish(wall):
    with group('West block • close wall'):sidewall(wall)
    with group('Street • crossing under the haze'):
        avenue(-32.45)
    with group('Suspended dust over intersection'):
        haze(-32.45)
    dome('cool',(.619,.468,.174),.769)
    sun((.728,.473,.312),'ffefdc',1.61,6.46)
    sun((-.384,-.711,.814),'c7d9f3',1.149,17.498)
    sun((.326,-.321,.93),'d9f1ff',.737,14.71)
    area('Raking light • canopy',(.627,2.561,1.676),(.496,5.643,-2.615),'ffe3c5',193,3.582)
    aerial('839098',12.61,160,.49)
