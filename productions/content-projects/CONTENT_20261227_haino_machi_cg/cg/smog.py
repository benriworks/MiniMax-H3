"""C19 | Distant city in the broadcast window, all geometry behind the set."""
from arcade import *

def daylight():
    sky('c4cee4',.778,'fff6bc','a9bac4')
    t=Set.scene.world.node_tree
    xyz=next(n for n in t.nodes if n.type=='SEPXYZ').outputs['Z']
    x=mathop(t,'MULTIPLY',xyz,-4.595,(-648,514))
    x=mathop(t,'ADD',x,.488,(-437,512))
    field=ramp(t,x,[(0.,tint('a0a19b',.853)),(.29,tint('a4aa9f',1.064)),(.368,tint('b9bba4',1.243)),
           (.502,tint('f6eea9',3.353)),(.625,tint('e2f9b4',3.313)),(.845,tint('c3d5b6',2.225)),(1.,tint('b7c9bc',1.8))],(-235,544),'EASE')
    rgb=next(n for n in t.nodes if n.type=='MIX_RGB')
    t.links.new(field,rgb.inputs[2])
    sun((.66,1,.374),'ffe6bc',1.235,16)
def over_city():
    daylight()
    rng=random.Random(4414)
    gnd=-18.641
    homes=[house(i,rng,True,.006) for i in range(17)]
    flats=[apartments(i,rng,.006,low=i<6) for i in range(13)]
    b=Batch('Above the neighbourhood')
    b.b((0,225,gnd-.113),(211,344,.224),'636063')
    land=[masonry('Lot '+col,col,.88,grain=.784,scale=.543) for col in ('847f6d','706d64','9c998b','8d8b7f','86867f')]
    def block(x,y,u,depth,width):
        rx=cos(R(u));ry=sin(R(u))
        def xy(a,b,z):return x+rx*a-ry*b,y+ry*a+rx*b,z+gnd
        size=2.129
        b.b(xy(0.,0.,.008),(size*width+.122,size*depth+.082,.022),rng.choice(land),(0,0,u))
        shade=rng.choices([0,1,2],weights=[.641,.247,.112])[0]
        for k in range(depth):
            for j in range(width):
                xx=(j-.5*width+.5)*size;yy=(k-.5*depth+.5)*size
                if abs(x+xx)>(y+yy+6.5)*.183:continue
                px,py,pz=xy(xx+rng.uniform(-.125,.131),yy+rng.uniform(-.092,.098),.024)
                if rng.uniform(0,1)<.082:
                    for h in range(rng.randint(2,6)):
                        b.b((px+rng.uniform(-.61,.61),py+rng.uniform(-.599,.599),pz+.316),(.542,.437,.679),
                            rng.choice(['34382c','29352b','515841','414d31']),rot=(15,31,rng.randrange(180)))
                    continue
                if shade==2 or rng.uniform(0.,1.)<.153:
                    tall=rng.uniform(.092,.111)+(.083 if rng.random()<.185 else 0.)
                    place(rng.choice(flats),(px,py,pz),u+rng.choice([0,90,180]),(rng.uniform(.128,.166),.162,tall))
                else:
                    d=rng.uniform(.167,.235) if not shade else rng.uniform(.213,.266)
                    place(rng.choice(homes),(px,py,pz),u+rng.choice([0,90,180,270])+rng.uniform(-1.23,1.76),
                          (d,d,rng.uniform(.126,.265)))
                if rng.random()<.168:
                    b.b((px-.817,py-.973,pz+.918),(.015,.015,1.837),'414444')
    for i in range(19):
        y=110.71+12.54*i
        for k in range(-round(y*.014)-1,round(y*.014)+2):
            x=k*13.13+sin(.743*i)*2.69
            if abs(x)>=y*.211:continue
            if (i,k) in [(5,2),(8,1),(4,-2),(13,-3),(4,0)]:
                place(rng.choice(flats[6:]),(x,y,gnd),-9.+5*k,(.351,.352,.262))
                continue
            block(x,y,rng.uniform(-13.27,11.54),5,rng.choice([5,6]))
    for i in range(68):
        x=rng.uniform(-61,62)
        y=rng.uniform(336,379)
        tall=rng.uniform(.191,.286)
        place(rng.choice(flats),(x,y,gnd),rng.uniform(-11,24),(.267,.249,tall))
    b.done()
    remove_proto(homes+flats)
    aerial('acbda9',97,327,.996)
    # These rooftops are on a different elevation from the studio.
    view=tuple(o for o in Set.group.objects if o.type=='MESH')
    rig=empty('High over the City')
    for o in view:o.parent=rig
    rig.rotation_euler.x=R(1.274)
    rig.location.z=-.024
