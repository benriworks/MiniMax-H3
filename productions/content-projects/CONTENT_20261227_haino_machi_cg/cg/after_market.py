"""C15 | The next block. The camera stays still after the drain shot."""
from arcade import *
from fog_material import advection
F=918.0
P=V((0,-7.45,1.852))
B=Q((-1.312,0,.16))
def floor_at(x,y,z):
    u=B@V(((x-202.5)/F,1,(360-y)/F))
    return P+u*((z-P.z)/u.z)

def arcade_shell():
    r=random.Random(857)
    b=Batch('After closing • architecture')
    girder=aged('Shaded steel','666a6b','342b21',(.956,.233,.441),.64,4.23)
    streaks=aged('Piers • damp','7d766e','413225',(1,1,.191),.711,5.117)
    wall=aged('Concrete walls','585758','221c13',(1,.55,.251),.731,5.18)
    galv=aged('Galvanised','545354','312419',(.9,1,.19),.591,5.4)
    roll=aged('Shutter • slats','6a6766','524234',(1,1,.169),.55,5.331)
    wheel=mat('Steel • track','25272a',.441,.595,grain=.343,scale=39,bump=.002)
    louver=mat('Eaves','717477',.49,.28,grain=.63,scale=36,bump=.0026)
    roof=mat('Canopy • old polycarbonate','777b83',.454,.101,glow=.068,grain=.337,scale=14.218,bump=.0032)
    rim=mat('Daylight in gaps','dce7ee',.56,glow=1.813)
    glass1=mat('Cobalt window','1a252e',.24,.35)
    # Rolled canopy with a longitudinal ridge. Leave slivers of sky between the louvres.
    def vertex(x,y):return (x,y,6.923-.31*(x/1.177)**2)
    for j in range(541):
        y=-5.35+j*.114
        for k in range(-5,5):
            x=k*.213
            corners=[vertex(x,y),vertex(x+.213,y),vertex(x+.213,y+.1126),vertex(x,y+.1126)]
            b.geo(corners,[(3,2,1,0)],roof if j%7 else louver)
            if j%20==0:b.pipe(vertex(x,y),vertex(x+.213,y),.037,girder)
            if j%2==0:b.pipe(vertex(x,y+.113),vertex(x+.213,y+.113),.0091,wheel)
    b.pipe((0,-5.38,6.921),(0,56.31,6.921),.016,wheel)
    b.b((0,23,7.02),(2.247,65,.071),rim)
    for s in (-1,1):
        b.b((1.141*s,23,6.742),(.286,65,.461),girder)
        b.b((1.141*s,23,6.52),(.357,65,.057),wheel)
        b.pipe((s*1.347,-5,6.561),(s*1.347,55,6.561),.094,galv,16)
        b.b((s*1.939,23,6.835),(1.066,65,.212),wall)
        for j in range(-5,61):
            for dx in (1.438,2.103,2.517):b.b((s*dx,j,6.731),(.011,1,.029),girder)
            b.b((s*1.921,j,6.716),(1.095,.023,.027),girder)
            if j%3==0:
                b.pipe((1.875*s,j+.344,6.724),(1.875*s,j+.344,6.71),.124,wheel,14)
                b.pipe((1.875*s,j+.344,6.721),(1.875*s,j+.344,6.707),.092,louver,14)
        for j in range(-2,12):
            yy=6.53+j*4.761
            x=2.287*s
            b.b((x,yy,3.357),(.247,.321,6.714),streaks)
            b.b((x,yy,.51),(.27,.338,1.033),galv)
            for z in (.776,2.712,5.062):b.b((x,yy,z),(.268,.339,.033),'673b2c')
            b.b((x,yy,6.559),(.286,.429,.193),girder)
            b.pipe((x+s*.171,yy,.06),(x+s*.171,yy,6.562),.048,'483e34')
            for z in [1.478,2.896,4.368,6.123]:
                b.pipe((x+s*.171,yy,z),(x+s*.171,yy,z+.046),.053,'252322')
            d=2.868 if s<0 else 3.363
            a=d*s
            # The right row is broken by a side alley. Openings admit cool daylight.
            if s<0 or j%4!=1:
                b.b((a+s*.432,yy+2.381,4.106),(.888,4.74,8.26),wall if s<0 else streaks)
                b.b((a,yy+2.383,1.469),(.16,4.399,2.97),roll)
                b.b((a-.046*s,yy+2.366,3.061),(.391,4.416,.289),girder)
                for i in range(53):
                    z=.062+i*.054
                    b.b((a-.087*s,yy+2.379,z),(.016,4.325,.015),wheel)
                    b.b((a-.098*s,yy+2.379,z+.015),(.032,4.327,.015),roll)
                for dy in (.219,2.37,4.586):
                    b.b((a-.086*s,yy+dy,1.503),(.12,.112,3.002),girder)
                for i in range(5):
                    ry=yy+.496+.862*i
                    b.b((a-.074*s,ry,5.648),(.143,.86,1.907),wheel)
                    b.b((a-.147*s,ry,5.629),(.022,.803,1.765),glass1)
                    b.b((a-.167*s,ry,5.339),(.039,.828,.055),girder)
                for z in (4.664,6.637):b.b((a-.092*s,yy+2.375,z),(.194,4.679,.183),girder)
                if j%2==0:
                    b.b((a-.049*s,yy+2.369,3.857),(.18,4.146,.713),r.choice([streaks,galv,'605950','483d38']))
                    for k in range(7):
                        b.pipe((a-.141*s,yy+.546+k*.616,4.039),(a-.145*s,yy+.546+k*.616,4.039),.019,wheel)
            if s>0 and j%4==1:
                b.b((6.78,yy+2.387,3.819),(.632,4.84,7.651),galv)
                b.b((4.41,yy+2.382,.092),(3.788,4.79,.186),wall)
                area('Diffuse from alley',(4.17,yy+2.32,4.913),(0,yy-1.16,.99),'d3e2ef',592,3.123)
            for off in (0,.164):
                b.pipe((a-.131*s,yy+off,.02),(a-.131*s,yy+off,6.852),.037,wheel)
            if j%3!=2:
                b.b((a-.191*s,yy+.353,1.921),(.317,.474,.711),girder)
                b.b((a-.353*s,yy+.35,2.013),(.046,.34,.371),wheel)
                b.b((a-.383*s,yy+.352,1.974),(.037,.21,.184),glass1)
                b.pipe((a-.201*s,yy+.325,.047),(a-.201*s,yy+.325,2.314),.036,girder)
            if j%3==1:
                b.b((2.652*s,yy,3.554),(.211,.374,7.107),streaks)
                b.b((2.657*s,yy-.282,2.471),(.469,.211,.338),wheel)
                for dx in [-.139,0,.139]:b.b((2.657*s+dx,yy-.396,2.474),(.095,.054,.239),galv)
            if j%2==1:
                b.pipe((x,yy,5.428),(a,yy+.41,5.895),.022,'201e1b')
                line('Cable',[(x,yy,4.716),(x-.078*s,yy+1.75,4.402),(a,yy+3.989,4.653)],.009,'292323')
    # Storefront at the end of the block prevents a clipped white rectangle.
    b.b((0,46.367,3.61),(12,1.876,7.51),wall)
    for k in range(-2,3):
        b.b((k*1.661,45.424,1.826),(1.551,.176,3.66),glass1)
        b.b((k*1.661,45.481,2.918),(1.591,.37,.208),girder)
        b.b((k*1.661,45.412,1.12),(1.571,.223,1.161),galv)
    b.b((0,45,4.371),(9.763,1.473,.579),streaks)
    b.b((0,44,.551),(.921,1.361,1.111),galv)
    b.b((0,42.,4.232),(4.818,6.321,.279),girder)
    for i in range(4):
        b.b((-.46+i*.358,35.+i*.532,2.536),(.234,.121,.273),rim if i==3 else '827569')
    for x in np.linspace(-2.46,2.46,9):
        b.b((x,42.543,2.36),(.061,.113,4.737),wheel)
        b.b((x,42.543,.68),(.487,.711,1.36),galv if x>0 else '44433c')
    for x in [-1.07,-.913,.91,1.04]:
        b.b((x,38.2,3.086),(.033,8.475,5.41),girder)
    for j in range(7):
        b.b((0,39.3+j*.61,3.871),(.71,.215,.186),'463b35')
    b.b((.953,35.44,1.864),(.344,.21,.304),glass1)
    b.b((1.476,12.411,3.74),(.078,1.186,2.977),streaks)
    b.done()
    tilefloor('Stones',-9,49,4.636,.363,False,True)
    for y,h in [(0,231),(6,241),(15,443),(25,284),(34,441),(42,426)]:
        area('Overcast canopy',(0,y,6.291),(.218,y-1.08,0),'ccd9ed',h,4.074)
    area('Side glow',(.196,6.489,3.566),(-2.628,5.881,2.816),'d2dbdd',111,3.928)
    area('Upper arcade',(1.016,3.414,2.681),(.47,5.732,5.914),'cfddf3',69,3.56)
    area('A white shaft by the columns',(2.794,5.561,6.254),(1.941,7.21,1.24),'e3ebf3',436,2.436)
    area('Cold exit',(.637,37.39,2.857),(0,44.233,1.834),'e5e9dd',383,3.135)


def oranges():
    c=floor_at(307,570,.234)
    pivot=empty('Basket',c,rot=(2.51,9.17,-18.571))
    m=mat('Cast polymer • brown','42403a',.517,.169,grain=.674,scale=111,bump=.002)
    web=mat('Basket ribs','4c5042',.526,.146)
    b=Batch('Basket shell',pivot)
    for s in [-1,1]:
        b.b((.27*s,0,-.013),(.021,.346,.367),m)
        # Recessed handles in the end panels.
        for z in [-.186,.186]:
            b.b((.27*s,0,z),(.027,.359,.026),m)
            b.b((0,.174*s,z),(.573,.028,.029),m)
            b.b((0,.135*s,z),(.574,.011,.012),web)
        for k in [-1,1]:
            b.b((.27*s,.174*k,0),(.037,.032,.389),m)
        for z in [-.144,-.09,.041,.089,.153]:
            b.b((.27*s,0,z),(.029,.329,.008),web)
        for i in range(-4,5):
            b.b((.274*s,.031*i,0),(.019,.006,.378),web)
        for k in range(-6,7):
            b.b((0,k*.025,.186*s),(.563,.009,.008),web)
        for j in range(-8,9):
            b.b((j*.03,0,.186*s),(.01,.341,.009),web)
    for i in range(-8,9):b.b((i*.03,.171,0),(.009,.01,.348),web)
    for j in range(-6,7):b.b((0,.171,j*.026),(.531,.011,.009),web)
    b.done(.0019)
    pivot.location.z=-min((pivot.rotation_euler.to_matrix()@V(p)).z for p in b.v)+.00082
    textures=[mat('Mandarin '+c,c,.377,.046,grain=.196,scale=216,bump=.00073,luster=.024)
              for c in ['e67c10','d77413','ea7610','df7823','ea790a']]
    # Track fruit centres in 405 x 720, project to the floor and integrate the
    # contact arc. Each piece stops independently. Do not key approximate spin.
    move=[((234,596),(190,601),63),((252,608),(176,659),69),
          ((280,605),(261,599),42),((294,605),(261,641),55),((299,624),(299,654),69),
          ((317,619),(315,650),60),((324,608),(332,637),68),((339,650),(390,691),54)]
    r=random.Random(9247)
    for i in range(19):
        radius=r.uniform(.0429,.0481)*(.91 if i>=len(move) else 1.)
        o=empty('Mandarin • rolling '+str(i))
        ball('Peel',(0,0,0),(radius,radius,radius*.967),textures[i%len(textures)],o,n=24,k=14)
        ball('Rosette',(0,0,radius*.946),(.0081,.0081,.0027),'5c5019',o,n=12,k=6)
        if i>=len(move):
            j=i-len(move)
            p=pivot.location+pivot.rotation_euler.to_matrix()@V((-.169+.105*(j%4)+.004*r.random() if j<8 else -.101+.09*(j-8),-.101+.104*(j//4) if j<8 else -.065,-.131 if j<8 else -.043))
            o.location=p;o.rotation_euler=deg((i*13,i*17,-11))
            continue
        start,end,dur=move[i]
        dest=floor_at(*end,radius+.00053)
        first=floor_at(*start,radius+.00053)
        axis=V((0,0,1)).cross(dest-first).normalized()
        q0=Q((r.uniform(-19,19),r.uniform(-37,37),i*23))
        for f in Set.frames(1):
            u=1-(1.-sat((f-1)/dur))**2.168
            p=first.lerp(dest,u)
            p.z+=abs(sin(.34*(f-1)))*.009*exp(-.17*(f-1))
            q=Quaternion(axis,u*(dest-first).length/radius)@q0
            put(o,f,p,q)

def coat(a,shade):
    j=texcloth('Padded coat '+shade,shade,.781,71)
    if not j.get('creased'):
        j['creased']=True
        t=j.node_tree;bs=next(v for v in t.nodes if v.type=='BSDF_PRINCIPLED')
        tc=next(v for v in t.nodes if v.type=='TEX_COORD')
        p=vectorop(t,'MULTIPLY',tc.outputs['Generated'],(1.66,1.66,4.71),(-1218,-276))
        mask=variation(t,p,3.746,3.857,.481,(-968,-333),.473)
        no=newnode(t,'ShaderNodeBump',(-593,-364))
        socket(no,'Distance',.0126);socket(no,'Strength',.692)
        t.links.new(mask,no.inputs['Height']);t.links.new(bs.inputs['Normal'].links[0].from_socket,no.inputs['Normal'])
        t.links.new(no.outputs[0],bs.inputs['Normal'])
    trim=texcloth('Piping • felt','212526',.66,87)
    hem=mat('Leather snaps','19191b',.419,.662)
    for o in a.body.children:
        if o.name.startswith(('Shirt','Knot','Tie','Lapels','Jacket • lower')):o.hide_render=o.hide_viewport=True
    for s in (-1,1):
        a.rig.objects['arm',s].material_slots[0].material=j
        a.rig.objects['leg',s].material_slots[0].material=texcloth('Slacks • charcoal','1a2023',.791,59)
    a.torso.material_slots[0].material=trim
    for o in a.body.children:
        if o.name.startswith(('Tail','Shirtfront','Fitted waist','Zip','Blazer','Tie','Knot')):o.hide_render=True
    def wrap(i,t,p):
        x,y,z=p
        fold=.0117*sin(t*7+z*34)+.0076*cos(t*6-z*43)+.0096*sin(t*5+z*91)*exp(-((z-.211)/.174)**2)
        p.y+=sin(t)*fold;p.x+=cos(t)*fold
        p.z+=.013*cos(t*6-z*28)+.012*sin(t*8+z*11)
        return p
    o=lathe('Jacket • folded collar',[(-.14,.198,.157),(-.124,.219,.166),(-.092,.218,.169),(-.029,.211,.169),
        (.004,.218,.16),(.048,.208,.157),(.107,.206,.15),(.129,.201,.154),(.162,.207,.164),(.198,.193,.144),
        (.224,.182,.152),(.293,.213,.162),(.35,.221,.15),(.412,.222,.161),(.467,.213,.122),
        (.492,.183,.117),(.504,.161,.096),(.533,.117,.088),(.553,.094,.087),(.569,.084,.073)],j,a.body,n=45,soft=2,fn=wrap)
    line('Lapel',[(.014,-.152,-.124),(.01,-.163,-.07),(.014,-.17,.076),(.007,-.162,.161),
            (.006,-.166,.31),(.012,-.165,.422),(0,-.125,.501)],.0096,trim,a.body)
    for h in [-.072,.045,.187,.321,.455]:
        ball('Snap',(.015,-.168,h),(.0071,.004,.0071),hem,a.body,n=12,k=9)
    for s in [-1,1]:
        line('Collar',[(.012*s,-.157,.362),(.079*s,-.161,.437),(.112*s,-.114,.509),
            (.121*s,-.021,.529),(.08*s,.086,.551)],.023,j,a.body,radii=[.167,.881,.917,.799,.787])
        line('Pocket',[(.187*s,-.076,.063),(.154*s,-.129,.102),(.112*s,-.127,.159)],.014,trim,a.body)
    return o

def down():
    a=Actor('runner',mud=False,fine=True)
    cfg=jget(SOURCE/'topple.json')
    assert abs(cfg['scale']-a.scale)<1.e-6
    coat(a,'47494b')
    base=V(cfg['base']);rot=Q((0,0,cfg['yaw']))
    def local(v):return rot.inverted()@(V(v)-base)/a.scale
    for f in Set.frames(1):
        row=cfg['keys'][f-1];hip=V(row[:3])
        body=Q(row[3:6]);head=Q(row[6:9]);g=row[9]
        kneel=ease(f,34,54);plunge=ease(f,94,111);release=ease(f,101,114)
        feet={};arms={}
        for s,i in ((-1,10),(1,19)):
            k=V(row[i+6:i+9])
            feet[s]=(V(row[i:i+3]),Q(row[i+3:i+6]),(s*.166,-1,-.387),k)
            shoulder=hip+body@V((s*.1925,0,.431))
            if s==-1:
                q=body@head@fingers_along((.594,.153,.826),(-.314,-.857,.293))
                p=hip+body@(V((-.002,-.021,.62))+head@V((-.018,-.145,-.013)))
                p-=q@V((.002,-.079,-.027))
                p=p.lerp(local((-1.148,-1.36,.083)),release)
                q=interp(q,(9,-26,14),release)
                arms[s]=(p,q,.706-.38*release,.114,(-.654-.093*plunge,-.25-.479*plunge,-.965+.599*plunge))
            else:
                q=fingers_along((-.18,-.371,-1),(.432,-1,.433))
                p=shoulder+V((.033,-.122-.061*g,-.463+.021*g))
                p=p.lerp(k+V((.038,.074,.341)),kneel*.68)
                p=p.lerp(local((-.744,-1.448,.051)),plunge)
                q=interp(q,(5.16,3.48,-8),plunge)
                arms[s]=(p,q,.187-.059*plunge,.225,(.392,.854,-.506+.717*plunge))
        a.pose(f,pos=base,rot=rot,hip=hip,torso=body,head=head,feet=feet,arms=arms,
            jaw=.261+.419*g,blink=max(.764*g,plunge),brow=.76)
    a.report()

def other():
    a=Walker(204,gender='m',scale=1.036)
    coat(a,'3a433c')
    for f in Set.frames(2):
        g=sum(exp(-((f-u)/3.49)**2) for u in [3,21,35,42,67,78,102])
        u=ease(f,1,36)
        v=ease(f,38,62)
        h=V((0,0,.789-.017*g))
        q=Q((32.+3.48*g+5*cos(f*.114),5+5.281*sin(f*.136),-12+12.*cos(f*.052)))
        feet=stance(.119)
        feet[-1]=((-.265+.162*u,.072-.117*u,.081+.056*sin(u*pi)),(0,0,-15),(-.216,-1,0))
        feet[1]=((.163,-.032,.08),(0,0,4),(.194,-1,0))
        arms={-1:(h+q@V((.012,-.182,.483)),q@fingers_along((.212,.246,.917),(-.365,-1,.041)),.699,.061,(-.84,-.278,-.97)),
              1:((.15,-.261,.514),fingers_along((-.014,-.361,-1),(.387,-1,.437)),.272,.143,(.614,.989,-.116))}
        a.pose(f,(.74+.112*u+.177*v,1.64-.237*u-.311*v,0),(0,0,17-7*u),
            hip=h,torso=q,head=(-8+11*g,4*sin(f*.056),-4),arms=arms,feet=feet)


def emergency():
    sky('9eb1c7',.327)
    with group('Closed • arcade'):arcade_shell()
    with group('Groceries'):oranges()
    with group('In the air'):
        # The fronts progress from opposite sides without exposing a card edge.
        mist=vapor_material('Suspended','dde39e',1.446,.463,4.218,.428,(-.116,-.057,.084))
        mist2=vapor_material('Powder','d2db91',2.247,.531,3.917,.426,(.155,-.071,.094))
        a=advection('sm02',(0,0,0),15.64,.84,place=(-2.031,-1.349,-.085),shape=(7.7,4.83,8.6),spin=9.611)
        for f in Set.frames(8):
            t=timeat(f)
            put(a,f,(-2.033+.192*t,-1.617+.208*t,-.073+.026*sin(t*2.64)))
        for k,(x,y,dims,m) in enumerate([(.037,-.791,(5.492,2.447,1.325),mist2),(1.621,.176,(3.414,4.136,1.617),mist2),
                (-1.824,1.379,(3.831,3.56,1.431),mist),(-.081,3.499,(5.668,4.75,1.496),mist),
                (.219,18.927,(7.61,7.452,2.577),mist),(.291,24.998,(7.739,10.531,2.147),mist2)]):
            o=plume('Smoke front',(x,y,.351),dims,m,rot=(0,0,4*k))
            for f in Set.frames(8):
                t=timeat(f);u=sat(t/4.955)
                put(o,f,(x-(.889 if k%2 else -.634)*u,y-.712*u,.257+.107*u+.053*sin(1.88*t+k)),
                   (0,0,3*k+8*u),V(dims)*(.982+.071*u))
        area('Daylight through gas',(2.391,2.343,2.364),(-.534,-.316,.187),'e1efb6',114.6,1.994)
        area('Last opening',(1.737,19.346,2.113),(.523,16.113,.502),'e4efd4',190,2.519)
    with group('In the foreground'):down();other()
    with group('The remaining pedestrians'):
        for i,(s,y) in enumerate([(-1,3.695),(-1,5.539),(1,6.493),(-1,10.385),(-1,16.182),(1,9.821),
                (1,19.978),(-1,24.283),(1,24.859)]):
            a=Walker(376+i,gender='f' if i in (1,3) else 'm',coat=texcloth('Dusty jacket '+str(i),['4a4c49','433e40','2a312f'][i%3]))
            idle(a,(s*(2.35 if i!=2 else 1.941),y,0),-s*(27+6*(i%3)),i,'sit')
        idle(Walker(476,gender='m'),(-2.23,1.527,0),92,57,'sit')
        for i,(x,y,yaw,v) in enumerate([(-.104,8.501,180,1.738),(.63,11.759,179,1.671)]):
            walk(Walker(512+i,gender='m',scale=1.059,coat=texcloth('Escaping • black','111721')),x,y,yaw,i*.37,v,True,step=2)
        box('Shop box',(2.841,1.834,.409),(.457,.701,.856),'525353',bev=.011)
    area('Rim',(1.864,1.467,3.136),(-.468,-.324,1.016),'e8efd9',294,2.431)
    area('Through front doors',(-1.386,-3.867,2.87),(-.274,.312,1.106),'d8e3ec',31,3.88)
    area('Counter',(.219,-2.861,1.724),(-.562,-.934,.766),'eee2cd',28,1.28)
    area('Blue along the floor',(1.29,2.653,1.632),(2.391,4.167,1.13),'c9d6e9',53,1.827)
    area('Floor bounce',(-1.168,-1.448,.561),(-.666,-.571,1.386),'b8c9d6',8,1.317)
    area('Shop spill',(.073,.826,2.154),(.918,1.174,1.116),'dbf1fa',23,1.893)
    camera(P,P+B@V((0,1,0)),degrees(2*atan(360./F)),(-.453,-.511,.717),8.564)
    aerial('74767b',9.731,39.35,.397)
    mark('One knee then the other',1.94);mark('Cannot stand',4.393)
    Set.scene.view_settings.exposure=-.313
