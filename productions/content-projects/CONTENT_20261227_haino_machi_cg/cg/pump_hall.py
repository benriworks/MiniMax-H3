"""C27. Steel galleries, transfer line, storage and crane movement."""
from pumps import *

def crane():
    keys=jget(SOURCE/'gantry.json')['camera']
    cam=camera((3.6,-8.6,7.94),(0,0,1.09),44,fstop=13.72)
    for f,(x,y,z,yaw,pitch,roll,fl) in enumerate(keys,1):
        p=V((x,y,z))
        a,b=R(yaw),R(pitch)
        front=V((-sin(a)*cos(b),cos(a)*cos(b),-sin(b)))
        shoot(cam,f,p,p+front,degrees(2*atan(600/fl)),(-.32,-.133,1.453),roll)

def bridges(b,r):
    # Bolt the rail posts to the two longitudinal stringers.
    def run(p,q,dim,height):
        u=unit(V(q)-V(p));v=V((u.y,-u.x,0))
        length=(V(q)-V(p)).length
        def w(x,y,z):return V(p)+float(x)*u+float(y)*v+V((0,0,z))
        angle=degrees(atan2(u.y,u.x))
        for y in (0,dim):
            b.b(w(length*.5,y,-.046),(length,.069,.128),r.dark,(0,0,angle))
            for z in (.061,height*.532,height):
                b.pipe(w(0,y,z),w(length,y,z),.0246 if z==height else .016,r.dark,10)
            for i in range(1+round(length/1.026)):
                x=length*i/max(1,round(length/1.026))
                b.pipe(w(x,y,0),w(x,y,height),.022,r.dark,10)
                b.b(w(x,y,.022),(.115,.084,.047),r.ring,(0,0,angle))
        for x in np.arange(.017,length,.034):
            b.b(w(x,dim/2,.007),(.009,abs(dim),.037),r.dark,(0,0,angle))
        for y in np.linspace(0,dim,8):
            b.b(w(length*.5,y,-.001),(length,.014,.016),r.ring,(0,0,angle))
        for x in np.arange(.16,length,.898):
            b.b(w(x,dim/2,-.046),(.072,abs(dim),.137),r.dark,(0,0,angle))
    run((-1.607,-5.383,2.731),(-1.607,3.679,2.731),-.926,.741)
    run((-1.607,3.679,2.731),(2.711,3.678,2.731),-.917,.741)
    run((2.711,3.678,2.731),(2.711,-5.371,2.731),-.978,.749)
    run((-1.607,-5.347,3.019),(2.711,-5.347,3.019),.839,.811)
    for y in [-4.742,-2.377,-.331,1.67,3.629]:
        b.pipe((-2.52,y,1.965),(-1.712,y,2.674),.038,r.dark,8)
        b.b((-2.111,y,2.611),(.945,.073,.071),r.ring)
    # The junction boxes and insulated wires are visible on the upper left wall.
    for j in [0,1]:
        b.b((-2.487,1.417,3.966-j*.188),(.121,.299,.231),r.wall)
        for i in (-1,1):
            y=1.417+.067*i
            b.pipe((-2.436,y,4.043-j*.186),(-2.4,y,4.043-j*.186),.037,r.fair,12)
            b.pipe((-2.46,y,2.61),(-2.46,y,3.719),.0142,r.dark,9)
    for y in [1.446,1.504]:
        b.pipe((-2.483,y,4.087),(-2.483,y,5.771),.014,r.dark,8)
    area('Upper service lights',(-1.1,1.473,4.59),(-2.413,2.12,3.691),'668a92',33.716,2.667)

def lines(r):
    b=Batch('Recirculating lines')
    for x in [-1.829,-1.458]:
        u,v=r.elbow(b,(x,2.581,2.391),(0,0,1),(-1,0,0),.115,1.676)
        b.pipe((x,2.581,.114),u,.115,r.paint,32)
        b.pipe(v,(-2.523,2.581,2.391),.115,r.paint,32)
        for z in [.493,1.121,1.476]:r.flange(b,(x,2.581,z),(0,0,1),.115)
        b.pipe((x,2.574,.226),(x,4.527,.226),.115,r.paint)
    for i in range(3):
        t=.411+.218*i
        r.run(b,(.393,2.47,t),(4.312,2.47,t),.096,2)
    for j,y in enumerate([1.348,-.531,-2.182]):
        x=1.243+.052*j
        motor(r,(x,y,0))
        # Feed and return lines turn through a pressure elbow on the drive side.
        height=1.402+.037*j
        u,v=r.elbow(b,(x,y,height),(0,0,1),(1,0,0),.142,1.927)
        b.pipe((x,y,.536),u,.142,r.paint,32)
        r.flange(b,(x,y,.746),(0,0,1),.142)
        r.flange(b,(x,y,1.032),(0,0,1),.142)
        r.run(b,v,(4.324,y,height),.142,3)
        if j==0:
            r.run(b,(.426,y,.478),(x,y,.478),.139,1)
            b.pipe((.426,y,.478),(.426,2.16,.478),.139,r.paint,32)
        elif j==1:
            u,v=r.elbow(b,(.495,y,.473),(0,1,0),(1,0,0),.142,1.961)
            r.run(b,v,(x,y,.473),.142,1)
        else:r.run(b,(.495,y,.473),(x,y,.473),.142,1)
    # Two parallel pipes run out of frame. The near side of the glass is retained
    # by the same flange which appears as a focus mark in the reference.
    b.pipe((.495,-.809,.473),(.495,-7.019,.473),.142,r.paint,36)
    for y in (-1.456,-2.682,-3.196,-4.745,-6.124):
        r.flange(b,(.495,y,.473),(0,1,0),.142)
    b.pipe((-.077,-1.264,.427),(-.077,-7.021,.427),.173,r.paint,44)
    for y in (-1.264,-2.341,-4.297,-6.016):
        r.flange(b,(-.077,y,.427),(0,1,0),.171)
    b.pipe((-.077,.469,.427),(-.077,2.056,.427),.173,r.paint,44)
    r.flange(b,(-.077,.47,.427),(0,1,0),.172)
    for y in [-1.131,-.271,.386]:
        b.b((-.077,y,.037),(.396,.11,.073),r.dark)
        b.b((-.077,y,.173),(.081,.067,.268),r.ring)
    for y in [-1.993,-4.127]:
        b.b((.498,y,.046),(.466,.299,.092),r.dark)
        b.b((.498,y,.242),(.17,.141,.35),r.panel)
    b.done()
    # Three narrow hoses follow the floor and the two raised barrels.
    jacket=mat('Supply hose','647764',.492,.224,grain=.539,scale=243,bump=.000179)
    for j in range(2):
        line('Hose',[(.149,.295,.49),(.236,.208,.524),(.267,-.117,.151),(.117,-.615,.031+j*.013),
              (-.32,-.721,.028+j*.015),(-.653,-.598,.029+j*.015),(-.704,-.302,.023+j*.016),(-.641,.228,.031+j*.032)],.0113,jacket)
    for s in [-1,1]:
        line('Return',[(.051*s,0,.844),(.144*s,.03,.782),(.263*s,.037,.746),(.281*s,.093,.688),(.26*s,.131,.471)],.0146,r.nickel)

def glass_line(r):
    # The emission advances down the translucent pipe. Highlights and sediment remain.
    m=mat('Suspension in glass','e3f775',.212,.035,glow=1.1)
    t=m.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    xyz=newnode(t,'ShaderNodeTexCoord',(-1638,133))
    sep=newnode(t,'ShaderNodeSeparateXYZ',(-1343,151));t.links.new(xyz.outputs['Object'],sep.inputs[0])
    shifted=newnode(t,'ShaderNodeVectorMath',(-1438,-347));shifted.operation='ADD'
    t.links.new(xyz.outputs['Object'],shifted.inputs[0])
    height=newnode(t,'ShaderNodeValue',(-1431,307))
    for f in (1,7,11,17,24,33,54,82,104,120):
        y=timeat(f)
        shifted.inputs[1].default_value=(0,0,-.783*y);key(shifted.inputs[1],f,'default_value')
        height.outputs[0].default_value=1.19+6.613*ease(y,.0,1.271)+.097*cos(y*4.71)
        key(height.outputs[0],f,'default_value')
    v=variation(t,shifted.outputs[0],5.634,5.148,.591,(-1072,-217),.369)
    inside=ramp(t,v,[(.281,'919c36'),(.464,'d6ee62'),(.547,'e2f981'),(.793,'ffffc4')],(-881,-308))
    edges=ramp(t,v,[(.208,(.17,)*3),(.514,(.53,)*3),(.747,(1.12,)*3)],(-894,-522))
    z=mathop(t,'SUBTRACT',height.outputs[0],sep.outputs['Z'],(-1056,141))
    g=mathop(t,'MULTIPLY',z,edges,(-549,-826))
    t.links.new(inside,bs.inputs['Base Color']);t.links.new(inside,bs.inputs['Emission Color'])
    t.links.new(g,bs.inputs['Emission Strength']);socket(bs,'Coat Weight',.56);socket(bs,'Coat Roughness',.116)
    cyl('Sight • line',(-.077,-.397,.427),.164,1.735,m,n=64,rot=(90,0,0))
    glass=mat('Sight • glass','f8ffc7',.143,.064,alpha=.109)
    cyl('Glass cover',(-.077,-.397,.427),.173,1.737,glass,n=64,rot=(90,0,0))
    rail=mat('Strip reflected in tube','fffbdb',.183,.315,glow=1.04,alpha=.532)
    for i in (-1,1):
        tube('Reflection',(-.077+.161*i,-1.25,.491),(-.077+.161*i,.47,.491),.0082,rail)
    for j in range(4):
        y=.258-.486*j
        lamp=point('Seeping light',(-.166,y,.653),'e3f674',3.731,.258)
        for f in Set.frames(5):
            t0=timeat(f);u=ease(t0,.256*j-.134,.295*j+.267)
            lamp.data.energy=(1.46+u*11.695)*(1+.067*sin(t0*2.46+j))
            key(lamp.data,f,'energy')
    tube('Feed',(-.077,0,.422),(0,0,.79),.052,r.nickel)

def store_room(r):
    rng=random.Random(113)
    with group('Empties, lids and drums'):
        stock=[(-1.017,1.402,1.148),(-.634,1.317,1.177),(-.858,.934,1.163),
               (-.482,.781,1.176),(-.497,.331,1.216),(.317,.182,1.173),
               (.296,.599,1.158),(.703,.701,1.212),(.716,.314,1.179),
               (.319,-.196,1.059),(.751,-.106,1.081),(-.494,-.261,1.104)]
        for j,(x,y,k) in enumerate(stock):
            yaw=rng.uniform(-166,166)
            o=drum(r,(x,y,.00053),yaw,k,sealed=True,fill=j not in (2,9))
            if j in (3,6):
                s=-1 if j==3 else 1
                p=V((-.239,2.498,0))+Q((0,0,-6.731))@(V((.091*s,-1.329,1.529))*.681)
                q=V((x,y,.00053))+Q((0,0,yaw))@(V((.084,0,.458))*k)
                hose=mat('Hose • oxidised soft PVC','acac5b',.42,.097,glow=.126)
                line('Drain hose',[p,p+V((.071*s,-.186,-.176)),(s*.187-.113,1.041,.728),
                        q+V((0,.076,.158)),q+V((0,.014,.091)),q],.0182,hose)
                cyl('Clamp',q,.024,.022,r.nickel,n=14,bev=.002)
        point('On the drums',(-.366,.371,.366),'edfa94',3.929,.234)
        area('Reflected from tank',(-.718,.94,1.348),(-.191,2.228,1.793),'9dc2c4',13.297,.593)
    with group('Spilled mist • eddies at floor level'):
        base=vapor_material('Thin sulphur','becc62',2.311,.369,6.361,.412,(-.129,-.319,.16))
        spill=vapor_material('Rising from the pipe','b9cd60',4.218,.343,6.523,.356,(-.417,-.257,.21))
        for j in range(9):
            u=j/8
            p=V((-.917-.718*cos(4.376*j),.016-2.867*u,.139+.071*cos(3*j)))
            o=plume('Mist',p,(1,1,1),spill if j%3 else base)
            for f in Set.frames(4):
                t=timeat(f);strength=.76*ease(t,1.761+.096*j,0)+1.19*ease(t,2.61+.054*j,4.836+.027*j)
                width=1.13+strength*.912
                put(o,f,p+V((-.142*strength,.112*cos(4*u+t),.079*strength)),sc=(width,1.15+.39*strength,.483+.257*strength+.098*sin(j*7.37+t*2.5)))
        for j in range(6):
            p=(.217+.63*sin(j*5.347),1.244-j*.718,.138)
            plume('Low cloud',p,(2.103,1.624,.594+.25*rng.random()),base)
        point('Low fog',(-1.173,-1.44,.183),'ebed95',4.861,.593)
    area('Hatch',(-1.761,.438,.814),(-.43,2.1,1.915),'c5edf8',73.34,.416)
    area('Turquoise ribbon',(-.917,.886,1.37),(-.297,2.1,1.877),'71e9b4',49.7,.487)
    area('On pipe riser',(-1.319,1.247,1.784),(-1.484,2.786,1.455),'89cfee',37.76,.696)
    area('Under the lamp',(-1.42,.891,2.063),(-1.721,-.833,.124),'a6d1ee',29.1,.537)
    area('Slate',(-.241,-2.521,1.484),(-1.374,-1.598,.03),'8fbacf',78.817,1.076)
    area('Wet blue',(.139,-2.711,2.713),(.012,-1.311,.371),'89bbd6',27.473,.326)
