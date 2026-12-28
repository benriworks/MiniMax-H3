"""C20. Compressed perspective across the river. The film's camera is locked in this shot."""
from transport import *

def bridge():
    b=Batch('River crossing')
    asphalt=masonry('Asphalt','404549',.739,.028,.854,29,.0048)
    p=next(n for n in asphalt.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    socket(p,'Specular IOR Level',.126)
    paint=masonry('Lane paint','c6c6c5',.486,.154,.725,29)
    ochre=masonry('Centerline','af783e',.525,.068,.601,27)
    guard=masonry('Guardrail','a8abad',.296,.548,.41,9)
    deck=aged('Concrete','777a78','5f5a52')
    water=mat('River','e5dace',.234,.32,glow=.915,grain=.12,scale=3.78,bump=.021)
    sodium=mat('Sodium light','def1ff',glow=.482)
    b.b((.51,103,-.347),(12.68,207,.694),asphalt)
    b.b((.51,61,-3.01),(479,224,.24),water)
    b.b((.51,139,-1.88),(226,99,3.632),'565949')
    for s in (-1,1):
        x=.481+s*5.014 if s<0 else .61+s*5.389
        b.b((x+.358*s,93,.132),(.736,174,.263),deck)
        b.b((x+.653*s,93,.718),(.065,174,.96),deck)
        for z in [.45,.716,1.216]:
            b.b((x if z!=1.216 else x+.649*s,93,z),(.066,174,.079 if z!=1.216 else .045),guard)
        for j in range(2,83):
            y=j*2.161
            b.b((x+.046*s,y,.461),(.116,.112,.817),guard)
            b.b((x+.629*s,y,.727),(.089,.072,1.008),guard)
            b.b((x+.646*s,y,.676),(.092,.091,.885),'59616b')
            if j<=26:
                for k in range(10):
                    b.b((x+.605*s,y+.215*k,.7),(.023,.018,.949),deck)
        b.b((x-.303*s,93,.0011),(.077,174,.002),paint)
        for j in range(8):
            y=j*21.741+18.16+1.92*s;xx=x+.476*s
            b.pipe((xx,y,.169),(xx,y,5.714),.081,guard)
            b.pipe((xx,y,.169),(xx,y,2.183),.112,guard)
            arc=[(xx-s*.846*(1-cos(u*pi/2)),y,5.714+.926*sin(u*pi/2)) for u in np.linspace(0,1,9)]
            for a,c in zip(arc,arc[1:]):b.pipe(a,c,.062,guard)
            b.pipe(arc[-1],(xx-1.916*s,y,6.667),.045,guard)
            b.b((xx-1.974*s,y,6.67),(.696,.264,.119),guard)
            b.b((xx-1.974*s,y,6.588),(.604,.241,.051),sodium)
    b.b((2.478,93,.0011),(.118,174,.002),ochre)
    for i in range(32):b.b((-.566,5.813+i*5.176,.0011),(.119,2.46,.002),paint)
    b.b((.51,20.26,.0012),(11.13,.245,.002),guard)
    for y in [20.05,20.15,20.37,20.45]:
        b.b((.51,y,.0013),(11.261,.036,.002),'252930')
    for j in range(-41,49):
        b.b((j*.132,20.197,.0035),(.082,.091,.003),'3c3b36')
    for y in [90,99.35]:
        for s in (-1,1):
            b.b((56.4*s,y,-.126),(100,5.1,.201),'515643')
            b.b((56.4*s,y-2.5,-1.834),(100,.12,3.407),deck)
    b.b((0,85,-2.619),(277,24,2.21),deck)
    b.b((0,80.046,-1.547),(277,7.13,.19),'646652')
    b.b((0,78.413,-1.482),(277,.32,.124),'292d28')
    b.b((0,73.121,-2.456),(277,.264,1.542),'494a42')
    # A second bridge connects the homes on the far bank.
    b.b((0,82.612,-.197),(277,4,.354),'67675a')
    for i in range(-15,16):
        x=2.58*i
        if abs(x)<7:continue
        for z in (.257,.468):b.b((x,80.66,z),(2.597,.058,.046),guard)
        b.b((x,80.68,.263),(.057,.072,.526),guard)
    for x,y,z in [(-1.12,151,3.461),(-.94,126,3.648),(1.64,137,3.117),(-.687,128,2.08)]:
        b.b((x,y,z),(.824,.25,.331),'1f2b2e')
        b.pipe((x-.19,y-.15,z),(x-.19,y-.33,z),.129,mat('Red signals','ff1d0a',glow=9.468),12)
        b.b((x+.34,y,z*.5),(.046,.041,z),guard)
    b.done()
    r=random.Random(432)
    houses=[house(i,r,low=True,lit=.031) for i in range(9)]
    towers=[apartments(i,r,lit=.029,low=False) for i in range(11)]
    def high(p,x,y,z,w,d,bearing):
        side=max(t.co.x for t in p.data.vertices)*2
        top=max(t.co.z for t in p.data.vertices)
        return place(p,(x,y,-.12),bearing,(w/side,d,z/top))
    for k in range(5):
        for j in [-1,1]:
            for i in range(6):
                x=j*(12.78+12.486*i)+r.uniform(-.968,.868)
                y=105+k*20.481+r.uniform(-3,3)
                if k==0 or r.random()<.316:
                    place(r.choice(houses),(x,y,-.132),r.uniform(-12,12),(.753,1.041,r.uniform(.303,.479)))
                else:high(r.choice(towers),x,y,r.uniform(5.368,9.215),r.uniform(8.04,11.321),.87,r.uniform(-8,8))
    for k in range(21):
        place(r.choice(towers),((k-10)*8.723,219+r.uniform(0,24),-.06),0,(.731,.871,r.uniform(.29,.59) if abs(k-10)<2 else r.uniform(.46,.844)))
    for s in (-1,1):
        for j in range(6):
            place(r.choice(houses),(s*(9.22+j*6.471),93.29-r.uniform(-1,1),-.157),-8*s,(.724,.773,r.uniform(.347,.528)))
    high(towers[6],-8.942,111.56,16.182,10.452,.971,-8)
    high(towers[1],-25.87,121.426,8.862,11.731,.89,7)
    high(towers[3],15.411,117.328,10.238,8.446,.951,9)
    high(towers[7],24.276,112.106,9.297,7.611,.897,-12)
    high(towers[4],34.636,117.483,8.826,7.779,.883,-8)
    high(towers[8],10.43,119.481,6.853,6.281,.938,0)
    for j in range(80):
        x=r.uniform(-75,75);y=r.uniform(244,378)
        high(r.choice(towers),x,y,r.uniform(6.07,14.952),r.uniform(7,15),1,r.uniform(-22,22))
    # Small repeating balconies and utility core on the left apartment block.
    b=Batch('Riverfront apartments')
    core=aged('Riverside annex','716c64')
    for x,y,n,z0 in [(-9.09,103,13,0),(12.733,99.145,4,0),(-19.94,112.446,8,0),
                     (28.513,115.216,5,0),(17.21,153,9,0)]:
        pitch=1.05
        b.b((x,y+.81,n*pitch*.5),(6.137,1.86,n*pitch),core)
        b.b((x+2.255,y-.295,n*pitch*.5),(.541,.641,n*pitch+.631),deck)
        for k in range(n):
            z=k*pitch+z0+.119
            b.b((x,y-.437,z),(6.231,.896,.116),deck)
            b.b((x,y-.84,z+.252),(6.267,.111,.391),deck)
            for l in range(7):
                a=x-2.612+l*.829
                b.b((a,y-.124,z+.525),(.741,.047,.795),r.choice(glass()) if r.random()>.047 else sodium)
                b.b((a-.402,y-.43,z+.471),(.061,.884,pitch),deck)
    b.done()
    remove_proto(houses+towers)
    trees=Batch('Willows and shrubs')
    for x in (-36,-29.32,-27,-17.42,21.112,27.1,30.46):
        y=r.uniform(76,79);z=-1.452
        trees.pipe((x,y,z),(x,y,z+1.862),.118,deck)
        for j in range(25):
            u=x+r.uniform(-1.635,1.631);v=y+r.uniform(-1.381,1.382);w=z+r.uniform(1.32,3.231)
            trees.pipe((x,y,z+.712),(u,v,w),.042,'333537',5)
            trees.pipe((u,v,w),(u-.036,v+.16,w+.631),r.uniform(.27,.561),r.choice(['24382e','35392f','384037']),6)
    trees.done()

def axle(parent,radius,x,width,y):
    b=Batch('Paired wheels',parent)
    wheels(b,0,x,0,0,radius,width,True)
    o=b.done(.003)
    o.location=(0,y,radius)
    return o

def motor(o,path,front,hei,scale,turn=0,rig=None):
    # Front is the local y of the lamp pair. Drive both wheels with the integrated arc length.
    o.scale=scale;o.rotation_euler.z=R(turn)
    t=Q((0,0,turn))@V((0,front*scale[1],0))
    o['lamp_y']=front;o['lamp_z']=hei
    o['axis_height']=scale[2]
    for f in Set.frames(1 if rig else 3):
        x,y=path[f-1]
        put(o,f,V((x,y,.0023))-t)
        if rig:
            for h in rig:
                h.rotation_euler.x=(path[0][1]-y)/(h.location.z*scale[1])
                key(h,f,'rotation_euler')

def convoy(track):
    r=random.Random(54877)
    flow=np.array(track['traffic'])
    for i,tr in enumerate(flow[:2]):
        o=truck((0,0,0));o.name='Lorry • '+str(i+1);o['flow']=i
        a=[axle(o,.532,1.231,.351,y) for y in (-2.14,1.982,3.128)]
        scale=.793 if i==0 else  .796
        motor(o,tr,-3.511,1.209,(.811,.797,scale),.812*(-1)**i,rig=a)
    prototypes=[car(i) for i in range(9)]
    fine=[car(i,True) for i in (4,5,2,7)]
    for i,(k,spacing,y0) in enumerate([(2,5.321,0),(3,5.436,0),(5,5.387,-9.49)]):
        for j in range(31):
            tr=flow[k].copy()
            if i==0 and j>0:
                tr=flow[4].copy();tr[:,1]-=4.568
            dist=tr-tr[0]
            delay=min(36,int(j*.83))
            p=tr[0]+dist[np.clip(np.arange(120)-delay,0,119)]*(1.-j*.018)
            p[:,1]+=y0+j*spacing
            if j:
                p[:,1]+=r.uniform(-.246,.246)
                p[:,0]+=r.uniform(-.107,.124)
            if j<2:
                m=(0 if i==0 else 1) if not j else (i+1)%4
                o=place(fine[m],(0,0,0))
                a=[axle(o,.329,.919,.195,y) for y in (-1.301,1.29)]
                scale=(.871,.996,1.021 if i==j==0 else 1.041 if i==1 else 1.079)
                if j==0 and i<2:o['flow']=k
            else:
                o=place(r.choice(prototypes),(0,0,0))
                scale=(r.uniform(.86,.976),.93,r.uniform(.931,1.146))
                a=None
            motor(o,p,-2.106,.655,scale,r.uniform(-1.47,1.218) if j else .2,a)
            if j==0 and i<2:
                for side in (-1,1):
                    point('Headlamp pool',(side*.61,-2.212,.598),'ffdf98',31.731,.139,parent=o)
    for j in range(18):
        s=r.choice([-1,1]);x=r.uniform(8,44)*s
        o=place(r.choice(prototypes),(x,82.41+r.uniform(-1.12,1.051),.014),r.choice([-90,90]),.509)
    remove_proto(prototypes+fine)


def roadblock(track):
    b=Batch('Folding barricades')
    black='14161a'
    frame=mat('Aluminium','8a9498',.348,.461)
    sign=mat('Stripes','c9cdc9',.6)
    lamps=track['beacons']
    poles=[(-4.17,10.86)]+lamps+[(5.044,11.71)]
    for (x,y),(x1,y1) in zip(poles,poles[1:]):
        w=hypot(x1-x,y1-y);a=degrees(atan2(y1-y,x1-x));q=Q((0,0,a))
        def boxx(u,v,z,d,e,h,m,tilt=0):b.b(V((x,y,z))+q@V((u,v,0)),(d,e,h),m,(0,tilt,a))
        for u,s in [(.051,1),(w-.05,-1)]:
            boxx(u,0,.466,.033,.041,.925,frame)
            boxx(u,0,.045,.054,.539,.057,frame)
            for j in (-1,1):
                b.pipe(V((x,y,.066))+q@V((u,j*.258,0)),V((x,y,.489))+q@V((u,0,0)),.009,frame,8)
            for z in (.174,.862):boxx(u,-.031,z,.049,.029,.056,'32393b')
        for z in (.911,.158):boxx(.5*w,.0,z,w-.079,.036,.033,frame)
        boxx(.5*w,0,.81,w-.117,.033,.099,sign)
        for u in np.arange(.17,w-.158,.208):boxx(u,-.025,.81,.094,.018,.112,black,36)
    for i,(x,y) in enumerate(lamps):
        b.pipe((x,y,.904),(x,y,.962),.081,black,14)
        b.pipe((x,y,.934),(x,y,.964),.071,frame,14)
        m=mat('Beacon '+str(i),'fb0601',.227,glow=.32)
        bulb=mat('Beacon core '+str(i),'ff1f01',.209,glow=1.6)
        lathe('Red lens',[(0,.07),(.011,.073),(.025,.069),(.092,.069),(.124,.06),(.148,.04),(.15,.01)],
                 m,loc=(x,y,.958),n=24,soft=1)
        ball('Warning lamp',(x,y-.057,1.031),(.038,.018,.033),bulb,n=16,k=8)
        for z in (.982,.994,1.066):hoop('Fresnel rings',(x,y,z),.068,.0039,m,n=24)
        l=point('Alarm',(x,y-.089,1.051),'ff0902',4.31,.066)
        v,w=[next(n for n in mx.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'] for mx in [m,bulb]]
        for f in Set.frames(1):
            k=track['brightness'][f-1][i]**1.69
            l.data.energy=.023+.413*k;key(l.data,f,'energy')
            v.default_value=.101+1.628*k;key(v,f,'default_value')
            w.default_value=.151+6.976*k;key(w,f,'default_value')
    b.done(.003)
    for j in range(2):
        pts=[]
        for i in range(1049):
            a=i*pi2/31;h=.441+.033*cos(i*.032)
            x=-4.176+i*(.014+.0004*cos(i*.005));y=7.894-j*.812+.098*x+h*cos(a);z=.485+h*sin(a)
            pts.append((x,y,z))
        wire=mat('Razor wire','9d9e9b',.287,.562)
        line('Concertina',pts,.005,wire,bz=False)
        b=Batch('Barbs')
        for x,y,z in pts[::3]:
            for k in [-1,1]:
                b.pipe((x-k*.014,y-.01,z-.013),(x+k*.014,y+.01,z+.013),.0028,frame,4)
        b.done()

def line_of_guards(track):
    for i,(x,y,k) in enumerate(track['soldiers']):
        a=Walker(65+i,'guard','m',camo(),k,uniform=True)
        for side in (-1,1):
            a.rig.objects['leg',side].material_slots[0].material=camo()
            for child in a.shoes[side].root.children:
                child.data.materials[1]=asmat('131713')
            lathe('Gaiter',[(-.031,.051,.099,-.045),(.017,.053,.07,-.016),(.049,.055,.068),
                (.091,.062,.069),(.143,.066,.074),(.176,.063,.069)],'26291e',a.shoes[side].root,n=20,soft=1)
        a.root.scale=(k*1.073,k,k)
        a.face.scale=(1.016,1.007,1.026)
        hem=[(.111*cos(u),.128*sin(u),.057+.004*cos(2*u)) for u in angles(48)]
        line('Helmet rim',hem,.0061,'6a7365',a.face,bz=False,loop=True)
        for s in (-1,1):
            box('Chest pocket',(s*.093,-.177,.286),(.146,.031,.117),camo(),a.body,.021)
            box('Pocket flap',(s*.093,-.196,.321),(.148,.013,.041),camo(),a.body,.008,(-2,0,s*3))
            line('Epaulette',[(s*.151,-.163,.318),(s*.145,-.104,.461),(s*.128,-.008,.507)],.013,camo(),a.body)
            for z in (.139,.152):
                hoop('Gaiter seam',(0,0,z),.0675,.0034,'242d21',a.shoes[s].root)
        a.face.name='Sentinel • '+str(i+1)
        for f in Set.frames(2):
            t=timeat(f)
            breath=sin(1.97*t+1.413*i)
            pos=V((x,y,.002))
            yaw=(-32,-6,7,-1,-6,8,-8,-7)[i]
            feet=stance(.17 if i==7 else [.141,.172,.142,.152,.157,.162,.153][i])
            for side,vals in feet.items():
                p,q,m=vals;feet[side]=((p[0],.027*sin(i*5+side*1.531),p[2]),(0,0,side*(14+3.031*cos(i*1.591))),m)
            torso=(4.2+.341*breath,.516*cos(t*1.593+i),-3+sin(t*2.332+i)*.97)
            hip=(.003*sin(1.431*t+2*i),.012,.84+.0013*breath)
            head=(-4+.82*breath,-1+.816*sin(t*2.671),3+(5 if i%3 else -3)*cos(1.196*t+i))
            if i==0:
                w=path(f,(1,.0),(5,.066),(10,.137),(16,.23),(26,.312),(35,.403),(50,.49),(68,.652),(81,.822),(120,1.398),linear=True)
                pos+=V((-w,-.14*w,0));yaw=-28-24*ease(f,0,28)
                for side in (-1,1):
                    # Pivot left. The second boot remains down until the jacket clears the lamp.
                    a0,b0,c0,d0=((1,15,43,59),(22,43,65,83))[int(side>0)]
                    u=ease(f,a0,b0);v=ease(f,c0,d0);wt=ease(f,88+(side+1)*7,106+(side+1)*7)
                    pitch=sin(pi*u)+sin(pi*v)+sin(pi*wt)
                    px0,py0=((-2.587,y-.083),(-2.33,y+.081))[int(side>0)]
                    px=px0-.311*u-.489*v-.501*wt;py=py0-.039*u-.038*v-.122*wt
                    local=(Q((0,0,yaw)).inverted()@(V((px,py,0))-V((pos.x,pos.y,0))))/k
                    feet[side]=((local.x,local.y,ANK+.047*pitch),(6*pitch,0,-34-yaw+7*side-22*u),(side*.161,-1,0))
                torso=(5.33,-2.2*sin(t*5),8)
                hip=(.009*cos(t*6),.017,.816-.01*cos(t*9))
                head=(-4,2,19)
            if i==7:head=(-3+breath,0,3-11*ease(f,96,117))
            a.pose(f,pos,(0,0,yaw),hip=hip,feet=feet,torso=torso,head=head,
               weapon=((-0.047,-.298,1.087+.005*breath+.012*cos(i*13.618)),(34+1.26*sin(3.52*i)+.75*breath,3,48.21+6.011*sin(i*1.79)+.92*cos(t*2.113+i))))
    lens=bpy.data.materials['Mask lenses']
    p=next(n for n in lens.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    socket(p,'Emission Color',color('acb5bc'));socket(p,'Emission Strength',.253)

def stage_bridge():
    tr=jget(SOURCE/'crossing.json')
    with group('Bridge | evening'):bridge()
    with group('Three lanes'):convoy(tr)
    with group('The cordon'):
        roadblock(tr);line_of_guards(tr)
    with group('Sunset and mist'):
        dome('dusk',lightfrom=(.109,.992,.072),strength=.872)
        area('Headlights',(0,16.45,2.517),(0,9,.916),'c9dbf4',52,5.421)
        area('Blue hour',(-5,5,4.247),(0,9,1.286),'aac1df',285,5.116)
        area('Sky fill',(1.042,12.011,7.418),(-.471,12.671,1.351),'e8ecff',514,9.16)
        area('Tinted glass',(-1.3,14.882,9.792),(-.471,27.671,1.601),'fff3e6',1117,11.933)
        sun((.231,.94,.143),'ffb579',1.196,11)
        aerial('a0a9bf',25,217,.541)
    area('Rim',(0,12.18,4.413),(0,9,1.68),'f7f5e7',211,2.86)
    area('Windscreen',(-2,13.09,6.37),(.616,23.811,2.118),'ffe4d5',226,9.76)
    spot=area('Evening reflection',(0,19,12.633),(0,24,.42),'fff6e8',492,7.41)
    spot.data.shape='RECTANGLE';spot.data.size_y=3.116
    c=camera(tr['eye'],tr['at'],tr['fov'],focus=14.23,fstop=23.45)
    c.data.shift_x=tr['shift']
    mark('Lorries stop',2.783)
    mark('Silver car stops',4.0)
    Set.scene.view_settings.exposure=-.541
