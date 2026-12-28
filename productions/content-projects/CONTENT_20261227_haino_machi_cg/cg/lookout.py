"""C24. A long lens follows the turn from a scraped profile to the stack."""
from report import treatment
from streets import *
from fog_material import advection
from footpath import Steps
from squall import fold_back,tufts

def skyline():
    # More small windows between the roofs. Farthest blocks below the ridge.
    r=random.Random(50511)
    b=Batch('North Ward')
    faces=('9b9e98','b3b5b1','797b7f','888d8e','a69e95')
    for row in range(7):
        y=135.412+7.711*row
        for j in range(10):
            x=-30+6.021*j+r.uniform(-.23,.37)
            height=r.uniform(-2.89,-1.781)+.16*row
            if j%4==1:height+=.518
            m=r.choice(faces)
            b.b((x,y,height-3.116),(5.182,5.1,6.232),m)
            b.b((x,y,height),(5.38,5.381,.178),'636863')
            for k in range(4):
                for l in range(2):
                    b.b((x-1.87+k*1.253,y-2.578,height-.753-2.139*l),(.991,.09,1.1),'42474b')
                    b.b((x-1.87+k*1.253,y-2.654,height-.744-2.139*l),(.047,.064,1.178),m)
            if j%3:b.b((x+.48,y,height+.634),(1.581,1.571,1.261),m)
            if j%4:
                b.pipe((x-1.418,y,height),(x-1.418,y,height+1.671),.042,'434957')
                for k in range(4):
                    b.b((x-1.722+k*.237,y,height+1.72),(.029,.623,.039),'43463b')
    b.done()

def rooftop():
    ground=aged('Roof • pitted concrete','939a99','676b6e',(.97,.59,.98),scale=34.54)
    box('Slab',(.016,-1.593,-.118),(7.611,6.671,.237),ground,bev=.009)
    plaster=aged('Plaster','858f95','27292b',(.77,.94,.51),scale=6.41)
    cap=aged('Watermarked concrete','a8b4bb','686d6f',(1,1,.826),scale=34.045)
    p=(-2.74,-1.786);q=(3.62,4.606)
    parapet(p,q,0,.383,plaster,cap)
    # Grime and rain trails over the near edge.
    r=random.Random(741)
    b=Batch('Coping')
    beam=V((*q,0))-V((*p,0));d=beam.normalized();left=V((-d.y,d.x,0))
    m=mat('Under the lip','252829',.897)
    for i in range(409):
        span=r.uniform(.93,5.13)
        x=V((*p,.409))+d*span-left*.2198
        w=r.uniform(.00065,.00377);h=r.uniform(.002,.014)
        if i%27==0:h=r.uniform(.061,.092)
        x.z-=r.uniform(.0,.109-h)
        b.geo([x+d*w,x-d*w,x-d*(.54*w)-V((0,0,h*.593)),x+d*(.1*w)-V((0,0,h))],[(0,1,2,3)],m)
    for h,a in [(.038,.104),(.017,.129),(.232,.099)]:
        b.pipe(V((*p,h))-left*a,V((*q,h))-left*a,.0061,'454b51',9)
    b.done()
    # Dust collects against the bottom edge of the wall.
    for j in range(74):
        p0=V((*p,0))+d*r.uniform(1.8,4.618)-left*r.uniform(.095,.174)
        ball('Chips',p0,(.005,.008,.002),'4b4949',n=7,k=4)

def staging(plan,cam,a):
    soles=Steps(a,[(1,0,0),(120,.01,0)],.76,0.).mesh
    p=V((.323,.031,.001))
    az=-147.33;yaw=Q((0,0,az))
    feet={}
    for side,x,y,ang in [(1,.262,-.019,-61.833),(-1,.415,.146,-137.12)]:
        q=Q((0,0,ang-az))
        v=yaw.inverted()@(V((x,y,.0))-p)
        v.z+=.00136-(soles[side]@np.asarray(q.to_matrix())[2]).min()
        feet[side]=(v,q,(.126*side,-1,.012))
    def align(v,uv,fr):
        pos=cam.rotation_quaternion.inverted()@(p+yaw@v-cam.location)
        width=-pos.z*2*tan(R(plan['fov'])*.5)
        target=V(((uv[0]-270)*width/960,(480-uv[1])*width/960,pos.z))
        return v+yaw.inverted()@(cam.rotation_quaternion@(target-pos))
    for f,key0 in enumerate(plan['keys'],1):
        eye=V(key0[:3]);at=V(key0[3:6]);u=key0[6];t=timeat(f)
        shoot(cam,f,eye,at,plan['fov'],(.254,.057,1.468))
        twist=Q((1.13+.71*sin(t*2.941)+.321*u,-.574+.843*u,6.46-6.71*u+.752*sin(1.326*t)))
        head=Q((-.179+.88*cos(t*2.33)+3.116*u,-1.74+1.844*u,39.919-28.064*u+.439*sin(t*3.03)))
        neck=V((0,-.013,.609))
        hip=V((-.007+.0047*sin(1.548*t),.017-.005*u,.869+.00178*sin(t*3.161)))
        crown=hip+twist@(neck+head@V((0,.009,.065)))
        target=align(crown,key0[9:11],f)
        hip+=(target-crown)*.851
        # The far sleeve passes between the torso and the concrete. The foreground
        # knuckles are tracked explicitly to keep the hand at the same height.
        arms={}
        for s in (-1,1):
            shoulder=hip+twist@V((.175*s,0,.431))
            w=sin(2.54*t+s)
            wrist=shoulder+V((s*( .056+.004*sin(t*2)),-.086-.032*u+.008*sin(2*t),-.515+.006*s))
            orient=Q((88-5*s+1.8*w,9*s,107*s+5*w))
            if s>0:
                knuckle=wrist+orient@V((0,-.071,-.017))
                wrist+=align(knuckle,key0[7:9],f)-knuckle
                # Ease the palm around the lower edge of the waistband.
                off=exp(-((f-38)/17.64)**2)
                wrist+=V((.011, .007,-.002))*off
            else:
                wrist+=V((.024,-.121,.017))
            distance=(wrist-shoulder).length
            if distance>.534:wrist=shoulder+(wrist-shoulder)*(.534/distance)
            arms[s]=(wrist,orient,(.976,.998,.962,.928,.962),.042,(.241*s,.387,-1))
        a.pose(f,p,yaw,arms=arms,hip=hip,torso=twist,feet=feet,head=head,neck=neck,
               blink=blinkat(t,.932,1.974,3.776),brow=.52,look=(-3.264+.376*cos(2.644*t),-1.12),jaw=.044)

def overlook_stack(tag='sm08'):
    plan=jget(SOURCE/'pillar.json')
    with group('Waterworks'):
        stack=treatment()
        skyline()
        dome('overcast',(.64,-.837,.29),strength=1.156)
        sun((-.484,-.711,1.17),'dcecfc',.94,36.366)
        aerial('93abc7',22.332,199,.682)
    with group('North wind'):
        if tag:
            advection(tag,stack,6.722,.916,shape=(1,1,1.124))
    with group('On the opposite rooftop'):
        rooftop()
        a=Actor(wind=1.285)
        from closeup import grime
        grime(a,1.678)
        fold_back(a);tufts(a.face)
        a.torso.scale=(1.028,1.083,1)
        a.face.scale=(1.032,1.051,1.068)
        for hand in a.hands.values():hand.root.scale=(.932,.941,.933)
        area('Overcast',(-1.68,-2.32,3.29),(.361,-.141,.966),'c7d8ec',76.9,3.17)
    cam=camera((0,-4.827,1.426),(0,0,1.08),27.6,fstop=11.627)
    staging(plan,cam,a)
    mark('There!',1.774);mark('The waterworks',3.188);mark('A gust',4.006)
    a.report()
    Set.scene.cycles.volume_biased=True
    Set.scene.cycles.volume_step_rate=1.274
    Set.scene.cycles.volume_max_steps=163
    Set.scene.view_settings.exposure=-.231
