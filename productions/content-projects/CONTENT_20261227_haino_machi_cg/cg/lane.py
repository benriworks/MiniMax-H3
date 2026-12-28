"""Recessive residential view under the C18 long lens."""
from arcade import *
def projected(u,v,d):
    return V(((u-202.5)*d/1660.,d-8.267,1.413+(360.-v)*d/1660.))
def bare(p,width,length,slant,seed,n=6):
    rng=random.Random(seed)
    b=Batch('Dormant tree '+str(seed))
    bark=aged('Winter bark','362f2c','292328',(.091,.083,1),scale=5.215)
    def branch(a,dt,h,w,k):
        span=h*unit(dt)
        tip=a+span
        mid=a+.48*span+.069*h*V((rng.uniform(-.64,.64),rng.uniform(-.93,.93),0))
        b.pipe(a,mid+.22*w*unit(dt),w,bark,9 if w>.036 else 5)
        b.pipe(mid,tip,.821*w,bark,8 if w>.036 else 4)
        if not k:return
        f=rng.uniform(-1,1)
        for j in range(3 if k==n or (k>1 and f>-.13) else 2):
            base=tip if j!=2 or k==n else mid
            alpha=rng.uniform(0,pi2)
            spread=rng.uniform(.11,.36) if not j else rng.uniform(.307,.629)
            d=unit(dt)
            v=V((d.x*.81+spread*cos(alpha),d.y*.73+spread*sin(alpha),d.z*.74+rng.uniform(.06,.297)))
            fac=rng.uniform(.537,.762) if not j else rng.uniform(.414,.727)
            branch(base,v,h*fac,w*(.711 if not j else .496),k-1)
    branch(V(p),(slant,.02,1),length,width,n)
    b.done()
def siding(b,x,y,base,top,wide,length,direction,name):
    s=direction
    ivory=masonry('Weathered boards '+name,'adaba1',.796,.068,.649,11,.00231)
    wood=aged('Cornice '+name,'aea894','716b5b',(.342,.32,1),scale=7.684)
    sill=masonry('Timber trim','877e6f',.623,.047,.36,16.14,.003)
    slates=[masonry('Slate | '+col,col,.673,.135,.467,46,.0018) for col in ('293039','2e343c','242d35','30333c','363a3e')]
    rng=random.Random(881+round(y))
    cx=x+s*wide*.5
    b.b((cx,y+length*.5,(base+top)*.5),(wide,length,top-base),ivory)
    for z in np.arange(base+.05,top,.095):
        b.b((cx,y-.022,z),(wide,.023,.112),ivory,(-11,0,0))
        b.b((x-s*.025,y+length*.5,z),(.023,length,.112),ivory,(0,11*s,0))
    b.b((x-s*.022,y-.037,(base+top)*.5),(.069,.079,top-base+.02),wood)
    b.b((cx,y-.051,top-.086),(wide,.111,.172),sill)
    for i in range(3):
        z=top-1.533-i*1.791
        if z<base+.42:continue
        for ox in [1.24,2.42]:
            px=x+s*ox
            b.b((px,y-.036,z),(.882,.112,1.182),wood)
            b.b((px,y-.097,z),(.729,.025,.982),'242c33')
            b.b((px,y-.123,z-.105),(.711,.033,.045),sill)
            b.b((px,y-.145,z-.608),(.974,.158,.051),sill)
            b.b((px,y-.117,z),(.042,.063,1.014),sill)
        for oy in (.846,2.801):
            py=y+oy
            b.b((x-s*.042,py,z),(.083,.881,1.27),wood)
            b.b((x-s*.091,py,z),(.036,.71,1.137),'212632')
            b.b((x-s*.104,py,z),(.044,.781,.073),wood)
            b.b((x-s*.102,py,z),(.023,.059,1.122),wood)
    b.pipe((x+s*.42,y-.114,base),(x+s*.42,y-.114,top),.033,'545958')
    b.pipe((x+s*.42,y-.114,top-.182),(x+s*.42,y-.229,top+.004),.036,'565957')
    for z in np.arange(.69,top,.736):
        b.pipe((x+s*.42,y-.099,z),(x+s*.42,y-.126,z+.064),.041,sill)
    rise=1.61
    endx=x-s*.113
    b.geo([(x-s*.013,y,top),(x-s*.013,y+length,top),(x-s*.013,y+.5*length,top+rise)],[(0,1,2)],ivory)
    for side in [-1,1]:
        e=y+length*.5+side*(.5*length+.256)
        dist=abs(y+length*.5-e)
        slope=degrees(atan(rise/dist))
        b.b((cx,(y+length*.5+e)*.5,top+rise*.5),(wide+.316,hypot(dist,rise),.082),slates[3],(-side*slope,0,0))
        b.b((endx,(y+length*.5+e)*.5,top+rise*.5),(.09,hypot(dist,rise),.167),wood,(-side*slope,0,0))
        b.pipe((endx,e,top-.038),(x+s*wide,e,top-.038),.047,'6b706e',12)
        if side>0 or y>23:continue
        for i in range(29):
            at=(i+.497)/29.
            py=e+dist*at-.029;z=top+rise*at+.061
            for j in range(18):
                b.b((endx+s*(.091+j*.187-(i%2)*.081),py,z+rng.uniform(-.002,.002)),
                   (.183,.142,.023),rng.choice(slates),(slope-3.9,0,0))
    aw=1.746
    b.b((x+s*1.44,y-.396,top-1.427),(aw,.873,.086),'3e4242',(0,-14*s,0))
    b.b((x+s*1.44,y-.818,top-1.498),(aw,.04,.061),wood,(0,-14*s,0))
    for j in range(4):
        b.b((x+s*(.787+.31*j),y-.419,top-1.741+.083*j),(.067,.731,.095),wood)
def service():
    b=Batch('Poles, relays, transformer and service lines')
    t=aged('Pole grain','494039','252421',(.22,.32,.038),scale=8.6)
    steel=masonry('Steel • oxidized','555755',.666,.42,.48,19,.0012)
    case=aged('Relay box','656b73','494c49',(.16,.19,.037),scale=4.6)
    for i,(u,v,d,w) in enumerate([(16,-36,16.5,.082),(131,-13,23.6,.067),(181,139,37.43,.052),(86,106,49.6,.057)]):
        p=projected(u,v,d);p0=V((p.x-.063,p.y,0))
        b.pipe(p0,p,w,t,13)
        for f in np.arange(.65,1.0,.071):
            b.pipe(p0.lerp(p,f),p0.lerp(p,f+.0053),w+.009,steel,13)
        if i==1:
            q=p+V((.192,.011,-.936))
            b.b(q,(.247,.216,.452),case)
            b.b(q+V((0,0,.182)),(.277,.242,.096),steel)
            for s in (-1,1):
                b.b(q+V((-.111,.011,s*.164)),(.327,.14,.02),steel)
            line('Service drip loop',[q+V((.094,-.03,-.154)),q+V((.172,0,-.247)),
                q+V((.173,.012,-.126)),q+V((.121,0,-.106))],.009,'242424')
        at=p+V((0,0,-.278))
        b.b(at,(.603,.026,.041),t)
        for s in [-1,1]:
            tip=at+V((s*.286,0,-.05))
            b.pipe(tip,tip+V((s*.012,0,.117)),.028,steel)
        for j in range(3):
            r=p0.lerp(p,.754+j*.081)
            b.pipe(r,r+V((.084,.027,-.119)),.026,steel)
    b.done()
    for z,(u,v,x,y,d,h) in enumerate([(11,-7,411,72,16.5,.093),(13,-17,413,128,16.5,.11),
        (6,-12,132,23,16.5,.18),(8,177,48,156,16.91,.061),(124,88,414,122,26.6,.184),
        (13,-8,128,231,17.6,.48),(183,156,338,223,37.43,.367),(317,-17,401,19,17.65,.017)]):
        a=projected(u,v,d);q=projected(x,y,d+(.616 if z!=2 else 10.1))
        line('Copper lines',[a.lerp(q,t)-V((0,0,h*sin(pi*t))) for t in np.linspace(0,1,13)],.00452 if z not in (2,5) else .00728,'17191c')


def lane():
    b=Batch('Houses on both sides of the road')
    siding(b,1.554,13.204,.031,4.231,5.282,4.633,1,'R')
    siding(b,-2.197,14.633,.018,3.636,4.661,4.949,-1,'L')
    siding(b,1.43,22.625,.045,4.166,5.71,4.29,1,'R2')
    siding(b,-2.13,21.471,.026,3.491,5.43,4.37,-1,'L2')
    b.done()
    service()
    for i,(x,y,r,h,s,k) in enumerate([(-2.044,16.147,.052,3.601,.031,6),(-1.871,19.831,.061,3.351,-.071,6),
        (-2.613,24.813,.092,3.738,.041,6),(1.514,14.48,.058,3.402,-.067,7),
        (2.728,24.946,.09,4.167,-.015,6),(1.723,31.62,.058,2.463,-.076,6),
        (-2.31,35.433,.062,2.628,-.023,6),(-2.667,6.776,.0091,1.61,.004,4)]):
        bare((x,y,0),r,h,s,222+i*7,k)
    bare((-2.348,7.231,1.447),.012,.412,.819,848,5)
    bare((-2.255,7.191,1.57),.009,.376,.481,875,5)
    for i,(x,y,z,lean) in enumerate([(-1.55,16.221,2.911,.034),(-1.269,14.185,2.539,-.145),
        (-1.981,18.128,2.416,-.11),(1.523,15.,3.42,-.096),(1.412,12.7,3.381,-.241)]):
        bare((x,y,0),.034,z,lean,2727+i,7)
    area('Window light',(-.407,9.94,4.253),(2.,13.,3.171),'c9d3d8',233,2.841)
    road=mat('Bitumen • cold','293139',.849,.064,grain=.983,scale=63,bump=.0127)
    t=road.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    tc=next(n for n in t.nodes if n.type=='TEX_COORD')
    g=tc.outputs['Object']
    for j,sc in enumerate((.836,28.87,122.3)):
        no=variation(t,g,sc,4.693,.571,(-1372,423+332*j),.05)
        dark=ramp(t,no,[(.278,(.045,)*3),(.449,(.238,)*3),(.502,(.91,)*3),(.583,(1.568,)*3),(.709,(2.426,)*3)],(-1103,486+327*j))
        mix0=blend(t,bs.inputs['Base Color'].links[0].from_socket,dark,[.399,.868,.972][j],(-686+j*209,427+162*j),'MULTIPLY')
        t.links.new(mix0,bs.inputs['Base Color'])
    b=Batch('Asphalt • cracks and gravel')
    b.b((0,18,-.081),(21,69,.162),road)
    rng=random.Random(19)
    for y in [.812,3.63,-2.774,7.841]:
        py=y
        for j in range(111):
            u=py+rng.uniform(-.011,.011)
            x=-2.2+.041*j
            b.pipe((x,py,-.00089),(x+.041,u,.0001),rng.uniform(.0019,.0041),'16191e',5)
            py=u
    gravel=['172028','383937','424144','191e1d','676562','28292a','161c20']
    for j in range(9313):
        x=rng.uniform(-1.734,1.734) if j<7027 else rng.choice([-1,1])*rng.uniform(1.217,1.668)
        y=rng.uniform(-3.1,9.619)
        r=rng.uniform(.0021,.0082)
        a=rng.uniform(0.,pi2)
        p=V((x,y,-.0012))
        v=p+V((cos(a),sin(a),0))*r
        q=p+V((-sin(a),cos(a),0))*r*1.41
        b.geo([p,q,v,p+V((r*.22,r*.19,r*.83))],[(1,0,3),(0,2,3),(2,1,3)],rng.choice(gravel))
    for s in (-1,1):
        for j in range(1651):
            x=s*rng.uniform(1.39,2.43);y=rng.uniform(2.72,14.671)
            r=rng.uniform(.022,.106)
            h=rng.uniform(.006,.074)
            z=rng.uniform(0,.014)
            a=V((x,y,z));p=a+V((.011,r,.026));q=a+V((r*.39,r*.44,h));m=rng.choice(['4a3423','594236','252420','2a281d','664f32'])
            b.geo([a,p,q,a+V((-.018,.052,.041))],[(0,1,2),(1,0,3)],m)
            if j%5==0:
                b.pipe((x,y,0),(x+rng.uniform(-.06,.08),y+.018,h*3.1),.0036,'4b4624',4)
    b.done()
    sky('a8b6b9',.62,'dfd7bd','a4adb0')
