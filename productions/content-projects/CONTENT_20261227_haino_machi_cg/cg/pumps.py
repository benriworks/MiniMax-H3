"""The pump gallery. Fixtures are laid out once then staged for each focal length."""
from mechanical import *
from portrait import weights, UP, DOWN, skey

def district_map(r,p,yaw=90,w=1.977,h=1.417,bright=1):
    o=empty('District map • plant',p,rot=(0,0,yaw))
    border=mat('Light box rim','a0ebbf',.304,.089,glow=3.72*bright)
    river=mat('Reservoir map','4ea6ad',.277,.09,glow=1.46*bright)
    lines=mat('Water supply map','a0e2a9',.378,.071,glow=2.34*bright)
    roads=mat('Street map','75b591',.39,.144,glow=.856*bright)
    dark=mat('Phosphor','205049',.414,.076,glow=1.334*bright,grain=.817,scale=27,bump=.00016)
    b=Batch('Light box and municipal streets',o)
    b.b((0,.054,0),(w+.134,.165,h+.129),r.dark)
    b.b((0,-.044,0),(w+.082,.047,h+.078),r.nickel)
    b.b((0,-.079,0),(w,.043,h),dark)
    for s in [-1,1]:
        b.b((0,-.102,s*h*.491),(w,.019,.013),border)
        b.b((s*w*.493,-.102,0),(.013,.019,h),border)
        b.b((s*w*.512,0,-p[2]*.5),(.044,.116,p[2]),r.ring)
        b.b((s*w*.512,-.033,-p[2]+.046),(.094,.337,.081),r.dark)
        for i in range(4):b.pipe((s*w*.513,-.066,(i-1.5)*.3*h),(s*w*.513,-.079,(i-1.5)*.3*h),.008,r.dark,8)
    # A fictional street plan, with intersections, a river and a reservoir.
    rng=random.Random(109)
    def map_pos(u,v,layer=0):return V(((u-.5)*w*.964,-.102-.003*layer,(v-.5)*h*.963))
    vs=[]
    for t in np.linspace(0,1,47):
        x=.633+.12*sin(7*t+2)+.11*t+.053*cos(16*t)
        width=.014+.069*exp(-((t-.19)/.114)**2)
        vs+=[map_pos(x-width,t),map_pos(x+width,t)]
    b.geo(vs,grid(2,47),river)
    trace=mat('Minor streets','6caa86',.427,.145,glow=.916*bright)
    blocks=mat('Service area','4c9780',.412,.122,glow=.862*bright)
    # Irregular block grids, cul-de-sacs, channel crossings and areas of open water.
    for col in range(7):
        for row in range(5):
            a=(.09-.143*col/4)+.17*sin(3*row+col)
            mx=(col+.5)/7;my=(row+.5)/5
            if abs(mx-(.633+.12*sin(7*my+2)+.11*my+.053*cos(16*my)))<.063:continue
            def block(x,y):
                return map_pos(mx+cos(a)*x-sin(a)*y,my+sin(a)*x+cos(a)*y,.63)
            for j in range(-4,5):
                x=j*.014
                y0=-.074 if rng.random()>.29 else -.033
                b.pipe(block(x,y0),block(x,.074),.000856,trace,4)
                if j%3==0:
                    b.pipe(block(-.056,j*.0246),block(.056,j*.0246),.00122,trace,4)
                if rng.random()<.29:
                    y=rng.uniform(-.062,.051)
                    b.geo([block(x,y),block(x+.012,y),block(x+.012,y+.023),block(x,y+.023)],[(0,1,2,3)],blocks)
    for j in range(273 if Set.shot in (27,33,34) else 78):
        xx=rng.random();yy=rng.random();a=rng.choice([-.32,.241,-.062,.063])+rng.randrange(4)*pi*.5
        v=map_pos(xx,yy,1)
        for i in range(rng.randrange(3,12)):
            d=rng.uniform(.024,.078)
            if rng.random()<.233:a+=rng.choice([-1,1])*(pi/2 if rng.random()<.52 else .419)
            xx+=d*cos(a);yy+=d*sin(a)*w/h
            if not (.01<xx<.99 and .01<yy<.99):break
            q=map_pos(xx,yy,1)
            b.pipe(v,q,.00092 if Set.shot in (33,34) else .00142,roads,4);v=q
    for j in range(5):
        v=None
        for a in angles(64):
            xx=.464+(.061+j*.072)*cos(a)*(.962+.046*sin(5*a))
            yy=.458+(.077+j*.078)*sin(a)*(.947+.087*cos(7*a))
            q=map_pos(xx,yy,2)
            if v is not None:b.pipe(v,q,(.00196 if j%2==0 else .00104) if Set.shot in (27,33,34) else .0031 if j%2==0 else .00197,lines,5)
            v=q
    for i in range(10):
        x=.459;y=.473;a=i*2.396
        v=map_pos(x,y,3)
        for j in range(22):
            a+=rng.uniform(-.221,.201)
            x+=cos(a)*.0448;y+=sin(a)*.059
            if not (.009<x<.991 and .01<y<.991):break
            w2=map_pos(x,y,3);b.pipe(v,w2,.00204 if Set.shot in (27,33,34) else .00352 if i%2 else .00474,lines,5);v=w2
            if j%5==2:b.pipe(v+V((0,-.002,0)),v+V((0,-.011,0)),.004 if Set.shot in (27,33,34) else .0125,border,12)
    b.done()
    for k in range(3):
        hoop('Central area',map_pos(.459,.473,6),.018*(k+1),.0035,lines,o,rot=(90,0,0))
    return o

def meter(b,p,r,angle=65,lit=False):
    x,y,z=p
    b.b(p,(.145,.061,.109),r.gasket)
    b.b((x,y-.033,z),(.13,.009,.097),r.nickel)
    b.b((x,y-.04,z),(.116,.012,.088),r.lamp if lit else r.pale)
    for a in np.linspace(-.746,.74,13):
        b.pipe((x+.061*sin(a),y-.047,z-.036+.061*cos(a)),(x+.072*sin(a),y-.047,z-.036+.072*cos(a)),.00092,r.dark,4)
    b.pipe((x,y-.048,z-.037),(x+.064*cos(R(angle)),y-.049,z-.037+.064*sin(R(angle))),.00155,'791f16',5)
    b.b((x,y-.049,z-.029),(.037,.004,.019),r.dark)

def switch_bank(r,p=(0,0,0),yaw=90,count=3,desk=True,seed=7):
    group0=empty('Switchboard',p,rot=(0,0,yaw))
    b=Batch('Breakers, ammeters and levers',group0)
    rng=random.Random(seed)
    w=.522
    body=aged('Painted cabinets','78827d','444943',(1.62,.91,.276),.526,3.849)
    for col in range(count):
        x=w*(col-(count-1)/2)
        b.b((x,0,1.071),(w-.009,.366,2.063),body)
        b.b((x,.021,.065),(w-.018,.382,.121),r.dark)
        b.b((x,-.188,1.489),(w-.028,.027,1.163),r.panel)
        b.b((x,-.208,1.493),(w-.05,.017,1.139),body)
        for s in [-1,1]:
            meter(b,(x+s*.117,-.211,1.799),r,rng.uniform(55,128),lit=col==2 and s==1)
            b.b((x+s*.116,-.226,1.934),(.118,.008,.027),r.dark)
            for i in range(3):
                b.b((x+s*.116-.038+.035*i,-.231,1.934),(.018,.003,.014),r.nickel)
            for t in [-1,1]:
                b.pipe((x+s*.219,-.219,1.506+t*.512),(x+s*.219,-.234,1.506+t*.512),.007,r.dark,8)
        for k in range(3):
            u=x+(k-1)*.131
            for j in range(2):
                b.pipe((u,-.214,1.563-j*.157),(u,-.242,1.563-j*.157),.033,r.gasket,12)
                b.pipe((u,-.241,1.563-j*.157),(u,-.253,1.563-j*.157),.021,
                    rng.choice([r.dark,r.dark,r.nickel,r.lamp]) if j==0 else r.panel,12)
                if j==1:b.pipe((u,-.25,1.417),(u+.017,-.302,1.373),.011,r.dark)
                b.b((u,-.223,1.502-j*.157),(.059,.009,.017),r.nickel)
        for j in range(5):
            b.b((x,-.198,.289+.049*j),(.257,.047,.016),r.gasket)
        if desk:
            b.b((x,-.368,.989),(w-.005,.554,.231),body,rot=(17,0,0))
            for k in [-1,0,1]:
                for j in range(3):
                    y=-.391+.11*(j-1);z=1.119+.033*(j-1)
                    b.b((x+k*.13,y,z),(.066,.057,.026),r.gasket,(17,0,0))
                    b.b((x+k*.13,y-.006,z+.014),(.049,.046,.02),
                        rng.choice([r.gasket,r.nickel,r.lamp,r.pale]),(17,0,0))
    b.done(.002)
    return group0

def fluids():
    green=mat('Luminous fluid','c3eb49',.189,.041,glow=.973 if Set.shot==27 else 1.648,grain=.269,scale=8,bump=.00052)
    live=mat('Backlit fluid','e1fb73',.177,.021,glow=2.543,grain=.246,scale=9.651,bump=.000417)
    film=mat('Tubing wall','dce0b8',.18,.17,alpha=.174)
    return green,live,film

def process_tank(r,p=(1.21,2.944,0),yaw=-21,scale=1.,lights=1.):
    o=empty('Reservoir • inspection window',p,rot=(0,0,yaw));o.scale=(scale,)*3
    m=corroded('Galvanised tank','899397' if Set.shot==27 else '75878a','3e3a2b' if Set.shot==27 else '613720',2.913 if Set.shot==27 else 2.493)
    if Set.shot in (27,28):
        tree=m.node_tree
        bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
        socket(bs,'Metallic',.732)
        socket(bs,'Coat Weight',.347);socket(bs,'Coat Roughness',.243)
        spec=next(n for n in tree.nodes if n.type=='TEX_COORD')
        weathering=variation(tree,spec.outputs['Object'],3.38,6.7,.536,(-1156,1344),1.017)
        wet=ramp(tree,weathering,[(.211,'512913'),(.385,'314744'),(.509,'89968a'),(.734,'8ba398'),(.857,'31302b')],(-812,1397))
        mixed=blend(tree,bs.inputs['Base Color'].links[0].from_socket,wet,.856,(-309,1416),'MULTIPLY')
        tree.links.new(mixed,bs.inputs['Base Color'])
    hoop_m=corroded('Tank strapping','655341','371e16',6.617)
    green,live,glass=fluids()
    lathe('Vessel',[(.0,1.021),(.045,1.151),(.099,1.151),(.117,1.092),(3.732,1.092),
                    (3.792,1.105),(3.858,1.087),(3.927,.892),(3.989,.505),(4.022,.16)],m,o,n=112)
    for h in (.111,.271,1.356,2.548,3.757,3.83):
        hoop('Steel strap',(0,0,h),1.103,.018 if h<2.9 else .03,hoop_m,o,n=96)
    if Set.shot==27:
        soot=mat('Blackened lid','091217',.743,.936)
        socket(next(n for n in soot.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),'Specular IOR Level',.123)
        cyl('Vessel cap',(0,0,3.938),1.113,.168,soot,o,n=94,bev=.053)
    cyl('Top hatch',(0,0,4.064),.28,.149,r.gasket if Set.shot==27 else hoop_m,o,n=44,bev=.032)
    line('Grab bar',[(-.127,0,4.14),(-.121,.0,4.226),(.126,.0,4.226),(.131,.0,4.14)],.016,r.dark,o)
    b=Batch('Fasteners',o)
    b.pipe((0,.012,3.985),(0,.012,4.137),.145,r.dark,24)
    for s in [-1,1]:
        b.pipe((s*.822,-.734,.174),(s*.822,-.734,3.716),.011,r.ring)
    if Set.shot==28:
        b.done()
        o=empty('Raised inspection port',(0,-.312,.646),o)
        o.scale=(.736,.768,.765)
        b=Batch('Smaller screws',o)
    u=1.82
    b.pipe((0,-.914,u),(0,-1.201,u),.432,m,72)
    b.pipe((0,-1.082,u),(0,-1.23,u),.487,hoop_m,72)
    b.pipe((0,-1.228,u),(0,-1.24,u),.438,r.gasket,72)
    b.pipe((0,-1.238,u),(0,-1.243,u),.414,'626536' if Set.shot==27 else '222f1d',72)
    for a in angles(16):
        x=.464*cos(a);z=u+.464*sin(a)
        b.pipe((x,-1.228,z),(x,-1.253,z),.0133,r.nickel,6)
    b.b((-.47,-1.24,u),(.172,.062,.134),r.ring)
    b.pipe((-.536,-1.246,u-.102),(-.536,-1.246,u+.102),.032,r.dark,12)
    b.done()
    hoop('Seal behind glass',(0,-1.269,u),.411,.0148,r.nickel,o,(90,0,0),64)
    lid=empty('Hatch • open',(-.537,-1.26,u),o,rot=(0,0,-161))
    for h,d,ma in [(0,.437,r.ring),(-.035,.4,r.gasket),(-.061,.376,m)]:
        cyl('Lid',(.422,h,0),d,.05,ma,lid,64,(90,0,0),.009)
    cyl('Hatch liner',(.422,.031,0),.376,.016,r.dark,lid,64,(90,0,0),.007)
    for a in angles(12):cyl('Bolt',(.422+.41*cos(a),-.042,.413*sin(a)),.016,.027,r.nickel,lid,6,(90,0,0))
    def fill(t):
        pts=[]
        for i in range(53):
            x=i/26-1;z=sqrt(max(0,1-x*x))
            pts.extend([(.409*x,-1.259,u-.409*z),(.409*x,-1.259,u+z*((.118 if Set.shot==27 else .046)+.018*sin(5*x+t)+.014*cos(9*x-t)))])
        return pts
    oil=mesh('Liquid behind port',fill(0),grid(2,53),green,o,smooth=True)
    for i,d in [(1,2.093),(2,4.19)]:
        k=skey(oil,'Level %d'%i,fill(d))
        for f in Set.frames(4):
            t=timeat(f)
            k.value=.445*(1+sin(4.167*t+d));key(k,f,'value')
    for j in range(46):
        a=j*2.4;x=.299*sin(a);z=-.232*abs(cos(j*3.849))
        ball('Bubbles',(x,-1.263,z+u),.0032+.0037*(.5+.5*cos(j*5.37)),live,o,n=8,k=4)
    hoop('Glass lip',(0,-1.262,u),.401,.009,glass,o,(90,0,0),64)
    point('Port glow',(0,-1.367,u-.046),'d5f955',16.76*lights,.381,parent=o)
    for s in [-1,1]:
        if Set.shot==27:continue
        line('Drain hose',[(.091*s,-1.329,u-.291),(.128*s,-1.501,u-.72),
                    (.152*s,-1.677,.473),(.157*s,-1.753,.232),(-.499+.113*s,-2.392,.085),(-.861+.121*s,-2.74,.425)],
                    .029,mat('Hose','b5bd67',.32,.097,glow=.23),o)
    return o


def motor(r,p,yaw=0):
    o=empty('Impeller pump',p,rot=(0,0,yaw))
    b=Batch('Pump and base',o)
    b.b((.641,0,.073),(1.867,.712,.141),r.wall)
    b.b((.641,0,.158),(1.833,.627,.054),r.dark)
    b.b((0,0,.263),(.363,.465,.222),r.ring)
    b.b((1.003,0,.237),(.623,.412,.165),r.tarnish)
    for s in [-1,1]:
        b.b((.619,.289*s,.197),(1.691,.035,.063),r.ring)
        for i in range(6):
            x=-.134+.293*i;b.pipe((x,.268*s,.148),(x,.268*s,.244),.018,r.nickel,6)
    for x1,x2,rad,m in [(-.179,.223,.284,r.tarnish),(-.086,.192,.293,r.ring),
            (.167,.311,.203,r.tarnish),(.283,.377,.116,r.ring),(.37,.572,.063,r.nickel),
            (.538,.731,.168,r.dark),(.689,1.382,.237,r.tarnish),(1.352,1.464,.196,r.panel)]:
        b.pipe((x1,0,.473),(x2,0,.473),rad,m,28)
    for a in angles(28):
        y=.233*cos(a);z=.473+.233*sin(a)
        b.b((1.059,y,z),(.562,.014,.054),r.panel,(degrees(a)-90,0,0))
    b.b((1.081,0,.738),(.219,.227,.076),r.ring)
    b.b((1.08,0,.78),(.237,.241,.02),r.tarnish)
    b.done(.0021)
    return o

def catwalk(b,r,ya,yb,x,w,z=3.72,d=1):
    x1=x+w*d
    for p in (x,x1):
        b.b((p,(ya+yb)/2,z-.071),(.092,yb-ya,.144),r.dark)
        walkway(b,p,ya,yb,z,r.dark)
    for p in np.arange(min(x,x1),max(x,x1),.139):
        b.b((p,(ya+yb)/2,z),(.016,yb-ya,.043),r.dark)
    for y in np.arange(ya,yb,.047):
        b.b((x+w*.5*d,y,z+.024),(w,.012,.031),r.dark)
def gallery(r,wide=False,late=False):
    with group('Pump gallery • concrete and pipework'):
        r.ground(10,18,(.11,-1.29),wet=Set.shot not in (27,33,34))
        b=Batch('Pump gallery')
        b.b((-2.739,-.38,2.99),(.238,12.4,6.06),r.wall)
        b.b((4.482,-.38,2.99),(.238,12.4,6.06),r.wall)
        b.b((.1,4.882,2.99),(9.18,.236,6.063),r.wall)
        if not wide:b.b((.1,-1.45,6.18),(9.18,12.659,.374),r.wall)
        for y in np.arange(-5.12,6.677,2.031):
            b.b((-2.603,y,2.98),(.14,.184,6.063),r.dark)
            if not wide:b.b((.33,y,5.887),(7.021,.173,.201),r.ring)
        for j in range(3):
            d=.208*j
            r.run(b,(-2.421+d*.71,-5,2.614+d),(-2.421+d*.71,4.45,2.614+d),.081 if j==0 else .129,4)
            r.run(b,(-2.411,4.532,2.813+d),(4.098,4.532,2.813+d),.097,2)
        for x in [-1.916,-1.469,2.867,3.679]:
            for y in [4.396]:
                b.pipe((x,y,.026),(x,y,4.2),.138,r.paint,22)
                for z in (.263,1.048,1.537,2.413,3.601):r.flange(b,(x,y,z),(0,0,1),.138)
                r.valve(b,(x,y,1.293),(0,-1,0),.152)
        if wide:
            from pump_hall import bridges
            bridges(b,r)
        b.done()
        if late:
            if Set.shot in (33,34):
                district_map(r,(-2.404,-.553,1.019),w=1.677,h=1.158,bright=2.312)
            else:district_map(r,(-2.404,-.671,1.127),w=2.18,h=1.613)
            panel=switch_bank(r,(-2.427,.762,.0) if Set.shot in (33,34) else (-2.397,1.448,.0),count=4)
            if Set.shot in (33,34):panel.scale=(.532,.818,.784)
            switch_bank(r,(-2.391,-2.631,0),count=3,desk=False)
        elif wide:
            district_map(r,(-1.969,-.742,1.159),w=1.491,h=1.079,bright=1.059)
            switch_bank(r,(-2.026,1.119,.0),count=4).scale=(.924,1.,.819)
            switch_bank(r,(-2.037,-2.176,0),count=2,desk=False).scale=(1.052,.963,.812)
        elif Set.shot==30:
            district_map(r,(-2.324,.376,.851),w=1.636,h=.984,bright=1.048)
            switch_bank(r,(-2.386,2.072,0),count=3).scale.z=.659
            switch_bank(r,(-2.311,-.911,0),count=2,desk=False).scale.z=.685
        elif Set.shot==28:
            district_map(r,(-2.417,-.685,1.253),w=1.585,h=1.351,bright=.881)
            switch_bank(r,(-2.415,1.439,0),count=4).scale=(.968,.951,1.033)
            switch_bank(r,(-2.431,-2.364,0),count=2,desk=False)
        else:
            district_map(r,(-2.336,-.231,1.318),w=1.912,h=1.346)
            switch_bank(r,(-2.381,1.822,0),count=4)
            switch_bank(r,(-2.379,-2.086,0),count=2,desk=False)
        b=Batch('Power lines')
        for y in [-.332,1.822]:
            if wide:y=-.728 if y<0 else 1.083
            if Set.shot==30:y+=.523
            if Set.shot==28:y-=.403
            high=1.893 if wide else 1.413 if Set.shot==30 else 1.771 if Set.shot in (33,34) else 2.247
            r.strip(b,(-1.773 if wide else -2.218 if Set.shot in (33,34) else -2.277 if Set.shot==28 else -2.156,y,high),1.444 if Set.shot==30 else 1.623,0,29.32 if wide else 22.42 if Set.shot in (33,34) else 37.35)
            for s in [-1,1]:b.b((-2.373,y+s*.568,high),(.971 if wide else .434,.032,.047),r.dark)
        for i in range(7):
            b.pipe((-2.505,-2.41+i*.145,2.13),(-2.505,-2.41+i*.145,2.92+i*.111),.027,r.nickel)
        b.done()
        if Set.shot==30:
            b=Batch('Guard above')
            catwalk(b,r,-4.182,4.1,-2.469,.65,3.16)
            r.run(b,(-2.196,-4.862,2.254),(-2.196,3.649,2.254),.161,6)
            r.run(b,(-2.196,3.639,2.254),(-2.196,3.64,.374),.159,3)
            ball('Elbow',(-2.196,3.632,2.21),.196,r.paint)
            b.done()
            area('Machine room upper glow',(-1.116,1.286,2.056),(-2.344,2.639,2.384),'70aebe',38.4,1.473)
            area('Deep wall',(-1.984,2.682,1.713),(-1.973,4.635,1.441),'97b3ba',23.315,1.331)
            area('Wall glow',(-1.836,-.028,2.845),(-1.016,4.,1.751),'87aab6',102.7,1.567)
            area('In the gallery',(-1.239,1.145,2.105),(-2.09,.741,2.044),'6397a9',29.5,.744)
        if wide:
            area('From ceiling',(-.721,1.934,5.12),(1,-1,.32),'78a4b7',134,2.942)
            area('Recessed in the back',(-1.131,.485,2.678),(-.119,2.061,1.864),'72b2c3',35.77,.716)
            area('High rail',(2.271,1.415,6.044),(.015,2.619,3.277),'5894ab',47.835,1.521)
            area('Lower concrete',(1.571,-1.574,2.129),(-1.344,-1.263,.316),'84b3ca',22.616,.731)
        area('Map fill',(-2.186,-.581,1.149),(-.826,-.491,.789),'85ffb1',19.142 if Set.shot in (33,34) else 38.383,1.223)
        area('Mercury vapour',(-1.256,2.19,3.335),(.786,1.21,1.667),'a1d3f3',73 if Set.shot==28 else 125,1.721)
        area('Railing edge',(2.399,-1.322,3.601),(-.794,1.433,.311),'77b8ee',52 if wide else 86,1.681)
        area('Blue vault',(-.856,-2.876,4.862),(1.128,0,.621),'accbdc',113,2.412)
    with group('Pump gallery • vessel'):
        tank=process_tank(r,(-.239 if wide else -.143 if Set.shot==28 else -.352 if Set.shot==30 else -.252 if Set.shot==33 else 1.198,2.498 if wide else 3.292,.0),-6.731 if wide else -18,.586 if Set.shot==30 else .682 if Set.shot==33 else .873 if Set.shot==28 else .681 if wide else 1.044)
        if not wide:return tank
        from pump_hall import lines
        lines(r)
    return tank

def bright_line(r):
    from pump_hall import glass_line
    glass_line(r)
    green=mat('Funnel • liquid','818d31',.38,.073,glow=.196)
    matte=mat('Steel funnel','616f66',.338,.814,grain=.201,scale=132,bump=.0000371)
    funnel=lathe('Funnel',[(.486,.053),(.911,.052),(.94,.078),(1.143,.236),(1.162,.252),
                 (1.178,.252),(1.179,.232),(1.157,.218),(.973,.054),(.923,.033),(.49,.033)],matte,n=58,caps=False)
    hoop('Lip',(0,0,1.173),.241,.019,matte,n=56)
    cyl('Pale liquid',(0,0,1.091),.172,.018,green,n=44)
    for s in (-1,1):
        tube('Brace',(s*.063,0,.56),(s*.199,0,1.114),.011,r.ring)
def drum(r,p,yaw=0,scale=1,sealed=True,fill=True):
    green,live,glass=fluids()
    o=empty('Lidded drum' if sealed else 'Open container',p,rot=(0,0,yaw))
    o.scale=(scale,)*3
    resin=mat('Translucent drum' if fill or Set.shot!=27 else 'Spent drum','cecdaa' if fill else '225461',.382,.021,glow=.186 if fill and Set.shot==27 else .123,grain=.55,scale=32,bump=.000431)
    pale=mat('Through plastic','bfd361' if Set.shot==27 else 'cdde7e',.377,.001,glow=.639,grain=.623,scale=14,bump=.00071) if fill else r.tarnish
    lathe('Barrel wall',[(0,.131),(.009,.144),(.02,.151),(.038,.151),(.058,.147),(.17,.147),(.175,.151),(.19,.151),
          (.2,.148),(.258,.146),(.267,.147)],pale,o,n=44)
    lathe('Container shoulder',[(.259,.146),(.321,.147),(.331,.153),(.351,.153),(.357,.148),
         (.385,.143),(.402,.131),(.415,.107),(.419,.087)],resin,o,n=44)
    if Set.shot==33 or (Set.shot==27 and not fill):
        cap=mat('Jug label','719084',.627,grain=.486,scale=113)
        for u in (.072,.232):
            hoop('Jug seam',(0,0,u),.148,.0027,cap,o)
        for j in range(2):
            theta=pi*j
            pts=[(.150*sin(a+theta),-.150*cos(a+theta),z) for z in (.089,.195) for a in np.linspace(-.46,.46,12)]
            mesh('Inventory label',pts,grid(12,2),cap,o,smooth=True)
            for i in range(4):
                z=.148+.0117*i
                line('Label stripe',[(.151*sin(a+theta),-.151*cos(a+theta),z) for a in np.linspace(-.411,.29,7)],
                    .00246,r.gasket,o,bz=False)
    line('Handle',[(-.116,0,.38),(-.095,0,.45),(-.05,0,.466),(.013,0,.466),(.028,0,.417)],.014,resin,o)
    cyl('Neck',(.084,0,.418),.038,.047,resin,o,n=32,bev=.003)
    if sealed:cyl('Cap',(.084,0,.448),.04,.022,r.dark,o,n=32,bev=.003)
    else:
        cyl('Mouth',(.084,0,.443),.028,.006,'1e2616',o,n=32)
        hoop('Rim',(.084,0,.445),.033,.003,resin,o,n=32)
    return o

def clutter(r,late=False):
    if Set.shot==27:
        from pump_hall import store_room
        return store_room(r)
    rng=random.Random(102)
    with group('Empties, lids and drums'):
        for j,(x,y) in enumerate([(-.436,.651),(-.19,.815),(.203,.74),(.544,.528),
                  (.686,.168),(.629,-.245),(.357,-.377),(.166,.297),(-.368,.164)]):
            if late:x+=(-.964 if Set.shot in (33,34) else .181);y+=(1.332 if Set.shot in (33,34) else .559)
            drum(r,(x,y,.0),rng.uniform(-166,166),rng.uniform(.978,1.147) if Set.shot in (33,34) else rng.uniform(1.074,1.461),sealed=j!=7,fill=j not in (1,3,6))
        point('From the chemicals',(.093,.028,.661),'cdea51',2.056 if Set.shot==28 else 7.919,.248)
        m=vapor_material('Sulphur haze','87b9c4' if Set.shot==28 else 'c7d85a',1.279,.527,3.616,.262 if Set.shot==28 else .439,(.227,-.193,.128))
        for j in range(7):
            x,y=(-.416+1.336*cos(j*2.29),.016+1.436*sin(j*2.29))
            if late and x<-.938:x+=1.8
            plume('Toxic mist',(x,y,.129),(.916+rng.random()*1.324,1.396+rng.random()*1.08,.586+rng.random()*.516),m)
        point('Spill',(.698,1.291,.631),'c8ef56',29.474,.522)


def villain_smile(a):
    """Offset lips and cheeks while preserving the recessed oral cavity."""
    head=a.head.rig
    o=head['o']
    base=np.array([v.co[:] for v in o.data.shape_keys.key_blocks[0].data])
    v=base.copy()
    cx,_,cz=(base[13]+base[14])/2
    for i,(x,y,z) in enumerate(v[:468]):
        dx=x-cx;dz=z-cz
        up=weights(abs(dx),.026,.013)*weights(dz,.003,.013)
        v[i,2]+=.0068*up
        v[i,0]+=.0037*up*(1 if dx>0 else -1)
        v[i,1]-=.00368*up*weights(z,.018,.023)
    rim=UP+DOWN[-2:0:-1]
    for i,j in enumerate(rim):v[-2*len(rim)+i]+=v[j]-base[j]
    return skey(o,'Smile',v)

def lenses(a):
    o=a.head.specs
    g=empty('Supply map • glint',(0,-.023,0),o)
    glow=mat('Map reflection','9fe799',.181,.183,glow=2.993,alpha=.94)
    fl=mat('Yellow reflection','e2efa7',.224,.09,glow=1.693,alpha=.601)
    rng=random.Random(5)
    def spot(x,z):
        return (x,-.002+.014*(x/.071)**2+.002*(z/.026)**2,z)
    for r in [.008,.017,.027,.036,.043]:
        for k in (-1,1):
            ps=[]
            for ph in np.linspace(-pi/2+.011,pi/2-.011,68):
                x=k*r*cos(ph)-.0027
                z=.0154*cos(3.4*r)+.69*r*sin(ph)-.013
                if z> .020 or z<-.019 or (abs(x)<.011 and z<-.008):
                    if len(ps)>2:line('Circular avenue',ps,.00021,glow,g,bz=False)
                    ps=[];continue
                ps.append(spot(x,z))
            if len(ps)>2:line('Circular avenue',ps,.00021,glow,g,bz=False)
    for k in range(17):
        ph=pi2*k/17+.141
        ps=[]
        for i in range(17):
            r=.001+i*.0034
            angle=ph+rng.uniform(-.063,.057)
            x=r*cos(angle)-.0027
            z=r*.693*sin(angle)+.0035
            if z>.02 or z<-.017 or (abs(x)<.018 and z<-.006):break
            ps.append(spot(x,z))
        if len(ps)>2:line('Radial streets',ps,.000192,glow,g,bz=False)
    for j in range(31):
        x=rng.uniform(-.0465,.045)
        z=rng.uniform(-.009,.017)
        ps=[spot(x,z),spot(x+.0031,z+.00025),spot(x+.0033,z-.003),spot(x+.0061,z-.003)]
        line('Grid',ps,.000166,glow,g,bz=False)
    for side in [-1,1]:
        ps=[spot(side*x,-.01+.0024*sin(x*324.18)) for x in np.linspace(.019,.052,31)]
        line('Watercourses',ps,.000691,glow,g,bz=False)
    screen=empty('Reflected control panel',(0,-.025,0),o)
    pts=[(x,-.021,z) for z in np.linspace(-.002,.003,8) for x in np.linspace(-.034,.034,53)]
    ob=mesh('Glow in the shield',pts,grid(53,8),fl,screen,smooth=True);ob.visible_shadow=False
    return g

def console(r,p=(0,0,0),yaw=0,thick_panel=False):
    o=empty('Operation console',p,rot=(0,0,yaw))
    b=Batch('Instrument deck',o)
    m=aged('Cabinet paint','7d8278','4b534f',stretch=(1.33,1,.521),rough=.433)
    inset=.079 if Set.shot==28 else 0.
    b.b((0,-inset,-.442),(1.178,.609-2*inset,.832),r.panel)
    b.b((0,-inset,-.042),(1.243,.637-2*inset,.083),m)
    b.b((0,-inset,-.021),(1.241,.641-2*inset,.024),r.dark)
    b.b((0,.031,.003),(.873,.089 if Set.shot==28 else .111,.006),r.gasket)
    light=mat('Fluorescent chart','dcea72',.224,.043,glow=4.131)
    b.b((0,.031,.009),(.862,.075 if Set.shot==28 else .095,.006),light)
    for i in range(31):
        b.b((-.409+.02614*i,-.005,.012),(.0011,.012+.008*(i%3==0),.0012),r.dark)
    for j in range(9):
        x=.1*(j-4)
        if Set.shot==28:
            x=.046*(j-4)+.018
            if j in (3,4,6):continue
            b.b((x,.117,.0031),(.026,.05,.006),r.gasket)
            b.b((x,.117,.0071),(.022,.044,.004),r.nickel if j not in (2,8) else r.lamp)
            b.b((x,.117,.009),(.023,.006,.002),r.dark)
            b.b((x,.091,.004),(.023,.014,.007),r.pale if j in (0,8) else r.ring)
            continue
        b.b((x,.194,.007),(.073,.054,.015),r.gasket)
        b.b((x,.194,.016),(.062,.043,.006),r.pale if j%3 else r.lamp)
        b.b((x,.139,.006),(.041,.018,.014),r.panel)
    for j in range(7):
        if Set.shot==28:
            x=.061+.192*(j-3)
            b.b((x,-.106,.005),(.122,.061,.011),r.gasket)
            b.b((x,-.105,.013),(.103,.05,.006),r.pale)
            if j!=3:
                b.b((x,-.042,.004),(.024,.02,.008),r.dark)
                b.b((x,-.042,.012),(.018,.014,.011),r.ring)
            continue
        x=.127*(j-3)
        b.b((x,-.169,.009),(.11,.093,.022),r.gasket)
        b.b((x,-.17,.023),(.093,.077,.01),r.pale)
        b.b((x-.023,-.143,.029),(.004,.037,.003),r.dark,(0,0,-17.334))
        b.b((x,-.212,.024),(.036,.012,.008),r.nickel)
    for s in [-1,1]:
        for i in range(3):
            b.pipe((s*.569,i*.254-.254,.001),(s*.569,i*.254-.254,.009),.009,r.nickel,6)
            x=s*(.463+.037*i)
            b.pipe((x,.004,0),(x,.004,.033),.014,r.dark,12)
            b.pipe((x,.004,.023),(x,.004,.035),.012,r.red if i==2 else r.nickel,12)
    b.done(.0012)
    return o
def latex_cuffs(a):
    m=mat('Protective latex','17242c',.30,grain=.15,scale=188)
    sleeves={}
    if Set.shot>=27:
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        socket(bs,'Roughness',.366)
        socket(bs,'Specular IOR Level',.128)
        m.node_tree.links.remove(bs.inputs['Base Color'].links[0]);socket(bs,'Base Color',color('0b111a'))
        socket(bs,'Coat Weight',.131)
        socket(bs,'Coat Roughness',.247)
    for s in [-1,1]:
        sleeve=a.rig.objects['arm',s]
        sleeve.data.materials.append(m)
        for p in sleeve.data.polygons:
            if p.index>=24*(19 if Set.shot>=27 else 17):p.material_index=len(sleeve.data.materials)-1
        if Set.shot>=27:
            def crumple(i,t,p):
                f=.038*sin(5*t+p.z*56)+.079*sin(2*t+p.z*125)*sin(pi*p.z/.215)
                return p.x*(1+f),p.y*(1+f),p.z+.00741*sin(2*t+p.z*54)
            sleeves[s]=lathe('Rubber gauntlet',[(0,.027),(.016,.034),(.027,.041),(.039,.044),(.057,.047),(.061,.049),(.068,.044),
                (.079,.05),(.086,.055),(.093,.056),(.11,.059),(.123,.054),(.134,.058),(.14,.056),(.163,.06),(.185,.065),(.19,.067),(.193,.064)],m,a.root,n=42,soft=1,fn=crumple)
            continue
        sleeves[s]=lathe('Glove cuff',[(0,.029),(.021,.034),(.039,.043),(.048,.044),(.062,.049),
            (.084,.053),(.092,.058),(.111,.054),(.12,.061),(.128,.063),(.137,.061),(.18,.066),(.186,.068),(.191,.067)],m,a.root,n=32,soft=1)
    return sleeves
def set_cuffs(a,sleeves,f):
    for s,o in sleeves.items():
        hand=a.hands[s].current
        elbow=a.elbows[s]
        put(o,f,hand,(elbow-hand).to_track_quat('Z','Y'))


def chair(r,where,yaw=0):
    o=empty('Operator chair',where,rot=(0,0,yaw))
    pad=mat('Vinyl upholstery','1a2226',.449,grain=.58,scale=154,bump=.00043)
    cyl('Gas lift',(0,.015,.231),.039,.31,r.dark,o,28,bev=.007)
    cyl('Chromed piston',(0,.015,.149),.025,.154,r.nickel,o,28)
    box('Seat',(0,-.031,.409),(.478,.491,.091),pad,o,.044)
    box('Seat back',(0,.173,.732),(.432,.101,.565),pad,o,.046,(-9,0,0))
    for s in [-1,1]:
        line('Arm rest tube',[(s*.201,0,.38),(s*.242,.079,.398),(s*.259,.062,.666),(s*.259,-.116,.683)],
             .012,r.nickel,o)
        box('Arm rest',(s*.257,-.062,.69),(.055,.307,.037),pad,o,.016)
    for a in angles(5):
        x=.307*sin(a);y=.307*cos(a)
        tube('Seat leg',(0,.015,.159),(x,y,.074),.021,r.nickel,o)
        cyl('Caster',(x,y,.049),.049,.071,r.dark,o,16,(90,0,-degrees(a)),bev=.013)
    return o

def held_trigger(r,root):
    """Hand prop with two-piece case and a single red pilot."""
    ob=empty('Control pendant',parent=root)
    resin=mat('Black Bakelite','14191d',.382,.296,grain=.277,scale=113,bump=.000094)
    box('Pendant',(-.00017,0,.001),(.07741,.135,.031),resin,ob,.0048)
    box('Backing',(0,0,-.014),(.072,.126,.006),resin,ob,.0018)
    box('Top plate',(0,-.022,.017),(.067,.072,.004),r.dark,ob,.0014)
    cyl('Bezel',(0,-.027,.021),.021,.004,r.nickel,ob,n=36,bev=.001)
    lacquer=mat('Red button','c3211d',.294,.167,glow=.368)
    ball('Signal red',(0,-.027,.024),(.017,.017,.009),lacquer,ob,n=34)
    for s in [-1,1]:
        for k in [-1,1]:cyl('Recessed screw',(s*.028,-.021+k*.029,.019),.0022,.0019,r.nickel,ob,n=8,bev=.00043)
    cyl('Fitting',(0,-.068,.0),.006,.003,r.nickel,ob,n=14,rot=(90,0,0))
    box('Metal end plate',(0,-.0673,0),(.067,.0018,.024),r.panel,ob,.00071)
    cyl('Fitting core',(0,-.0698,.0),.0021,.00053,r.gasket,ob,n=14,rot=(90,0,0))
    for j in range(6):box('Grip',(0,.021+j*.007,.016),(.058,.003,.002),r.gasket,ob,.00061)
    return ob

def hanging_coat(a,base_z,front=0,side=0):
    """Split coat skirts sit on the lap, the back is tucked behind the pelvis."""
    r=fabric('doctor')[0]
    for o in a.body.children:
        if o.name.startswith('Tail of coat'):o.hide_render=True
        if o.name.startswith(('Shirtfront','Lapel','Fold')):
            if o.type=='MESH':
                for v in o.data.vertices:
                    if v.co.z<.039:v.co.z=.039+.286*(v.co.z-.039)
            elif o.type=='CURVE':
                for p in o.data.splines[0].bezier_points:
                    if p.co.z<.039:p.co.z=.039+.286*(p.co.z-.039)
    for s in [-1,1]:
        low=Set.shot in (33,34)
        vs=[];n=57 if low else 21
        rows=49 if low else 17
        for j in range(rows):
            u=j/(rows-1)
            for i in range(n):
                v=i/(n-1)
                q=s*(.066+.17*v+.071*u+side)
                z=base_z+.127-.051*u-.141*(v**3.25)+.019*sin(4*pi*v+u)
                if front:z-=front*u
                ripple=.0076*sin(12*v+17*u)+.0053*cos(u*6-v*14)
                z+=ripple
                x=q+.017*sin(u*9)*v
                y=-.013-.334*u-.081*cos(v*1.867)+.023*sin(7*v)
                if u<.3125:
                    w=smooth(u/.3125)
                    z=mix(base_z+.114+.036*sin(pi*v),z,w)
                    y=mix(-.156+.16*v*v,y,w)
                if Set.shot==30:
                    # Fabric over both bent knees. Leave the shirt and trousers visible between the two skirts.
                    d=.067+.412*u-.022*v**2+.018*ease(u,.768,1)+.0062*sin(7*v+u)
                    y=-d
                    centre=.076+min(d,.394)*(.144 if s<0 else .217)
                    angle=-.458+.116*u+2.14*v+.132*sin(6.1*u-.54)
                    rad=.118+.007*cos(3*u+2*v)+.0069*cos(17*v+8*u)+.0063*sin(19*v-28*u)
                    x=s*(centre+rad*sin(angle)+.016*v**4+.004*u**2)
                    z=.507+rad*cos(angle)-.017*u**2-.043*v**3-.114*ease(u,.881,1)+.004*sin(6*u+17*v)
                    if u<.33:
                        x=mix(s*(.061+.139*v),x,ease(u,0,.33))
                        z=mix(.614-.042*v**3,z,ease(u,0,.33))
                        y=mix(-.116+.167*v*v,y,ease(u,0,.33))
                if Set.shot in (33,34):
                    # Drape the edge down the outside of each trouser leg. No cloth cache is needed.
                    d=.046+.302*u-.037*v**2+.0083*sin(6*v+u)
                    y=-d
                    centre=.079+d*(.166 if s<0 else .456)
                    peak=.112+d*(.129 if s<0 else .354)
                    angle=-.142+.613*u+1.943*v+.081*sin(u*5.1-.5)
                    r0=.1+.0105*cos(3*u+1.8*v)+.00427*cos(13*v+9*u)
                    x=s*(centre+r0*sin(angle)+.048*v**4)
                    z=peak+r0*cos(angle)-.107*v**5+.0044*sin(6*u+17*v)
                    z=max(.008+.0023*cos(19*u),z)
                    if u<.31:
                        x=mix(s*(.059+.163*v),x,ease(u,0,.31))
                        z=mix(.24-.053*v**3,z,ease(u,0,.31))
                    if v>.55:
                        z=max(.008+.0036*sin(26*u),z)
                    if s>0:
                        x+=.056*ease(u,.142,.634)*(1-v)**2
                        z-=.047*ease(u,.161,.632)*(1-v)**1.9
                    if s<0:
                        # The back edge turns under the leg and crumples on
                        # contact with the concrete. Space for the right glove
                        # is maintained on the outside of the long seam.
                        d=.047+.361*u+.025*v**2-.016*v+.0092*sin(5*v+u)
                        slip=ease(u,.17,.68)
                        cross=ease(v,.69,.999)
                        angle=.073+.653*u+1.704*v+.038*sin(12*u+v)
                        radius=.103+.0068*sin(4*v+7*u)+.0033*cos(21*v+11*u)
                        lateral=.083+.142*d+radius*sin(angle)
                        x=-lateral+.077*cross+.022*slip*(1-v)
                        y=-d-.044*cross*slip-.013*sin(15*v+u)*cross
                        edge=.011+.0038*cos(17.3*u-3*v)+.0022*sin(37*v+15*u)
                        z0=.112+.111*d+radius*cos(angle)-.133*v**3-.026*slip
                        z=mix(max(z0,edge),edge,ease(v,.596,.897))
                        if u<.37:
                            x=mix(-(.052+.148*v),x,ease(u,0,.37))
                            y=mix(-.11+.15*v**2,y,ease(u,0,.37))
                            z=mix(.237-.029*v-.181*v**3,z,ease(u,0,.37))
                        z+=.0062*sin(14*u+13*v)*sin(pi*v)*ease(v,.962,.631)
                        z=max(z,.0053)
                vs.append((x,y,z))
        o=mesh('Hem over thighs',vs,grid(n,rows),r,a.root,smooth=True)
        thick(o,.0038);subdiv(o,1)
        line('Seam over leg',vs[::n],.0024,r,a.root,bz=False)
        if low:
            line('Pressing • bottom edge',vs[-n:],.00253,r,a.root,bz=False)
            line('Under folded lapel',vs[-2*n:-n],.00079,r,a.root,bz=False)
    if Set.shot in (33,34):
        # Loose portion of the rear vent visible beyond the hip.
        pts=[];m=48
        for j in range(37):
            t=j/36
            for i in range(m):
                q=i/(m-1)
                x=-.146+t*.239+.0093*sin(9*q+2*t)-.05*q
                y=-.086-.389*q-.019*sin(4*t+1.216*q)-.016*t
                z=.0077+.00384*cos(21.*q+3*t)+.00288*sin(18*t+14*q)+.0054*exp(-42*(q-.93)**2)*sin(21*t)
                z+=.018*exp(-((q-.864-.043*sin(4*t))/.073)**2)
                pts.append((x,y,max(.00397,z)))
        o=mesh('Coat • loose back vent',pts,grid(m,37),r,a.root,smooth=True)
        subdiv(o,1);thick(o,.00291)
        line('Stitch • curled hem',pts[m-1::m],.00212,r,a.root,bz=False)
