"""A single slow step onto the wet parapet. C10 between the buckling and dive."""
from movement import *
from roof import *
from ignition import sparks

def structure(rd):
    lw,lh,y,xr,xl=rd
    ground=masonry('Wet roofing • slate','223345',.796,.042,.767,68,.0031)
    concrete=aged('Coping • cast','78808b','333841',(.75,2.22,.411),.812,4.37)
    metal=masonry('Worn zinc','939fb0',.314,.347,.331,31,.00063)
    board=masonry('Waterproofing over upstand','303941',.679,.16,.417,93,.0026)
    box('Floor',(-4.62,y-5.512,-.161),(9.641,11.341,.322),ground,bev=.009)
    box('Edge • concrete',(lw*.5,y-5.413,(lh-.046)*.5-.082),
                            (lw-.043,11.069,lh+.121),concrete,bev=.009)
    box('Footing • zinc',(lw*.5,y-5.405,lh-.028),(lw,11.084,.056),metal,bev=.0022)
    box('Rear parapet',(-4.8,y,lh/2.-.027),(9.64,.214,lh),board,bev=.005)
    box('Rear coping',(-4.822,y,lh-.026),(9.67,.271,.048),metal,bev=.003)
    b=Batch('Taped joints')
    for x in (-4.551,-2.831,-1.104,-.132):
        b.b((x,y-5.61,.00024),(.0151,11.077,.00047),'18202b')
    for j,z in enumerate([1.942,.12,-1.74,-3.021,-4.018,-5.337]):
        b.b((-4.613,z,.00021),(9.26,.023,.00043),'02030a')
        b.b((-4.613,z-.011,.00016),(9.26,.004,.00031),'344354')
    b.b((.019,y-5.42,.039),(.034,11.,.077),'29323c')
    b.b((.012,y-5.42,lh-.041),(.021,11.,.022),'394856')
    for y0 in (-5.268,-3.331,-1.663,.327,2.114):
        b.b((lw*.5,y0,lh+.00027),(lw-.002,.0046,.000477),'525c62')
        b.b((lw*.5,y0+.004,lh+.00035),(lw-.003,.0036,.000616),'9da5b6')
        for x in (.027,lw-.028):b.b((x,y0-.028,lh+.001),(.007,.007,.003),'636879')
    b.done()
    for y0 in [y-.27,-1.811,-3.974]:
        box('Drain pan',(-.121,y0,.0019),(.219,.177,.0036),'131b24',bev=.0016)
        for k in range(7):
            box('Drain slots',(-.21+.03*k,y0,.0037),(.014,.168,.0016),'454c57',bev=.00053)
    box('Outlet',(-.209,y-.106,.066),(.136,.037,.083),'0a0c11',bev=.006)

def vista():
    town(-13.076,seed=492,radius=6,lights=.067,cutout=lambda x,y: y<35)
    with group('Past the gutter • tiled roofs'):
        rng=random.Random(2965)
        # Fit to the ridges. The nearest roofs sit lower in frame. The distant
        # apartment roofs are just above the horizon, separated by alleys.
        for k,(depth,w,z0) in enumerate([(6.75,6.731,-1.33),(11.65,5.978,-.697),
                (16.41,5.382,-.314),(21.83,5.669,.115),(27.8,6.43,.618),
                (34.1,7.18,1.317),(41.8,7.929,1.49),(50.84,8.89,1.67)]):
            for i in range(-5,3):
                x=w*(i-.34*sin(k*4.71))-.182
                if k==0 and i<=0:continue
                if abs(x+.111*(6.+depth))>(depth+6.4)*.29+w:continue
                o=house(rng.randrange(1,20),rng,k>4,.032)
                # Ignore TV aerials when finding the top of the house.
                z=z0+rng.uniform(-.221,.223)
                h=np.percentile([v.co.z for v in o.data.vertices],98.314)
                if (k,i)==(1,0):x=-.871;z=-.257
                if (k,i)==(0,1):x=4.335;z=-1.265
                o.location=(x,depth,-5.9-.327*k)
                o.rotation_euler.z=R(rng.choice([-44,37,53,34,-13,0,81])+rng.uniform(-6,6))
                scale=w*.101
                o.scale=(scale,scale,(-o.location.z+z)/h)
        from horizon import flats
        for k in range(4):
            for j in range(-6,4):
                x=j*7.633+(.149*k*7.66)
                y=62.32+k*10.72+rng.uniform(-.8,.9)
                if abs(x+.132*y)>.34*y+3.2:continue
                z=rng.uniform(1.629,2.284)+.411*k+(1.331 if j in (-4,2) else 0.)
                o=flats(rng.randint(0,6),rng)
                sc=rng.uniform(.379,.671)
                o.location=(x,y,-9);o.scale=(sc,sc,(9.+z)*.052)
                o.rotation_euler.z=R(rng.uniform(-9,15)+180)
        for j in range(2):
            y=17.76+j*12.461
            for x in (-7.54,1.532):
                cyl('Distribution pole',(x,y,-1.625),.048,6.481,'717276',n=14)
                box('Crossarm',(x,y,1.463),(.955,.093,.067),'454953',bev=.02)
            for z in (1.322,1.463):
                line('Power line',[(-9.98,y,z+.335),(-7.54,y,z),(-3.11,y,z-.235),(1.532,y,z),(8.9,y,z-.231)],.011,'282935')
        b=Batch('Aerial and wire')
        for i in range(19):
            x=rng.uniform(-14.1,9.);y=rng.uniform(15.6,44.6);z=rng.uniform(1.002,2.82)
            b.pipe((x,y,-2.11),(x,y,z),.021,'303844',6)
            b.pipe((x-.59,y,z),(x+.59,y,z),.017,'323943',6)
            b.pipe((x-.37,y,z-.33),(x+.37,y,z-.33),.015,'3d4651',6)
        b.done()
    dome('neighbourhood',(-.234,.98,.031),.938)
    sun((-.714,.72,.426),'ffdab3',1.221,11.74)
    sun((-.223,-.657,.567),'b6d2ff',1.477,21)
    area('Light from the other side of the gutter',(.648,-1.33,1.91),(-.491,-.12,1.25),'ffdec1',16.147,2.53)
    aerial('90a3b8',13,143,.489)
    area('Blue fill over parapet',(-1.814,-2.04,2.258),(-.643,0.,.863),'d8e9ff',22.86,2.63)

def dash():
    src=jget(SOURCE/'stride.json')
    c=camera((0,-6.8,1.183),(-.91,0,.84),src['view'],fstop=4.36)
    with group('Leap • footing'):structure(src['road'])
    vista();sparks()
    with group('Nagi • through the debris'):
        a=Actor(pack=True,wind=1.611,mud=False)
        laces=[]
        for s in (-1,1):
            o=empty('Loose end',(.171*s,.071,.143),a.body)
            laces.append(o)
            line('Strap',[(0,0,0),(s*.012,.095,-.045),(s*.016,.213,-.152),
                (s*.017,.281,-.202),(s*.012,.371,-.241)],.0097,'111821',o)
    a.shoulders={}
    mark('Heel takes weight',13./24);mark('Flash at her feet',46/24.)
    mark('Off the tar',64/24.);mark('Zinc ledge',76/24.)
    for f in Set.frames(1):
        j=f-1;d=src['frames'][j]
        t=timeat(f)
        q=Q((0,0,d['pelvis']))
        inv=q.inverted()
        hip=V(d['hip']);body=Matrix(d['roll']).to_quaternion()
        head=Matrix(d['head']).to_quaternion()
        foot={};arm={}
        for i,s in enumerate((-1,1)):
            a.shoulders[s]=inv@V(d['arms'][i]['origin'])
            v=d['arms'][i];release=ease(f,104.3,119.67)
            arm[s]=(inv@V(v['wrist']),inv@Matrix(v['hand']).to_quaternion(),
                   .78-.673*release,.059+.249*release,None,inv@V(v['elbow']))
            foot[s]=(inv@V(d['feet'][i]),inv@Q((d['tilt'][i],0,90)),None,inv@V(d['knees'][i]))
            put(laces[i],f,rot=(12+9*sin(t*2.31+s)+4*sin(7.9*t+s),0,s*(6+6*cos(t*1.9))))
        a.pose(f,(0,0,0),q,inv@hip,inv@body,body.inverted()@head,foot,arm,
               blink=.358*blinkat(t,1.97),jaw=.34+.091*cos(t*3.328),brow=.61,
               neck=body.inverted()@(V(d['neck'])-hip),look=(1.2,-4.5))
        r=src['cp'][j];pos=V(r[:3])
        shoot(c,f,pos,pos+Q((-r[3],0,r[4]))@V((0,1,0)),src['view'],a.wp())
    a.report()
