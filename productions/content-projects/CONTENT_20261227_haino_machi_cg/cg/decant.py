"""C27. Pour in the first frame and continue throughout the crane move."""
from pumps import *
from pail import PROFILE,SCALE,MOUTH

def resin(keys):
    # Measure height along world gravity in the moving local space. This also
    # allows the walls of the jug to flex without rotating the apparent liquid.
    m=mat('LDPE • translucent drum','d8e0ab',.287,.016,glow=.433,grain=.214,scale=122,bump=.00032)
    t=m.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    tc=newnode(t,'ShaderNodeTexCoord',(-1721,421)).outputs['Object']
    g=newnode(t,'ShaderNodeVectorMath',(-1353,611));g.operation='DOT_PRODUCT'
    t.links.new(tc,g.inputs[0])
    level=newnode(t,'ShaderNodeValue',(-1353,794)).outputs[0]
    for f,mat0 in enumerate(keys['drum'],1):
        t0=timeat(f)
        g.inputs[1].default_value=mat0[2];key(g.inputs[1],f,'default_value')
        level.default_value=.525+.265*mat0[2][2]+.0031*sin(5.47*t0)-.0121*t0
        key(level,f,'default_value')
    h=mathop(t,'SUBTRACT',level,g.outputs['Value'],(-1051,643))
    ripple=variation(t,tc,13.121,5.19,.521,(-1181,177),.41)
    h=mathop(t,'ADD',h,mathop(t,'MULTIPLY',ripple,.027,(-989,356)),(-834,647))
    col=ramp(t,h,[(.246,'a8b8ad'),(.401,'b6c57f'),(.526,'bdd56d'),(.555,'d4ef79'),(.629,'e8fa8c'),(.708,'9bac52'),(.794,'8e9a56')],(-627,602))
    t.links.new(col,bs.inputs['Base Color']);t.links.new(col,bs.inputs['Emission Color'])
    strength=ramp(t,h,[(.203,(.103,)*3),(.51,(.129,)*3),(.584,(1.143,)*3),(.697,(.616,)*3)],(-564,267))
    t.links.new(strength,bs.inputs['Emission Strength'])
    socket(bs,'Coat Weight',.352);socket(bs,'Coat Roughness',.24)
    return m

def vessel(keys):
    jar=empty('Pour • drum')
    m=resin(keys)
    lathe('Pour • body',PROFILE,m,jar,n=92,soft=2)
    tab=mat('Pour • handle','ccccab',.423,.012,grain=.141,scale=416,bump=.00011)
    for h in (.011,.031,.156,.339,.47,.482):
        hoop('Pour • casting seam',(0,0,h),.187 if .14<h<.41 else .1925,.00244,m,jar,n=74)
    x,z,w=keys['clasp']['-1']['handle']
    cyl('Pour • bar',(x,0,z),w,.222,tab,jar,n=32,rot=(90,0,0),bev=.0025)
    for s in (-1,1):
        line('Pour • rib',[(x,.093*s,z),(x,.107*s,z),(-.21,.114*s,z),(-.143,.109*s,z)],w,tab,jar,roundness=4)
        box('Pour • lug',(-.148,s*.108,z),(.04,.029,.071),tab,jar,.0091,(0,0,-s*24))
    cyl('Pour • neck',(.052,0,.529),.053,.05,tab,jar,n=44,bev=.002)
    cyl('Pour • outlet',(.052,0,.557),.043,.008,'617454',jar,n=44)
    for j in (.543,.552,.561):hoop('Pour • thread',(.052,0,j),.051,.003,tab,jar,n=48)
    cyl('Pour • plug',(-.116,.003,.509),.021,.032,'304240',jar,n=28,bev=.003)
    return jar

def spill(keys):
    m=mat('Fluid • in air','e4fa89',.217,.013,glow=1.693,grain=.186,scale=98,bump=.00057)
    centres=np.array(keys['positions'])[:,:3]
    orientations=np.array(keys['drum'])
    target=np.array([.013,.009,1.091])
    nozzle=centres+orientations@MOUTH
    ts=(np.arange(120))/24.
    vel=np.gradient(nozzle,axis=0)*24
    def frames(f):
        t=timeat(f)
        # A different time of departure for each ring, and a nonzero initial speed.
        vs=[]
        for j in range(28):
            u=j/27
            ti=t-.23*u
            k=max(0,min(119,int(ceil(ti*24))))
            p=nozzle[k]+vel[k]*(ti-ts[k])
            d=target-p+np.array([.009*sin(10.18*ti),.0072*cos(8.272*ti),0])
            z=p[2]-target[2]
            vert=min(.163,max(-.197,orientations[k][2,2]*.615))
            flight=(vert+sqrt(max(.00001,vert*vert+2*9.81*z)))/9.81
            v=np.array([d[0]/flight,d[1]/flight,vert])
            t1=flight*u
            q=p+v*t1+[0,0,-4.905*t1*t1]
            tangent=unit(v+[0,0,-9.81*t1])
            a=unit(V((0,1,0)).cross(tangent));b=tangent.cross(a)
            taper=1-.251*u+.057*sin(13*ti+1.5*u)
            width=(.04018+.0046*ease(t,.113,2.21))*taper
            for ang in angles(20):
                r=width*(1+.071*sin(ang*3+ti*16)+.02*cos(ang*5+ti*36))
                vs.append(V(q)+a*r*cos(ang)+b*r*sin(ang))
        return vs
    surface=mesh('Pour • moving surface',frames(1),walls(28,20),m,smooth=True)
    surface.shape_key_add(name='Rest')
    for f in range(2,121):
        k=skey(surface,'Stream • %03d'%f,frames(f))
        k.value=0;key(k,f-1,'value')
        k.value=1;key(k,f,'value')
        if f!=120:k.value=0;key(k,f+1,'value')
    subdiv(surface,1)
    point('Glow in funnel',(.042,.007,1.252),'dbf679',1.386,.134)
    for j in range(3):
        ring=hoop('Ripple • impact',(0,0,1.103),.083,.0027,m,n=42)
        for f in Set.frames(1):
            t=timeat(f)
            u=(1.747*t+j/3.)%1.
            put(ring,f,(.011*cos(3*t),.006*sin(5*t),1.103-.014*ease(u,.81,1)),sc=(.516+1.183*u,.516+1.183*u,1.))
    rng=random.Random(154322)
    for i in range(22):
        o=ball('Splash',(0,0,0),.003,m,n=9,k=6)
        phase=rng.random();alpha=pi2*rng.random()
        v=rng.uniform(.343,.968);rv=rng.uniform(.187,.42)
        for f in Set.frames(1):
            t=timeat(f);u=(t*4.06+phase)%1.
            dt=u*2*v/9.81;rad=dt*rv+.028
            w=.0044*max(.03,sin(pi*u))
            put(o,f,(.014+rad*cos(alpha),.008+rad*sin(alpha),1.095+v*dt-4.905*dt*dt),sc=(w,w,1.7*w))


def lower_coat(a):
    m=bpy.data.materials['Stained lab coat']
    xs=[];rows=42;cols=94
    def co(u,t):
        # The split panels fall away from the chest as the carrier leans forward.
        vent=.236+.134*u+.061*u*u
        q=vent+t*(pi2-2*vent)
        z=.068-u*.503+(.0093*cos(q*4+1.47*u)+.0083*cos(9*q+u*.45))*ease(u,.05,.36)
        wave=((.014*sin(pi*u)+.004)*cos(q*7+u*2.87)+.0084*sin(q*9+u*2.721))
        wave*=.39+.61*ease(u,.13,.396)
        swell=.021*ease(u,.0,.187)+.042*ease(u,.518,.89)
        m=1./(abs(sin(q))**4+abs(cos(q))**4)**.25
        x=(.205+swell+.028*u+wave)*sin(q)*m
        y0=-.007+.442*(z-.044)+.008*cos(q*2.127)*sin(pi*u)
        y=(.158+.029*ease(u,.016,.286)+.016*ease(u,.75,.948)+wave)*-cos(q)*m+y0
        return (x,y,z)
    for j in range(rows):
        for i in range(cols):xs.append(co(j/(rows-1),i/(cols-1)))
    o=mesh('Skirt • cotton',xs,grid(cols,rows),m,a.body,smooth=True)
    thick(o,.0056);subdiv(o,1)
    # Join the dropped hem to the tunic along the back and both flanks.
    top=[]
    for j in range(8):
        u=j/7
        for x,y,z in xs[:cols]:
            top.append((x*(1.-.254*u),y*(1.-.37*u),z+.0271*u+.0031*sin(pi*u)))
    o=mesh('Skirt • yoke',top,grid(cols,8),m,a.body,smooth=True)
    thick(o,.0058);subdiv(o,1)
    # Tailor the jacket to meet the wrap of the skirt at the waist.
    for v in a.torso.data.vertices:
        x,y,z=v.co[:]
        gain=ease(z,.158,.049)
        if gain:
            v.co.x*=1.+.274*gain
            v.co.y*=1.+.269*gain
            v.co.y-=.013*gain
    for j in (0,1):
        line('Skirt • bound seam',[co(u,j) for u in np.linspace(.015,1,33)],.0036,m,a.body,bz=False)
    line('Hem',[co(.997,u) for u in np.linspace(0,1,94)],.0034,m,a.body,bz=False)
    boot=mat('Boot • gum','22292a',.482,.072,grain=.419,scale=121,bump=.00041)
    soft=mat('Boot • rim','3f4949',.681,.071,grain=.399,scale=174,bump=.00037)
    for s in (-1,1):
        def fn(i,t,p):
            z=p.z;fold=.0041*cos(7*t+z*21)+.0015*sin(z*119+t*3)
            p.x+=fold*cos(t);p.y+=fold*sin(t)
            return p
        leg=lathe('Boot • shaft',[(.451,.064),(.454,.067),(.465,.068),(.477,.064),(.494,.068),
             (.546,.069),(.613,.063),(.64,.059),(.675,.053),(.714,.053),(.758,.058),(.791,.059),(.826,.05)],
             boot,a.root,n=44,fn=fn)
        a.rig.bind(leg,'leg',s);subdiv(leg,1)
        for z in [.483,.505]:
            lip=lathe('Boot • rib',[(z-.004,.065),(z,.068),(z+.004,.067)],soft,a.root,n=44,fn=fn)
            a.rig.bind(lip,'leg',s);subdiv(lip,1)
        a.shoes[s].root.scale=(1.132,1.036,1.)

def perform(r):
    from silver import aged_face
    data=jget(SOURCE/'pour.json')
    m=SCALE
    a=Actor('doctor',wind=.19)
    a.scale=m;a.root.scale=(m,)*3
    aged_face(a)
    cuffs=latex_cuffs(a);lower_coat(a)
    for v in cuffs[1].data.vertices:
        v.co.x*=.889;v.co.y*=.889
    for s in (-1,1):
        a.hands[s].root.scale=(data['clasp'][str(s)]['size'],)*3
    # Creases accumulate on the inside of the bent sleeve.
    for side in (-1,1):
        sleeve=a.rig.objects['arm',side]
        for vert in sleeve.data.vertices:
            x,y,z=vert.co[:]
            theta=atan2(y,x)
            fold=(.076*cos(8*theta+z*26)+.032*sin(4*theta-83*z))
            fold+=.131*sin(z*183+1.43*sin(4*theta)+.611*cos(8*theta))*exp(-((z-.271)/.078)**2)
            k=1.+fold*ease(z,.024,.126)*ease(z,.396,.296)
            vert.co.x*=k;vert.co.y*=k
    a.face.scale=(1.157,1.168,1.143)
    a.head.specs.scale=(.996,.872,.82)
    a.head.specs.location=(0,-.073,.097)
    a.head.specs.rotation_euler.x=-.419
    with group('Container aperture and liquid'):
        jar=vessel(data)
        spill(data)
    root=V((-.949,-.351,0));xrot=Q((0,0,80.347));inv=xrot.inverted()
    def relative(x):return inv@(V(x)-root)/m
    feet={s:(relative(data['feet'][str(s)]),inv@Q((0,0,57 if s<0 else 98)),(s*.196,-1,0)) for s in (-1,1)}
    for f in range(1,121):
        i=f-1;t=timeat(f);q=data['positions'][i]
        b=V(q[:3]);dr=Matrix(data['drum'][i]).to_quaternion()
        put(jar,f,b,dr)
        torso=Q(q[8:11]);face=Q(q[11:14])
        arms={}
        for s in (-1,1):
            clasp=data['clasp'][str(s)]
            w=b+dr@V(clasp['wrist'])
            l=V(data['elbows'][str(s)][i])
            arms[s]=(relative(w),inv@dr@Quaternion(clasp['quat']),clasp['curl'],clasp['spread'],(s*.22,.47,-.49),relative(l))
        a.pose(f,root,xrot,hip=relative(q[5:8]),torso=inv@torso,head=torso.inverted()@face,feet=feet,arms=arms,
             brow=.112+.056*sin(4*t),blink=blinkat(t,.713,3.337),jaw=.019+.006*cos(t*6.732),look=(3.14*sin(1.77*t),-7.16))
        set_cuffs(a,cuffs,f)
    a.report()
    area('Silver hair • rim',(-1.36,.587,2.411),(-.749,-.236,1.741),'d9eff6',41.16,.531)
    area('The wall light',(-1.59,-.941,2.424),(-.932,-.448,1.283),'f2f8ff',48.16,.627)
    area('Liquid glow',(-.426,.013,1.155),(-.931,-.342,.824),'daed6d',3.044,.678)
