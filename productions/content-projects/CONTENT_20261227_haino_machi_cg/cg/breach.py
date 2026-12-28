"""C05–06. Seen from the girl's shoulder, then an oblique pickup across the wall."""
from movement import *
from roof import *
from launch import spline
from footpath import Steps

def light_cage(root,pos,azimuth,near=False):
    o=empty('Bulkhead light',pos,root,(0,0,azimuth))
    m=mat('Lamp cage','272923',.404,.61,grain=.412,scale=10,bump=.0008)
    dim=mat('Glowing edge • glass','ff9e28',glow=1.321)
    hot=mat('Amber safety lamp','ffca63',glow=9.41 if near else 16.1)
    box('Base',(0,0,0),(.156,.076,.252),m,o,.036)
    ball('Cover',(0,-.053,0),(.074,.043,.117),dim,o)
    ball('Reeded diffuser',(0,-.071,.003),(.064,.047,.099),hot,o,n=32,k=22)
    for z in [-.069,.0,.069]:
        line('Guard • arc',[(cos(t)*.074,-.042-.082*sin(t),z) for t in np.linspace(0,pi,24)],.0043,m,o)
    for s in [-1,1]:
        line('Guard',[(s*.052,-.05-.061*cos(t),.118*sin(t)) for t in np.linspace(-1.52,1.52,19)],.0045,m,o)
        ball('Cap',(0,-.053,s*.111),(.073,.059,.018),m,o)
        cyl('Lug',(0,-.014,s*.13),.024,.016,m,o)
    point('Pool of light',(0,-.213,.002),'ffb344',7.14 if near else 27.9,.092,parent=o)

def landing_door(close=False):
    origin=(0,0,0) if close else (10.36,-.51,.34)
    r=empty('Landing • stair enclosure',origin,rot=(0,0,0 if close else -90))
    a,b,H=(.811,1.221,2.452) if close else (1.366,1.366,2.615)
    concrete=aged('Parge coat • stairwell','999693' if close else '99948e','433c35',(1,1,.114),.799,7.9)
    wall=aged('Inner coat','ae9270','443729',(1.2,1.16,.312),.9,3.85)
    iron=aged('Door enamel','455d69' if close else '627383','353939',(1,1,.41),.536,2.64)
    m=mat('Gasket • stairwell','171c1d',.644)
    trim=masonry('Frame • galvanized','948974' if close else '37393c',.467,.346,.341,48,.00051)
    plate=masonry('Zinc flashing','bebfbf' if close else '7a7770',.37,.313,.57,63,.0013)
    stone=aged('Tar bloom','777876','494644',(1,2,.62),.803,3.68)
    for s,w in [(-1,a),(1,b)]:
        x=.5*s*(w+.545)
        box('Landing wall',(x,.165,H/2),(w-.545,.33,H),concrete,r,.0061)
        box('Trimmed return',(x,-.004,.063),(w-.546,.024,.128),stone,r,.003)
        box('Door frame',(s*.542,.018,1.093),(.058,.073,2.185),trim,r,.003)
        box('Seal',(s*.507,.032,1.072),(.014,.034,2.139),m,r,.002)
        box('Outer flank',(s*(w-.105),1.639,H/2),(.211,3.166,H),concrete,r,.005)
        box('Inner flank',(s*(w-.22),1.66,H/2),(.018,2.845,H-.013),wall,r)
        for z in (.172,1.072,1.963):
            cyl('Hardware',(s*.54,-.02,z),.006,.008,trim,r,12,(90,0,0))
    box('Opening lintel',(0,.1048,H/2+1.082),(1.096,.2088,H-2.164),concrete,r,.005)
    box('Steel head',(0,.012,2.157),(1.14,.075,.049),trim,r,.002)
    box('Floor sill',(0,.003,.008),(1.127,.192,.018),metal:=masonry('Dark plate','4a4638',.42,.72),r,.002)
    box('Rear wall',((b-a)/2,3.038,H/2),(a+b,.197,H),wall,r)
    box('Stair ceiling',((b-a)/2,1.522,H+.015),(a+b+.09,3.169,.08),stone,r,.004)
    thickness=.131 if close else .047
    box('Crown • lip',((b-a)/2,1.502,H+.044+thickness/2),(a+b+(.242 if close else .065),3.272,thickness),plate,r,.006)
    box('Soffit',((b-a)/2,1.502,H+.034),(a+b+.214,3.25,.018),metal,r,.003)
    if close:
        for x in (-.897,.594,1.351):
            box('Solder',(x,-.137,H+.11),(.007,.004,.13),'8c8986',r,.002)
        box('Light jamb',(.63,.742,1.111),(.182,1.291,2.228),wall,r,.008)
        light_cage(r,(.523,.241,1.956),-90,True)
        cyl('Soffit fixture',(.393,.089,2.145),.036,.032,metal,r,24)
        cyl('Disk',(.393,.089,2.128),.031,.008,mat('Pin spot','ffdc86',glow=4.44),r)
        point('Inner spill',(.28,.231,2.074),'ffb780',3.864,.078,parent=r)
    else:
        light_cage(r,(0,-.038,2.391),0)
        box('Wall • extension',(1.484,1.163,1.181),(.226,1.293,2.362),stone,r,.018)
        box('Lower edging',(1.536,1.163,2.365),(.19,1.314,.059),plate,r,.006)
        point('Stairs',(.046,1.26,2.238),'ffae42',77.4,.362,parent=r)
        point('Stairs • landing',(-.541,.427,2.028),'ffab38',28.4,.23,parent=r)
    s=-1 if close else 1
    hinge=empty('Hinge',(-s*.518,-.061,0),r)
    box('Stairwell door',(s*(.488 if close else .514),0,1.073),(.978 if close else 1.032,.058,2.112),iron,hinge,.007)
    box('Bottom edge',(s*.514,0,.046),(1.029,.064,.052),metal,hinge,.004)
    for z in [.181,.941,1.974]:
        cyl('Hinge pin',(0,-.01,z),.012,.136,trim,hinge,16,bev=.0014)
    for i in (-1,1):
        o=empty('Lock',(s*.942,.032*i,1.023),hinge)
        cyl('Rosette',(0,.016*i,0),.042,.031,metal,o,24,(90,0,0),.0035)
        cyl('Lock',(0,.003*i,-.112),.019,.013,trim,o,24,(90,0,0),.0035)
        line('Door lever',[(0,.017*i,0),(0,.073*i,0),(-.032*s,.076*i,.001),(-.126*s,.076*i,.002)],.013,trim,o)
    box('Door closer • body',(s*.244,.06,1.988),(.271,.081,.076),trim,hinge,.008)
    cyl('Pivot',(s*.143,.092,1.961),.019,.07,metal,hinge)
    tube('Articulated link',(s*.143,.092,1.929),(s*.326,.074,1.936),.01,metal,hinge)
    for x in [.09,.884]:
        box('Angle plate',(s*x,.031,2.095),(.056,.01,.011),trim,hinge)
    for surface,factor in [(iron,.063),(concrete,.27 if close else .412),(wall,.149),(stone,.524)]:
        p=next(v for v in surface.node_tree.nodes if v.type=='VALTORGB')
        for color0 in p.color_ramp.elements:
            v=color0.position
            if v<.5:color0.color=tuple(k*(1+(1-factor)*.74) for k in color0.color[:3])+(1.,)
            else:color0.color=tuple(k*(1-(1-factor)*.295) for k in color0.color[:3])+(1.,)
        noise=next(v for v in surface.node_tree.nodes if v.type=='BUMP')
        socket(noise,'Distance',.000625 if surface==iron else .00124)
    return hinge

def near_wall():
    m=aged('Stained concrete • bridge','8b8b8b','504842',(.916,1.037,.339),.881,7.29)
    cap=masonry('Folded flashing','c8cdd1',.403,.29,.426,84,.00111)
    parapet((2.94,1.326),(7.46,-.956),0,.297,m,cap)
    box('Wall crossing',(7.364,1.774,.161),(.174,5.689,.317),m,bev=.006)
    box('Flash across',(7.358,1.663,.308),(.19,5.312,.025),cap,bev=.004)
    roofing(4.075,-.36,6.799,7.76,0)
    roofing(11.29,-.238,7.68,8.94,.34,True)
    box('Front fascia',(7.455,-.232,.092),(.023,8.93,.184),aged('Shadow seam','202326','0d0d11',scale=22),bev=.002)
    box('Zinc edge',(7.45,-.232,.309),(.016,8.93,.049),m,bev=.004)

def shoulder(a,f):
    # Screen-space marks are the centre of the hair, not the eye sockets.
    x,z,d,pitch,yaw,guard=spline(f,[(1,13,215,.827,5,1,0),(51,13.62,215.34,.826,5.15,2.18,0),
        (71,13.29,215.21,.822,5.3,.1,.01),(74,14.3,213.75,.821,6.08,-.1,.24),
        (78,21.16,226.53,.813,11.21,-5.46,.934),(81,20.04,229.4,.837,11.7,-6.01,1),
        (87,15.3,229.17,.859,10.6,-3.63,.886),(99,7.3,224.04,.915,7.46,1.76,.368),
        (110,3.41,222.75,.902,6.74,1.44,.117),(120,1.24,223.47,.906,6.316,1.18,.037)])
    t=timeat(f)
    hip=V((.0011*sin(t*3.152),0,.854-.024*guard))
    r=Q((0,0,94.4+yaw));h=Q((pitch,1.043*cos(t*2.186),-4.79-5.167*guard));neck=V((0,-.02,.625))
    head=Q((-pitch*.867,-.945*sin(t*2.3),4.87+1.61*guard-yaw))
    target=V((2.08+d,-.51+(135-x)*d/323.7,1.85+(218.5-z)*d/323.7))
    p=target-r@(hip+h@(neck+head@V((0,.031,.033))))
    arms={-1:((-.227-.022*guard,-.134-.212*guard,.764+.063*guard),(-7,88,8),.44,.15,(-.082,.284,-1.1))}
    a.pose(f,p,r,hip=hip,torso=h,head=head,neck=neck,arms=arms)


def sentry(a,f,pt,az,phase,stride,level=0,index=0,ready=0,energy=1,steps=None,clearance=0.):
    t=timeat(f)+index*.82
    motion=gait(phase,False,stride,energy=.632*energy,lean=9,wide=1.12)
    if steps is not None:steps.plant(pt,az,motion['feet'])
    hip=motion['hip']
    hip.z-=.017+.026*ready-.004*index-.015*ready*ease(f,45,120)+.0025*sin(3.42*t)
    motion['torso']=Q((9.71+.81*sin(t*4.21),1.43-1.455*ready+.67*sin(t*3),-8.65+.97*sin(t*2.138)))
    # Both gloves are keyed in prop coordinates. A small roll exposes the leading forearm.
    k=1-ready
    snug=(.032+.016*index)*(1-ease(f,70,93)) if Set.shot==5 else 0
    p=hip+V((-.127+.052*ready,-.378-.061*k+snug,.488-.164*k+.004*sin(t*3.431)-clearance))
    draw=21.37*index*(1-ease(f,76,92)) if Set.shot==5 else 0
    q=Q((4.13+clearance*41.2+34.16*k+.51*sin(t*2.67),-4.22-12.4*k,2.45+30.91*k-draw+1.47*sin(t*1.723)))
    arms={}
    for side in (-1,1):
        v=prop_hand(side,5.)
        pole=(-.497,.179,-.886) if side<0 else (.143,.321,-1.19)
        if clearance:
            pole=(-.746+.181*index,.19,-.773-.027*index) if side<0 else (.127,.347,-1.113)
        arms[side]=(p+q@(V(v[:3])*.001),q@Q(v[3:6]),.5,.06,pole)
    motion['arms']=arms
    a.pose(f,(*pt,level),(0,0,az),**motion,weapon=(p,q),
           head=(-6.46-.23*ready+.769*cos(3.68*t),-8.591*ready-1.433+1.491*cos(t*1.893),7.73+1.53*sin(t*1.903)),
           neck=(-.017*ready,-.032,.621))

def breach():
    from close_roof import nape
    with group('Threshold • light over the door'):
        near_wall()
        d=landing_door()
    town(-10.084,seed=296,radius=6,lights=.421,cutout=lambda x,y: x<29)
    skylights()
    dome('neighbourhood',(1,-.506,.047),.891)
    sun((.397,-.994,.351),'ffb47e',1.123,9.45)
    sun((-.549,.198,.938),'aac8f6',1.183,26.)
    aerial('656376',15,216,.266)
    with group('In silhouette • Nagi'):
        a=Actor(wind=1.05,fine=True,mud=False)
        nape(a)
        close_hair(a)
        a.width=.944
        a.hood.root.scale=(1.135,1.174,1.224)
        a.hood.root.location.z+=.023
        a.face.scale=(1.081,1.033,1.044)
    men=[]
    for i in (0,1):
        with group('Pursuer '+str(i+1)):men.append(Actor('soldier',fine=True,armed=True))
    for m in men:
        m.scale=1.128;m.root.scale=(m.scale,)*3
    mark('Lock gives way',2.222);mark('Edge-on',2.714);mark('Recoil',3.106)
    c=camera((2.08,-.51,1.85),(10.36,-.51,1.294),73.01,focus=(10.29,-.5,1.741),fstop=6.97)
    knot=[(1,0),(54,0),(55,4),(56,14.64),(57,21.39),(59,34.16),(61,44.82),(63,60.3),
          (66,84.37),(69,101.57),(71,119.26),(74,130.9),(77,164.12),(79,169.05),(84,167.2),
          (88,159.76),(94,143.19),(99,130.12),(103,130.83),(111,134.6),(120,136.27)]
    # Positions are independent of the leaf. The second man must clear the threshold before spreading out.
    marks=[[(1,11.89,-.528),(46,11.753,-.518),(52,11.47,-.496),(60,10.999,-.498),(66,10.569,-.537),
            (70,10.295,-.53),(75,10.053,-.523),(81,9.795,-.456),(87,9.557,-.349),(94,9.231,-.252),
            (103,8.896,-.187),(112,8.531,-.103),(120,8.226,-.053)],
           [(1,12.807,-.914),(49,12.374,-.851),(59,11.998,-.965),(67,11.656,-.911),(77,11.125,-.783),(83,10.848,-.697),
            (86,10.71,-.682),(92,10.471,-.682),(101,10.093,-.711),(112,9.695,-.663),(120,9.361,-.68)]]
    walk=[Steps(m,marks[i],1.004-.094*i,.227+.213*i) for i,m in enumerate(men)]
    for f in Set.frames(1):
        turn=spline(f,knot)[0]
        put(d,f,rot=(0,0,-turn))
        shoulder(a,f)
        for i,m in enumerate(men):
            xy,phase=walk[i].sample(f)
            u=ease(f,67,93)
            sentry(m,f,xy,-89.028-(1-i)*7.839*u+3.74*i*u,phase,walk[i].stride,
                   .34,i,.018+.073*ease(f,79,120),steps=walk[i])
    for m in men+[a]:m.report()

def corner():
    p=(-1.876,-1.887)
    m=aged('Hardened concrete','a7a7ae','82818b',(1,1,.419),.881,4.148)
    cap=masonry('Lapped corner • aluminum','b1bac4',.49,.248,.244,87,.00113)
    parapet((2.245,3.77),(2.245,-1.798),0,.817,m,cap)
    for i,(x,y) in enumerate(((2.201,p[1]),(p[0],2.915))):
        mid=(.5*(x+p[0]),.5*(y+p[1]))
        w,h=(x-p[0],.181) if i==0 else (.181,y-p[1])
        box('Cast parapet',(*mid,.39),(w+(.234 if not i else .035),h+(.231 if i else .034),.969),m,bev=.006)
        box('Top flashing',(*mid,.871),(w+.018,h+.018,.026),'414748',bev=.002)
        # The two metal sheets are mitred at the near corner.
        pts=[(-.122,-.122),(x-p[0]+.079,-.122),(x-p[0]+.079,.122),(.122,.122)]
        if i:pts=[(b, y-p[1]+.079 if a>.3 else a) for a,b in reversed([(-.122,-.122),(1.,-.122),(1.,.122),(.122,.122)])]
        vv=[(p[0]+a,p[1]+b,.914+.104*j-.039+i*.002) for j in (0,1) for a,b in pts]
        o=mesh('Folded metal',vv,BF,cap);bevel(o,.0021)
        for j in range(5):
            dist=.216+j*.873
            a,b=(p[0]-.039,p[1]+dist) if i else (p[0]+dist,p[1]-.037)
            cyl('Cap screw',(a,b,.979+.002*i),.0092,.005,'514f49',None,6,bev=.0007)
    tube('Raised miter',(p[0]-.126,p[1]-.124,.978),(p[0]+.124,p[1]+.126,.978),.0071,cap,n=10)
    roofing(.27,.34,5.82,5.269,0,True)

def pickup(clearance=0.):
    with group('Threshold • oblique reverse'):
        d=landing_door(True)
        d.rotation_euler.z=R(80.1)
        corner()
    dome('dusk',(1,.526,.023),.904)
    sun((.964,-.681,.233),'ff965c',1.031,6.71)
    sun((-.981,.302,.523),'7fc2ff',1.198,19)
    with group('Thin roofline in the haze'):
        rng=random.Random(884)
        b=Batch('Distant roofs')
        for i in range(120):
            u=rng.uniform(.21,1.548);r=rng.uniform(52,108)
            b.b((r*cos(u),r*sin(u),-7.),(9,8,rng.uniform(8.3,15.151)),'212333')
        for i in range(86):
            r=rng.uniform(33,58)
            u=rng.uniform(.295,.981)
            x=r*cos(u);y=r*sin(u)
            h=rng.uniform(-.655,.612)
            b.b((x,y,h-3),(rng.uniform(.6,3.3),rng.uniform(.6,2.1),6.),rng.choice(['171825','261e1e','242132']))
            if i%7==0:b.pipe((x,y,h-.216),(x,y,h+.52),.034,'171b28',6)
        b.done()
    aerial('6a6678',13,125,.411)
    area('From the sky',(-3.98,-.85,3.541),(-1.82,-1.21,1.131),'87c2ff',36.7,2.33)
    area('Lamp edge',(.64,-1.862,2.462),(-.44,-1.476,1.58),'ffa356',29.1,1.468)
    area('Sinking sun • reflection',(1.241,-3.699,2.074),(-1.217,-1.493,1.483),'ffb174',103,1.526)
    area('High clouds',(-3.778,-2.419,3.087),(-1.364,-1.311,1.421),'a4cbff',34,.945)
    men=[]
    for i in (0,1):
        with group('Pursuer '+str(i+1)):men.append(Actor('soldier',fine=True,armed=True))
    for m in men:
        m.face.scale=(1.092,1.08,1.053);m.width=1.027
    c=camera((-3.8,-3.74,1.44),(0,0,1.51),44,fstop=4.88)
    # The perspective fit is documented in breach_fit.py. These are the two end marks.
    tracks=[[(1,-.991,-.778),(26,-1.111,-.929),(48,-1.173,-1.054),(74,-1.313,-1.175),(96,-1.412,-1.268),(120,-1.488,-1.368)],
            [(1,.004,-.833),(26,-.107,-1.006),(48,-.249,-1.047),(74,-.364,-1.162),(96,-.457,-1.262),(120,-.587,-1.362)]]
    walk=[Steps(m,tracks[i],.864-.106*i,.388+i*.43,
                lambda f: np.array([1.,-1.])*(.053-.026*ease(f,21,76) if i else .047-.011*ease(f,21,96)))
          for i,m in enumerate(men)]
    for f in Set.frames(1):
        t=timeat(f)
        x,y,z,az,tilt,l=spline(f,[(1,-3.796,-3.741,1.441,48.61,-1.797,623.36),
                                    (54,-3.609,-3.575,1.44,48.548,-1.851,633.341),
                                    (120,-3.366,-3.381,1.44,48.508,-1.935,648.025)])
        cp=V((x,y,z))+sway(t,.124)
        target=cp+V((sin(R(az)),cos(R(az)),tan(R(tilt))))
        for i,(m,g) in enumerate(zip(men,tracks)):
            xy,phase=walk[i].sample(f)
            yaw=degrees(atan2(cp.x-xy[0],xy[1]-cp.y))
            sentry(m,f,xy,yaw+1.183+.6*cos(t*1.91+i),phase,walk[i].stride,0,i,1,.537,walk[i],clearance)
        shoot(c,f,cp,target,degrees(2*atan(240/l)),men[0].wp((0,-.107,.024)))
    for m in men:m.report()


def skylights():
    from horizon import flats
    rng=random.Random(558)
    pieces=[flats(i,rng,True) for i in range(5)]
    for i,(x,y,h) in enumerate([(41.12,-15.84,15.44),(62,-17,10.7),(57,-20.2,16.3),
                                   (43.2,9.,14.444),(79.,14.2,15.1),(71.,-23.4,17.37)]):
        o=pieces[i%5]
        scl=h/max(v.co.z for v in o.data.vertices)
        place(o,(x,y,-11.22),rng.uniform(-111,-66),(.592,.544,scl))
    remove_proto(pieces)

def close_hair(a):
    # A rougher back layer breaks up the cap's highlight.
    for mat0 in bpy.data.materials:
        if mat0.name.startswith('Groom '):
            p=next(n for n in mat0.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            socket(p,'Roughness',.612);socket(p,'Metallic',.0)
            socket(p,'Specular IOR Level',.056)
        if mat0.name in ('Heather • graphite','Hood seam'):
            ramp=next(n.color_ramp for n in mat0.node_tree.nodes if n.type=='VALTORGB')
            for e in ramp.elements:e.color=tuple(v*.44 for v in e.color[:3])+(1.,)
    from portrait import skey
    mats=[mat('Nape • '+s,s,.369,.046,luster=.018) for s in ('0f1115','0e1012','14171b','1c1922','101317')]
    rng=random.Random(410)
    verts=[];alt=[];ids=[];faces=[]
    for i in range(169):
        a0=rng.uniform(-.46,pi+.42)
        drift=rng.uniform(-.309,.363)
        length=rng.uniform(.209,.254)
        wave=rng.uniform(.006,.013)
        off=rng.uniform(.001,.006)
        for j in range(21):
            t0=rng.uniform(-.04,.091)
            angle=a0+rng.uniform(-.076,.076)
            fr=rng.uniform(.71,1.142)
            width=rng.uniform(.00034,.00163) if j<8 else rng.uniform(.00012,.00032)
            if j<5:width*=1.649
            h=length*rng.uniform(.94,1.064)
            for k in range(23):
                t=k/22
                u=angle+drift*t+.0525*sin(6.94*t+3.78*a0)+.09*cos(t*4.567+fr)
                r=(.021+.0863*sqrt(max(0,1-(max(0,1-2.35*t))**2))-.0091*t*t+off+
                   wave*cos(8.48*t+1.972*a0)*t*t-.0124*exp(-((t-.801)/.135)**2))
                z=.134-t*h+.00471*cos(t*5.192+a0)+.00371*sin(7.531*a0)
                r+=.00736*exp(-((t-.516)/.232)**2)+.0134*ease(t,.733,1.)*sin(i*8.821)
                z+=.0171-.0216*ease(t,.2,1.)
                p=V((r*cos(u),r*sin(u)*1.107+.023,z))
                r2=V((.0144*sin(5.372*t+5.91*a0)+.0124,.015*sin(t*6.114+fr),.0093*cos(6.714*t+a0)))*t*t
                for g in (-1,1):
                    v=V((-sin(u),cos(u),.078))*width*(1-.974*t**3)*g
                    verts.append(p+v);alt.append(p+v+r2)
                if k:
                    n=len(verts);faces.append((n-4,n-3,n-1,n-2));ids.append((j+i)%len(mats))
    o=mesh('Loose locks • back',verts,faces,mats,a.face,smooth=True,mid=ids)
    k=skey(o,'Across the neck',alt)
    for f in Set.frames(3):
        t=timeat(f);k.value=.476+.198*sin(t*3.542)+.233*sin(t*9.147)
        key(k,f,'value')
