"""Rooftop sets. The first parapet is 1.08 m above the landing roof."""
from town import *
START=1.08
FAR=6.50
EDGE=4.60
XEND=-4.6
TRACK=-1.11
TANK=(-3.32,1.998)
DWAY=(10.36,-.43,START)
def facade(x,y,w,d,h,variant=False,gnd=GROUND):
    m=aged('Panel • pale' if variant else 'Panel • concrete','98999a' if variant else '8e8486','464447',scale=2.48)
    trim=asmat('747476');joint='353537';light='c5c5c0'
    z=gnd+(h-gnd)/2
    box('Structure',(x,y,z-.046),(w,d,h-gnd-.088),m,bev=.028)
    b=Batch('Facade details')
    panes=glass()
    for s in [-1,1]:
        yy=y+s*(d/2+.021)
        xx=x+s*(w/2+.021)
        for j in range(1,5):
            zh=h-j*2.82+.93
            b.b((x,yy,zh-1.46),(w,.032,.011 if Set.shot in (1,2,3) else .029),'696765' if Set.shot in (1,2,3) else joint)
            b.b((xx,y,zh-1.46),(.041,d,.029),joint)
            for i in range(-1,2):
                a=x+i*w*.308
                if not variant or i==1:
                    b.b((a,yy,zh),(1.53,.078,1.48),joint)
                    b.b((a,yy+s*.043,zh),(1.41,.037,1.32),panes[(i+j*3)%len(panes)])
                    b.b((a,yy+s*.073,zh),(.044,.055,1.32),trim)
                    b.b((a,yy+s*.091,zh-.741),(1.67,.223,.105),trim)
                b.b((xx,y+i*d*.278,zh),(.095,1.84,1.48),joint)
                b.b((xx+s*.05,y+i*d*.278,zh),(.045,1.71,1.30),panes[(i+j)%len(panes)])
                b.b((xx+s*.079,y+i*d*.278,zh),(.042,.053,1.34),trim)
                b.b((xx+s*.08,y+i*d*.278,zh-.722),(.145,1.882,.089),trim)
        for k in np.linspace(x-w/2+.06,x+w/2-.06,6 if variant else 56):
            b.b((k,yy,z),(.012,.028,h-gnd),trim)
        for i in (0,.29):
            xx=x+(-.313 if variant else .381)*w+i
            b.pipe((xx,yy+s*.141,gnd),(xx,yy+s*.141,h-.243),.061 if i==0 else .044,'949595')
            for zh in np.arange(gnd,h,1.49):b.b((xx,yy+s*.084,zh),(.147,.144,.048),joint)
            b.b((xx,yy+s*.126,h-.24),(.232,.251,.29),trim)
    b.done(.005)
    if Set.shot in (1,2,3):
        b=Batch('Service entry • openings')
        u=y-d*.5-.083
        by=x+.025
        for j in range(1,5):
            zz=h-j*2.82+.931
            b.b((by,u,zz),(1.617,.158,1.47),'413e42')
            b.b((by,u-.068,zz),(1.507,.081,1.361),panes[(j*3)%len(panes)])
            b.b((by,u-.133,zz),(.052,.054,1.39),'3d4148')
            b.b((by,u-.115,zz-.693),(1.722,.277,.109),trim)
            b.b((x-1.23,u-.057,zz+.436),(.148,.132,.127),'aaabac')
        b.b((x,y-d/2-.22,gnd+.053),(w+.019,.539,.103),'72695c')
        b.b((x,y-d/2-.502,gnd+.019),(w+.082,.071,.062),'383536')
        for i in range(13):
            xx=x-w/2+.28+i*.681
            b.b((xx,y-d/2-.56,gnd+.021),(.594,.16,.024),'584f48')
        for j in range(3):
            xx=x-w*.461+.268*j
            b.b((xx,y-d/2-.217,gnd+.362),(.092,.146,.737),'716656')
        b.done(.009)
        if not variant:
            b=Batch('Sash • A')
            for j in [1,2,3,4]:
                z1=h-j*2.82+.941
                b.b((x-.3,u-.128,z1),(.194,.052,1.313),'555b64')
                b.b((x+.476,u-.128,z1),(.366,.052,1.313),'585d63')
                b.b((x+.159,u-.152,z1),(.041,.043,1.372),'737471')
            b.done(.003)
        if variant:
            b=Batch('Trench grating • back street')
            for i in range(3):
                u=x-w/2-.367-i*.12
                b.b((u,y-d*.5+1.91,gnd+.064),(.14,4.36,.071),'5a5354')
            for i in range(6):
                yy=y-d*.5+.48+i*.862
                b.b((x-w*.5-.926,yy,gnd+.052),(.521,.44,.092),'3b3936')
                for off in range(5):
                    b.b((x-w*.5-.926,yy-.132+off*.063,gnd+.104),(.406,.027,.019),'716b61')
            b.done(.008)
            point('Warm gap',(x-w/2-.572,y-d/2+.211,gnd+.839),'ffbd57',47,.331)
            area('Bounced • alley',(x-w/2-.56,y-d*.5+1.815,gnd+2.456),(x-w/2-.812,y-d*.5+.378,gnd-.41),'ffb24a',109,1.21)
    xx=x-w*.338;yy=y-d*.5-.2
    b=Batch('Utility cabinet')
    b.b((xx+.76,yy,gnd+.692),(.82,.401,1.17),light)
    b.b((xx+.76,yy-.219,gnd+.692),(.7,.044,1.06),trim)
    b.b((xx,yy,gnd+2.83),(.316,.405,.172),mat('Step light','ffc066',glow=6))
    b.done(.016)
    area('Service entrance',(xx,yy-.37,gnd+2.76),(xx+.15,yy-.45,gnd),'ffb24c',155 if Set.shot in (1,2,3) else 172,1.26)
def roofing(x,y,w,d,z,bright=False):
    c='c4c3bd' if bright else '434b54'
    if Set.shot in (1,2,3):c='a2abc1' if bright else '606b7b'
    coat=aged('Cold membrane' if not bright else 'Worn white concrete',c,'363335' if bright else '131a21',(2.3,.81,1),.88 if bright else .825,1.4)
    if Set.shot in (1,2,3):
        if bright:coat=aged('Faded white','929fb4','3c424a',(.79,4.15,1.),.864,1.274)
        else:coat=masonry('Cold membrane • sealed',c,.813,.017,.33,88,.0021)
    box('Flat roof • slope',(x,y,z-.086),(w,d,.172),coat,bev=.004)
    b=Batch('Felt seams')
    m=asmat('8b8781' if bright else '2a3037')
    if Set.shot in (1,2,3) and not bright:m=asmat('444c5c')
    for i in range(1,9):
        b.b((x-w/2+i*w/9,y,z+.0005),(.011,d-.091,.0015),m)
    for j in range(1,6):
        b.b((x,y-d/2+j*d/6,z+.0008),(w-.066,.011,.0018),m)
    b.done()
    if bright:
        m=aged('Safety stripe','f5b139','73582c',(4,1,1),.68,3.5)
        box('Yellow line',(x-w/2+.615,y,z+.0026),(.176,d-.3,.0025),m)
    # scattered repair marks and paint wear in the membrane
    b=Batch('Surface wear')
    rng=random.Random(92+int(bright))
    if Set.shot in (1,2,3) and not bright:
        for i in range(96):
            j=rng.randrange(1,6)
            b.b((x+rng.uniform(-w*.44,w*.44),y-d/2+j*d/6+rng.gauss(0,.031),z+.0022),(rng.uniform(.01,.081),rng.uniform(.131,.397),.0017),rng.choice(['444b54','515969','626975']))
        b.done()
        return
    cl=['8c8985','76706f','bbb8ad'] if bright else ['313641','303740','494e56']
    if bright and Set.shot in (1,2,3):
        for j in range(159):
            xx,yy=x-w/2+rng.choice([.437,.94,1.66,2.866])+rng.gauss(0,.132),rng.uniform(-3.63,3.59)
            b.b((xx,yy,z+.0043),(rng.uniform(.026,.316),rng.uniform(.006,.041),.001),rng.choice(['424149','434a52','4c525d','585763']),(0,0,rng.gauss(0,2)))
    for j in range(69 if bright else 27):
        a=x+rng.uniform(-w*.45,w*.45);p=y+rng.uniform(-d*.46,d*.46)
        for i in range(rng.randint(2,8)):
            k=rng.uniform(.008,.056)
            b.b((a+rng.gauss(0,.054),p+rng.gauss(0,.079),z+.0029),(k,rng.uniform(.2,3)*k,.0014),rng.choice(cl),(0,0,rng.gauss(0,13)))
    b.done()
def parapet(a,b,z,h=.29,m=None,cap=None):
    m=m or aged('Parapet stucco','949391','4b4845',scale=4.8)
    cap=cap or masonry('Parapet trim','b6bbc1',.35,.31,.26,32,.0003)
    p=V((a[0],a[1],z));q=V((b[0],b[1],z));v=q-p;mid=(p+q)/2
    d=v.length+.018
    angle=degrees(atan2(v.y,v.x))
    box('Roof wall',mid+V((0,0,h/2-.017)),(d,.169,h+.034),m,bev=.007,rot=(0,0,angle))
    if Set.shot==24:
        box('Slab top',mid+V((0,0,h-.017)),(d+.024,.438,.128),cap,bev=.007,rot=(0,0,angle))
        box('Slab • drip course',mid+V((0,0,h-.087)),(d+.012,.224,.018),'4a4e52',bev=.004,rot=(0,0,angle))
        return
    box('Ledge cap',mid+V((0,0,h-.011)),(d+.024,.204,.062),cap,bev=.009,rot=(0,0,angle))
    box('Flashing',mid+V((0,0,.03)),(d,.185,.064),'535659',bev=.004,rot=(0,0,angle))
    for i in range(1,max(round(d/.953),1)):
        pt=p.lerp(q,i/round(d/.953))
        box('Standing cap seam',pt+V((0,0,h-.011)),(.014,.209,.065),'6a6c73',bev=.001,rot=(0,0,angle))

def ac(p,yaw=0,fine=True):
    o=empty('Condenser',p,rot=(0,0,yaw))
    m=masonry('Baked white enamel','d3d2c9',.44,.13,.22,81,.00046)
    slat=asmat('aeafb1');shade=asmat('303744');dark=asmat('141c23')
    box('AC',(0,0,.45),(.932,.338,.68),m,o,.026)
    box('Cover',(0,0,.783),(.945,.355,.038),m,o,.012)
    b=Batch('Condenser grille',o)
    if fine:
        for x in [-.333,.333]:
            b.b((x,0,.051),(.132,.43,.101),slat)
            b.b((x,0,.113),(.066,.41,.027),shade)
        b.b((.292,-.174,.441),(.006,.026,.608),slat)
        b.b((.354,-.183,.701),(.115,.01,.038),'2f5a80')
        b.b((.359,-.189,.701),(.073,.011,.011),'afceda')
        for s in (-1,1):
            for i in range(14):
                b.b((s*.469,0,.277+i*.028),(.01,.228,.011),slat)
    else:b.b((0,0,.062),(.55,.38,.124),slat)
    r=.273
    c=V((-.086,-.179,.454))
    cyl('Heat exchanger',c,r,.033,dark,o,48,(90,0,0))
    for i in range(6):
        a=i*pi/3
        ball('Fan',c+V((.14*cos(a),-.021,.14*sin(a))),(.117,.008,.049),shade,o,(0,14-degrees(a),0),n=12,k=7)
    cyl('Motor',c+V((0,-.037,0)),.065,.031,slat,o,24,(90,0,0))
    for i in range(1,13 if fine else 8):
        hoop('Fan guard',c+V((0,-.051,0)),r*i/(12 if fine else 7),.003 if i<12 else .007,slat,o,(90,0,0),32)
    for a in angles(10):
        b.pipe(c+V((0,-.053,0)),c+V((r*cos(a),-.053,r*sin(a))),.004,m,5)
    b.done(.001)
    for z in (.251,.389):
        line('Line set',[(.447,.044,z),(.516,.044,z),(.548,.12,.149),(.538,.224,.035),(.409,.372,.027)],.019,'bcb6a0',o)
    return o

def cistern(p,old=False):
    o=empty('Elevated cistern',p)
    red=aged('Rusty tank' if old else 'Vermilion tank','813724' if old else 'b54836','4b251a',rough=.51,scale=5)
    m=masonry('Tank stand','513535',.56,.54,grain=.52)
    band=asmat('7a3729');chrome=masonry('Ladder','a48a75',.45,.56,.62,13)
    box('Steel tank',(0,0,1.28),(1.32,1.19,1.19),red,o,.156)
    for z in (.83,1.57):
        box('Belt',(0,0,z),(1.351,1.212,.057),band,o,.025)
    cyl('Cap',(-.18,0,1.895),.235,.103,red,o,32,bev=.013)
    cyl('Cap rim',(-.18,0,1.942),.251,.04,band,o,32,bev=.01)
    b=Batch('Steel frame',o)
    b.b((0,0,.694),(1.342,1.193,.049),m)
    for s in [-1,1]:
        for r in [-1,1]:
            b.b((s*.592,.519*r,.351),(.062,.066,.702),m)
            b.b((s*.592,.519*r,.056),(.216,.216,.112),'938981')
        b.pipe((s*.6,-.53,.068),(-s*.6,-.53,.694),.023,m)
        b.pipe((s*.6,.53,.068),(s*.6,-.53,.694),.023,m)
        b.pipe((.264+.169*s,-.708,.144),(.264+.169*s,-.708,1.922),.021,chrome)
        b.pipe((.264+.169*s,-.708,1.922),(.264+.169*s,-.312,1.922),.021,chrome)
    for j in range(8):b.pipe((.1,-.714,.224+j*.222),(.432,-.714,.224+j*.222),.013,chrome)
    b.done(.002)
    line('Feed line',[(-.88,-.36,.015),(-.88,.28,.032),(-.88,.36,.175),(-.88,.36,1.64),(-.88,.30,1.742),(-.58,.27,1.748)],.037,m,o)
    return o
def exit_stair(pos=DWAY,yaw=-90):
    root=empty('Stairwell',pos,rot=(0,0,yaw))
    m=aged('Stairwell plaster','918e8b','494845',(1,1,.21),.8,3.8)
    steel=aged('Exit • blue steel','636d77','393d3f',rough=.57,scale=8.9)
    trim=mat('Exit trim','414949',.41,.58)
    stone=asmat('626366')
    for s in [-1,1]:
        box('Door surround',(s*.974,.13,1.32),(.838,.31,2.64),m,root,.014)
        box('Side wall',(s*1.273,1.14,1.32),(.24,2.21,2.64),m,root,.014)
        box('Jamb',(s*.561,-.039,1.06),(.075,.1,2.17),trim,root,.005)
    box('Overdoor',(0,.133,2.39),(1.27,.316,.5),m,root,.007)
    box('Lintel',(0,-.037,2.136),(1.19,.104,.076),trim,root,.006)
    box('Stairwell • back wall',(0,2.13,1.316),(2.69,.26,2.64),m,root)
    box('Stairwell • roof',(0,1.044,2.683),(3,2.632,.212),stone,root,.015)
    box('Drip cap',(0,1.074,2.792),(3.066,2.694,.097),'b4b2b0',root,.011)
    hinge=empty('Hinge',(-.533,-.093,0),root)
    box('Escape door',(.533,-.017,1.061),(1.072,.073,2.118),steel,hinge,.008)
    for r in [-1,1]:
        box('Panic bar',(.96,r*.057,1.026),(.09,.061,.192),trim,hinge,.008)
        tube('Door handle',(.976,r*.11,1.023),(.792,r*.11,1.023),.024,'9c998b',hinge,12,.002)
        box('Closer',(.16,r*.05,2.024),(.268,.158,.080),trim,hinge,.009)
    box('Bulkhead mount',(0,-.057,2.38),(.267,.113,.145),trim,root,.026)
    ball('Caged bulb',(0,-.143,2.376),(.102,.063,.068),mat('Exit lamp','ffb854',glow=9),root)
    point('Overhead glow',(0,-.276,2.363),'ffae46',24,.13,parent=root)
    point('Stairwell • tungsten',(0,.944,1.983),'ffb057',139,.25,parent=root)
    box('Window light',(.72,1.422,1.911),(.22,.49,.127),mat('Exit lamp','ffb854',glow=9),root,.023)
    return hinge

def roofs(two=True,door=False,extra=True,city=True,pov=False,reverse=False,level=START):
    with group('A • landing roof'):
        facade(0,.0,9.2,8.4,0)
        roofing(0,0,9.2,8.4,0)
        for s in [-1,1]:parapet((XEND,s*4.106),(EDGE,s*4.106),0,.221)
        parapet((XEND+.083,-4.2),(XEND+.083,4.2),0,.226)
        parapet((EDGE-.083,-4.2),(EDGE-.083,4.2),0,1.02 if reverse else .166)
        if pov:
            tank=cistern((-3.57,1.631,0));tank.scale=(.698,)*3
            for x in [-2.383,-1.251,-.119]:ac((x,2.164,0))
        else:
            cistern((-3.602,3.339,0) if Set.shot in (9,10) else (-3.96,.763,0) if Set.shot==7 else (*TANK,0))
            if Set.shot==7:
                for x in [-2.653,-1.563,-.463]:ac((x,3.68,0),26)
            else:
                for x in [-1.82,-.603,.62]:ac((x+(.584 if Set.shot==1 else 0),3.68,0))
    if reverse:
        facade(FAR+4.63,0,9.26,8.4,.831,True)
        roofing(FAR+4.63,0,9.26,8.4,.831,True)
        parapet((FAR+.074,-4.2),(FAR+.074,4.2),.831,.132)
        if Set.shot==4:
            from horizon import flats
            o=flats(23,random.Random(801),True)
            o.location=(45.3,-14.76,GROUND);o.scale=(.773,.67,.754);o.rotation_euler.z=R(-103.)
            for j in range(7):
                box('Hall windows',(42.456,-13.017,-6.566+j*1.443),(.151,.14,.238),mat('Late windows','ffb349',glow=7))
                box('Hall windows',(42.435,-15.116,-6.566+j*1.443),(.148,.165,.228),mat('Lamp • cream','ffd487',glow=4.7))
            box('Lift house',(44.93,-14.93,2.916),(1.252,.926,1.733),'6d6971')
            antenna=Batch('TV aerial')
            antenna.pipe((44.89,-14.92,3.212),(44.89,-14.92,4.692),.052,'353740')
            antenna.done()
            line('Power cable',[(4.38,-.4,.317),(4.29,-.396,.056),(4.02,-.259,.026),(3.78,-.283,.026)],.01,'0a0f1a')
        else:
            o=apartments(88,random.Random(104),.35);o.location=(23.4,-4.42,GROUND);o.scale=(.76,.56,16.5/max(1,max(v.co.z for v in o.data.vertices)))
            for j in range(6):
                box('Hall windows',(16.61,-3.093,-5.742+1.635*j),(.098,.362,.505),mat('Late windows','ffbe66',glow=8))
    if two:
        with group('B • upper roof'):
            facade(FAR+4.63,0,9.26,8.4,level,True)
            roofing(FAR+4.63,0,9.26,8.4,level,True)
            for s in [-1,1]:parapet((FAR,s*4.119),(FAR+9.26,s*4.119),level,.22)
            parapet((FAR+.074,-4.2),(FAR+.074,4.2),level,.164)
            parapet((FAR+9.18,-4.2),(FAR+9.18,4.2),level,.18)
    if extra:
        with group('C • neighbouring roof'):
            facade(-10.53,-2.414,8.2,7.6,-.58)
            roofing(-10.53,-2.414,8.2,7.6,-.58)
            parapet((-6.5,-6.216),(-6.5,1.38),-.58,.169)
            parapet((-14.56,1.294),(-6.48,1.294),-.58,.163)
            for y in [-3.2,-2.05,-.9]:ac((-13.83,y,-.58),90,False)
    if city:town()
    if door:
        with group('B • light over the exit'):return exit_stair((DWAY[0],DWAY[1],level))
def evening(sunvec=(-.131,1,.029),power=3.012,gold=False):
    if Set.shot in (1,2,3):
        dome('neighbourhood',(.089,1,.036) if Set.shot==1 else (-.942,.36,.061))
        sun((-.0686,1,.516) if Set.shot==1 else (-1,.298,.532),'d8e1fb',3.557,6.58)
        sun((-.51,-.68,.279) if Set.shot==1 else (.632,-.427,.266),'ffe8db',.812,21)
        sun((.728,-.113,.323),'c6e4ff',.737,23.1)
        aerial('757689',27.464,269.5,.512)
        return
    dome('gold' if gold else 'dusk',sunvec)
    sun((-.467,1,.532),'ffe0b3' if not gold else 'ffab6a',power,6.6)
    sun((.7,-.2,.64),'c2daff',1.07,26)
    aerial('8a91a4' if not gold else '93858b',11.2,183,.53)
