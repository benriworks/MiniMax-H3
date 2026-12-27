"""Second focal plane of C18, four independently measured foreground figures."""
from cvplayer import *
from read_extras import order

def pale_orbit(a,target,side):
    from ocular import shades,arithmetic,mixrgb
    m=mat('Clouded iris • '+a.person+' '+side,'121417',.392)
    t=m.node_tree;bs=next(o for o in t.nodes if o.type=='BSDF_PRINCIPLED')
    coord=newnode(t,'ShaderNodeTexCoord',(-1320,126));coord.object=target
    uv=newnode(t,'ShaderNodeVectorMath',(-1125,192));uv.operation='MULTIPLY'
    t.links.new(coord.outputs['Object'],uv.inputs[0]);uv.inputs[1].default_value=(1.,1.,0.)
    lens=newnode(t,'ShaderNodeVectorMath',(-932,171));lens.operation='LENGTH'
    t.links.new(uv.outputs[0],lens.inputs[0])
    x=arithmetic(t,'MULTIPLY',lens.outputs[1],.513,-747,258)
    tint=['b2bbc1','c6c7bc','b3b7b6','c1bdbf'][a.n-181]
    grey=shades(t,x,[(0.,'69726d'),(.072,'828582'),(.172,tint),(.396,'969fa1'),(.48,'797e81'),
                   (.553,'31353a'),(.619,'0c0b0e'),(.779,'080912'),(.96,'050709')],-535,246)
    op=newnode(t,'ShaderNodeAttribute',(-558,716));op.attribute_name='Shadow of eyelid'
    light=mixrgb(t,grey,op.outputs['Fac'],.628,-223,245,'MULTIPLY')
    t.links.new(light,bs.inputs['Base Color']);t.links.new(light,bs.inputs['Emission Color'])
    socket(bs,'Emission Strength',.259*a.gain)
    socket(bs,'Specular IOR Level',.084)
    return m

def mould(a,i):
    from dermal import facial_shell
    from ocular import eyes
    a.rebind()
    for o in a.skull.children:
        if o.name.startswith(('Pinna','Helix','Concha')):
            if o.type in ('CURVE','MESH'):
                if o.data.users>1:o.data=o.data.copy()
                o.data.materials[0]=mat('Ear • ash '+str(i),['252431','312f34','23252e','31363d'][i],.742)
        if o.name.startswith('Temple'):
            o.scale*=.824
    # Each brow and jaw has its own width and the tilt already performed
    # by the rig. Do not add a second animation to the same head turn.
    v=a.xyz
    x,y,z=a.base[:468].T
    cheek=cyc(-y,.001,.052)*cyc(-z,.0,.031)
    v[:,:,0]*=1.-[.056,.034,.105,.037][i]*cheek
    v[:,:,1]+=.00411*cyc(abs(x),.018,.042)*cyc(-z,-.014,.019)*cyc(-z,.048,.017)
    v[:,:,1]-=.00267*np.exp(-((z-.021)/.0069)**2-((abs(x)-.049)/.014)**2)
    v[:,:,1]+=.00393*np.exp(-((z-.011)/.0086)**2-((abs(x)-.042)/.015)**2)
    facial_shell(a)
    eyes(a)
    # Darken the lip recess and raise the front edge of the shifting coat.
    o=a.skin
    for slot in (2,3):
        o.data.materials[slot]=mat('Orbital • dark rim '+str(slot),'06050a' if slot==2 else '0c0b11',.691)
    dishevelled(a,i)
    ash_coat(a,i)
    from draggled import numb
    numb(a,i)
    print('C18 • in focus',i,a.old.name,np.sum(a.data['valid']),flush=True)

def second_plane(hero):
    fitted=[]
    for i,o in enumerate(order()):
        a=Character.__new__(Character)
        a.n=181+i;a.old=o;a.head=o.parent
        a.N=120;a.age=np.arange(1,121);a.s=hero.s;a.person='Figure '+str(i+1)
        a.doctor=False;a.masked=False;a.gain=hero.gain;a.expos=hero.expos
        with np.load(DATA/f'wrap_{a.n}.npz') as f:a.data=d={k:f[k] for k in f.files}
        assert d['sha']==hero.data['sha'] and str(d['name'])==o.name
        a.proj=d['view'];a.undone=np.linalg.inv(a.proj)
        a.lens=d['lens'];a.c=d['center'];a.uv=d['uv'];a.iris=d['iris']
        a.xyz=d['xyz'].copy();a.base=d['base']
        mould(a,i)
        fitted.append(a)
    silhouettes(fitted)


def dishevelled(a,i):
    from sprint import fibre_field
    for o in a.skull.children:
        if o.name.startswith(('Short cut','Breeze','Temple')):hide(o)
    rng=np.random.default_rng(904+i)
    tones=['07080c','101219','16161a','20222a','28262b','343037','45404b']
    mats=[mat('Charred hair '+c,c,.686,grain=.163,scale=654,bump=.000289) for c in tones]
    for m in mats:
        bs=next(s for s in m.node_tree.nodes if s.type=='BSDF_PRINCIPLED')
        socket(bs,'Specular IOR Level',.114)
    ht=[.138,.133,.139,.132][i];w=[.079,.074,.074,.074][i]
    def model(phi,t):
        c=np.cos(phi);s=np.sin(phi)
        z0=-.025+.041*cyc(c,-.51,.211)+.058*cyc(c,.121,.644)
        z0+=cyc(c,.632,.861)*[.036,.042,.048,.058][i]
        z0+=.0069*np.sin(7.2*phi+.721*i)*cyc(c,.416,.988)
        z0+=.0031*np.cos(17.6*phi+.676*i)
        z0-=.0198*np.exp(-((s-.097)/.244)**2)*cyc(c,.7,.981)*(i==3)
        theta=t*np.arccos(np.clip((z0-.034)/(ht-.034),-.814,.938))
        A=w*s*np.sin(theta)+[.005,-.008,.004,-.001][i]*(1-t)
        B=.011-c*np.sin(theta)*(.104+.0071*cyc(c,.471,.838))+.0137*(i==3)*(1-t)+.0041*(i<2)
        C=.034+(ht-.034)*np.cos(theta)
        C+=np.sin(theta)*np.cos(theta)*(.0111*np.cos(5.441*phi+.452*i)*cyc(c,-.231,.887)+.00372*np.sin(17*phi))
        if i in (0,1):
            C+=np.cos(theta)**2*.00477*(.45+np.cos(A*146.))
        return np.stack([A,B,C],2)
    angles=np.arange(96)*(pi2/96)
    u=np.linspace(.004,1.,34)[:,None]
    dome=model(angles[None]+u*.0,u)
    skull=mesh('Pursuer • hairline',dome.reshape(-1,3),grid(96,len(u),True),mats[1 if i<2 else 2],a.skull,smooth=True)
    thick(skull,.0031)
    n=[1540,1478,1213,1207][i];r=lambda s:rng.normal(.0,s,(n,1))
    t=np.linspace(.0,1.,15)[None]
    phi=rng.uniform(-pi,pi,(n,1));phi+=.0274*np.sin(36*phi)
    phase=r(2.61)
    flow=.427*np.sin(phi+1.937*i)+.116*np.cos(7.311*phi)+r(.091)
    stage=phi+flow*t+.048*np.sin(12*t+phase)
    length=rng.uniform(.517,1.071,(n,1))*(.696 if i==3 else 1.)
    h=(rng.uniform(.886,1.037,(n,1))-t*length)
    h[::4]-=rng.uniform(.041,.476,h[::4].shape)
    p=model(stage,h)
    normal=unitv(p-[0.,.0,.041])
    fly=[.00841,.00981,.00431,.00181][i]+r(.00374)
    rf=np.sin(t*pi)*fly+.00261*np.cos(13.71*t+phase)
    p+=normal*rf[:,:,None]
    p[:,:,2]+=np.sin(9.92*t+41.32*phi+phase)*[.0041,.0038,.0021,.001][i]
    width=rng.uniform(.000092,.00128,(n,1))*(.021+.977*np.sin(pi*t)**.639)
    width[::6]*=2.76
    ids=rng.integers(0,4 if i<2 else 6,n)
    if i==3:ids[::4]=rng.integers(4,7,len(ids[::4]))
    fibre_field('Rain • hair '+str(i),a.skull,p,width,mats,ids)

def ash_coat(a,i):
    body=a.head.parent
    for o in body.children:
        if o.name.startswith(('Coat braid','Turnover','Lining fold','Lining','Unbuttoned','Rusty Stud','High collar','Pocket flap','Worn patch','Coat pocket')):
            hide(o)
        if o.name.startswith('Neck'):
            o.data.materials[0]=mat('Cold shadow','171923',.731)
        if o.name.startswith('Tunic'):
            o.scale.y*=.927;o.scale.z*=.91
    from streets import masonry
    coat=masonry('Rain worn field coat '+str(i),['171c20','2a2219','222528','0c0d12'][i],.773,.036,.477,93,.000919)
    trim=masonry('Lapels • '+str(i),['23272d','2a2219','27292d','181d21'][i],.83,.031,.495,116,.00076)
    cloth=masonry('Old shirt '+str(i),['383b3e','313438','474746','2a3236'][i],.839,.029,.773,93,.00074)
    slate=mat('Trouser stud','292325',.517,.486)
    for m in (coat,trim,cloth):
        bs=next(o for o in m.node_tree.nodes if o.type=='BSDF_PRINCIPLED')
        socket(bs,'Specular IOR Level',.131)
    # The yoke runs from shoulder to shoulder beneath the lapels. A collar
    # band rolls over its top and travels with the base of the neck.
    def crease(j,t,p):
        p.z+=.0031*sin(6.1*t+i*2.6+j*.711)
        p.z-=.0291*ease(p.z,.414,.562)
        p.y+=.0037*sin(8*t+j*.527+1.39*i)
        return p
    throat=masonry('Throat • grey '+str(i),['23282e','293239','26292c','242730'][i],.671,.025,.541,89,.000951)
    def tendon(j,t,p):
        p.y-=.0043*cos(7*t-j*.113+i*.794)+.0046*sin(3.*t+j*.5)
        p.z+=.00121*cos(6*t+j*.613+.721*i)
        return p
    lathe('Throat • raised sinews',[(.423,.052,.06,-.085),(.468,.064,.072,-.066),
         (.493,.063,.069,-.055),(.509,.057,.065,-.042),(.522,.051,.062,-.031),
         (.538,.052,.056,-.019),(.559,.053,.051,-.012),(.589,.051,.052,-.0),(.614,.041,.042,.007)],
         throat,body,n=48,soft=1,fn=tendon)
    lathe('Trapezius • raised wool',[(.368,.173,.112,-.002),(.404,.201,.121,.0),
         (.453,.204,.12,-.003),(.479,.189,.118,-.006),(.505,.154,.113,-.008),
         (.527,.122,.101,-.008),(.549,.099,.086,-.004),(.558,.088,.081,-.008),(.562,.069,.068,-.006),
         (.557,.05,.049,-.015)],coat,body,n=48,soft=2,fn=crease)
    lathe('Collar • worn around the neck',[(.478,.088,.112,-.018),(.503,.088,.107,-.014),
         (.542,.077,.09,-.019),(.558,.073,.084,-.018),(.562,.067,.079,-.019),(.561,.054,.074,-.009)],
         cloth,body,n=39,soft=1,fn=crease)
    v=np.linspace(.0,1.,71)[:,None];u=np.linspace(-1,1,36)[None]
    z=.501-([.52,.491,.572,.516][i])*v+.00411*np.sin(13*u-18*v)
    z-=cyc(v,.149,.0)*([.048,.072,.096,.076][i]*(1.-cyc(abs(u+.119*np.sin(i)),.012,.38))+.0161*(1.-u*u))
    x=.114*u+.0091*np.sin(v*9.39+i)
    y=-.184+.041*cyc(v,.221,.0)+.057*u*u+.00371*np.cos((33+3*np.sin(i))*v+(4.+np.sin(i*1.8))*u+i*6.71+1.71*np.sin(9*v-3*u))
    y+=.00221*np.sin(57*v-9*u+3.48*i+1.43*np.cos(13.*v+5.*u))
    y-=.0048*np.cos(8.*u+2.*v-.98*i)*cyc(v,.07,.23)
    y-=.00461*np.cos(72*v-14*u+.632*np.cos(63*v+2.76*u))*cyc(v,.69,.93)
    p=np.stack([x,y,z],2)
    line('Shirt • open throat',p[0]-[.0,.0021,.0],.0034,cloth,body,1,bz=False)
    o=mesh('Torn • shirt',p.reshape(-1,3),grid(u.size,v.size),cloth,body,smooth=True)
    subdiv(o,1)
    if i!=1:
        line('Shirt • placket',p[:,18]+[0,-.0022,0],.0046,cloth,body,1,bz=False)
        for row in range(16,69,11):
            ball('Shirt • button',p[row,18]+[0,-.006,0],(.00571,.0031,.00571),slate,body,n=8,k=4)
    # Coat shoulders cover the sleeve heads. A centre facing made in two
    # pieces leaves the rumpled shirt visible all the way to the chin.
    for side in (-1,1):
        z=np.linspace(.538,-.073,94)[:,None];u=np.linspace(0,1,31)[None]
        e=(.053+.038*cyc(z,.521,.403))*(.531 if i==0 else 1.17 if i==2 else .745 if i==3 else .877)+.0131*np.sin(z*16.13+i*2.74+side)
        e+=.061*cyc(z,.121,-.161)
        w=.197-.018*cyc(z,.446,.511)-.083*cyc(z,.494,.545)+.011*np.sin(19*z+i)
        z1=z+.00513*np.sin(7*u+z*36+side*1.727)+.00314*np.cos(19*u+z*73)
        x=side*(e+(w-e)*np.sin(1.86*u)+.0173*cyc(z,.32,-.016))
        y=-.198+.074*cyc(z,.445,.533)+(.202+.022*np.cos(z*12))*u**1.631
        y+=.00573*np.sin(12.447*u+25*z+i*5.7)
        y+=.00312*np.sin(27*u-94*z+.682*np.sin(27*z))
        y+=.021*cyc(z,.156,-.028)
        z1-=.0211*cyc(z,.421,.538)*u-.0101*cyc(z,.444,.538)
        layer=np.stack([x,y,z1],2)
        o=mesh('Worn twill • front',layer.reshape(-1,3),grid(u.size,z.size),coat,body,smooth=True)
        subdiv(o,1);thick(o,.0044)
        line('Worn twill • welt',layer[:,0],.00211,trim,body,1,bz=False)
        P=np.array([[.554,.046,.092,.067,.044],[.531,.051,.13,.108,.073],
           [.502,.052,.166,.148,.113],[.458,.077,.188,.161,.112],[.451,.075,.194,.134,.148],
           [.443,.071,.204,.149,.136],[.384,.063,.212,.134,.168],[.292,.057,.207,.101,.186],
           [.252,.056,.208,.072,.202]])
        h,l,d,r,b=curve(P[None],46)[0].T[:,:,None]
        f=np.linspace(0.,1.,15)[None]
        lift=.007*np.sin(f*11.19+31*h+.91*side)
        xx=side*(l*(1.-f)+r*f)+.00371*np.cos(72*h)
        yy=-d*(1.-f)-b*f-.00921*np.sin(pi*f)+lift
        if i==1:
            xx+=side*.0111*f
        zz=h-.024*f+.00347*np.sin(21*f+64*h+i*side)
        lft=cyc(h,.382,.554)
        xx+=side*.0187*(1.-lft)
        zz+=.0033*lft
        if i==1:zz-=.016*f
        if i in (1,2,3):
            xx+=side*.0121*cyc(h,.515,.412)
            yy-=.0141*cyc(h,.399,.512)
            zz-=(.0231 if i==1 else .0317)*cyc(h,.511,.421)
        q=np.stack([xx,yy,zz],2)
        o=mesh('Rain • notched collar',q.reshape(-1,3),grid(f.size,h.size),trim,body,smooth=True)
        thick(o,.00463);subdiv(o,1)
        if i in (0,1) or i==3 and side>0:
            panel=layer[21:36,3:12].copy();panel[:,:,1]-=.0129
            o=mesh('Patch pocket',panel.reshape(-1,3),grid(panel.shape[1],panel.shape[0]),coat,body,smooth=True)
            thick(o,.0057);subdiv(o,1)
            if i==1:
                flap=panel[:4].copy();flap[:,:,1]-=.0075
                o=mesh('Pocket flap • overcast',flap.reshape(-1,3),grid(flap.shape[1],4),trim,body,smooth=True)
                thick(o,.0051)
        if i==1:
            for k in range(17,87,14):
                ball('Button • shell',layer[k,1]+[0,-.004,0],(.0071,.004,.0071),slate,body,n=9,k=6)

def silhouettes(fitted):
    # Reuse the high-resolution faces as linked casts at distance, each with
    # its own scale, existing gait, silhouette and sight line. The pale of the
    # pupils grows weaker as the fog obscures them.
    heads=[o for o in bpy.data.collections['The infected'].all_objects if o.type=='EMPTY' and o.name.startswith('Head')]
    for j,head in enumerate(heads):
        dark=mat('Linen • lost in the fumes '+str(j),['333538','28262e','423e3c'][j%3],.814,grain=.739,scale=89,bump=.00244)
        lathe('Wool yoke • rear',[(.387,.186,.11),(.446,.21,.117),(.478,.181,.113),(.505,.144,.104),
              (.528,.113,.096),(.551,.097,.086),(.563,.067,.077),(.562,.059,.074)],dark,head.parent,n=34,soft=2)
        for q in list(head.parent.children):
            if q.name.startswith(('Shirt','Lapels','Zip','Wool yoke')):hide(q)
        # Repeat the shirt patterns at the depth of the second row. The
        # simplified shoulder below is kept as an inner lining.
        from types import SimpleNamespace
        ash_coat(SimpleNamespace(head=head),[0,3,2,1,2,0][j])
        for o in head.children:
            if o.name.startswith(('Face','Eyes','Mouth','Head','Chin')):hide(o)
            if o.name.startswith(('Hair cap','Bob')):
                o.scale.x*=.958;o.scale.z*=[.71,.736,.715,.76,.779,.811][j]
                for v in o.data.vertices:v.co.z+=.0129*sin(v.co.x*68+v.co.z*54+j*2.3)
            if o.name.startswith(('Nape','Sideburn')):o.scale.z*=.763
        a=fitted[[2,0,3,1,0,3][j]]
        inst=empty('Second row • '+str(j),parent=head)
        inst.scale=(1.012+.021*(j%3),1.01,.962+.0081*j)
        inst.location.z=-.0114
        for src in (a.skin,):
            q=bpy.data.objects.new('Second row • face '+str(j),src.data)
            Set.group.objects.link(q);q.parent=inst
            subdiv(q,1)
        # Eyes in the rear are too small to require the close-up iris rig.
        for k in (0,1):
            c=a.live[84,EYES[k][0][4]]*.5+a.live[84,EYES[k][1][4]]*.5
            ball('Second row • shadow',c+[0,.0067,0],(.013,.0082,.0098),'0d0b10',inst,n=12,k=8)
            ball('Second row • pupil',c+[0,-.0012,0],.00414,mat('Distant glow','91908f',.416,.088,.173*a.gain),inst,n=9,k=6)
