"""The residential district. Tiled roofs, kerbs, low voltage lines and apartment blocks."""
from atmos import *
GROUND=-11.6

def masonry(label,c,rough=.78,metal=.0,grain=.53,scale=11,bump=.002):
    return mat(label,c,rough,metal,grain=grain,scale=scale,bump=bump)
def aged(label,c,stain='5c574e',stretch=(1,1,.12),rough=.83,scale=3.2):
    m=mat(label,c,rough,grain=.45,scale=24,bump=.0034)
    if m.get('old'):return m
    m['old']=True;t=m.node_tree;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    tc=next(n for n in t.nodes if n.type=='TEX_COORD')
    a=vectorop(t,'MULTIPLY',tc.outputs['Object'],stretch,(-960,-535))
    n=variation(t,a,scale,6,.66,(-750,-560),.13)
    s=ramp(t,n,[(.31,(.8,)*3),(.392,(.48,)*3),(.48,(.066,)*3),(.56,(.022,)*3),(.71,(.34,)*3)],(-492,-530))
    col=blend(t,p.inputs['Base Color'].links[0].from_socket,stain,s,(-219,415))
    t.links.new(col,p.inputs['Base Color'])
    return m
def lit_windows():
    return [mat('Window '+c,c,.33,.13,glow=g*(.48 if Set.shot in (1,2,3) else 1.)) for c,g in [('ffc064',2.9),('ffe6ae',1.7),('ffe1be',.63),('ffbd7e',.83),('aecbe0',.67)]]
def paint():
    return [masonry('Stucco '+c,c,grain=.34,scale=6) for c in ('ddd3c7','aa9783','c5bbab','b1b5b0','887f77','d4d2c5','aeaea8','a59488','737b86','baa28e')]
def tile():
    return [masonry('Tile '+c,c,.676 if Set.shot in (1,2,3) else .42,.12 if Set.shot in (1,2,3) else .24,.56,23,.003) for c in ('354963','253745','273446','253545','47505f','4a555f','4d5260','564b4f','343840','594339','354d57')]
def glass():
    return [mat('Dusk pane '+c,c,.24,.39) for c in ['30343b','434a54','506075','3e4552','273342','1e2530']]
def hiproof(b,z,w,d,r,roof,eave,detail=True,hip=True):
    # Four planar faces meet at a tiled ridge. Hipped short ends vary with the plot.
    x=w/2+.44;y=d/2+.48
    a=x-min(x*.78,y*.93) if hip else x
    h=y*r
    vv=[(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z),(-a,0,z+h),(a,0,z+h)]
    b.geo(vv,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],roof)
    b.b((0,0,z-.104),(2*x,2*y,.184),eave)
    b.b((0,0,z+h+.068),(a*2+.087,.23,.149),roof)
    for s in (-1,1):
        b.b((0,y*s,z-.106),(2*x+.11,.13,.18),roof)
        b.b((s*x,0,z-.110),(.12,2*y,.19),roof)
        for k in (-1,1):
            b.pipe((a*s,0,z+h+.055),(x*s,k*y,z+.038),.093,roof,6)
    if not detail:return
    for s in (-1,1):
        for j in range(1,max(3,round(2*x/.292))):
            u=-x+j*(x*2/round(2*x/.292));v0=max(0,(abs(u)-a)/(x-a+1e-9))*y
            b.pipe((u,s*v0,z+r*(y-v0)+.013),(u,s*y,z+.013),.026,roof,5)
        for j in range(1,round(y/.341)):
            v=j*y/round(y/.341);u=a+(x-a)*(v/y)
            b.b((0,s*v,z+r*(y-v)+.015),(2*u,.027,.029),roof)
        if hip:
            for j in range(1,round(y*2/.316)):
                v=-y+j*y*2/round(y*2/.316)
                u=a+(x-a)*abs(v)/y
                b.pipe((u*s,v,z+r*(y-abs(v))+.018),(x*s,v,z+.017),.024,roof,5)
def house(i,rng,low=False,lit=.24):
    w=rng.uniform(6.2,8.5);d=rng.uniform(5.5,7.6)
    c=rng.choice(paint());roof=rng.choice(tile())
    if i==6 and Set.shot in (1,2,3):roof=masonry('Smoked glazed ceramic','545f72',.521,.128,.55,36,.0037)
    awning=rng.choice(['50535c','d6cebf','887e78','424856'])
    frame=rng.choice(['544843','2e3133','353535','999fa3','3c3e44'])
    dark=glass();warm=lit_windows()
    level=2 if rng.random()>.13 else 3
    h=rng.uniform(2.48,2.77);top=level*h+.2
    b=Batch('Machiya | %02d'%i)
    b.b((0,0,top/2),(w,d,top),c)
    b.b((0,0,.18),(w+.16,d+.16,.36),'757575')
    hiproof(b,top,w,d,rng.uniform(.275,.46),roof,awning,not low,rng.random()>.25)
    for j in range(level):
        b.b((0,0,j*h+.22),(w+.036,d+.036,.086),awning)
        for s in [-1,1]:
            for k in (-1,0,1):
                p=(k*w*.314,(d*.5+.036)*s,j*h+1.51)
                u=.65 if j==0 and k==0 else .885
                a=1.04 if j==0 and k==0 else .69
                b.b(p,(u*2,.09,a*2),frame)
                if j==0 and k==0:continue
                b.b((p[0],p[1]+.052*s,p[2]),(u*2-.132,.021,2*a-.143),rng.choice(warm) if rng.random()<lit else rng.choice(dark))
                b.b((p[0],p[1]+.065*s,p[2]),(.055,.04,2*a),frame)
                if not low:
                    b.b((p[0],p[1]+.117*s,p[2]+a+.06),(u*2+.25,.44,.085),awning)
                    b.b((p[0],p[1]+.063*s,p[2]-a),(u*2+.16,.18,.094),frame)
                    if rng.random()<.23:b.b((p[0]+u*.64,p[1]+.086*s,p[2]),(.66,.044,1.31),awning)
            if not low or j>0:
                for y in (-1.46,1.46):
                    b.b((s*(w/2+.01),y,1.63+j*h),(.08,1.28,1.09),frame)
                    b.b((s*(w/2+.07),y,1.63+j*h),(.043,1.11,.94),rng.choice(warm) if rng.random()<lit*.52 else rng.choice(dark))
        if j==0 and not low:
            b.b((0,-d/2-.56,2.52),(w+.12,1.37,.22),roof,(8,0,0))
            b.b((0,-d/2-.44,.15),(2.31,1.02,.3),'9b9088')
            b.b((.71,-d/2-.06,1.96),(.13,.21,.19),rng.choice(warm))
        if j==1 and rng.random()<.65:
            b.b((0,-d/2-.431,h+.34),(w*.87,1.071,.192),awning)
            b.b((0,-d/2-.99,h+1.25),(w*.87,.083,.074),frame)
            b.b((0,-d/2-.99,h+.712),(w*.87,.083,.525),c)
            if not low:
                for x in np.arange(-w*.43,w*.43,.32):
                    b.b((x,-d/2-.99,h+.86),(.045,.041,.85),frame)
    if not low:
        for s in (-1,1):
            b.b((s*(w/2-.058),-d/2-.12,top/2),(.103,.124,top),awning)
            b.b((s*(w/2+.125),.0,.726),(.29,.916,.792),'c8c6bc')
        if rng.random()>.24:
            b.b((-.68,.55,top+1.59),(.044,.044,3.53),frame)
            b.b((-.68,.55,top+3.15),(1.21,.036,.042),frame)
            for v in range(-3,4):b.b((-.68+v*.179,.55,top+3.15),(.026,.74-abs(v)*.08,.029),frame)
        b.b((0,3.98,.58),(9.42,.19,1.161),rng.choice(paint()))
        b.b((4.54,0,.499),(.12,7.93,1.),'807d7c')
    return b.done()

def apartments(i,rng,lit=.29,low=False):
    w=rng.uniform(10,16);d=rng.uniform(7.75,11.2);n=rng.randint(3,7);top=n*2.67
    b=Batch('Apartment block | %02d'%i);m=rng.choice(paint());frame=rng.choice(['655e56','596067','77756c'])
    b.b((0,0,top/2),(w,d,top),m)
    b.b((0,0,top+.11),(w+.27,d+.27,.27),frame)
    b.b((w*.25,.7,top+1.24),(3.1,3.6,2.5),m)
    b.b((w*.24,.4,top+3.29),(.081,.081,3.),frame)
    panes=glass();glow=lit_windows()
    for floor in range(n):
        z=floor*2.67+1.35
        for s in [-1,1]:
            for x in [-.38,-.14,.115,.374]:
                a=.69 if low else .94
                pane=rng.choice(panes) if rng.random()>lit else rng.choice(glow)
                b.b((x*w,s*(d/2+.031),z),(a*2,.09,1.39),pane)
                if not low:b.b((x*w,s*(d/2+.089),z),(.055,.05,1.39),frame)
            for y in [-.26,0,.26]:
                pane=rng.choice(panes) if rng.random()>lit*.63 else rng.choice(glow)
                b.b((s*(w/2+.03),y*d,z),(.091,.92,1.23),pane)
            if not low or s>0:
                b.b((0,s*(d/2+.46),z-1.17),(w+.12,1.12,.15),frame)
                b.b((0,s*(d/2+1.04),z-.834),(w+.13,.144,.594),m)
                for x in [-.49,.0,.49]:b.b((x*w,s*(d/2+.47),z),(.087,1.172,2.67),m)
    return b.done()

def place(proto,loc,rot=0,sc=1):
    o=obj(proto.name.split('.')[0],proto.data,loc)
    o.rotation_euler.z=R(rot)
    o.scale=(sc,sc,sc) if isinstance(sc,(float,int)) else sc
    return o
def remove_proto(obs):
    for o in obs:bpy.data.objects.remove(o,do_unlink=True)
def town(gnd=GROUND,seed=178,variant=0,radius=6,lights=.27,lanes=True,clear=0,cutout=None,waterworks=False):
    opening=Set.shot in (1,2,3)
    roofline=4<=Set.shot<=12
    if opening:
        lights=.221
    rng=random.Random(seed)
    with group('District • tiled roofs'):
        prototypes=[house(i,rng,i>=11,lights) for i in range(22)]
        b=Batch('Street grid')
        asphalt=masonry('Road surface','393b40',.71,grain=.63,scale=24,bump=.003)
        b.b((0,0,gnd-.181),(363,363,.33),asphalt)
        for j in range(-radius-1,radius+2):
            for i in range(-radius-1,radius+2):
                x=11.48*i+1.28;y=10.84*j+.52
                if clear and abs(x)<clear and abs(y)<clear:continue
                if abs(y)<9.45 and -10<x<22:continue
                if cutout and cutout(x,y):continue
                if abs(y)<4 and abs(x)<27 and variant:continue
                xc=x+rng.uniform(-.31,.31);yc=y+rng.uniform(-.43,.43)
                dist=hypot(x,y)
                p=rng.randrange(11) if dist<32 else rng.randrange(11,22)
                turn=rng.choice([0,90,180,270])+rng.choice([0,0,0,.6,-.8])
                sc=(rng.uniform(.94,1.03),rng.uniform(.96,1.02),rng.uniform(.89,1.09))
                if opening:
                    if (i,j)==(0,4) or y<-5.5:continue
                    if i==0:xc-=.887
                    if i==1:xc+=1.062
                    if (i,j)==(0,1):
                        p=6;xc=-.428;yc=11.824;turn=-12.61
                        sc=(1.207,1.134,12.270/np.percentile([v.co.z for v in prototypes[p].data.vertices],93.21))
                    elif j>=1:
                        sc=(sc[0],sc[1],sc[2]*(1+.091*abs(cos(.812*i+1.451*j))))
                if Set.shot==7 and (i,j)==(-1,1):
                    p=6;turn=-17.34;xc=-10.965;yc=10.92
                    sc=(1.18,1.14,12.112/np.percentile([v.co.z for v in prototypes[p].data.vertices],93.21))
                place(prototypes[p],(xc,yc,gnd),turn,sc)
                if dist<45:
                    b.b((x,y,gnd+.012),(9.86,9.14,.126),'807c74')
                    b.b((x-4.94,y,gnd+.081),(.15,9.12,.12),'a39f94')
        remove_proto(prototypes)
        if lanes:
            for x in np.arange(-48,53,11.48):
                for k in range(-11,12):
                    if abs(x)<21 and abs(k)<2:continue
                    b.b((x-2.48,k*4.02,gnd+.009),(.059,1.89,.014),'bbb7a3')
        b.done()
        towers=[apartments(i,rng,lights,i>3) for i in range(10)]
        for i in range(0 if waterworks or opening or roofline else 39):
            a=pi2*(i+rng.uniform(-.22,.22))/39
            d=rng.uniform(99,169)
            x=d*cos(a);y=d*sin(a)
            place(towers[rng.randrange(4,10)],(x,y,gnd),rng.choice([0,90]),(1.3,1.2,rng.uniform(.36,.94)))
        for x,y in [(-62,29),(-52,-40),(67,-6),(22,52),(63,36),(-9,-67),(-46,69),(81,12)]:
            if (opening or roofline) and (y<0 or y>20):continue
            place(rng.choice(towers[:4]),(x,y,gnd),rng.choice([0,180]),(.89,1.07,rng.uniform(.36,.72)))
        if not waterworks and not opening and not roofline:place(towers[2],(-2.1,63,gnd),0,(.77,.88,.985))
        if not opening and not roofline:place(towers[1],(-59,9.6,gnd),90,(.52,.84,.73))
        remove_proto(towers)
        # Beyond the detailed district, low skylines recede into a serrated mountain range.
        dist=Batch('Distant roofs')
        near=paint();top=glass()
        for i in range(0 if waterworks else 538):
            a=i*2.399963;d=rng.uniform(86,157)
            x=d*cos(a);y=d*sin(a);h=rng.uniform(5.4,12.25)
            m=rng.choice(near)
            dist.b((x,y,gnd+.5*h),(6.3,7.2,h),m)
            dist.b((x,y,gnd+h),(6.7,7.66,.37),rng.choice(top))
            if i%4==0:dist.b((x+1.7,y,gnd+h+.63),(1.7,2.53,1.84),m)
        dist.done()
        if opening:
            from horizon import far_city,avenue
            far_city(gnd);avenue(gnd)
        if roofline:
            from horizon import far_city
            far_city(gnd)
        for j in range(0 if opening or roofline else 3):
            vs=[];n=300
            for i,a in enumerate(angles(n)):
                r=168+j*38
                z=gnd+6+4*j+2.5*sin(6*a+j)+1.8*cos(16*a-2*j)+rng.uniform(-.6,.6)
                if waterworks:
                    z=gnd+3.464+1.828*j+1.51*sin(8*a+j)+.996*cos(19*a-2*j)+rng.uniform(-.82,.769)
                vs.extend([(r*cos(a),r*sin(a),gnd-24),(r*cos(a),r*sin(a),z)])
            mesh('Distant ridge',vs,[tuple(k%(n*2) for k in q) for q in grid(2,n+1)],['333546','46435a','62566a'][j])
    if waterworks:return
    with group('Wire, power & lamps'):
        poles(gnd,rng)
def poles(gnd,rng):
    b=Batch('Electric poles')
    old='625d56';steel='474a4f'
    lit=mat('Road lamp','ffbb61',glow=7)
    for x in (-27.62,-4.47,18.45,41.61):
        last=None
        for i in range(-3,4):
            y=i*17.1-5.74
            if -5<x<19 and -4<y<6:continue
            top=gnd+rng.uniform(8.14,9.6)
            b.pipe((x,y,gnd),(x,y,top),.104,old,9)
            b.b((x,y,top-.32),(2.09,.12,.105),steel)
            b.b((x+.236,y,top-1.),(.37,.36,.72),'83837e')
            b.pipe((x,y,top-3.42),(x-1.17,y,top-3.22),.041,steel)
            b.b((x-1.16,y,top-3.2),(.39,.3,.18),lit)
            if abs(x)<31 and abs(y)<34:
                point('Sodium lamp',(x-1.16,y,top-3.38),'ffb852',129,.29,shadow=False)
            for k in (-.9,-.52,.13,.9):
                b.pipe((x+k,y,top-.32),(x+k,y,top-.112),.046,'797670')
                if last:
                    py,pz=last
                    line('Service wire',[(x+k,py,pz-.122),(x+k,(y+py)/2,(top+pz)/2-.742),(x+k,y,top-.122)],.0125,'17181c',roundness=0)
            last=(y,top)
    b.done()
