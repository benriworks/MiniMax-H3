"""C09. Glance back, loop the pack over both shoulders, tighten and break away."""
from movement import *
from roof import *
from close_roof import nape,scars,airlocks
from harness import Wearing

def machinery():
    # The measured front corners, feet and branding strip all belong to separate units.
    for j,y in enumerate([-.667,.224,1.326,2.438]):
        pos=(.615-.012*j,y,0)
        o=ac(pos,-90)
        o.scale=((1.049 if not j else .837 if j==1 else 1.18),.995,1.17-.0073*j)
        m=masonry('Enamel • powder','bfc5cb',.5,.239,.361,68,.00067)
        for a in (-1,1):
            box('Mount',(a*.332,0,.039),(.18,.451,.074),m,o,.003)
        box('Wiring cover',(.354,-.182,.337),(.126,.013,.372),m,o,.006)
        for k in range(16):
            box('Cooling slot',(.356,-.19,.204+.0098*k),(.096,.006,.0028),'687278',o,.00071)
        for x in (-.427,.267,.438):
            for z in (.175,.731):
                cyl('Screw',(x,-.174,z),.006,.009,'454b4d',o,10,(90,0,0),.0007)
        v=[];faces=[]
        for i,a in enumerate(angles(96)):
            c=cos(a);t=sin(a);r=.293/max(abs(c),abs(t))
            for s,d in [(r,-.169),(r,-.215),(r-.003,-.222),(r-.008,-.225),(.279,-.225),(.274,-.221),(.274,-.188)]:
                v.append((-.086+c*s,d,.454+t*s))
            for k in range(6):
                start=i*7+k;end=(start+7)%(96*7)
                faces.append((start,start+1,end+1,end))
        mesh('Faceplate • service',v,faces,m,o,smooth=True)
        cyl('Badging',(-.086,-.238,.454),.049,.012,m,o,36,(90,0,0),.002)
        for i in range(1,11):hoop('Fan grille • wire',(-.086,-.23,.454),.273*(i+.52)/12.,.0024,m,o,(90,0,0),54)
    tank=cistern((1.199,3.827,0))
    tank.scale=(.855,.826,.846)
    steel=masonry('Cold riser','5b6366',.516,.413,.291,31,.000521)
    line('Riser',[(.692,3.404,.054),(.594,3.404,.131),(.594,3.404,1.481),
        (.594,3.404,1.536),(.628,3.404,1.564),(.736,3.404,1.564)],.016,steel)
    for h in (1.223,1.508):
        cyl('Bushing',(.594,3.404,h),.023,.023,steel)
    m=aged('Ledge • concrete','6a6b6f','302e31',(.64,2.612,.311),.84,6.14)
    parapet((-.811,-1.629),(-.811,4.139),0,.171,m)
    parapet((-.807,4.139),(1.839,4.139),0,.118,m)
    dark=aged('Waterproof tape','27303b','151b24',(.863,8,1),.823,3.53)
    box('Upstand',(-.711,1.05,.077),(.026,5.874,.151),dark,bev=.004)
    box('Return',(-.709,1.05,.134),(.031,5.874,.027),'141921',bev=.004)
    m=masonry('Roof • slate','273643',.816,.024,.741,87,.0024)
    box('Black felt',(.563,.63,-.133),(2.983,7.319,.266),m,bev=.003)
    b=Batch('Sealed joints')
    for x in [-.614,.037,.694,1.348]:
        b.b((x,.63,.000427),(.017,7.32,.00082),dark)
        b.b((x-.009,.63,.000544),(.0011,7.322,.00113),'161d28')
    for y in [-1.251,.619,2.489]:b.b((-.134,y,.00064),(1.16,.008,.00121),'191e24')
    b.done()
    for x in (-.41,.036,.354):
        box('Drain at toe',(x,3.893,.002),(.327,.087,.004),steel,bev=.002)

def distant():
    town(-12.523,seed=578,radius=6,lights=.081,cutout=lambda x,y: y<38.01)
    # Several alternating rows, with ridge lines either parallel or perpendicular
    # to the drain. Z is fitted to the roof, excluding the aerial on some houses.
    with group('Further roofs'):
        rng=random.Random(5617)
        def dwelling(i,x,y,gnd,az,sc,z):
            o=house(i,rng,False,.092)
            h=np.percentile([v.co.z for v in o.data.vertices],99.44)
            o.location=(x,y,gnd);o.rotation_euler.z=R(az);o.scale=(sc,sc,(z-gnd)/h)
            return o
        for i,(x,y,z,az,sc) in enumerate([(-3.682,5.713,.464,44.94,.486),
                (-.095,10.029,.219,-11.334,.618),(-5.821,11.03,.379,-46.,.532),
                (5.636,9.941,.389,24.61,.443)]):
            dwelling(i+1,x,y,-4.914,az,sc,z)
        for k,(y,w) in enumerate([(16.55,5.115),(22.81,6.163),(30.05,7.796),(38.26,8.31),(47.54,8.994)]):
            for j in range(-3,4):
                x=j*w+.41*w*cos(k*3.671)+rng.uniform(-.143,.143)
                if abs(x)>y*.32+w:continue
                dwelling(10+k*10+j,x,y,-5.14-.311*k,rng.choice([31,-47,34,35,40,-43,25,-18,72])+rng.uniform(-3,3),w*.097,rng.uniform(.44,1.21))
        b=Batch('Roof flashes and antennas')
        for k in range(17):
            x=rng.uniform(-10.7,9.51);y=rng.uniform(24.3,47.81);h=rng.uniform(1.2,2.61)
            b.pipe((x,y,-.603),(x,y,h),.023,'363f48',6)
            for z in (h,h-.136):b.pipe((x-.4,y,z),(x+.4,y,z),.016,'495161',6)
        b.done()
        line('Wire',[(-3.83,16.2,1.991),(.473,16.27,1.198),(9.411,16.67,1.791)],.0081,'2b3039')
    dome('neighbourhood',(-.091,1,.023),.921)
    sun((-.789,.593,.463),'9bcfff',1.721,12.021)
    sun((-.763,-.461,.39),'ffdfc4',1.266,18.93)
    aerial('6c7281',11,174,.446)
    area('Body fill',(-.33,-1.164,1.611),(-.096,-.006,.773),'c4dcff',11.431,1.733)
    area('Back light',(-.85,.883,1.672),(-.21,.057,.769),'ffdfb8',26,1.466)

def play(a,kit,c,data,f):
    frame=data['frames'][f-1]
    cp=data['cp'][f-1]
    tilt,pan=cp[3:]
    t=timeat(f)
    base=Q((0,0,frame['pelvis']));inv=base.inverted()
    q=Matrix(frame['roll']).to_quaternion()
    head=Matrix(frame['face']).to_quaternion()
    grip=frame['arms']
    a.shoulders={}
    arms={};feet={}
    for i,s in enumerate((-1,1)):
        g=grip[i]
        a.shoulders[s]=inv@V(g['origin'])
        cl=1.-ease(f,101.,104.6)
        curl=[.674*cl+.046,.735*cl+.054,.779*cl+.086,.816*cl+.107,.556*cl+.139]
        arms[s]=(inv@V(g['wrist']),inv@Matrix(g['hand']).to_quaternion(),curl,.026+.122*(1-cl),None,inv@V(g['elbow']))
        feet[s]=(inv@V(data['feet'][i]),inv@Matrix(data['sole'][i]).to_quaternion(),None,inv@V(frame['lift'] if i else data['knee']))
    yaw,pitch,gap,opening=data['head'][f-1][6:]
    brow=.42+.36*ease(f,75,91)-.324*ease(f,108,117)
    jaw=sat((gap-.934)/12)
    bend=ease(f,52.,70.)*(1-ease(f,91.,98.))
    a.pose(f,(0,0,0),base,inv@V(frame['hip']),inv@q,q.inverted()@head,feet,arms,
           blink=blinkat(t,.469,2.311,3.796),jaw=jaw,look=(yaw,pitch),brow=brow,
           closed=1.-ease(gap,1.43,3.754),neck=q.inverted()@(V(frame['neck'])-V(frame['hip']))+V((0,-.013-.029*bend,-.009+.009*bend)))
    kit.key(f,frame)
    v=V(cp[:3]);qcam=Q((-tilt,0,pan))
    shoot(c,f,v,v+qcam@V((0,1,0)),47.,a.wp())
    return brow

def knee_pad():
    # Resting the weight against the felt compresses the last few mm of
    # fabric. Apply after the skeleton and the smooth modifier.
    leg=bpy.data.objects['Cargo trousers • R']
    group=bpy.data.node_groups.new('Knee • compressed against the roof','GeometryNodeTree')
    group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    src=newnode(group,'NodeGroupInput',(-694,258))
    out=newnode(group,'NodeGroupOutput',(491,175))
    mod=leg.modifiers.new('Weight on the right knee','NODES')
    mod.node_group=group
    p=newnode(group,'GeometryNodeInputPosition',(-755,-121))
    sep=newnode(group,'ShaderNodeSeparateXYZ',(-551,-110))
    edit=newnode(group,'GeometryNodeSetPosition',(232,175))
    mx=newnode(group,'ShaderNodeMath',(-318,-342));mx.operation='SMOOTH_MAX'
    mx.inputs[1].default_value=.00044;mx.inputs[2].default_value=.00931
    combine=newnode(group,'ShaderNodeCombineXYZ',(-35,-116))
    def pipe(a,i,b,j):group.links.new(a.outputs[i],b.inputs[j])
    pipe(p,0,sep,0);pipe(sep,'X',combine,'X');pipe(sep,'Y',combine,'Y')
    pipe(sep,'Z',mx,0);pipe(mx,0,combine,'Z')
    pipe(combine,0,edit,'Position');pipe(src,'Geometry',edit,'Geometry');pipe(edit,'Geometry',out,'Geometry')

def shoulder_load():
    cfg=jget(SOURCE/'sling.json')
    with group('Condensers • tap line and cistern'):machinery()
    distant()
    mark('Catch the loops',.324);mark('Lift',.634);mark('Behind her head',1.263)
    mark('Pull down',1.875);mark('Tighten',2.421);mark('Snap',3.355);mark('Release',4.231)
    c=camera((0,-2.29,1.1),(0,0,.679),47,fstop=5.63)
    with group('Nagi • one knee down'):
        a=Actor(wind=1.107,mud=False)
        nape(a);marks=scars(a);airlocks(a,.887)
        a.face.scale=(1.085,1.056,1.048)
        from harness import dirt
        dirt(a)
        knee_pad()
    with group('Flexible webbing • two halves of latch'):kit=Wearing()
    for f in Set.frames(1):
        brow=play(a,kit,c,cfg,f)
        for k in marks:k.value=brow;key(k,f,'value')
    a.report()
