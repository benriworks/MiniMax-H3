"""Soft knit fabric with fine pilling and continuous folded sweatshirt openings."""
from cvplayer import *
def jersey(a):
    c={4:'3c4350',7:'343e4a',9:'303844',13:'444a58',16:'33383d',22:'41454b',25:'333944',26:'363f49',31:'3b4653',32:'414952',35:'39454a'}.get(a.n,'333c49')
    m=mat('Indigo • woven jersey',c,.832,0,.015*a.gain,grain=.579,scale=769,bump=.000432,luster=.029)
    t=m.node_tree;bs=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
    socket(bs,'Specular IOR Level',.162 if a.n==22 else .156 if a.n==7 else .108)
    coord=newnode(t,'ShaderNodeTexCoord',(-1674,-831))
    q=newnode(t,'ShaderNodeVectorMath',(-1461,-841));q.operation='MULTIPLY'
    q.inputs[1].default_value=(1.534,1.014,2.157)
    t.links.new(coord.outputs['Object'],q.inputs[0])
    old=bs.inputs['Normal'].links[0].from_socket
    for j,(freq,amp) in enumerate([(24.,.00293),(138.,.000521),(1364.,.000127)]):
        n=newnode(t,'ShaderNodeTexNoise',(-1164,-413*j-511));socket(n,'Scale',freq)
        socket(n,'Detail',1.75);socket(n,'Roughness',.517)
        t.links.new(q.outputs[0],n.inputs[0])
        b=newnode(t,'ShaderNodeBump',(-818+245*j,-433-273*j))
        socket(b,'Distance',amp);socket(b,'Strength',.574 if a.n==7 else .47)
        t.links.new(n.outputs[0],b.inputs['Height']);t.links.new(old,b.inputs['Normal']);old=b.outputs[0]
    t.links.new(old,bs.inputs['Normal'])
    welt=mat('Raised seam • hem','242b32' if a.n==7 else '2f3338',.792,grain=.415,scale=731,bump=.00022,luster=.02)
    stitch=mat('Cotton stitches','404550' if a.n==7 else '50575e',.871,grain=.648,scale=367,bump=.000167)
    return m,welt,stitch

def neck_opening(a,body,d,mats):
    m,welt,stitch=mats;n=a.n
    for o in list(body.children):
        if o.name.startswith(('Folds of a damp hood','Bound edge','Grey thread','Hood • narrow facing',
           'Hood • behind','Cotton cord','Interior of collar','Hood • welt','Collar • edge',
           'Inside the cowl','Cowl • gathered','Drawstring • caught','Piping','Inner hem','Yoke seam','Inner hood • shaded','Shoulder seam')):hide(o)
    for obj in body.children:
        if not obj.hide_render and obj.name in ('Cowl','Collar seam') and obj.type!='EMPTY':hide(obj)
    # The measured front V shifts laterally in the perspective close-up.
    if n==35:
        target=np.load(DATA/f'wardrobe_{n:02d}.npz')['measured']
        from bespoke import screen
        anchor=np.array([-.009,-.109,.508])
        center=transform(d['body'],np.broadcast_to(anchor,(a.N,1,3)))[:,0]
        diff=target[:,0]-screen(d,center)
        p=screen(d,center+.001*d['body'][:,:3,0])-screen(d,center)
        q=screen(d,center+.001*d['body'][:,:3,2])-screen(d,center)
        shift=np.linalg.solve(np.stack((p,q),axis=2),diff[:,:,None])[:,:,0]*.001
        shift=np.clip(shift,[-.021,-.021],[.029,.014])
    else:shift=np.zeros((a.N,2))
    # Rings turn from the dark interior, over the rolled edge, through the
    # second fold and beneath the front yoke. No open ends or flat black caps.
    sel=[(.071,-.021,-.017),(.074,-.018,-.01),(.079,-.013,.000),(.084,-.009,.0025),
         (.09,-.004,.0064),(.095,-.002,.00841),(.097,.001,.00961),(.101,.004,.00964),
         (.104,.007,.00873),(.106,.009,.00719),(.109,.012,.00591),(.11,.014,.00439),
         (.113,.016,.00333),(.116,.018,.00141),(.119,.02,.0),(.126,.021,-.002),
         (.132,.022,-.0061),(.136,.021,-.0094),(.135,.018,-.014),(.129,.014,-.0176),
         (.128,.012,-.0219),(.133,.017,-.0211),(.14,.021,-.0217),(.146,.023,-.0245),
         (.153,.022,-.028),(.16,.019,-.031),(.164,.011,-.035),(.161,.002,-.041),
         (.154,-.009,-.047),(.144,-.021,-.057),(.13,-.036,-.071),(.112,-.052,-.087)]
    H=len(sel);W=148
    r,dr,dz=np.array(sel).T[:,:,None]
    theta=np.arange(W)*pi2/W
    ux=np.sin(theta);uy=np.cos(theta);near=np.maximum(uy,0.)
    v=np.arange(H)[:,None]/(H-1.)
    center=.496 if n==22 else .508
    top=.556 if n==22 else .545
    z0=top-(top-center)*near**2.06-.0123*np.exp(-(ux/.241)**2)*near+.0103*np.maximum(-uy,0.)
    x=r*ux+.0067*np.sin(theta*5.77+v*5.12)*ux**2
    x+=(-.009 if n==35 else 0.)*near**3
    y=-(.0965+dr)*uy-.0169*near**4+.031*ux*ux
    y+=.00721*np.sin(3.0*theta+4.91*v)*near**2
    y+=.0177*np.sin(v*6.27+1.9*theta)*np.maximum(-uy,.0)**2
    z=z0+dz-.0213*np.maximum(.0,v-.684)+.0069*np.sin(5.0*theta+1.57*v)
    z-=.0312*ux**2*v**1.611
    z-=.00666*np.sin(11*theta+8.613*v)*ux**2
    x+=np.clip(.00811*ux*np.sin(7*v+7*theta),-.007,.007)*v
    if n in (8,13):
        # A flat facing that turns inside out as it approaches the nape.
        if n==8:lift=d['rise']
        d=near**1.36
        x*=.884+.141*d
        z+=.0167*ux**2-.0025*uy
        z-=.007*d+.033*near**6+.019*near*cyc(v,.732,.132)
        z+=.026*cyc(v,.071,.831)*d
        z+=.017*near*np.sin(theta*2.0)*np.sin(v*3.14)
        y-=.019*d
        y+=.0188*d*cyc(v,.91,.301)
        y-=.00721*d*np.cos(15.*v+3.*theta)
        if n==8:
            x*=1.033;z+=.024;y-=.044*d
        else:
            z+=.00698;z-=.0141*cyc(-ux,.741,.991)
            # Thin topstitch and triangular opening under the chin.
            t=cyc(near,.12,.973)
            z+=.0113*t*cyc(v,.562,.081)
            z-=.0117*t*cyc(v,.453,.916)
            y+=.0132*t
            y+=.619*t*(y.mean(0,keepdims=True)-y)
            x*=1.-.043*cyc(-ux,.5,.935)
        x+=.00431*np.sin(7.*theta+v*3.04)*ux**2
    if n==4:
        y-=.0074*near**2
        z+=.00471*near**2+.021*ux**2+.01*uy**2
        z-=.008*near**3*ux
        z-=.0211*cyc(-ux,.381,.921)*cyc(v,.97,.521)
        x*=.881+.119*near**2
        reach=cyc(near,.124,.876)
        z-=.0114*reach*v-.0145*reach*(1.-v)
        y+=.0071*reach
        y+=.643*reach*(y.mean(0,keepdims=True)-y)
        x+=.00523*reach*np.sin(5.*v+4.2*theta)
        # A low crossover spreading into the chest as the hood rolls behind
        # the head. Reduce the volume of the second fold in the throat.
        throat=cyc(near,.083,.868)
        z-=.0162*throat*cyc(v,.016,.691)
        y+=.0191*throat*cyc(v,.353,.942)
        z+=.0063*ux*near
        x*=1.-.099*cyc(v,.496,.913)
        z-=.0403*throat+.0063*near**6
        y-=.0089*throat
        z-=.0184*cyc(v,.01,.673)*near**3
        y+=.0243*throat*cyc(v,.24,.611)
        z+=.0134*near**3-.0061*ux*near
        y+=.0012*throat+.0028*cyc(v,.052,.381)*near**2
        z-=.0131*throat*cyc(v,.316,.641)
    if n==22:
        x*=.896+.015*cyc(v,.73,.105)
        x-=.017*ux*near*cyc(v,.0,.713)
        z+=.0171*ux**2-.019*near**4*cyc(v,.27,.89)
        z+=.00681*np.sin(3*theta+4.57*v)
        y-=.0214*near
        y+=.0129*near*np.sin(7.13*v+1.57*ux)
        y-=.00743*near**4*np.sin(theta*6.+.408)
        z+=.0121*near*ux-.0097*near**7
        z-=.021*near**1.8*cyc(v,.0,.84)
        z+=.0071*np.sin(6.41*theta+4.87*v)*near
        g=cyc(near,.18,.813)
        y+=g*.489*(y.mean(0,keepdims=True)-y)
        y+=.00811*near*np.sin(2.37*theta+v*8.174)
        y-=.0077*cyc(v,.6,.31)*near
    # Asymmetric diagonal folds where the two channels cross near the throat.
    f=near**2.2
    u=ux-(.031 if n==35 else -.083)
    ridge=.0142*np.exp(-((u-.47*(v-.31))/.097)**2)*f*np.sin(np.pi*v)
    y+=ridge
    z-=.38*ridge
    q=np.exp(-((u+.24-.743*(v-.51))/.122)**2)*f*np.sin(np.pi*v)
    y-=.00518*q
    z+=.00238*q
    x-=.0127*f*(v-.5)
    z+=.00544*f*np.cos(7.9*u+3.38*v)
    if n==35:
        z+=.00324*np.sin(9*theta+6.106*v)
        z-=.0215*np.maximum(v-.424,.0)*f
        y-=.00357*f*np.sin(v*6.89)
    if n in (31,32):
        x+=.019*near**3
        y-=.015*near**1.84+.017*np.sin(theta)*near
        z-=.029*near**1.851
        z+=.015*ux**2*(1.-v)
    p=np.stack((x,y,z),2)
    warped=np.repeat(p[None],a.N,0)
    if n==8:
        warped[:,:,:,2]+=lift[:,None,None]*.814
    warped[:,:,:,0]+=shift[:,None,None,0]*near**2
    warped[:,:,:,2]+=shift[:,None,None,1]*near**2
    lining=mat('Interior of the hood','1a1e26',.859,.0,grain=.32,scale=875,bump=.000341)
    mids=[1]*(W*4)+[0]*(W*(H-5))
    shell=surface('Crossed hood • fleece',warped,grid(W,H,True),[m,lining],body,mid=mids,level=1,step=8)
    thick(shell,.0023)
    # Shadowed roll under the chin and two close parallel rows of thread.
    for row,rad,ma in [(6,.00177,welt),(9,.000482,stitch),(10,.000397,stitch),(21,.00109,welt)]:
        xyz=warped[:,row].copy()
        xyz[:,:,0]+=ux*.00113
        xyz[:,:,1]-=uy*.00174
        xyz[:,:,2]+=.000463
        trace('Hood • rib',np.concatenate([xyz,xyz[:,:1]],axis=1),rad,ma,body,k=6)
    if n==22:
        for side in (-1,1):
            cord=mat('Braided tie','2c2d32',.74,grain=.648,scale=781,bump=.000381)
            ps=[(.032*side,-.134,.489),(.033*side,-.158,.451),(.034*side,-.165,.411),
                (.036*side,-.179,.358),(.037*side,-.202,.279)]
            line('Drawstring',ps,.0038,cord,body,2)
    print('Hood controls',np.round(np.percentile(shift,[10,90],axis=0)*1000,3),flush=True)
def dress(a,d):
    body=a.head.parent
    root=body.parent
    m,welt,thread=jersey(a)
    for o in root.children_recursive:
        if o.type not in ('MESH','CURVE') or o.hide_render:continue
        if a.n in (7,35) and o.name.startswith(('Knitted cuff','Sleeve rib','Cuff seam')):
            o.data.materials[0]=mat('Knitted • cuff detail','333941' if a.n==35 else '232835',.877,.0,.003*a.gain,
                grain=.794,scale=837,bump=.000773,luster=.053) if o.name.startswith('Knitted cuff') else thread if o.name.startswith('Cuff seam') else welt
        for i,ma in enumerate(o.data.materials):
            if not ma:continue
            if ma.name.startswith('Heather • graphite'):o.data.materials[i]=m
            if a.n==7 and ma.name.startswith(('Purl','Cover stitch • marl')):o.data.materials[i]=welt
        if a.n==7 and o.name.startswith('Lockstitch'):o.data.materials[0]=thread
    if a.n==7:
        from turning_coat import sew
        sew(a,body,d,(m,welt,thread))
    else:neck_opening(a,body,d,(m,welt,thread))
    if a.n==35:
        from parted import sew
        sew(a,body,d,(m,welt,thread))
    if a.n==22:
        lower_legs(a,root)
        from closet_fleece import fold
        fold(a,root,(m,welt,thread),d)

def lower_legs(a,root):
    # Washed dark cotton under the light from the storeroom opening.
    denim=mat('Charcoal • brushed cotton','23282c',.864,.016,.009*a.gain,grain=.813,scale=326,bump=.001863,luster=.092)
    cuffs=mat('Gaiter • rib','1d2227',.852,.004,.008*a.gain,grain=.776,scale=427,bump=.001312,luster=.059)
    seam=mat('Top stitch • grey on grey','32363a',.913,grain=.57,scale=575,bump=.000813)
    rand=mat('Midsole • fine ash','27292a',.84,grain=.682,scale=187,bump=.00151,luster=.03)
    dust=mat('Nubuck • charcoal','202226',.774,.013,.003*a.gain,grain=.887,scale=158,bump=.00091,luster=.037)
    panels=mat('Toe • woven panel','161a1c',.786,.014,.009*a.gain,grain=.921,scale=568,bump=.00142,luster=.06)
    laces=mat('Woven lace','202228',.654,grain=.629,scale=839,bump=.000871)
    meshpanel=mat('Eyelet • deep grey','23272d',.556,.561,grain=.7,scale=529,bump=.00026)
    for o in list(root.children_recursive):
        if o.hide_render:continue
        if o.name.startswith(('Trouser hem','Eyelet')) and o.parent==a.head.parent:
            hide(o);continue
        if o.name.startswith(('Cargo trousers','Stitch • leg')):
            o.data.materials[0]=denim
            if o.name.startswith('Cargo trousers'):
                for vert in o.data.vertices:
                    x,y,z=vert.co
                    theta=atan2(y,x)
                    ann=ease(z,.413,.52)*ease(z,.72,.683)
                    r=(.073*sin(134*z+2.19*sin(theta*3.))+.069*cos(212*z+sin(6*theta))+.041*cos(11*theta+z*23))*ann
                    vert.co.x*=1.+r
                    vert.co.y*=1.+r
            continue
        if o.name.startswith(('Cowl • gathered','Crimp','Sleeve • stitch','Shoulder stitch','Inside the cowl')):
            hide(o);continue
        if not o.name.startswith(('L • instep','R • instep')):continue
        foot=o
        side=1 if o.name.startswith('L') else -1
        for h in list(o.children):
            if h.name.startswith('Trouser hem'):hide(h)
            if h.name.startswith('Ankle'):
                h.scale.x*=.846;h.scale.y*=.865;h.scale.z*=.602
            if h.name.startswith(('White midsole','Tread','Sole piping')):h.data.materials[0]=rand
            if h.name.startswith(('Toe box','Tongue')):h.data.materials[0]=panels
            if h.name.startswith('Flat lace'):h.data.materials[0]=laces
            if h.name.startswith(('Cross seam','Binding','Heel edging')):h.data.materials[0]=dust
            if h.name.startswith('Eyelet'):h.data.materials[0]=meshpanel
        # The cuff contracts below the bunched folds, with a separate cover stitch.
        shape=[(.076,.031,.032),(.075,.036,.038),(.077,.041,.042),(.082,.042,.042),
               (.089,.039,.042),(.093,.038,.041),(.101,.039,.042),(.107,.042,.045),(.11,.044,.046),
               (.114,.042,.045),(.118,.042,.046),(.12,.037,.038),(.123,.052,.056),(.126,.053,.055),
               (.133,.052,.053),(.145,.054,.053),(.151,.051,.054),(.157,.045,.049),(.163,.051,.054),
               (.172,.052,.056),(.18,.05,.054),(.19,.043,.047)]
        if a.n==22:shape=shape[:10]+[(.118,.036,.035),(.125,.034,.035)]
        if a.n in (31,32,33):shape=[]
        def purl(i,t,p):
            low=1-ease(i,8,11)
            r=1.+.026*cos(6*t+1.8*sin(3.*t+.19*i))+.011*sin(13*t+.36*i)
            r+=.031*low*sin(47*t)+.054*(1.-low)*sin(3*t+.68*i)
            return V((p.x*r,p.y*r-.01291-.00647*ease(i,8,19),p.z+.0028*sin(3*t+side)+.00386*cos(4*t+.424*i)))
        if shape:
            o=lathe('Fluted ankle • inset hem',shape,cuffs,foot,rot=(-7,0,0),n=144,soft=1,fn=purl,caps=False)
            o.data.materials.append(denim)
            for p in o.data.polygons:
                if p.index>=11*144:p.material_index=1
            for i,r in [(2,.00072),(4,.00047),(9,.00052)]:
                z,w,b=shape[i]
                pts=[purl(i,t,V(((w+.00053)*cos(t),(b+.00053)*sin(t),z))) for t in angles(144)]
                hem=line('Cuff • topstitch',pts,r,seam,foot,loop=True,bz=False)
                hem.rotation_euler=deg((-7,0,0))
        # Panels hug the last. Imperfect rows of ventilation eyelets catch the rim.
        rows=[]
        for z,y,w in [(-.037,-.186,.026),(-.03,-.185,.036),(-.021,-.177,.04),(-.013,-.167,.041),(-.007,-.155,.044),(-.002,-.148,.043),(.0001,-.142,.039)]:
            rows.append([(u*w+side*.0018,y+.048*u*u,z-.021*u*u) for u in np.linspace(-1,1,29)])
        o=mesh('Leather • curved toe guard',sum(rows,[]),grid(29,len(rows)),dust,foot,smooth=True)
        thick(o,.0019);subdiv(o,1)
        line('Stitch • toe',rows[-2],.000738,seam,foot,bz=False)
        for i in range(3):
            for j in range(11):
                x=(j-5)*.00453+.0021*(i%2)
                y=-.14+i*.005+.018*(x/.042)**2
                z=.003+.0014*i-.00731*(x/.042)**2
                ball('Breather',(x,y,z),(.000743,.0012,.00127),dust,foot,n=7,k=4)
        # Introduce slight variation in the two lacing lengths.
        for d in [-1,1]:
            pts=[(0.,-.061,.064),(d*.023,-.056,.068),(d*.043,-.069,.052),(d*.036,-.082,.055),(d*.018,-.073,.062),(.001,-.062,.061)]
            line('Bow at instep',pts,.00184,laces,foot,roundness=2)
    print('Rebuilt the ribbed hem and shoe construction',flush=True)

def cap(a,body,d,old,mats):
    # Restore the original garment in shoulder space for each pose, then find
    # a new line of stitches on it. The cross seam curves *down* into the
    # underarm. Its meeting point was measured in the source with LK.
    m,welt,thread=mats
    L,W=52,64
    target=np.load(DATA/'wardrobe_07.npz')['measured']
    basis=np.asarray(old.matrix_basis)
    blocks=old.data.shape_keys.key_blocks
    gridposes=[]
    for k in blocks:
        co=np.empty(len(old.data.vertices)*3,np.float32)
        k.data.foreach_get('co',co)
        gridposes.append(co.reshape(-1,3)[:W*L])
    def knot(k):
        tokens=k.name.split()
        return float(tokens[-1]) if tokens[-1].isnumeric() else 1.
    stamps=np.array([1.]+[knot(k) for k in blocks[1:]])
    assert stamps[-1]>90 and np.all(np.diff(stamps)>0),stamps
    F=a.N
    T=d['camera']@d['body']
    lens=d['film']
    index=np.interp(a.age,stamps,np.arange(len(stamps)))
    g=np.minimum(index.astype(int),len(stamps)-2)
    w=cyc(index-g,.0,1.)[:,None,None]
    poses=np.array(gridposes)
    b0=poses[g]*(1-w)+poses[g+1]*w
    p=transform(np.broadcast_to(basis,(F,4,4)),b0).reshape(F,L,W,3)
    u=np.linspace(0.,1.,L)[None,:,None]
    h=np.arange(W)[None,None,:]*pi2/W
    # Compress the cloth across the deltoid and build two vertical ripples.
    t=.48*np.sin(3.2*h+3.68*u)+.19*np.sin(6.4*h-9.8*u)+.33*np.cos(4*h+11.2*u)
    depth=.0056*np.sin(h*5.0+6.342*u+1.17*t)+.00319*np.cos(12.*h+8*u+2.36*t)
    depth+=-.01381*np.exp(-((h-.892-.709*(u-.547)**2+.093*u)/.184)**2)*cyc(u,.12,.59)
    depth*=cyc(u,.047,.319)*cyc(u,1.,.842)
    p[:,:,:,0]-=np.cos(h)*depth
    p[:,:,:,1]+=np.sin(h)*depth
    # Torso and shoulder shift in the same 3-D coordinates, independently of the lens.
    lift=cyc(u,.76,.154)
    p[:,:,:,1]+=.01767+.01217*(1.-lift)+.00947*cyc(-np.sin(h),.0,.841)
    p[:,:,:,0]+=.0013
    p[:,:,:,2]+=.0046-.003*cyc(u,.137,.0)
    cam=transform(T,p.reshape(F,-1,3))
    xy=lens[:,None,:2]+cam[:,:,:2]/cam[:,:,2:]*lens[:,None,2:]
    xy=xy.reshape(F,L,W,2)
    def along(v,g,h):
        i=np.clip(np.floor(g).astype(int),0,L-2);j=np.floor(h).astype(int)%W
        f=np.arange(len(v))[:,None]
        return (v[f,i,j]*(1-(h%1)[:,:,None])+v[f,i,(j+1)%W]*(h%1)[:,:,None])*(1.-(g-i)[:,:,None])+(v[f,i+1,j]*(1.-(h%1)[:,:,None])+v[f,i+1,(j+1)%W]*(h%1)[:,:,None])*(g-i)[:,:,None]
    # Find the closest garment surface in a bounded arc; wrinkle curvature
    # is kept. Damp the fitted parameters to preserve temporal coherence.
    def nearest(k,y0,y1):
        d2=np.sum((xy[:,y0:y1,:13]-target[:,k,None,None])**2,axis=3)
        d2-=d2.min((1,2))[:,None,None]
        v=np.exp(-.5*d2/6.71**2)
        v/=v.sum(axis=(1,2))[:,None,None]
        z=(v*np.arange(y0,y1)[None,:,None]).sum((1,2))
        x=(v*np.arange(13)[None,None,:]).sum((1,2))
        return z,x
    g0,h0=nearest(0,0,8)
    g1,h1=nearest(1,12,24)
    def filter(v):
        ker=np.exp(-.5*(np.subtract.outer(a.age,a.age)/7.6)**2)
        return (ker/ker.sum(1,keepdims=True)@v)[:,None]
    g1=filter(g1)
    h1=filter(h1)
    h0=filter(h0)
    print('Fitted stitch',np.round([h0[0,0],g1[0,0],h1[0,0]],2),flush=True)
    seam=np.arange(0,L)[None,:]+a.age[:,None]*.0
    theta=h1+(h0-h1)*np.exp(-seam/6.63)+.721*np.sin(.117*(seam-g1))-.453*cyc(seam,21.,39.)
    # The back of the seam runs past the armpit, behind the near elbow.
    az=np.linspace(-32.,32.,143)[None,:]
    roll=g1+13.48*cyc(az,-.37,14.861)*cyc(az,31.,16.229)+.217*np.sin(.279*az)
    roll-=.633*np.sin(az*.348)*cyc(az,1.,-5.)*cyc(az,-32.,-21.)
    xtra=az+h1
    hide(old)
    shell=surface('Raglan • shaped shoulder',p,grid(W,L,True),m,body,level=1,step=5)
    thick(shell,.0016)
    def catmull(g,h):
        i=np.floor(g).astype(int)
        j=np.floor(h).astype(int)
        def basis(w):
            return [(1.-w)**3/6.,(4.-6.*w*w+3.*w*w*w)/6.,(1.+3.*w+3.*w*w-3.*w*w*w)/6.,w**3/6.]
        f=np.arange(F)[:,None]
        pts=np.zeros(g.shape+(3,))
        for q,cv in enumerate(basis(g-i)):
            for k,cu in enumerate(basis(h-j)):
                pts+=p[f,np.clip(i+q-1,0,L-1),(j+k-1)%W]*(cv*cu)[:,:,None]
        return pts
    def stitch(g,h,mr,radius,name):
        path=catmull(g,h)
        outer=along(p,g,h+.273)-along(p,g,h-.273)
        vertical=along(p,np.clip(g+.619,0.,L-1.),h)-along(p,np.clip(g-.619,0.,L-1.),h)
        normal=unitv(np.cross(outer,vertical))
        path+=normal*(radius*.28+.000771)
        if name.startswith('Dart'):
            path=np.concatenate([path[:,:1]+np.array([.0147,-.0043,.0027]),path],axis=1)
        trace(name,path,radius,mr,body,k=7)
    for extra,radius,material in [(0.,.000946,welt),(-.228,.000438,thread),(.231,.000406,thread)]:
        stitch(seam,theta+extra,material,radius,'Dart • shoulder')
        stitch(roll-extra,xtra,material,radius,'Dropped shoulder • double seam')
