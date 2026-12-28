"""Foot roll and shadow detail in the 174–179 s exit."""
from movement import *
from atmos import *

@lru_cache(None)
def shoe_support(s):
    # The sneaker here uses the same sole mesh as C31–32. Evaluate each angle to
    # find the height and the rolling distance about the instantaneous centre of contact.
    with np.load(SOURCE/'soles.npz') as data:
        P=data[str(s)]*.001
    angle=np.arange(-18.,65.1,.1)
    t=np.radians(angle)
    lower=-np.min(P[:,2,None]*np.cos(t)+P[:,1,None]*np.sin(t),axis=0)
    d=np.r_[0,np.cumsum((lower[:-1]+lower[1:])*.5*np.diff(t))]
    d-=np.interp(0.,angle,d)
    return angle,lower,d

def support(s,pitch):
    angles,z,travel=shoe_support(s)
    return np.interp(pitch,angles,z),np.interp(pitch,angles,travel)

def footfall(u,s,stride,world_y):
    end=.594
    yaw=6.372*s
    def stand(t):
        pitch=path(t,(0,-11.26),(.087,0),(.39,0),(.468,6.14),(.532,19.1),(end,38.21))
        z,d=support(s,pitch)
        x=s*.0627+sin(R(yaw))*d
        y=stride*(t-.258)-cos(R(yaw))*d
        return V((x,y,z)),pitch
    if u<=end:
        v,pitch=stand(u);h=0.
    else:
        # Smooth the ankle speed at toe-off and at the next heel strike.
        t=(u-end)/(1-end)
        pitch=path(t,(0,38.21),(.21,46.017),(.416,29.47),(.723,1.887),(.901,-9.61),(1,-11.26))
        z,d=support(s,pitch)
        w=sat((t-.036)/.913)
        transfer=w*w*w*(10+w*(-15+6*w))
        v=V((s*(.0627+.022*sin(w*pi)**2)+sin(R(yaw))*d,stride*(u-.258-transfer)-cos(R(yaw))*d,z))
        h=.093*sin(t*pi)**2*(1.217-.748*t)
    # The inner paving tile is 1.5 mm above the poured concrete.
    v.z+=h+.00174-.00144*ease(world_y-v.y,.116,.236)
    return v,(float(pitch),0,yaw),(s*.079,-1,.01)

def advance(t):
    # The next right heel strike falls near frames 11 and 42, the left near 26 and 57.
    stride=1.178
    phase=.7762*t+.1694
    y=-1.453+stride*.7762*t
    motion=gait(phase,False,stride=stride,energy=.721,lean=6.14,wide=.743)
    hip=motion['hip']
    hip.x+=.0078+.01211*sin(3.32*t-.975)
    hip.z-=.011
    for s in (-1,1):
        u=(phase+(.5 if s<0 else 0))%1
        v,q,pole=footfall(u,s,stride,y)
        motion['feet'][s]=v,q,pole
        # Drop the pelvis a little at heel strike. Do not extend either shin to reach the floor.
        hip.z=min(hip.z,v.z+sqrt(max(.011,.8057**2-(hip.x+.079*s-v.x)**2-(hip.y-v.y)**2)))
        # Relaxed hand, a little weight in the fingers after the phone has disappeared.
        swing=cos(pi2*(u-.056))
        wrist=V((s*(.224+.0091*cos(2*pi2*phase+s)),.105*swing-.028+.011*sin(t*3.754),.788+.013*swing-.006*sin(2*pi2*u)))
        q=fingers_along((.041*s,.133+.322*swing,-1),(s,-.173-.097*swing,-.064))
        motion['arms'][s]=(wrist,q,[.147,.197,.229,.278,.357],.173,(s*.261,1,-.429))
    return y,phase,motion

def dressing(r):
    # Service pipes crop the sunlit opening. In the foreground everything is in silhouette.
    b=Batch('Return valves, inspection tags and meter cable')
    for side in [-1,1]:
        x=.961*side
        b.b((x,-2.167,.069),(.468,.969,.147),r.ring)
        b.b((x,-1.972,.189),(.253,.458,.18),r.dark)
        b.pipe((x,-1.99,.494),(x,-2.044,.494),.255,r.ring,46)
        for j in range(12):
            a=pi*j/6
            y=-2.126
            b.pipe((x+.212*cos(a),y,.519+.212*sin(a)),(x+.212*cos(a),y-.037,.519+.212*sin(a)),.0101,r.dark,6)
        for z in (.63,.66,.701,.961):
            b.pipe((x,-.851,z-.012),(x,-.851,z+.022),.1,r.ring,22)
        r.run(b,(x,-.812,.527),(x,-.812,2.429),.069,3,r.paint)
        r.valve(b,(x,-.812,1.761 if side>0 else .852),(-side,0,0),.096,.132)
        b.pipe((x,-.83,1.376),(x,-1.261,1.376),.039,r.ring,24)
        b.b((x,-1.265,1.364),(.161,.214,.196),r.dark)
        for k in [-1,1]:
            b.pipe((x-.053*side,-1.377,1.364+.057*k),(x-.053*side,-1.398,1.364+.057*k),.01,r.nickel,6)
    b.b((-.912,-1.927,1.143),(.284,.207,.197),r.ring)
    b.b((-.915,-2.052,1.121),(.292,.06,.184),r.dark)
    b.pipe((-.813,-2.018,1.171),(-.657,-2.018,1.171),.031,r.nickel,12)
    for h in [.671,.933,1.022]:
        b.pipe((-.721,-.78,h),(-1.126,-.78,h),.028,r.nickel,22)
    b.pipe((-.824,-.882,.627),(-.824,-.882,1.246),.036,r.panel,22)
    r.valve(b,(-.824,-.882,.869),(1,0,0),.083,.068)
    for y in [-3.432,-2.339,-1.329]:
        b.pipe((-.533,y,.061),(-.533,y+.027,.061),.059,r.dark,32)
    for z in [3.263,3.492]:
        b.b((0,-.347,z),(2.397,.172,.057),r.dark)
    b.b((0,-.138,3.073),(2.138,.329,.129),r.ring)
    b.b((0,.209,3.165),(2.126,.162,.238),r.dark)
    b.b((0,-.203,3.018),(2.126,.204,.021),r.panel)
    b.done(.00117)
    for i in [-1,1]:
        line('Meter lead',[(-.823+i*.026,-1.89,1.12),(-.817+i*.061,-1.884,.891),
             (-.793+i*.041,-1.874,.801+i*.047),(-.746+i*.039,-1.656,.928),
             (-.773+i*.018,-1.47,1.12),(-.814,-1.288,1.328)],.0081,r.gasket)
    # Ragged speckles across a pitted, dry surface. Streaks on the threshold catch the light.
    m=bpy.data.materials['Industrial floor'];t=m.node_tree
    bs=next(g for g in t.nodes if g.type=='BSDF_PRINCIPLED')
    coord=newnode(t,'ShaderNodeNewGeometry',(-1717,2671)).outputs['Position']
    p=variation(t,coord,66.28,7.161,.733,(-1412,2187),1.026)
    tint=ramp(t,p,[(.16,'0f141a'),(.422,'1d2627'),(.461,'47443f'),(.621,'7f8181'),(.739,'e0ded9')],(-1217,2292))
    base=blend(t,bs.inputs['Base Color'].links[0].from_socket,tint,.548,(-913,2164))
    base=vectorop(t,'MULTIPLY',base,(.261,.347,.389),(-597,1971))
    t.links.new(base,bs.inputs['Base Color'])
    r0=ramp(t,p,[(.287,(.577,)*3),(.443,(.781,)*3),(.581,(.61,)*3),(.612,(.41,)*3),(.733,(.812,)*3)],(-1117,2531))
    t.links.new(r0,bs.inputs['Roughness'])
    b0=newnode(t,'ShaderNodeBump',(-465,-622));socket(b0,'Strength',.464);socket(b0,'Distance',.0271)
    t.links.new(bs.inputs['Normal'].links[0].from_socket,b0.inputs['Normal'])
    t.links.new(p,b0.inputs['Height']);t.links.new(b0.outputs[0],bs.inputs['Normal'])
    socket(bs,'Specular IOR Level',.042)
    rng=random.Random(1916)
    b=Batch('Mortar crumbs')
    chips=[mat('Aggregate '+c,c,.661,grain=.613,scale=123,bump=.000341) for c in ['1b1a18','212319','242927','4c4339','6b6057']]
    for _ in range(2166):
        x=rng.uniform(-.889,.937);y=rng.uniform(-4.961,-.031)
        if abs(x)<.198 and y>-1.78:continue
        w=rng.uniform(.0011,.0178 if x<-.279 or x>.368 else .00611)
        b.geo([(x+.682*w*cos(j),y+w*sin(j),.0014) for j in angles(5)]+[(x,y,.0014+w*rng.uniform(.197,.446))],
             [(i,(i+1)%5,5) for i in range(5)],rng.choice(chips))
    b.done()
