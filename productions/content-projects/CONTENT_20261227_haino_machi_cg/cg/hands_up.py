"""C08, the false surrender. One locked lens, two independent planes of action."""
from movement import *
from roof import *
from footpath import Steps
from landing import street,felt
from launch import spline

def ledge(level,edge):
    w=6.42;d=7.2
    m=aged('Concrete • bleached','c0ccda','747881',(.743,6.7,1.),.874,1.23)
    box('High terrace',(edge+w*.5,0,level-.176),(w,d,.352),m,bev=.007)
    stone=aged('White cement','e1e1df','777671',(2.4,1,.769),.799,5.21)
    cap=masonry('Parapet • reflection','dadbe4',.5,.218,.31,137,.00051)
    box('Edge wall',(edge+.041,0,level+.091),(.201,7.241,.19),stone,bev=.005)
    box('Standing seam',(edge+.154,0,level+.013),(.068,7.224,.022),'7c7978',bev=.002)
    for i in range(-2,3):
        box('Folded coping',(edge+.036,i*1.723+.284,level+.197),(.235,1.706,.043),cap,bev=.0031)
    gold=aged('Stripe • safety','ffb110','9f6718',(6,1,1),.841,4.2)
    box('Safety band',(edge+.573,0,level+.001),(.195,d,.0023),gold,bev=.002)
    rng=random.Random(153)
    b=Batch('Paint wear • grit')
    for j in range(1250):
        x,y=(rng.uniform(.119,2.164),rng.uniform(-1.44,1.43)) if j>640 else (rng.uniform(.13,.236),rng.uniform(-1.267,1.347))
        if .45<x<.692 and j%9:continue
        k=rng.choice(['353531','3b3f45','8b8783','888680','7b7d88','4e5056'])
        l=rng.uniform(.005,.061)
        b.b((edge+x,y,.00293+level),(l,.00456,.00041),k,(0,0,rng.uniform(-5.1,4.2)))
        for i in range(3):
            b.b((edge+x+rng.normalvariate(0,.026),y+rng.uniform(-.015,.013),level+.00273),
                (rng.uniform(.002,.011),rng.uniform(.001,.005),.000269),k)
    b.done()
    for y in (-1.63,.884):box('Roof joint',(edge+1.89,y,level+.001),(3.448,.008,.002),'6d6972')
    for i in range(26):
        x,y=rng.uniform(.136,.235),rng.uniform(-1.33,1.14)
        line('Crack',[(edge+x+.011*sin(k*2.3+i),y+k*.017,.0026+level) for k in range(rng.randint(4,12))],
             rng.uniform(.0005,.0021),'3a3737',bz=False)

def reverse(cp,pitch):
    # Re-use the first-person method of lining up the 3D street. No background plate.
    original=Set.shot
    try:
        Set.shot=3
        street(cp,pitch,1.984)
        with group('Low roof • tank, condensers, waterproofing'):
            o=empty('Far parapet',(cp.x-8.5+4.602*1.142,.057,0))
            o.scale=(1.142,1.149,1.122)
            old=set(bpy.data.objects);felt()
            for obj0 in set(bpy.data.objects)-old:
                if not obj0.parent:obj0.parent=o
        evening()
    finally:Set.shot=original
    dome('neighbourhood',(-.934,.381,.086),.989)
    ledge(.4388,cp.x-3.424)
    for d in bpy.data.lights:
        if d.type=='SUN' and d.energy>3:d.energy=2.837;d.angle=R(16.524)
    area('Clouds • reflection',(5.492,-2.762,2.73),(3.7,.1,1.4),'ffdfbf',42,2.12)
    area('Pale key',(7.221,-.501,4.783),(7.178,.601,1.54),'c6dcff',47,2.873)

def guard(a,f,cp):
    t=timeat(f)
    # The guard holds still, with a tiny shift due to his breathing.
    p=V((-.05136,-.25087,.958+.00146*sin(4.377*t)))
    q=Q((50.68465+.142*sin(2.168*t),-23.7574,34.5032+.11*cos(2.853*t)))
    arms={}
    for side in (-1,1):
        v=prop_hand(side,5.)
        pole=(-.592,.313,-.832) if side<0 else (.48,.41,-.841)
        arms[side]=(p+q@(V(v[:3])*.001),q@Q(v[3:6]),.564,.06,pole)
    a.pose(f,(cp.x-.786895,.41213,.4388),(0,0,-51.965),hip=(0,0,.847),
           torso=(10.334+.201*sin(t*3.021),.3,-6.384),head=(-12.534,-4,-22.91),
           neck=(-.012,-.025,.621),arms=arms,weapon=(p,q))

def parley():
    cfg=jget(SOURCE/'surrender.json')
    px,py,pz,pitch,angle=cfg['camera']
    cp=V((px,py,pz))
    S,C=sin(R(pitch)),cos(R(pitch))
    focal=360./tan(.5*R(angle))
    with group('The gap between roofs'):reverse(cp,pitch)
    with group('In the near field'):b=Actor('soldier',armed=True)
    for ob in b.armed.children:
        if ob.name.startswith(('Barrel band','Bore','Opening','Barrel.002')):
            ob.scale.x=.723;ob.scale.y=.723
    b.scale=1.008394;b.root.scale=(b.scale,)*3
    with group('Crossing • palms out'):
        from close_roof import scars,nape
        a=Actor(wind=1.031,mud=False)
        blemish=scars(a)
        nape(a)
        a.face.scale=(1.123,1.117,1.125);a.width=1.067
        a.torso.scale=(1.141,1.183,1.073)
        a.hood.root.scale=(1.096,1.064,.931);a.hood.root.location.z+=.022
        for hand in a.hands.values():hand.root.scale=(1.234,1.15,1.167)
    # Collapse blown-out speculars on the cheek in the last direct light.
    face=a.head.rig['o']
    m=face.data.materials[0]
    t=m.node_tree
    p=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
    b0=p.inputs['Base Color']
    t.links.new(blend(t,b0.links[0].from_socket,(.784,.683,.619),.893,(-156,-583),'MULTIPLY'),b0)
    socket(p,'Specular IOR Level',.159)
    mark('Palms already up',.004);mark('Right foot forward',2.433);mark('Beneath the wall',4.476)
    c=camera(cp,cp+V((-C,0,-S)),angle,focus=5.623,fstop=3.01)
    marks=[(1,px-cfg['root'][0][0],-.009),(120,px-cfg['root'][-1][0],.016)]
    walk=Steps(a,marks,.937,.793)
    def plane(p,d):
        x,y=p
        r=(360-y)/focal
        height=d*(S-r*C)/(C+r*S)
        return V((px-d,(x-202.5)/focal*(d*C+height*S),pz-height))
    for f in Set.frames(1):
        t=timeat(f)
        u=(f-1)/119.
        guard(b,f,cp)
        xy,phase=walk.sample(f)
        motion=gait(phase,False,walk.stride,energy=.611)
        walk.plant(xy,90.,motion['feet'])
        pos=V((*xy,0));r=Q((0,0,90));d,across=cfg['root'][f-1]
        nose,hr,hl,er,el,chest,hem=cfg['tracked'][f-1]
        lean=3.569+.47*sin(phase*pi2)
        h=Q((lean,1.149*cos(phase*pi2+.237),1.639*cos(phase*pi2-.549)))
        head=Q((-4.432-.526*sin(2.16*t),1.411*cos(2.816*t),.643+1.621*sin(3.422*t)))
        neck=V((0,-.023,.616+.035*u))
        pt=V([x*y for x,y in zip(face.data.vertices[1].co,a.face.scale)])
        rest=h@(neck+head@pt)
        hi=plane(nose,d+rest.y)
        hip=r.inverted()@(hi-pos)-rest
        # Smooth the gait at each change of support, constrain both links and let
        # the spine extend a few millimetres as the weight settles over the foot.
        hip.z=.43*hip.z+.57*(motion['hip'].z-.012+.0081*u)
        hip.y=motion['hip'].y*.34
        hip.x*=.894
        for side,(p0,*_) in motion['feet'].items():
            v=hip+V((side*.079,0,0))-p0
            maximum=p0.z+sqrt(max(.0001,.8021**2-v.x*v.x-v.y*v.y))
            hip.z=min(hip.z,maximum)
        dx=r.inverted()@(hi-pos)-rest-hip
        neck+=h.inverted()@V((dx.x*.845,0,dx.z*.873))
        for k in blemish:k.value=.379+.059*cos(t*4.114);key(k,f,'value')
        arms={}
        for side,hand in ((-1,hr),(1,hl)):
            ctr=r.inverted()@(plane(hand,d-.09)-pos)
            forward=V((.068*side+.025*sin(3.26*t+side),.074+.017*sin(3.787*t),1)).normalized()
            q=fingers_along(forward,(.08*side,1,.021))
            wr=ctr-forward*.065
            wr.y=-.108+.014*sin(t*2.139+side)
            arms[side]=(wr,q,[.111,.117,.132,.183,.451],.38,(side*.731,.21,-1))
        a.pose(f,pos,r,hip=hip,torso=h,head=head,neck=neck,arms=arms,feet=motion['feet'],
               jaw=.159+.039*cos(t*3.612),blink=blinkat(t,1.215,3.729),look=(4.835,2.347),brow=.33)
        shoot(c,f,cp,cp+V((-C,0,-S)),angle,a.wp())
    a.report();b.report()
