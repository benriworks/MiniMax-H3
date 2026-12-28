"""ACT II. The outbreak. Six short tracking shots and long-lens reactions."""
from arcade import *

def before():
    from arcade_walk import crowded
    crowded()

def streets(n):
    if n==13:before()
    elif n==14:drain()
    elif n==15:fall()
    elif n==16:stairway()
    elif n==17:procession()
    elif n==18:outrun()


def cloud(label,ctr,dims,m,drift=(.31,-.54,.09),start=.36,roll=0):
    o=plume(label,ctr,dims,m,rot=(0,0,roll))
    for f in Set.frames(12):
        t=timeat(f);k=t/5
        h=start+(1-start)*smooth(k)
        put(o,f,V(ctr)+V(drift)*k,(0,0,roll+7*k),(dims[0]*h,dims[1]*h,dims[2]*(.57+.43*h)))
    return o

def drain():
    from gutter import leak
    leak()


def fall():
    from after_market import emergency
    emergency()


def backstreet():
    r=random.Random(3528)
    b=Batch('Service alley')
    from gutter import patina
    wet=patina('Rain-dark asphalt',['0d0f0e','22272a','323635','737772'],.681,207.,.137,.0014)
    grout=aged('Stone','696963','303130',(.5,.97,.15),scale=5.6)
    mortar=aged('Old concrete','74757a','262830',(.746,.698,.462),scale=2.461)
    steel=aged('Galvanised','656767','39231b',(.991,1.387,.492),rough=.41,scale=11)
    trim=masonry('Metalwork','454a4a',.48,.37,.65,64,.003)
    lamp=mat('Entry light','d3e1de',glow=2.98)
    frames=glass()
    b.b((0,9.51,-.086),(11,37,.169),wet)
    for k in range(-2,9):
        b.b((0,k*1.245,-.001),(4.08,.01,.004),'201e21')
        for i in range(26):
            x=r.uniform(-1.67,.802);y=k*1.245+r.random()*1.243
            b.b((x,y,.001),(r.uniform(.007,.027),r.uniform(.005,.019),.003),r.choice(['474747','272622','191e21']),(1,4,r.uniform(0,180)))
    for s,x in ((1,1.061),(-1,-1.781)):
        b.b((x+s*1.27,10.143,5.66),(2.526,26.541,11.356),mortar)
        for j in range(5):
            y=j*5.586
            for k in range(4):
                z=k*2.74
                if s>0 and j<=1 and k<=1:continue
                b.b((x-s*.023,y,z+.032),(.048,5.598,.048),trim)
                if (not k and j==0) or (j==0 and s>0 and k<2):continue
                yy=y+r.choice([1.21,.716,1.813])
                b.b((x-.034*s,yy,z+1.317),(.113,1.364,1.693),trim)
                for t in (-1,1):
                    b.b((x-.098*s,yy+t*.301,z+1.317),(.052,.57,1.478),r.choice(frames))
                b.b((x-.124*s,yy,z+.513),(.206,1.444,.103),mortar)
            for v in (() if s>0 and j==0 else (.11,.29)):
                y1=y+v+2.102
                b.pipe((x-.091*s,y1,.06),(x-.091*s,y1,10.7),.054 if v<.2 else .022,trim)
                for z1 in range(3):b.pipe((x-.091*s,y1,2.5*z1+1.826),(x-.091*s,y1,2.5*z1+1.89),.064,steel)
            if s<0:
                if j<2:continue
                b.b((x+.018,y,2.341),(.44,.119,.129),trim)
                b.b((x+.208,y,2.307),(.114,.157,.113),lamp)
                if j==1 or j==2:point('Lamp',(x+.286,y,2.211),'f9ffc5',15,.11)
            else:
                yy=y+4.541
                b.b((x-.079,yy,3.603),(.128,1.143,2.53),trim)
                b.b((x-.137,yy,3.577),(.047,1.038,2.41),mortar)
                b.b((x-.202,yy-.391,3.241),(.116,.176,.051),steel)
    for j in range(70):
        z=.115*j
        b.b((-1.78,4.106,z),(.011,14.032,.008),'474740')
        for k in range(-11,30):
            b.b((-1.78,k*.347+.172*(j%2),z+.056),(.011,.008,.114),'43453f')
    for a in range(4):
        x=.072+a*.036
        b.b((1.059-x,2.983,4.783),(.016,14,.019),trim)
    b.b((0,19.3,4.936),(12,3,9.871),grout)
    for x in np.arange(-2.94,3.94,1.597):
        for z in [1.6,4.891,7.33]:
            b.b((x,17.797,z),(.942,.091,1.702),trim)
            b.b((x,17.701,z),(.808,.126,1.514),r.choice(frames))
    for s in (1,):
        for j in range(2):
            x=1.003*s-.37;y=6.127+4*j+s*1.66
            b.b((x,y,.444),(.648,.688,.834),'2b3935')
            b.b((x,y,.883),(.682,.712,.081),trim)
            b.b((x,y-.21,.936),(.221,.059,.077),steel)
    b.done(.0021)
    area('Shaft of daylight',(-.662,3.31,7.648),(.474,2.37,1.657),'dbebff',366,3.516)
    area('End of alley',(.02,13.26,5.352),(0,10.156,1.501),'f8f9ff',763,4.15)
    area('Reflected sky',(-.92,-2.689,3.896),(.568,.608,1.508),'c0d2e6',106,2.52)
    sky('9eb3cb',.457,'ebf5ff','7e8ea6')

def stairway():
    from fire_escape import climb
    with group('Fire escape • alley'):backstreet()
    climb()

def roof_slope(b,p,w,d,pitch,m,ridge=True):
    x,y,z=p
    b.b((x,y,z),(w,d,.103),m,(-pitch,0,0))
    dz=tan(R(pitch));d*=cos(R(pitch))
    n=ceil(w/.226);m0=ceil(d/.245)
    near=pitch>=0 and d>.984
    if near:
        # Half-round caps and curved lapped pans catch the wet sky at different angles.
        r=random.Random(round(abs(d*141)+32*w+19*z))
        dw=w/n;rho=d/m0
        for j in range(n):
            u=x-w/2+j*dw
            b.pipe((u,y-d/2,z+d*dz/2+.059),(u,y+d/2,z-d*dz/2+.059),.037,m,12)
            for k in range(m0):
                y1=-d*.5+rho*k;y2=y1+rho
                h=.065+r.uniform(-.006,.004)
                q=[(0,.009),(.114,.003),(.27,-.001),(.556,-.004),(.815,.0),(1,.009)]
                a=[(u+i*dw,y+v,z-v*dz+h+rise+vv) for v,vv in [(y1,-.003),(y2-.019,.018),(y2+.003,.0165),(y2+.007,-.023)]
                     for i,rise in q]
                b.geo(a,grid(len(q),4,False),m)
                b.pipe((u,y+y2-.026,z-dz*(y2-.026)+.059),(u,y+y2-.004,z-dz*(y2-.004)+.059),.041,m,10)
    else:
        for j in range(n):
            u=x-w/2+(j+.5)*w/n
            b.pipe((u,y-d/2,z+d*dz/2+.049),(u,y+d/2,z-d*dz/2+.049),.047,m,9)
    if ridge:b.pipe((x-w/2,y-d/2,z+d*dz/2+.109),(x+w/2,y-d/2,z+d*dz/2+.109),.114,m,12)

def old_houses():
    r=random.Random(71)
    roof=masonry('Blue-black kawara','14191f',.198,.112,.849,117,.00492)
    rt=roof.node_tree;bp=next(n for n in rt.nodes if n.type=='BSDF_PRINCIPLED')
    uvw=next(n for n in rt.nodes if n.type=='TEX_COORD').outputs['Object']
    vn=variation(rt,uvw,8.683,6.73,.71,(-913,-618),.239)
    shine=ramp(rt,vn,[(.318,(.763,)*3),(.493,(.469,)*3),(.571,(.18,)*3),(.623,(.104,)*3)],(-464,-526))
    rt.links.new(shine,bp.inputs['Roughness'])
    socket(bp,'Specular IOR Level',.238)
    plaster=aged('Lime plaster','aaa394','444645')
    timber=aged('Damp cedar','3b302a','131315',(.172,1,.693))
    shutters=masonry('Lattice','332c27',.59,.14,.65,12,.002)
    shade='171d23'
    trim='252726'
    glow=mat('Through the panels','ece3b5',glow=2.331)
    b=Batch('Wet stone paving')
    wet=masonry('Wet slate','565d5f',.261,.201,.77,63,.0027)
    # Patches of standing water interrupt the roughness of the road.
    t=wet.node_tree;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    tc=next(n for n in t.nodes if n.type=='TEX_COORD')
    up=variation(t,tc.outputs['Object'],1.38,4.46,.611,(-748,499),.194)
    ref=ramp(t,up,[(.32,(.44,)*3),(.48,(.35,)*3),(.577,(.128,)*3),(.71,(.063,)*3)],(-356,545))
    t.links.new(ref,p.inputs['Roughness'])
    b.b((0,4.235,-.056),(17,38,.112),wet)
    for j in range(-7,16):
        b.b((0,j*1.476,.0001),(7.6,.012,.001),shade)
        for s in (-1,1):
            b.b((s*(3.534 if s>0 else 2.846 if j<=1 else 2.58),j*1.476,.066),(.747,1.461,.13),shutters)
            b.b((s*(3.167 if s>0 else 2.476 if j<=1 else 2.206),j*1.476,.082),(.101,1.461,.161),wet)
    b.done()
    for s in (-1,1):
        for i in range(-1,4):
            x=([3.34,2.849,2.597,2.429,2.427][i+1]*s if s<0 else 3.942)
            y=i*6.106
            node=empty('Machiya house',(x,y,0),rot=(0,0,s*90))
            b=Batch('Two storeys',node)
            h=5.646+r.uniform(-.329,.372)
            if i==0 and s<0:h-=1.61
            b.b((0,-3.242,h/2),(6.03,6.49,h),plaster)
            b.b((0,.018,1.37),(6.023,.11,2.681),timber)
            b.b((0,.083,.23),(5.993,.216,.452),shutters)
            for j in range(-3,4):
                b.b((j,.118,h/2),(.126,.152,h),timber)
                if j==3:continue
                b.b((j+.5,.11,1.455),(.813,.035,1.886),
                      glow if ((i==0 and j<0 or i==2 and j>0) and s<0) else shade)
                b.b((j+.5,.029,h-1.353),(.78,.069,1.46),shade)
                for k in range(9):
                    b.b((j+.133+.091*k,.159,1.45),(.046,.036,2.032),shutters)
                for k in range(4):
                    b.b((j+.151+.233*k,.073,h-1.354),(.042,.061,1.56),timber)
            for z in [.361,2.463,2.776,h-2.113,h-.56,h-.179]:
                b.b((0,.106,z),(6.115,.213,.109),timber)
            for z,ep in [(2.588,1.21),(h,.82)]:
                for j in range(-10,11):
                    b.b((j*.296,.454,z),(.075,ep,.097),timber,(-15,0,0))
                b.b((0,ep-.146,z-.088),(6.17,.087,.174),shade)
            roof_slope(b,(0,.575,2.856),6.194,1.481,16,roof,False)
            roof_slope(b,(0,-1.408,h+.81),6.208,4.669,21,roof)
            roof_slope(b,(0,-5.77,h+.791),6.208,4.667,-21,roof,False)
            for u in [-2.813,2.716]:
                b.pipe((u,.235,.144),(u,.235,h+.02),.049,trim,9)
                for z in np.arange(.462,h-1,.816):b.pipe((u,.235,z),(u,.235,z+.061),.062,trim,9)
            b.done()
    b=Batch('Foreground eaves')
    roof_slope(b,(.1,-10.177,6.497),12.085,2.61,21,roof,False)
    b.done()
    # The facades, lamp controls, footsteps and the cloud are kept separate.

def procession():
    from watchers import alley
    with group('Old district'):
        old_houses()
    alley()

def empty_street():
    from lane import lane
    lane()

def flutter(a):
    m=texcloth('Black wool coat','171c25')
    parts=[]
    for s in [-1,1]:
        vs=[]
        for v in np.linspace(0,1,12):
            for h in np.linspace(0,1,17):
                b=-1.026+h*2.563-.112*v
                w=(.201+.049*v)*cos(b)+.018*v*sin(h*pi*4)
                j=(.171+.041*v)*sin(b)+.108*v*v
                z=.316-.431*v+.015*v*sin(2*pi*h)+.009*v*sin(13*h+.4)
                j+=.054*v+.016*h*v
                w*=1.+.017*sin(28*h+6*v)
                w*=.612+.388*ease(v,0,.267)
                j*=.617+.383*ease(v,.003,.362)
                vs.append((s*w,j,z))
        o=mesh('Jacket tail',vs,grid(17,12),m,a.body,smooth=True);subdiv(o,1);thick(o,.006)
        co=[]
        for j,p in enumerate(vs):
            x,y,z=p;v=1-z/.319
            co.append((x*(1+.213*v*v),y+.072*v*v,z+.057*v*v))
        parts.append(skey(o,'Flight',co))
    tie=next(o for o in a.body.children if o.name.startswith('Tie'))
    a.face.scale=(1.008,1.032,1.015)
    a.width=1.039
    for o in a.body.children:
        if o.name.startswith('Shirt collar'):o.hide_render=True
    wool=texcloth('Lapel • twill','171c24',.738,79)
    poplin=texcloth('In the wind','8c9294',.481,87)
    # A curved placket and notched lapels, with seam rolls flowing down the chest.
    for s in (-1,1):
        rings=[(.543,.051,-.091,.067,-.058),(.524,.067,-.133,.108,-.084),(.491,.075,-.176,.141,-.092),
           (.451,.101,-.183,.159,-.113),(.443,.099,-.187,.122,-.148),(.435,.104,-.188,.169,-.118),
           (.406,.107,-.189,.171,-.097),(.365,.112,-.19,.156,-.115),(.327,.099,-.196,.138,-.164),
           (.253,.092,-.196,.128,-.14),(.167,.111,-.179,.136,-.102),(.081,.138,-.15,.17,-.062)]
        vs=[]
        for z,x,y,x1,y1 in rings:
            for u in np.linspace(0,1,9):
                vs.append((s*(x+u*(x1-x)),y+u*(y1-y)-.013*sin(pi*u),z-.019*sin(pi*u)*z+.012*ease(z,.296,.541)*u))
        panel=mesh('Notched lapel',vs,grid(9,len(rings)),wool,a.body,smooth=True)
        subdiv(panel,2);thick(panel,.006)
        line('Rolled edge',vs[::9],.0024,'151923',a.body)
    lathe('Belt',[(.003,.188,.146,-.031),(.009,.189,.154,-.034),(.045,.189,.158,-.034),
       (.049,.187,.154,-.034)],'191a1c',a.body,n=60,soft=1)
    for s in (-1,1):
        box('Leather band',(s*.031,-.196,.028),(.005,.008,.034),'464237',a.body,.002)
        box('Brushed brass',(0,-.196,.028+s*.017),(.063,.008,.005),'645b48',a.body,.002)
    a.torso.scale.x=.923
    for o in a.face.children:
        if o.name.startswith('Short cut'):
            o.scale=(.981,.967,.751);o.location.z+=.006
        if o.name.startswith('Breeze'):o.scale=(1,.957,.894)
    m0=texcloth('Combed fringe','131522',.676,189)
    rng=random.Random(136)
    for s in [-1,1]:
        ball('Sideburns',(.071*s,.005,.067),(.012,.059,.052),m0,a.face,rot=(7,-9*s,1*s))
        for k in range(37):
            q=k/36
            x=(q-.42)*.085;h=rng.uniform(-.011,.012)
            line('Swept locks',[(x,-.069,.098+h*.66),(x+.021*s,-.071,.126+h),(.065*s,-.016,.119+h),
             (.089*s,.032,.081+h)],.00481,m0,a.face,1,True,False,[.745,1,.67,.087])
        for k in range(19):
            x=rng.gauss(0,.027)
            line('Receding hairline',[(x,-.08,.089+.004*cos(291*x)),(x+.017*s,-.08,.124+rng.random()*.014),
             (x+.019*s,-.033,.136+rng.random()*.022),(.055*s,.047,.124)],.0027,m0,a.face,1,True,False,[.603,1,.71,.061])
    vs=[];fs=[];rng2=random.Random(1818)
    from detail import face_surface
    sk=face_surface(a)
    for s in [-1,1]:
        for i in range(1507):
            x=rng2.uniform(.0006,.0587);z=rng2.uniform(-.052,.001)
            if z>-.017 and x<.021 and not -.013<z<-.0065:continue
            if (z<-.046 and x>.019) or (x>.033 and z<-.036):continue
            p=sk(s*x,z,.000285);w=rng2.uniform(.00011,.00057)
            if p.y>-.018 or abs(p.y+.055)<1e-7:continue
            j=len(vs)
            vs.extend((p+V((w,0,0)),p+V((-w,0,0)),p+V((s*w*.712,-.00019,-rng2.uniform(.00056,.00165)))))
            fs.append((j,j+1,j+2))
    mesh('Evening stubble',vs,fs,mat('Stubble','231f22',.617,alpha=.574),a.face,smooth=True)
    shirting=texcloth('Crumpled poplin','81898e',.716,99)
    vs=[]
    for j in range(57):
        v=j/56;w=.111+.01*sin(4.8*v)+.021*cos(3*v)+.0057*cos(16*v)-.033*ease(v,.822,1.)
        for i in range(29):
            u=i/14-1
            y=-.173-.011*sin(pi*v)+.017*u*u+.00149*cos(v*31+u*4.643*cos(5.181*v))+.00083*sin(v*77-u*5.749*sin(8*v))+.00171*cos(v*57+u*7.826*sin(v*4.23))*abs(u)**.53
            y+=.048*ease(v,.674,1.)+.022*u*u-.017*exp(-((v-.097)/.143)**2)
            y+=.00431*cos(v*53+u*7.434-1.71*sin(14.2*v))+.0093*sin(69*v+u*12.39)*abs(u)**1.3
            vs.append((w*u,y,.042+.472*v+.017*cos(3.142*u)*ease(v,.8,1.)))
    shirt=mesh('Wind in the shirt',vs,grid(29,57),shirting,a.body,smooth=True)
    thick(shirt,.003)
    lathe('Wind collar',[(.473,.076,.109,-.042),(.513,.086,.086,-.038),
          (.53,.077,.081,-.039),(.547,.058,.069,-.019)],shirting,a.body,n=46,soft=1)
    for s in [-1,1]:
        pts=[]
        for z,x,y,x1,y1 in [(.548,.049,-.098,.064,-.036),(.531,.026,-.152,.073,-.112),
                            (.502,.013,-.177,.081,-.154),(.478,.051,-.184,.087,-.171),
                            (.466,.074,-.189,.088,-.181),(.453,.083,-.188,.088,-.188)]:
            for u in np.linspace(0,1,7):
                pts.append((s*(x+(x1-x)*u),y+(y1-y)*u-.01*sin(pi*u),z+.004*cos(3.*u)))
        o=mesh('Collar open',pts,grid(7,6),poplin,a.body,smooth=True)
        subdiv(o,1);thick(o,.0047)
        line('Shoulder line',[(s*.061,-.094,.488),(s*.168,-.069,.457),(s*.204,-.042,.437)],.0062,'15181d',a.body)
    for o in a.body.children:
        if o.name.startswith('Knot'):o.location=(0,-.188,.48);o.scale=(.77,.929,.687)
        if o.name.startswith(('Shirtfront','Fold','Lapel','Shirt collar')):o.hide_render=True
        if o.name.startswith('Wind collar'):o.scale=(.966,.908,.944)
    tie.hide_render=True;tie.hide_viewport=True
    pts=[]
    for j in range(24):
        u=j/23
        w=.014+.018*u
        y=path(u,(0,-.183),(.263,-.204),(.36,-.205),(.736,-.212),(1,-.241))
        for g in (-1,0,1):pts.append((w*g,y+g*g*.004,.481-.427*u+abs(g)*.023*u**11))
    cloth=mesh('Wind in the tie',pts,grid(3,24),texcloth('Black silk','11191f',.46,174),a.body,smooth=True)
    thick(cloth,.004);subdiv(cloth,2)
    waves=[]
    for s in (-1,1):
        co=[]
        for j,(x,y,z) in enumerate(pts):
            u=(j//3)/23
            co.append((x+s*.059*u*u+.008*sin(pi*u)*s,y-.061*u**1.6,z+.022*u**3))
        waves.append(skey(cloth,'Crosswind '+str(s),co))
    for f in Set.frames(2):
        t=timeat(f)
        for j,k in enumerate(parts):
            k.value=.447+.436*sin(8.265*t+j*pi-1.15);key(k,f,'value')
        for j,k in enumerate(waves):
            k.value=.427+.375*cos(10.46*t+pi*j+.228)*(.698+.292*cos(t*8.5))
            key(k,f,'value')

def outrun():
    with group('Edge of town'):empty_street()
    with group('The infected'):
        from stragglers import back_row,walk_into_light
        for i in range(10):
            if i>=4:back_row(i);continue
            a=Actor(['sick','sick2'][i%2],wind=.339,fine=False)
            if i in [0,1,2,3]:
                a.root.scale=[(.97,1,1.026),(1.112,1.06,1.081),(.962,1.02,1.043),(1.03,.974,.985)][i]
                m=masonry('Coat worn '+str(i),['222d36','493d2c','3f4544','161c21'][i],rough=.81,grain=.932,scale=18,bump=.004)
                a.torso.material_slots[0].material=m
                for s in [-1,1]:
                    a.rig.objects['arm',s].material_slots[0].material=m
                    box('Coat pocket',(.134*s,-.097,.136),(.088,.037,.083),m,a.body,.014,(0,0,s*38))
                    for child in a.body.children:
                        if child.name.startswith('Raincoat'):child.material_slots[0].material=m
                a.face.scale=(1.082,1.08,1.08)
                for obj in a.face.children:
                    if obj.name.startswith('Short cut'):obj.scale.z=.68+.066*i
                dark='151919'
                if i in (0,2):
                    for s in (-1,1):
                        line('Turned collar',[(s*.089,.021,.52),(s*.136,-.092,.488),(s*.067,-.172,.341)],.038,m,a.body,radii=[.931,1,.076])
                    patch=texcloth('Torn shirt','373935',.563,76)
                    for z in (.124,.255,.331):cyl('Shirt stud',(.01,-.172,z),.007,.009,dark,a.body,n=8,rot=(90,0,0))
                if i in [2,3]:
                    for ob in a.face.children:
                        if ob.name.startswith(('Breeze','Short cut')):
                            ob.scale=(.961 if i==2 else 1,.939 if i==2 else 1.021,.836 if i==2 else .943)
                for child in a.body.children:
                    if child.name.startswith(('Shirtfront','Lapel')):
                        child.material_slots[0].material=masonry('Rags '+str(i),['313741','454643','555754','444343'][i],.716,.021,.911,16,.0061)
                for side in (-1,1):
                    line('Ragged collar',[(side*.047,-.103,.514),(side*.104,-.122,.457),
                         (side*.059,-.175,.341),(side*.029,-.152,.204)],.024,m,a.body,radii=[.173,1,.63,.069])
                    for j in range(4):
                        z=.091*j+.014
                        pts=[(side*.082,-.148,z+.009),(side*.133,-.112,z+.032),(side*.147,-.087,z+.075)]
                        line('Folded denim',pts,.011,m,a.body,radii=[.417,1,.291])
                    for j in range(5):
                        z=.423-.068*j
                        line('Placket wear',[(side*.028,-.184,z+.021),(side*.017,-.173,z),
                              (side*.005,-.169,z-.028)],.0096,'313536',a.body,radii=[.084,.999,.193])
                if i==2:a.torso.scale=(.964,1.083,1.017)
                walk_into_light(a,i,m)
    with group('Cloud and cold sun'):
        m=vapor_material('Cloud in distance','f5f19d',1.426,.872,6.276,.425,(.037,-.088,.052))
        m2=vapor_material('Dust','adb197',.713,.448,6.366,.433,(-.087,-.083,.052))
        cloud('Low',(-.136,10.987,1.174),(12.561,8.718,5.527),m,(.167,-1.061,.322),.923)
        cloud('Further',(2.56,16.196,1.469),(13.164,11.196,5.933),m,(-1.197,-.771,.263),.962)
        cloud('Haze',(.139,7.31,1.27),(7.817,4.331,3.229),m2,(-.884,-.236,0),.928)
        cloud('Across a garden',(-1.016,9.711,1.314),(5.621,4.411,4.934),m,(-.371,-.476,.076),.941)
        area('Daylight',(-.28,7.63,6.259),(0,3.834,1.228),'f8edd9',641,3.452)
        area('Bounce',(-2.886,-1.502,5.43),(.591,2.541,1.26),'d5d9df',249,3.96)
    with group('The man in front'):
        a=Actor('runner',wind=.644)
        flutter(a)
        k=area('Key for the runner',(-1.714,-2.3,3.357),(0,0,1.477),'d8dfed',125,2.084)
        area('Front fill',(-3.5,.774,4.011),(.023,3.422,1.497),'d2d8e8',468,4.27)
    from race import run_front
    run_front(a,k)
