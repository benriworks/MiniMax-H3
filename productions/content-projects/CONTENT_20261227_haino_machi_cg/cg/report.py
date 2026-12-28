"""News, a dark storage space and the source of the plume."""
from streets import *
from transport import *

@lru_cache(None)
def spoken(n):return jget(SOURCE/'dialogue.json')[str(n)]['jaw']
def syllable(n,f):return spoken(n)[min(f-1,len(spoken(n))-1)]

def arcbar(label,p,whd,material,depth=.34,edge=.003):
    x,y,z=p;w,h,d=whd
    vs=[];fs=[];n=88
    for k in range(n+1):
        u=2*k/n-1
        yy=y+depth*(u*u)
        dz=(.125 if y>1 and z>1 else -.054 if y>1 else -.128 if z<.80 else -.008)*u*u
        for u1,v1 in [(-h,-d),(h,-d),(h,d),(-h,d)]:
            vs.append((x+.5*w*u,yy+u1*.5,z+v1*.5+dz))
    fs=walls(n+1,4,True)
    o=mesh(label,vs,fs,material)
    bevel(o,edge)
    return o
def anchor():
    with group('Over the city'):
        from smog import over_city
        over_city()
    with group('News desk and set') as setpieces:
        ice=mat('Cool white','f2f4ff',.316,.116)
        glass=mat('Glass on rail','b8b7b5',.234,.492)
        white=mat('LED','d8fcff',.21,glow=2.604)
        dark=mat('Tinted panels','324662',.211,.437)
        blue=mat('Edge light','5792ff',.32,.044,glow=2.023)
        cyan=mat('Strip light','42baff',.385,.044,glow=3.226)
        floor=mat('Polished epoxy','788597',.237,.184)
        box('Stage',(0,.194,-.028),(8,5.709,.053),floor)
        for s in (-1,1):
            box('Bay',(s*1.724,2.423,1.35),(1.13,.246,3.5),dark,bev=.015,rot=(0,0,-5*s))
            for j in [0,1,2]:
                box('Wall bands',(s*1.687,2.268,.586+j*.57),(1.09,.037,.073),glass,bev=.006)
        for z,h,y,m in [(2.006,.207,2.433,glass),(1.858,.044,2.405,dark),(1.894,.022,2.326,white),
                    (1.879,.013,2.333,blue),(.504,.051,2.367,glass),(.476,.018,2.364,blue),(.453,.029,2.364,white),(.086,.702,2.449,ice)]:
            arcbar('Set | ribbon',(0,y,z+(.054 if z>1. else .107)),(4.491,.18,h),m,-.172)
        # Desk materials use long horizontal specular highlights, not screen textures.
        for z,h,y,d,m in [(.493,.536,-.554,.251,ice),(.239,.067,-.57,.27,glass),
               (.279,.044,-.571,.273,white),(.376,.094,-.565,.279,floor),(.437,.021,-.576,.267,glass),
               (.527,.042,-.571,.268,blue),(.575,.042,-.586,.226,ice),(.632,.035,-.58,.27,white),
               (.692,.035,-.572,.267,glass),(.726,.033,-.59,.242,cyan),(.751,.018,-.586,.243,blue),
               (.78,.033,-.578,.25,glass),(.808,.044,-.437,.576,ice),(.835,.018,-.431,.59,glass)]:
            arcbar('Desk | ribbon',(0,y,z),(2.635,d,h),m,.169)
        for j in range(4):
            box('Breaking news | printed copy',(-.322+j*.004,-.546-j*.003,.8451+j*.0011),(.384,.222,.001),ice,rot=(0,0,4-j*2))
        box('Notes',(-.065,-.492,.846),(.214,.216,.003),'cdd2ce',bev=.002,rot=(0,0,11))
        tube('Pen',(-.529,-.528,.852),(-.483,-.659,.852),.006,'132031')
        for j in range(12):
            box('Lines',(-.274,-.646+j*.017,.848738),(.189,.0014,.000065),'404447')
        arcbar('Desk base',(0,-.563,.131),(2.622,.18,.317),ice,.169)
        for ob in setpieces.objects:
            if ob.name.startswith(('Desk','Notes','Lines','Breaking news','Pen')):ob.location.z-=.020
        box('Seat',(-.427,.177,.737),(.513,.077,.526),'b3b3a9',bev=.036,rot=(-7,0,0))
        box('Chair',(-.393,0,.428),(.486,.376,.107),dark,bev=.044)
        area('Desk key',(-1.968,-1.75,2.463),(-.403,0,1.034),'fff3e5',61,2.44)
        area('Right softbox',(1.149,-1.42,1.962),(-.361,0,1.2),'e0ecff',38,1.871)
        area('Hair light',(-.016,.835,2.042),(-.412,0,1.177),'ffeddd',26,1.137)
    with group('Anchor | 臨時ニュース'):
        a=Actor('anchor',wind=0,mud=False)
        a.face.scale=(1.102,1.063,1.06);a.width=.921
        a.torso.scale=(.927,.974,1)
        # Collarbone, under-chin shadow and neckline. The knitted shell and
        # the lapels have their own binding, set just above the sternum.
        v=[]
        planes=[(.454,.044,.16),(.456,.046,.159),(.467,.05,.153),(.484,.052,.143),
                 (.497,.055,.134),(.504,.061,.129),(.511,.064,.12),(.518,.061,.112),
                 (.526,.056,.102),(.536,.047,.091),(.547,.041,.078),(.563,.039,.067),
                 (.582,.039,.063),(.598,.041,.064),(.614,.043,.072),(.634,.041,.07)]
        cols=43
        for z,w,d in planes:
            for u in np.linspace(-1,1,cols):
                x=u*w
                depth=d-.027*u*u-.009*u**6
                depth+=.0041*exp(-((abs(x)-(.014+.171*(z-.521)))/.0079)**2-((z-.551)/.039)**2)
                depth+=.0058*exp(-((z-.503-.139*abs(x))/.0091)**2)*(1-exp(-(x/.011)**2))
                depth-=.0027*exp(-(x/.014)**2-((z-.519)/.012)**2)
                v.append((x,-depth,z+.0041*u**2))
        under=mat('Warm undertone','b89181',.583,grain=.042,scale=134,bump=.00014)
        o=mesh('Neckline',v,grid(cols,len(planes)),under,a.body,smooth=True);subdiv(o,1)
        for obj in a.body.children:
            if obj.name.startswith('Neck') and not obj.name.startswith('Neckline'):obj.data.materials[0]=under
        line('Top binding',v[:cols],.0032,'213052',a.body,bz=False)
        front=[(x*(1.01+.66*u),y-.002+.015*u+.002*sin(159*x)*u,z+.001-.125*u) for u in [0,.037,.18,.73,1] for x,y,z in v[:cols]]
        o=mesh('Blouse',front,grid(cols,5),texcloth('Knit','1b2b4b',.846,131),a.body,smooth=True)
        thick(o,.002);subdiv(o,1)
        for s in (-1,1):
            a.hands[s].root.scale=(.889,.879,.893)
            line('Jacket • seam',[(s*.096,-.024,.506),(s*.142,-.023,.49),(s*.17,-.015,.461)],.002,'28334b',a.body)
            ball('Ear stud',(s*.075,-.014,.012),.006,mat('Pearl','e5e4dc',.26,.32),a.face)
        m=mat('Mic','18191b',.544)
        box('Lavalier',(.079,-.161,.392),(.019,.021,.025),m,a.body,.003)
        ball('Windscreen',(.079,-.168,.407),(.011,.011,.014),m,a.body)
        cam=camera((0,-4.804,1.44),(0,0,1.034),34.32,fstop=22.2)
        from bulletin import present
        present(a,cam)
    Set.scene.view_settings.exposure=-.436

def report(n):
    if n==19:anchor()
    elif n==20:blockade()
    elif n==21:buses()
    elif n==22:refuge()
    elif n==23:search()
    elif n==24:source()


def blockade():
    from crossing import stage_bridge
    stage_bridge()

def buses():
    from evac import evacuation
    evacuation()

def refuge():
    from mobile import shelter,Mobile,tear_tracks,grief
    from detail import raised_brow
    from closeup import grime,creases,sleeve_detail,grip
    from plant import dermis
    with group('Utility closet'):
        shelter()
        from reaction import storeroom
        storeroom()
    with group('The news sinks in'):
        a=Actor(wind=.087)
        phone=Mobile(a)
        sleeve_detail(a)
        from reaction import sleeves
        sleeves(a)
        a.face.scale=(1.099,1.065,1.095)
        a.width=1.018
        for s in (-1,1):
            a.hands[s].root.scale=(.886,.879,.902)
            a.shoes[s].root.scale=(1.132,1.123,1.104)
        sorrow=grief(a)
        dermis(a)
        grime(a,.843)
        from resolve import waterline,complexion
        complexion(a);waterline(a)
        from reaction import colour,tension
        colour(a)
        eyebrows=raised_brow(a,sorrow)+creases(a,sorrow)
        folds,press=tension(a,sorrow);eyebrows+=folds
        from reaction import Performance
        capture=Performance(a)
        tear_tracks(a,-1,-1.06,3.71,.052)
        tear_tracks(a,1,-.818,3.923,.052)
        area('Shelf light',(.273,-.721,.104),(.027,-.582,.021),'d3dfe7',.794,.507)
        area('Diffuse through doorway',(-.309,-.937,.97),(-.203,.368,.497),'b2c4d7',3.297,1.131)
    with group('Outside light'):
        sky('465875',.246)
        area('From the doorway',(-.399,-1.513,1.552),(0,-.069,.53),'9bb4bd',9.881,.714)
        area('From the side',(.774,-.731,.878),(.024,0,.459),'92a5a9',4.461,.501)
        area('Reflection on fingers',(-.552,-1.13,.669),(0,-.461,.493),'d3dde7',1.156,.391)
        area('Narrow • hands',(-.251,-.633,.852),(.041,-.576,.461),'edf4ff',.926,.163)
        area('Edge light',(.043,.316,1.21),(.0,.007,.693),'778b93',3.116,.538)
        area('Open door • lower frame',(-.081,-1.436,.426),(-.096,-.438,0),'bdd3d8',7.113,.93)
        area('Crown',(-.184,-.107,1.271),(.008,-.10,.776),'cae6ef',1.192,.167)
        area('Cloth • left edge',(-.271,-.628,.377),(-.201,-.234,.451),'9aacbc',1.131,.338)
        area('Overhead bounce',(-.27,-.339,1.267),(.241,.248,.768),'adc7cf',.881,.356)
    cam=camera((0,-3.03,.723),(0,-.141,.512),23.861,fstop=7.2)
    for f in Set.frames(1):
        t=timeat(f)
        v=ease(t,1.43,3.579)
        hold=ease(t,4.134,4.792)
        shiver=(.021+.371*v)*sin(32.34*t)*sin(22.26*t)
        z=.576-.004*v-.091*hold+.003*shiver
        loc=V((.002*cos(t*3)+.012*ease(t,3.285,3.681)+.001*shiver,-.513-.006*v+.081*hold,z+.002*sin(1.718*t)))
        q=Q((12.4+2*v+34.2*hold+shiver,1.04*cos(t*4.7)*(1-hold)+57.131*hold+2*v,.811*sin(2*t)*(1-hold)-19.472*hold))
        lum=(1+.059*sin(t*9))*(1-ease(t,4.052,4.442))
        # The raised camera block rolls past the index finger at the top of the turn.
        slip=1.56*exp(-((f-112.272)/1.033)**2)+.069*ease(f,114.5,116.9)
        phone.pose(f,loc+q@V((0,.001*slip,.000121*exp(-((f-113)/1.104)**2))),q,lum*.929)
        arms={};feet={}
        for s in (-1,1):
            space,angle,bend,width=grip(s,f)
            arms[s]=(loc+q@space,q@angle,bend,width,(s*(.799+.056*hold),.119+.071*hold,-.991))
            feet[s]=((.0576*s,-.35,.09056),(-.951,0,1.41*s),(-.011*s,-.18,1))
        hip=V((0,0,.139+.0014*sin(t*2.688)))
        tremble=sin(11.731*t)*(.071+1.015*v)
        tilt=4.071+1.351*v+4.768*hold+.372*tremble
        emotion=path(t,(0,.109),(1.319,.167),(1.969,.666),(2.67,.981),(3.437,.836),(4.065,.964),(4.855,.999))
        close=path(t,(0,.375),(1.5,.417),(1.915,.024),(2.807,.029),(3.001,.061),(3.211,1),(4.952,1))
        jaw=path(t,(0,.201),(1.475,.174),(1.84,.684),(2.176,.811),(2.537,.921),(2.76,.806),(2.982,.661),(3.213,0),(5,.0))
        press.value=ease(t,2.937,3.269)*(.743+.257*hold);key(press,f,'value')
        for shape in [sorrow,*eyebrows]:
            shape.value=emotion;key(shape,f,'value')
        blink=path(t,(0,.133),(1.309,.171),(1.83,.266),(2.644,.317),(3.21,.424),(3.841,.513),(4.179,.586),(4.464,.886),(4.819,.938))
        a.pose(f,hip=hip,torso=(tilt,.261*sin(3*t)+.426*hold,.422*sin(1.81*t)),neck=(0,-.075,.593),
           head=(.731+1.341*v+8.314*hold+.464*tremble,.21*cos(t*5)-.417*v,.391*sin(3.641*t)+.51*hold),
           arms=arms,feet=feet,brow=.866*emotion,look=(.787*sin(1.864*t),-9.3-10.71*ease(t,1.09,3.184)),
           blink=max(blinkat(t,1.47)*.421,blink),
           jaw=jaw*(1+.131*shiver),closed=close)
        capture.record(f)
        dolly=path(t,(0,.051),(1,.119),(2,.213),(2.616,.285),(3.237,.381),(3.743,.462),(4.248,.659),(4.543,.81),(4.945,.915),linear=True)
        p=V((0,-3.266+.983*dolly,.79+.042*v))+sway(t,.081)
        aim_z=path(t,(0,.507),(1,.512),(1.56,.515),(2.45,.522),(3.209,.536),(3.86,.538),(4.231,.546),(4.54,.559),(4.938,.565))
        shoot(cam,f,p,(.001*sin(t)+.004*hold,-.172,aim_z),23.882,a.wp())
    capture.bake()
    mark('A breath',1.828);mark('Press lips together',3.14);mark('Screen darkens',4.216);mark('Clasp the phone',4.679)
    a.report()
    Set.scene.view_settings.exposure=-.314


def corroded(label='Exposed metal',base='8d9793',rust='66371e',scale=11.264):
    m=masonry(label,base,.447,.414,.752,47,.0051)
    if m.get('rust'):return m
    m['rust']=1
    t=m.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    tc=next(n for n in t.nodes if n.type=='TEX_COORD')
    a=vectorop(t,'MULTIPLY',tc.outputs['Object'],(1.57,1.57,.419),(-961,712))
    b=variation(t,a,scale,7.1,.712,(-766,762),.37)
    rx=ramp(t,b,[(.123,'1c1616'),(.308,'331d14'),(.418,rust),(.466,'966341'),(.483,base),(.641,'969892'),(.802,'555953')],(-523,722))
    if Set.shot in (26,27):
        grain=variation(t,tc.outputs['Object'],48.61,6.211,.685,(-1062,1016),.412)
        dist=blend(t,b,grain,.391,(-762,1037))
        rx=ramp(t,dist,[(.203,'201b15'),(.423,'402918'),(.459,'61432c'),(.47,base),(.542,base),(.688,'a1a597'),(.776,'4a5455')],(-512,1062))
        bmp=newnode(t,'ShaderNodeBump',(-277,-826))
        socket(bmp,'Strength',.612);socket(bmp,'Distance',.0136)
        t.links.new(grain,bmp.inputs['Height'])
        t.links.new(bs.inputs['Normal'].links[0].from_socket,bmp.inputs['Normal'])
        t.links.new(bmp.outputs[0],bs.inputs['Normal'])
    result=blend(t,rx,bs.inputs['Base Color'].links[0].from_socket,.482,(-172,462),'MULTIPLY')
    t.links.new(result,bs.inputs['Base Color'])
    return m
def tank_cylinder(p):
    o=empty('Corroded cistern',p)
    m=corroded();lid=corroded('Lid','694d3e','482614')
    strap=mat('Oxidised','50372d',.429,.614,grain=.88,scale=59,bump=.00198)
    cyl('Cistern',(0,0,.691),.523,1.341,m,o,n=72,bev=.009)
    for z in [.047,.434,.849,1.336]:
        cyl('Strap',(0,0,z),.534,.026,strap,o,n=72,bev=.002)
        hoop('Lip',(0,0,z+.014),.53,.004,lid,o,n=72)
    for a in angles(15):
        line('Seam',[(.5236*cos(a),.5236*sin(a),.052),(.5236*cos(a),.5236*sin(a),1.329)],.0014,lid,o)
        tube('Panel on cap',(.126*cos(a),.126*sin(a),1.459),(.532*cos(a),.532*sin(a),1.358),.005,strap,o,n=7)
    lathe('Conical lid',[(1.336,.541),(1.359,.542),(1.451,.156),(1.477,.137)],lid,o,n=80)
    cyl('Top',(0,0,1.484),.156,.036,strap,o,n=64,bev=.005)
    tube('Outlet',(-.507,-.208,.195),(-.507,-.208,1.214),.019,strap,o)
    line('Bend',[(-.507,-.208,1.203),(-.507,-.208,1.243),(-.462,-.188,1.277)],.019,strap,o)
    for z in [.136,.736,1.122]:cyl('Ferrule',(-.507,-.208,z),.029,.043,lid,o,n=24)
    return o
def rain_film(m,scale=1.661):
    t=m.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    tc=next(n for n in t.nodes if n.type=='TEX_COORD')
    a=vectorop(t,'MULTIPLY',tc.outputs['Object'],(1,.821,1.5),(-975,-557))
    n=variation(t,a,scale,6.4,.6,(-736,-594),.383)
    h=ramp(t,n,[(.276,(.13,)*3),(.421,(.157,)*3),(.478,(.25,)*3),(.511,(.42,)*3),(.751,(.56,)*3)],(-538,-532))
    t.links.new(h,bs.inputs['Roughness'])
    c=blend(t,bs.inputs['Base Color'].links[0].from_socket,h,.484,(-286,437),'MULTIPLY')
    t.links.new(c,bs.inputs['Base Color'])
    socket(bs,'Coat Weight',.158);socket(bs,'Coat Roughness',.182)
    return m
def street_level(z):
    b=Batch('Wet road')
    r=random.Random(711)
    edge=aged('Kerb','817e72','454f51')
    wet=masonry('Wet asphalt','262a2e',.278,.107,.672,10.22,.0042)
    rain_film(wet,1.621)
    stripe=masonry('Centre line','969a98',.506,.057,.583,74)
    b.b((-6.026,29,z-.118),(13.37,88,.232),wet)
    for x in [-11.773,-.441]:
        b.b((x,16,z+.066),(1.986,62,.137),edge)
    for j in range(9):
        b.b((-5.471-j*.027,1.713+j*4.86,z-.003),(.151,1.913,.007),stripe)
    for x in [-8.184,-1.693]:b.b((x,16,z-.003),(.103,60,.007),stripe)
    # The alley bends behind an industrial corner. Keep a narrow sightline past the fog.
    lead=aged('Sheds','545859','2c3235')
    for k in range(2):
        u=1.2 if k else -14.366
        b.b((u,47,z+4.764),(6.359,13.56,9.531),lead)
        for y in range(42,55,3):
            x=u+(-3.187 if k else 3.187)
            for j in range(3):
                b.b((x,y,z+1.623+2.754*j),(.073,1.681,1.637),'344049')
                b.b((x,y,z+.832+2.754*j),(.214,1.854,.123),'626764')
            b.pipe((x,y+1.372,z+.131),(x,y+1.372,z+8.811),.089,'726d62')
    b.b((-4.198,54.265,z+4.149),(15.71,5.611,8.393),lead)
    for k in range(6):
        x=-11.709+2.638*k
        b.b((x,51.443,z+3.617),(.341,.53,7.24),'434443')
        for j in range(3):
            b.b((x+1.369,51.336,z+1.412+j*2.554),(2.112,.26,1.39),'262929')
            b.b((x+1.369,51.187,z+1.412+j*2.554),(.091,.13,1.42),'484846')
    b.b((-8.421,50.746,z+.18),(6.271,.733,.325),edge)
    for k in range(4):
        x=-10.519+k*1.687
        b.b((x,50.746,z+1.363),(1.464,.781,1.625),'606058')
        for j in range(8):b.b((x,50.291,z+1.27+j*.072),(1.105,.043,.04),'33383b')
    line('Service lane • bend',[(-5.822,32,z+.01),(-5.822,43.53,z+.01),(-6.64,47.263,z+.01),
          (-9.216,48.61,z+.01),(-11.799,48.61,z+.01)],.058,stripe)
    for k in range(8):
        x=-10.831+.842*k
        b.pipe((x,41.337,z),(x,41.337,z+.869),.056,'645a47')
    b.pipe((-10.923,41.337,z+.854),(-4.883,41.337,z+.854),.057,'726454')
    for yy in (14.554,20.109,27.114):
        box('Grated gutter',(-10.614,yy,z+.01),(.297,.665,.028),'292a28')
        for k in range(8):b.b((-10.614,yy-.256+k*.071,z+.024),(.297,.023,.015),'666963')
    m=mat('Yellow railing','866339',.367,.417)
    for iy in (26.39,):
        for dx in (-9.253,-8.684):
            for y in (iy-.759,iy+.72):
                b.pipe((dx,y,z+.101),(dx,y,z+.894),.037,m)
            b.pipe((dx,iy-.79,z+.882),(dx,iy+.728,z+.882),.049,m)
        b.b((-9.371,iy,z+.386),(.48,.816,.528),'404240')
    b.done()
    for k in range(5):
        yy=7.883+k*7.55
        facade(-15.703,yy,6.836,7.371,r.uniform(-1,5.513),k%2,z)
        facade(3.293+(.431 if k==0 else .235 if k==1 else 0),yy,6.596,7.35,r.uniform(.136,5.27),k%2,z)
        if k%2==1:
            for j in range(3):ac((-11.827,yy+j*.94,z+.106),90,False)
        for yy2 in (yy-2.896,yy+2.76):
            tube('Drainpipe',(-12.078,yy2,z),(-12.078,yy2,3.28),.073,'424548')
        if k==0:continue
        line('Overhead cable',[(-12.239,yy,z+6.82),(-5.08,yy+.22,z+6.437),(.011,yy+.466,z+6.682)],.0054,'24282a')
        p=V((-9.863,yy+3.411,z+4.513))
        line('Roadside lamp',[(-9.863,yy+3.411,z),p-V((0,0,.827)),p,p+V((1,0,.084))],.062,'393937')
        box('Luminaire',p+V((1,0,.084)),(.657,.386,.148),'232b31',bev=.042)
        box('Lens',p+V((1.01,0,-.007)),(.556,.315,.072),mat('Sodium','fcfdda',glow=8),bev=.021)
        area('Pool on road',p+V((1.096,0,-.21)),p+V((1.757,.434,-4.906)),'e6f5df',172,.565)
    from fog_material import advection
    advection('sm05',(0,0,z),2.538,.748)
    area('Yellow haze',(-9.212,24.733,z+4.416),(-9.633,24.91,z+.841),'e6f1c1',137,1.927)
    yellow=vapor_material('Streetlight halo','e0e8bb',1.375,.898,3.948,.396,(.399,-.163,.337))
    cloud('Steam',(-8.571,26.339,z+3.298),(3.923,3.514,3.415),yellow,(.501,-.373,.214),.916)
    column=vapor_material('Drift','b7be84',.932,.556,3.91,.417,(-.387,.026,.226))
    cloud('Bank',(-4.414,29.338,z+2.237),(4.186,4.933,4.631),column,(-.782,-.951,.671),.782)
    m2=vapor_material('Kerbside','c5d8cb',.114,.147,4.731,.437,(.063,-.062,.104))
    cloud('Behind',(-6.221,30.284,z+1.922),(16.062,13.723,9.26),m2,(-.74,-1.26,.34),.944)

def search():
    from sweep import night_watch
    night_watch()

def clarifier(p,r=7.5,yaw=0):
    o=empty('Circular settling tank',p,rot=(0,0,yaw))
    wall=aged('Concrete basin','b5afa7','605e59',(.66,.61,.2),scale=3.17)
    metal=masonry('Deck structure','535e60',.37,.496,.47,23)
    handrail=mat('Handrails','c6c7bb',.431,.37)
    water=masonry('Water','778c95',.213,.38,.634,16,.0041)
    cyl('Foundation',(0,0,1.121),r,2.242,wall,o,n=112,bev=.063)
    cyl('Liquid surface',(0,0,2.289),r-.19,.112,water,o,n=128)
    lathe('Dike',[(2.148,r),(2.593,r),(2.636,r-.036),(2.636,r-.233),(2.281,r-.233)],wall,o,n=128,caps=False)
    cyl('Axis',(0,0,2.537),.586,.648,metal,o,n=24,bev=.046)
    box('Drive',(0,0,2.959),(.668,.859,.709),handrail,o,.051)
    b=Batch('Access catwalk',o)
    for k in (-1,1):
        b.b((k*r*.5,0,2.658),(r,.783,.132),metal)
        for s in [-1,1]:
            b.pipe((0,.383*s,3.42),(r*k,.383*s,3.42),.031,handrail)
            b.pipe((0,.383*s,3.022),(r*k,.383*s,3.022),.018,handrail)
            for x in np.linspace(.041,r-.035,8):
                b.pipe((k*x,.383*s,2.633),(k*x,.383*s,3.452),.024,handrail)
    for a in angles(26):
        b.pipe((r*cos(a),r*sin(a),.053),(r*cos(a),r*sin(a),2.596),.043,metal)
    b.done()
    return o

def treatment(g=-8.71):
    town(g,seed=45,radius=6,lights=.034,lanes=False,cutout=lambda x,y:abs(x)<40 and -8<y<93,waterworks=True)
    rng=random.Random(156)
    roofs=[house(i,rng,i>5,lit=.006) for i in range(16)]
    blocks=[apartments(i,rng,lit=.005,low=i>2) for i in range(7)]
    for j in range(21):
        y=84+j*4.873
        for k in range(-8,9):
            x=5.161*k+.748+1.771*sin(3.06*j)+rng.uniform(-.21,.21)
            p=(x,y+rng.uniform(-.481,.519),g+.29+.187*j+.38*cos(x*.31))
            if rng.random()<.146:
                place(rng.choice(blocks),p,rng.choice([0,180]),(.355,.403,rng.uniform(.197,.317)))
            else:
                proto=rng.choice(roofs[:6] if j<3 else roofs[6:])
                place(proto,p,rng.choice([0,90,180,270])+rng.choice([0,-1,1]),
                    (rng.uniform(.429,.534),rng.uniform(.419,.502),rng.uniform(.419,.648)+.052*sin(y*.33)))
    remove_proto(roofs+blocks)
    b=Batch('Yard')
    concrete=aged('Grey concrete','ced1cd','787368',(.62,1,.15),scale=4.4)
    steel=masonry('Galvanised iron','747c7d',.51,.413,.412,7)
    glass=mat('Blue window','30475a',.26,.316)
    b.b((0,47,g+.047),(65,75,.108),concrete)
    for x in (-19.433,-.453,17.71):
        b.b((x,43.713,g+.11),(2.319,68,.026),'595b5b')
    for x,y,r,angle in [(.176,38.58,6.002,-22),(-12.426,44.426,8.792,-4),(15.577,42.65,7.329,31),
                  (-7.003,53.123,6.128,8),(7.783,57.23,7.332,-6),(-4.431,20.62,5.109,17)]:
        clarifier((x,y,g+.1),r,angle)
    for x in [-24.133,21.763]:
        for j in range(4):
            y=31+j*7.96
            b.b((x,y,g+1.021),(7.68,7.32,2.057),concrete)
            b.b((x,y,g+2.077),(6.98,6.869,.105),'38464f')
    for x,y,h,w,d in [(-.961,76.621,9.309,3.126,6.911),(10.427,70.147,3.311,12.9,8.791),
                     (-11.311,73.174,2.866,15.65,8.491),(18.541,17.727,4.921,8.787,14.07)]:
        z=g+.11
        b.b((x,y,z+h*.5),(w,d,h),concrete)
        b.b((x,y,z+h),(w+.297,d+.23,.243),steel)
        for i in range(round(w/1.774)):
            x1=x-w/2+.741+1.548*i
            b.b((x1,y-d/2,z+h-.691),(1.093,.106,.573),glass)
            b.b((x1+.73,y-d/2,z+h/2),(.122,.326,h),concrete)
        for i in range(round(h/2.71)):
            b.b((x,y-d/2,z+2.416*i+.651),(w,.079,.038),steel)
        for s in (-1,1):
            b.pipe((x+s*(w*.5-.11),y-d/2-.259,z),(x+s*(w*.5-.11),y-d/2-.259,z+h+.187),.089,steel)
        b.b((x-.4,y-.22,z+h+.362),(.951,1.13,.776),steel)
        b.pipe((x+.674,y+.421,z+h),(x+.674,y+.421,z+h+1.431),.041,steel)
    # Narrow service ladder, fall protection hoop, concrete ribs and antenna.
    for x in [-2.823,-2.151]:
        b.pipe((x,72.514,g+.32),(x,72.514,1.504),.041,steel)
    for i in range(30):
        h=g+.37+i*.344
        b.pipe((-2.823,72.514,h),(-2.151,72.514,h),.031,steel)
    for i in range(5):
        b.b((-2.51,72.814,g+1.436+i*1.754),(.235,.449,.112),steel)
        b.b((-.71,73.143,g+1.32+i*1.826),(3.512,.243,.103),concrete)
    b.pipe((.721,74.32,.667),(.721,74.32,2.678),.014,steel)
    for h in [1.466,2.134,2.423]:
        b.pipe((.531,74.32,h),(.916,74.32,h),.018,steel)
    for j in range(6):
        x=-1.259+.458*j
        b.b((x,73.096,.266),(.319,.156,.471),glass)
        b.b((x,73.096,-.022),(.453,.271,.069),steel)
    for y in [68.918,69.179,69.553]:
        b.pipe((-13.61,y,g+3.263),(8,y,g+3.263),.103,steel,12)
    for i in range(9):
        xx=-13.643+2.696*i
        b.b((xx,69.221,g+1.737),(.174,1.176,3.427),steel)
    stack=(-2.461,71.861,1.851)
    x,y,z=stack
    b.pipe((x,y,g+.157),stack,.214,steel,26)
    for k in range(9):
        h=z-.128-1.071*k
        b.pipe((x,y,h),(x,y,h+.116),.284,'555b5e',22)
        b.pipe((x,y-.218,h),(x,y-.218,h+.108),.069,steel)
    for j in range(5):
        a=-16.31+j*7.913
        b.pipe((a,62.3,g+2.084),(a,68,g+2.084),.211,steel)
    b.pipe((-16.31,64.17,g+2.087),(16.674,64.17,g+2.087),.446,steel)
    b.pipe((-16.31,64.99,g+2.624),(16.674,64.99,g+2.624),.127,steel)
    for i in range(4):
        z=g+2.338+i*.435
        x1=-22.61
        b.pipe((x1,62.91,z),(x1,32.717,z),.173,steel,12)
        b.pipe((x1,58.791,z),(-5.864,58.791,z),.141,steel)
        b.pipe((x1+2,58.791,z-.043),(-3.814,58.791,z-.043),.052,steel)
        for j in range(7):
            x2=x1+.992+j*2.718
            b.pipe((x2,58.791,z),(x2+.145,58.791,z),.189,steel,12)
            if i==3:b.b((x2,58.791,g+1.953),(.157,1.098,3.822),concrete)
    for j in range(3):
        ox=-19.361+5.473*j
        oy=78.249
        b.b((ox,oy,g+1.614),(4.963,4.183,3.219),concrete)
        b.b((ox,oy,g+3.241),(5.207,4.427,.18),steel)
        for l in range(4):
            b.b((ox-1.897+l*1.247,oy-2.117,g+2.363),(1.023,.084,.984),glass)
            b.b((ox-1.897+l*1.247,oy-2.168,g+2.363),(.063,.059,.993),steel)
        for h in [.11,.86,1.582]:
            b.b((ox,oy-2.153,g+h),(5.067,.131,.093),steel)
        b.b((ox-1.246,oy,g+3.737),(1.135,.914,.921),steel)
    b.done()
    return stack

def source():
    from lookout import overlook_stack
    overlook_stack()
