"""Shoppers seen against the lit arcade. Attach the second-pass hair,
cold-weather clothes and bags to the existing moving skeletons in C13."""
from cvplayer import *
from sprint import fibre_field

def take(parent,prefix):
    return next(o for o in parent.children if o.name.startswith(prefix))

def cloth(c,g=.68,b=.00028):
    return mat('Weave • '+c,c,.823,grain=g,scale=697,bump=b,luster=.018)

def cut(head,num,long=False,tone=0):
    rng=np.random.default_rng(84*num+47)
    for o in head.children:
        if o.name.startswith(('Nape','Bob','Bun','Sideburn','Hair cap','Sides')):hide(o)
    shades=[['070a0f','0c1015','10161e','141a22','222930'],
            ['100d0d','141011','201817','281e1b','382a22'],
            ['0f0e12','131419','181820','232632','383c42'],
            ['191818','2d2a27','3b3a38','555555','7f7971']][tone]
    mats=[]
    for i,v in enumerate(shades):
        m=mat('Market • '+v,v,.64-.058*i,grain=.322,scale=604,bump=.00014)
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        socket(bs,'Specular IOR Level',.149+.03*i)
        socket(bs,'Anisotropic IOR Level',.391)
        mats.append(m)
    part=(1.-(num%3))*.282
    width=.090+(.0084 if long else .0)+rng.uniform(.0,.0031)
    height=.117+(.005 if long else .0)+rng.uniform(-.0034,.0027)
    length=.152 if num==42 else .173 if num==113 else .078 if num==110 else .097
    tilt=rng.uniform(.052,.183)*(1 if num%2==1 else -1)
    def point(phi,t,extra=0.):
        az=phi+.221*tilt*np.sin(phi*3.61+t*2.75)+tilt*t**2
        q=np.cos(phi)
        s=np.sin(phi)
        across=cyc(q,.733,.421)
        fringe=np.maximum(0.,q)**5
        fall=cyc(q,.683,.379) if long else np.zeros_like(q)
        end=1.174+.517*cyc(q,.84,.05)+.764*cyc(q,.0,-.84)
        end+=.183*fringe*(num!=41)+.136*np.sin(phi*4+num*.618)*np.maximum(q,0.)
        end+=.047*np.sin(phi*14.-.831)+.077*np.sin(phi*6.71+part)
        end=end*(1.-fall)+fall*1.705
        u=t*(1.+fall*.388)
        th=end*np.minimum(u,1.)
        reach=np.minimum(1.,np.maximum(0.,(u-1.)/.388))
        groove=(.00182*np.sin(17.*phi+3.4*t)+.00113*np.sin(26.*phi-4.6*t)+.00234*np.sin(9.*phi-5*t))
        lift=np.sin(pi*t*.91)**2
        rad=groove*lift
        rad+=.00222*np.sin(phi*4-.16)*t
        rad+=extra
        d=(width+rad)*np.sin(th)+reach*.0045*np.sin(5*phi+t)
        x=d*np.sin(az)+part*.063*(1.-t)**2
        y=.013-(.102+rad)*np.sin(th)*np.cos(az)
        y+=.0035*reach*np.sin(21*phi+3*reach)
        z=.049+(height+rad)*np.cos(th)
        z-=reach*(length+.009*np.cos(13.*phi)+.0062*np.sin(5.*phi))
        x+=.0031*reach*np.sin(6.8*reach+7*phi)
        # Let the lower locks skim the coat, and narrow again at the tips.
        x+=np.sin(az)*(.015*reach-.0077*reach**3)
        y-=np.cos(az)*.0083*reach
        y+=cyc(q,-.28,-.85)*.014*t
        return np.stack([x,y,z],axis=-1)
    n=104;h=26
    t=np.linspace(.006,1.,h)[:,None];phi=np.linspace(-pi,pi,n,endpoint=False)[None,:]
    p=point(phi,t)
    fs=grid(n,h,True)
    fs.append(tuple(reversed(range(n))))
    dome=mesh('Hair • swept crown '+str(num),p.reshape(-1,3),fs,mats[1],head,smooth=True)
    thick(dome,.0049)
    for i,(n,segments,radius) in enumerate([(132,15,.00413),(577 if num in (41,42,113,43) else 258,12,.000521)]):
        ph=rng.uniform(-pi,pi,(n,1))
        v0=rng.uniform(.005,.601,(n,1))
        a=np.linspace(.0,1.,segments)[None,:]
        v=v0+(1.+rng.uniform(-.043,.119,(n,1))-v0)*a
        ph=ph+rng.normal(0,.088,(n,1))*np.sin(1.9*a)+rng.normal(0,.061,(n,1))*(1.-a)
        d=rng.uniform(.00088,.0091,(n,1))*np.sin(pi*a)**1.2
        d+=-.0032*(1.-a)+rng.normal(.0012,.0023,(n,1))*a
        loc=point(ph,v,d)
        loc[:,:,2]-=a**3*rng.uniform(-.003,.012,(n,1))
        w=radius*rng.uniform(.51,1.47,(n,1))*(.45+.55*np.sin(a*3.11))*cyc(a,1.057,.691)
        m=rng.choice(len(mats),n,p=[.195,.349,.267,.15,.039])
        fibre_field('Hair • locks '+str(num),head,loc,w,mats,m,(.0,.009,.047),i==0)
    # A separate ear shell and hollow, with its own warmer reflected light.
    skin0=mat('Arcade • ear','a57762',.735,grain=.243,scale=592,bump=.00011)
    umber=mat('Arcade • ear shade','835544',.788)
    for ob in head.children:
        if ob.name.startswith('Ear'):
            ob.material_slots[0].link='OBJECT'
            ob.material_slots[0].material=skin0
            if not long:
                s=1 if ob.location.x>0 else -1
                x=s*.081
                ball('Ear • hollow',(x,.0,.018),(.009,.011,.021),umber,head,n=14,k=9)
                line('Ear • helix',[(s*.0854+.004*s*cos(t),.0147*sin(t),.019+.026*cos(t)) for t in angles(20)],
                     .0036,skin0,head,bz=False,loop=True)


def refit(m,new):
    m.material_slots[0].link='OBJECT'
    m.material_slots[0].material=new

def coat(root,body,num,base,puff=0.):
    """Cut the back piece on the animated jacket. Keep the articulated
    sleeve, strengthening the elbow crease and taper of the wrist rib."""
    from sleeve_drape import cubic
    jacket=take(body,'Jacket')
    hide(jacket)
    edge=mat('Press • '+str(num),tint(base.diffuse_color,.562),.742,grain=.45,scale=436,bump=.00027)
    a=np.array([v.co[:] for v in jacket.data.vertices]).reshape(-1,21,3)
    n=92
    phi=np.arange(n)*21/n
    j=phi.astype(int)
    ctl=cubic(*[a[:,(j+k)%21] for k in (-1,0,1,2)],(phi-j)[None,:,None])
    v=np.linspace(0.,len(a)-1.,89)
    h=np.minimum(len(a)-2,v.astype(int))
    p=cubic(*[ctl[np.clip(h+k,0,len(a)-1)] for k in (-1,0,1,2)],(v-h)[:,None,None])
    x,y,z=p.transpose(2,0,1).copy()
    t=np.arange(n)[None,:]*pi2/n
    front=np.maximum(.0,-np.sin(t));back=np.maximum(.0,np.sin(t))
    scale=cyc(z,-.079,-.021)*cyc(z,.515,.453)
    bulk=.00437*np.sin(5.*t+.7*np.sin(z*24))*np.cos(49*z-1.33)
    bulk+=.00339*np.cos(12.*t+18.6*z+.41*np.sin(z*57))+.00273*np.sin(101*z-4*t)
    bulk+=.00551*np.cos(24*t+4.1*z)*np.exp(-((z-.045)/.076)**2)
    bulk+=.0073*np.cos(64.*z-4*t)*np.exp(-((z-.059)/.087)**2)
    bulk+=.0093*back*np.sin(6.*t-.3)*np.sin(32*z+4*t)
    bulk+=.0081*np.cos(t*13.+5*z)*cyc(z,.283,.372)*back
    bulk*=scale
    bulk+=puff*(np.cos(37*z+np.sin(t*2))*.0076+.009)
    if num==113:
        z+=.171*cyc(z,.331,-.089)
        bulk*=.45
        bulk+=.00217*np.sin(31*t)*scale
        y*=.963
        x*=.961
    x*=1.101+.055*np.sin(cyc(z,.03,.438)*pi)
    y*=1.151
    x+=np.cos(t)*bulk
    y+=np.sin(t)*bulk
    if num==41:
        x*=1.+.043*scale
        y*=1.+.061*scale
        z+=.0123*np.cos(t*3.33)*cyc(z,.212,.003)
    p=np.stack([x,y,z],axis=-1)
    coatmesh=mesh('Woven coat • '+str(num),p.reshape(-1,3),walls(len(v),n,True),base,body,smooth=True)
    coatmesh.data.materials.append(edge)
    for face in coatmesh.data.polygons:
        if face.index<9*n:face.material_index=1
    subdiv(coatmesh,1)
    for row in (7,10):
        q=p[row]+np.stack([np.cos(t[0])*.0015,np.sin(t[0])*.0015,t[0]*0.],axis=1)
        line('Double welt',q,.00117,edge,body,bz=False,loop=True)
    if num!=113:
        span=np.arange(2,n//2-1)
        q=p[54,span].copy()
        q[:,1]+=.003
        line('Shoulder yoke',q,.00271,edge,body,bz=False)
        q[:,2]-=.006
        line('Top stitch',q,.00156,edge,body,bz=False)
        for xindex in [4,n//2-4]:
            q=p[11:64,xindex].copy()
            q[:,1]+=.002
            line('Panel seam',q,.0021,edge,body,bz=False)
    for ob in root.children:
        if ob.name.startswith('Sleeve'):
            refit(ob,base)
            for v in ob.data.vertices:
                x,y,z=v.co
                t=atan2(y,x)
                d=.101*cos(89.*z+1.61*sin(t*2))+.082*sin(135.*z+3*t)
                d+=.113*sin(z*49.-4.*t)
                v.co.x*=1.+d*ease(z,.008,.147)*ease(z,.522,.401)
                v.co.y*=1.+d*ease(z,.008,.147)*ease(z,.522,.401)
            ob.data.materials.append(edge)
            for face in ob.data.polygons:
                if face.center.z>.479:face.material_index=len(ob.data.materials)-1
    return edge

def messenger(b):
    # The narrow folded shopping bag hangs high behind his left shoulder.
    hide(take(b,'Crossbody messenger bag'))
    hide(take(b,'Belt'))
    base=cloth('122231');trim=cloth('263744')
    hardware=mat('Market • nickel','8c9399',.472,.704)
    b=empty('Left shoulder • +X after turn',parent=b)
    b.scale.x=-1.
    bag=empty('Shopper • side satchel',(-.163,.154,.186),b,(12.,-4.,19.))
    def pinch(i,t,p):
        x,y,z=p
        r=.0096*sin(6*t+6*z)+.0023*cos(i*1.31+t*3)
        return (x+cos(t)*r,y+sin(t)*r,z+.0087*cos(t*3+i*.281))
    lathe('Market bag • canvas',[(-.141,.042,.039),(-.128,.087,.059),(-.119,.096,.081),
        (-.031,.089,.084),(.033,.065,.068),(.097,.055,.059),(.138,.034,.051),(.148,.033,.021)],
        base,bag,n=32,fn=pinch,soft=2)
    for s in (-1,1):
        line('Vertical stays',[(.047*s,.031,.119),(.062*s,.067,.022),(.072*s,.066,-.069),(.067*s,.053,-.121)],
             .003,trim,bag)
        hoop('Handle fixing',(0,s*.037,.137),.012,.0024,hardware,bag,n=19,rot=(0,90,0))
    line('Long handle',[(-.206,.174,.304),(-.217,.128,.38),(-.164,.041,.512),(-.15,-.066,.483),(-.179,-.124,.306),
             (-.191,-.101,.205),(-.19,.114,.268)],.012,trim,b)
    box('Handle slider',(-.197,.103,.420),(.03,.014,.042),hardware,b,.004,(35,-8,-14))
    line('Stitched handle',[(-.156,.109,.306),(-.177,.081,.407),(-.151,.022,.505),(-.143,-.052,.502)],.0071,base,b)

def saturday(s):
    choices={
        41:(False,0,'131e26',.794),42:(True,1,'898989',0.),
        43:(False,0,'273640',.43),44:(False,2,'172431',.149),45:(False,3,'343e44',.06),
        46:(True,2,'919388',0.),47:(True,1,None,0.),48:(True,2,None,0.),
        49:(False,2,None,.0),50:(True,0,'493e42',.0),51:(False,3,None,.0),
        109:(False,2,'343331',.88),110:(True,1,'41413b',.34),111:(True,0,'927752',.8),
        112:(False,3,'242d28',.38),113:(True,1,'adb4b2',.0),114:(False,3,'343739',.78),
        130:(True,1,None,.0),131:(True,0,None,.0),132:(False,2,None,.0)}
    for num,(bob,tone,color,puff) in choices.items():
        root=s.objects['Crowd • '+str(num)+' civilian']
        b=take(root,'Spine');head=take(b,'Head')
        cut(head,num,bob,tone)
        for o in b.children:
            if o.name.startswith('Neck'):
                refit(o,mat('Shade • in the arcade','a7755c',.83,grain=.25,scale=114,bump=.00022))
                o.scale.x*=.93;o.scale.y*=.89
            if o.name.startswith('Collar'):
                refit(o,cloth('222a30'))
                o.scale.z=.934;o.location.z+=.018
            if num==113 and o.name.startswith(('Zip','Shirt','Lapels')):hide(o)
        if color:
            m=cloth(color)
            seam=coat(root,b,num,m,puff)
            if num==41:messenger(b)
            if num==113:
                skirt=take(b,'Pleats')
                refit(skirt,cloth('958472'))
                lathe('Mid-rise waist',[(.008,.171,.146),(.039,.176,.141),(.071,.178,.14),
                    (.089,.176,.133),(.093,.177,.135),(.103,.17,.128)],cloth('8d7b67'),b,n=39,soft=1)
                line('Lace collar',[(.093*cos(t),.080*sin(t),.514+.009*sin(t)) for t in angles(36)],.011,m,b,bz=False,loop=True)
                bag=empty('Canvas shopper',(-.226,.014,.069),b,(0,3,13))
                cloth0=cloth('191f24')
                lathe('Shopper',[(-.142,.047,.093),(-.132,.066,.123),(.022,.062,.125),
                        (.106,.031,.113),(.129,.024,.094)],cloth0,bag,n=31,soft=2)
                line('Sling',[(-.217,-.111,.153),(-.19,-.129,.34),(-.158,-.024,.512),
                      (-.216,.108,.324),(-.243,.101,.14)],.012,cloth0,b)
    pleated(s)
    print('Arcade shoppers',len(choices),flush=True)


def pleated(s):
    # Loosely drape two knee-length skirts around their actual moving legs.
    # Form a smooth envelope of the two calf sections at each height, rather
    # than a single unchanging cone with the shoes moving through its hem.
    parts=[]
    for num in (110,113):
        root=s.objects['Crowd • '+str(num)+' civilian']
        spine=take(root,'Spine')
        hide(take(spine,'Pleats'))
        rig=next(ob for ob in root.children if ob.type=='ARMATURE')
        for ob in root.children:
            if ob.name.startswith('Cargo trousers'):
                if num==110:
                    for v in ob.data.vertices:
                        f=.34+.47*cyc(v.co.z,.476,.638)
                        v.co.x*=f;v.co.y*=f
        parts.append((num,spine,rig,[]))
    for f in range(1,121):
        s.frame_set(f)
        for num,spine,rig,trace in parts:
            m=spine.matrix_world.inverted()@rig.matrix_world
            pts=[]
            for side in 'RL':
                a=rig.pose.bones['Thigh.'+side]
                b=rig.pose.bones['Shin.'+side]
                # Both deform bones start at z=0 in the bind pattern.
                # The shin origin is offset by the length of the thigh.
                ankle=b.head+(b.tail-b.head)*(.807/.405)
                pts.append([m@a.head,m@a.tail,m@ankle])
            trace.append(pts)
    for num,spine,rig,v in parts:
        textile=cloth('8c7661' if num==113 else '292520')
        trim=cloth('766355' if num==113 else '1f1c19')
        joints=np.asarray(v)
        h=37;n=92
        t=np.linspace(.0,1.,h)[None,:,None]
        z=.089-t*(.680 if num==113 else .651)
        def lerp_along(side):
            a,b,c=joints[:,side,0,None],joints[:,side,1,None],joints[:,side,2,None]
            u=np.clip((z-a[:,:,2:])/(b[:,:,2:]-a[:,:,2:]),0.,1.)
            v=cyc(z,.09,-.69)
            p=a+u*(b-a)+(c-b)*np.clip((z-b[:,:,2:])/(c[:,:,2:]-b[:,:,2:]),0.,1.)
            # Shade the steep crease at the knee into a gentle curve.
            for _ in range(4):
                p[:,1:-1,:]=.25*p[:,:-2]+.5*p[:,1:-1]+.25*p[:,2:]
            return p[:,:,:2]
        right,left=[lerp_along(k) for k in [0,1]]
        mid=(right+left)*.5
        spread=(left-right)*.5
        angle=np.arange(n)[None,None,:]*pi2/n
        c=np.cos(angle);d=np.sin(angle)
        u=cyc(t,.032,.384)
        w=.174+.018*cyc(t,.046,.225)+.049*t
        depth=.137+.042*cyc(t,.061,.424)+.055*t
        e=spread[:,:,1:2]*u
        # Tilt the hem toward the leading foot. Ease below the knee.
        r=.0056*np.cos(13.*angle+1.62*t+.45*e)+.0091*np.sin(10*angle-3.22*t+5*e)
        r+=.014*np.sin(6*angle+.531*np.sin(2*angle)+1.44*t)*cyc(t,.143,.652)
        r+=.0023*np.cos(53*t+4*angle)+.0075*np.cos(14*t+5*angle)*np.exp(-((t-.316)/.16)**2)
        r*=cyc(t,.005,.14)
        x=mid[:,:,0:1]*u+(w+r)*c
        y=mid[:,:,1:2]*u+(np.sqrt(depth**2+1.03*e**2)+r)*d
        y+=e*c*.832-.011*u
        z1=z+(.011*np.cos(5*angle+.917*t)+.009*sin(.737*num)*np.sin(3*angle+2.4*t))*cyc(t,.113,.421)
        z1=z1+.006*np.cos(13*angle)*t+.063*abs(e)*t**3
        p=np.stack([x,y,z1],axis=-1)
        fs=[face[::-1] for face in grid(n,h,True)]
        ids=[int(k//n in (0,1,h-2)) for k in range(len(fs))]
        drape=surface('Market • pleats '+str(num),p,fs,[textile,trim],spine,mid=ids,level=1,step=3)
        thick(drape,.0027)
    s.frame_set(1)
