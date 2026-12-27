"""The office worker breaking clear of the fog, C18."""
from cvplayer import *

def fibre_field(name,base,p,w,mats,idx,sweep=(0.,.005,.049),shadow=True):
    normal=unitv(p-np.asarray(sweep))
    tangent=unitv(np.gradient(p,axis=1))
    trans=unitv(np.cross(normal,tangent))
    v=w[:,:,None]*trans
    q=np.stack([p-v,p+v],axis=2).reshape(-1,3)
    a,b=p.shape[:2]
    layout=np.arange(len(q)).reshape(a,b,2)
    strips=np.stack([layout[:,:-1,0],layout[:,:-1,1],layout[:,1:,1],layout[:,1:,0]],2)
    o=mesh(name,q,strips.reshape(-1,4),mats,base,smooth=True,mid=np.repeat(idx,b-1))
    o.visible_shadow=shadow
    return o

def tousle(a,d):
    # The temples sit below the fringe. The front is windblown, nearly
    # vertical over the nose. Estimate its span and depth along a 3-D arc.
    for o in a.skull.children:
        if o.name.startswith(('Breeze','Swept locks','Receding','Sideburns','Evening stubble','Short cut')):hide(o)
    scalp=empty('Wind • cropped black hair',parent=a.skull)
    rng=np.random.default_rng(18941)
    mats=[]
    for j,c in enumerate(['070a0e','090e14','0a0f16','0e121c','151923','20212c','282c37','383943']):
        m=mat('Running • hair '+c,c,.719-.0311*j,.037,grain=.205,scale=864,bump=.000074)
        bs=next(p for p in m.node_tree.nodes if p.type=='BSDF_PRINCIPLED')
        socket(bs,'Specular IOR Level',.107+j*.0177)
        socket(bs,'Anisotropic IOR Level',.446)
        mats.append(m)
    crown=d['crown'];lower=d['lower'];sides=d['envelope']
    hair_top=np.clip(np.nanmedian(crown[144:184])*.001,.148,.175)
    hairline=np.clip(np.nanmedian(lower[142:191])*.001,.105,.131)
    widths=np.nanmedian(sides[109:158],axis=0)
    half=np.clip((widths[1]-widths[0])*.0005,.086,.098)
    cx=np.clip(np.mean(widths)*.001,-.004,.003)
    print('hair • crown/fringe/temple',np.round(1000*np.array([hair_top,hairline,half,cx]),2))
    def dome(phi,h):
        s,c=np.sin(phi),np.cos(phi)
        minz=-.015+.054*cyc(c,-.607,.129)+.063*cyc(c,.123,.708)+.017*cyc(c,.541,.877)
        minz+=(.0029*np.cos(12.*phi)+.00171*np.sin(27*phi))*cyc(c,.371,.71)
        minz+=cyc(c,.573,.792)*(hairline-.119)
        a0=np.arccos(np.clip((minz-.047)/(hair_top-.056),-.951,.891))*h
        x=cx+(.00217*cyc(h,.49,.883)+half-.0093)*np.sin(a0)*s
        y=.014-(.126-.015*cyc(c,.487,.87))*np.sin(a0)*c
        y-=.0047*cyc(c,.58,.89)
        z=.047+(hair_top-.056)*np.cos(a0)
        return np.stack([x,y,z],-1)
    N=137
    mode=np.arange(N)*(pi2/N)-pi
    h=np.linspace(.002,1.021,54)[:,None]
    p=dome(mode[None,:]+h*.0,h)
    o=mesh('Hairline • temples',p.reshape(-1,3),grid(N,len(h),True),mats[2],scalp,smooth=True)
    thick(o,.0041)
    for layer,count,blade in [(0,1473,True),(1,4835,False)]:
        r=lambda x:rng.normal(0.,x,(count,1))
        t=np.linspace(0.,1.,24)[None,:]
        h0=rng.uniform(.714,1.046,(count,1));h0[::3]=rng.uniform(.389,.844,h0[::3].shape)
        h1=h0-rng.uniform(.263,.719,(count,1))
        h=h0+(h1-h0)*t
        ang=rng.uniform(-pi,pi,(count,1))
        phase=rng.uniform(-pi,pi,(count,1))
        s=np.where(ang<-.105,-1.,1.)
        phi=ang+.017*np.cos(7*t+phase)+s*t*(.449+r(.143))+.145*np.sin(2.74*ang)*np.sin(pi*t)
        p=dome(phi,h)
        v=unitv(p-[0.,.024,.063])
        width=(rng.uniform(.00069,.00261,(count,1)) if blade else rng.uniform(.000063,.000224,(count,1)))
        lift=r(.00271)+(.00391 if blade else .00715)
        fuzz=.00182*np.cos(9.21*t+phase)+.00102*np.sin(19.*t+phase+phi)
        rise=.00203+fuzz+lift*(.33+.64*np.sin(pi*t))
        p+=v*rise[:,:,None]
        p[:,:,2]+=t**2*(.0056+r(.00398))*cyc(np.cos(ang),.494,.892)
        p[:,:,1]+=.008727*t**2
        w=width*(.021+.994*np.sin(pi*t)**.472)*(1.-t**4)
        grade=rng.choice(8,count,p=[.133,.179,.203,.191,.144,.094,.041,.015])
        fibre_field('Crown • '+str(layer),scalp,p,w,mats,grade,shadow=blade)
    # Short tufts driven upwards by the run. Roots follow the irregular
    # front hairline estimated on the registered neighbourhood of the brow.
    for i,count in enumerate([622,2241]):
        r=lambda s:rng.normal(0,s,(count,1))
        t=np.linspace(0,1,22)[None,:]
        x0=rng.uniform(-.058,.051,(count,1))
        x0+=.00171*np.sin(496*x0)
        phase=r(3.91)
        top=np.interp(x0*1000,np.arange(330)-165.,np.nan_to_num(crown,nan=139.))*.001
        f=np.interp(x0*1000,np.arange(330)-165.,np.maximum(.001*np.nan_to_num(lower,nan=77.),.072))
        root=.121-.004*cyc(abs(x0),.021,.05)-.016*cyc(abs(x0),.052,.061)
        root=.694*root+.306*f+.00297+.00176*np.sin(185.*x0)-.00103*np.cos(139*x0)+r(.00194)
        radius=np.sqrt(np.clip(1.-(x0/.082)**2,.19,1))
        y0=-.0883*radius+r(.00181)
        height=top-.0035+.0047*np.cos(149*x0)+r(.0061)
        height-=.0161*cyc(abs(x0),.022,.05)
        height+=.0054*np.sin(281.*x0)-.0011*np.sin(367.*x0)+.0056*cyc(x0,-.021,-.042)
        height[::19]+=.00631
        x=x0+t*(.0051+r(.00571)+.00583*np.cos(x0*327)+.0161*np.sin(x0*41))
        z=root+(height-root)*np.sin(t*2.46)+.00083*np.cos(10.21*t+phase)
        y=y0-.0063*np.sin(pi*t)+(.091+r(.0114)+.018*radius)*t**1.719+.00111*np.sin(11.*t+phase)
        x+=.00141*np.sin(8.7*t+phase)
        p=np.stack([x,y,z],axis=2)
        blade=rng.uniform(.000511,.00213,(count,1)) if not i else rng.uniform(.000062,.000191,(count,1))
        w=blade*(.027+.91*np.sin(pi*t)**.527)
        c=rng.choice(8,count,p=[.172,.192,.181,.161,.156,.083,.041,.014])
        fibre_field('Fringe • airborne '+str(i),scalp,p,w,mats,c,shadow=not i)
    for side in (-1,1):
        # A narrow wedge of hair comes down in front of each ear.
        n=261
        u=np.linspace(.0,1.,n)[:,None];t=np.linspace(.0,1.,13)[None,:]
        z=.104-t*rng.uniform(.045,.068,(n,1))+.0027*np.sin(15.*u)
        y=-.026+.022*u-.00267*np.sin(5*t+17*u)
        x=side*(.075+.00271*u+.007*np.sin(pi*t)+.00127*np.sin(93.*u+14*t))
        p=np.stack([x,y,z],axis=2)
        c=rng.integers(0,5,n)
        fibre_field('Short temples',scalp,p,.0011*(1.-t**3.)+u*.000049,mats,c)
    # Keep the individual locks in the skull frame while the front sweeps
    # sideways together a few millimetres during a change of direction.
    for o in scalp.children:
        if not o.name.startswith('Fringe'):continue
        v=np.empty(3*len(o.data.vertices),np.float32);o.data.vertices.foreach_get('co',v)
        v=v.reshape(-1,3)
        q=cyc(v[:,2],.102,.173)
        o.shape_key_add(name='Standing')
        for side in (-1,1):
            key0=o.shape_key_add(name='To the '+('right' if side<0 else 'left'))
            x=v.copy();x[:,0]+=.00391*side*q;x[:,1]+=.0042*q;x[:,2]+=.0023*q
            key0.data.foreach_set('co',x.ravel())
            for f in range(1,63):
                w=.67*sin(f*.418)+.391*sin(.761*f-.629)
                key0.value=sat(side*w);key(key0,f,'value')

def stubble(a):
    # Parent very short hairs to the solved moving cheeks and philtrum.
    # Fixed barycentric seeds prevent sparkle as the jaw opens.
    rng=np.random.default_rng(876)
    tris=np.array([p.vertices[:] for p in a.old.data.polygons[:852]],dtype=int)
    ref=a.live[0,tris]
    y=np.cross(ref[:,1]-ref[:,0],ref[:,2]-ref[:,0])
    area=norm(y)
    ids=rng.choice(len(tris),size=33016,p=area/area.sum())
    mix0=rng.dirichlet([1.,1.,1.],len(ids))
    base=(ref[ids]*mix0[:,:,None]).sum(1)
    x,y,z=base.T
    x=abs(x)
    sel=(z<-.023-(.035*cyc(x,.052,.015)))&(z>-.084)&(y<-.023)
    sel|=(x>.039)&(z<.001-1.93*(.071-x))&(z>-.033)&(y<-.019)
    sel|=(z<-.009)&(z>-.019)&(x<.026)&(x>.003+cyc(z,-.017,-.01)*.0091)
    ids=ids[sel][::2];mix0=mix0[sel][::2]
    F=a.live[:,tris[ids]]
    p=np.sum(F*mix0[None,:,:,None],axis=2)
    rng2=np.random.default_rng(706)
    normal=unitv(np.cross(F[:,:,1]-F[:,:,0],F[:,:,2]-F[:,:,0]))
    normal*=np.where(normal[0:1,:,1:2]>0,-1.,1.)
    p+=normal*.000241
    n=len(ids)
    r=rng2.uniform(.000067,.000234,(n,1))
    dr=np.column_stack([rng2.normal(.0,.000452,n),rng2.normal(.0,.000103,n),-rng2.uniform(.000481,.001791,n)])
    q=np.stack([p+r*[1,0,0],p-r*[1,0,0],p+dr+normal*.000493],axis=2)
    m=mat('Day-old stubble','221e21',.744,.031,alpha=.663)
    o=surface('Beard • short stubble',q.reshape(a.N,-1,3),np.arange(n*3).reshape(n,3),m,a.skull,step=2,level=0)
    o.visible_shadow=False
    print('Stubble count',n,flush=True)

def race(a):
    d=np.load(DATA/'office_18.npz')
    assert d['uid']==a.data['sha']
    tousle(a,d)
    stubble(a)
    gusts(a)
    grips=np.load(DATA/f'cloth_18_{a.input}.npz')
    assert grips['sha']==a.data['sha']
    from dexterity import tailor
    tailor(a,grips)
    business(a,grips)
    bridge(a,grips)
    stride(a,grips)
    from fogbound import second_plane
    second_plane(a)
    from draggled import street_wear
    street_wear(a)


def business(a,grips):
    body=a.head.parent
    root=body.parent
    wool=mat('Soot on worsted','0a1018',.879,.003,grain=.283,scale=515,bump=.000334,luster=.027)
    facing=mat('Lapel • rolled edge','0f161c',.821,.011,grain=.351,scale=806,bump=.000376,luster=.037)
    inset=mat('Underside and seam','06080e',.862)
    broad=mat('Steel grey cotton','67707a',.764,.029,grain=.228,scale=817,bump=.000246,luster=.051)
    fold=mat('Pale collar • white cotton','6e7479',.786,.019,grain=.231,scale=817,bump=.00018,luster=.024)
    tie=mat('Tie • navy silk','07111d',.541,.068,grain=.199,scale=891,bump=.000316,luster=.053)
    backneck=mat('Neck • shade under jaw','332629',.815,.036,.037*a.gain)
    for m in [wool,facing,broad,fold,tie,inset]:
        sh=next(b for b in m.node_tree.nodes if b.type=='BSDF_PRINCIPLED')
        socket(sh,'Specular IOR Level',.049 if m in (wool,facing) else .239)
    for o in list(body.children):
        if o.name.startswith(('Collar open','Knot','Notched lapel','Wind collar','Rolled edge','Shoulder line',
                              'Wind in the shirt','Wind in the tie','Tie','Lapels')):hide(o)
        elif o.name.startswith('Neck'):o.data.materials[0]=backneck
        elif o.name.startswith(('Tunic','Jacket tail')):
            for i in range(len(o.data.materials)):o.data.materials[i]=wool
    for o in root.children:
        if o.name.startswith(('Sleeve •','Stitch • arm')):
            for i in range(len(o.data.materials)):o.data.materials[i]=wool
    # Shirt width ranges from about 160 mm just beneath the open collar to
    # just over 230 mm above the waist (median of the visible chest patch).
    v=np.linspace(.0,1.,111)[:,None];u=np.linspace(-1.,1.,73)[None]
    chest=.147-.045*cyc(v,.631,.936)-.032*cyc(v,.892,1.)
    x=chest*u-.0045+.00324*np.cos(14.1*v+.87*u)
    z=.043+v*.491+.00293*np.cos(2.139*v+u)
    d=.174-.0145*u*u+.00847*np.sin(v*pi)-.0523*cyc(v,.819,1.)-.00315*np.sin(11.3*v+u)
    d+=.00291*np.cos(25*v+6.3*u-1.3*np.sin(u*4.))+.00137*np.sin(46.1*v+16*u)
    d+=.0077*np.cos((63.21+5.11*np.cos(2.*u))*v-7.1*u+.417*np.sin(85*v+4.*u))*cyc(v,.38,.018)
    d+=.0029*np.cos(51.61*v+14*u)*cyc(abs(u),.447,.8719)
    d+=.00382*np.sin(48.*v+13.8*u+.341*np.sin(24.79*u))*cyc(v,.47,.696)*cyc(v,.992,.892)
    d-=.036*cyc(abs(u),.837,1.)+.007*cyc(v,.938,1.)
    z-=.0236*cyc(v,.831,1.)*(1.-cyc(abs(u),.19,.836))
    d+=.0162*cyc(v,.82,1.)
    d+=.00183*np.sin(44.*v-7.*u+.39*np.sin(10.2*u))*cyc(v,.31,.71)*cyc(v,.903,.82)
    p=np.stack([x,-d,z],2)
    o=mesh('Strained shirtfront',p.reshape(-1,3),grid(u.size,len(v)),broad,body,smooth=True)
    subdiv(o,1)
    for i in (33,38):
        line('Button band',p[:,i]+[.0,-.0012,.0],.00137,broad,body,1,bz=False)
    # The running shirt stretches diagonally with the shoulder as the left
    # hand rises. The placket remains stationary on its centre seam.
    o.shape_key_add(name='Ironed',from_mix=False)
    for j in (-1,1):
        b=o.shape_key_add(name='Shoulder pull '+str(j),from_mix=False)
        q=p.copy()
        r=cyc(u*j,.137,.737)*cyc(v,.11,.39)*cyc(v,.976,.827)
        st=np.sin(64*v-6.*j*u+.711*np.sin(13.61*v))*r
        q[:,:,1]-=.00441*st
        q[:,:,2]+=.0117*r+.0031*st
        b.data.foreach_set('co',np.float32(q.ravel()))
        for f in range(1,63):
            b.value=.49+.421*j*np.cos((f-34.)*pi2/18.74)+.062*np.cos(f*.67)
            key(b,f,'value')
    # Shoulder and chest are connected in the same darted panel. The rolled
    # lapel and reverse have independent faces and an angular notch.
    model=np.array([[.008,.145,.143,.185,.059],[.065,.141,.166,.189,.053],
        [.131,.131,.154,.185,.049],[.183,.125,.164,.182,.047],[.24,.128,.171,.19,.037],
        [.325,.12,.182,.191,.024],[.412,.107,.182,.199,.023],[.455,.098,.177,.206,.018],
        [.493,.085,.172,.211,.014],[.511,.074,.154,.197,.010],[.527,.072,.132,.154,.013],
        [.539,.066,.092,.093,.022],[.539,.056,.079,.067,.016]])
    z,edge,front,w,back=curve(model[None],117)[0].T[:,:,None]
    t=np.linspace(0,1.,45)[None]
    for side in (-1,1):
        l=edge+.0087*cyc(z,.229,.43)*cyc(z,.538,.486)-.0051*side+.0018*np.cos(z*39+side*2)-.00781*cyc(z,.317,.51)
        w1=w+.0314*cyc(z,.356,.473)*cyc(z,.541,.501)+.0093*cyc(z,.21,.061)+.00721*np.sin(z*14+side)
        x=side*(l+(w1-l)*np.sin(t*pi*.543))
        y=-front-.0156+(front+.0156+back)*t**1.85
        y+=.0043*np.sin(51*z+11*t+side*1.9)+.00151*np.cos(118*z-14*t)
        y+=.00658*np.sin(21*z-9*t+side)*cyc(z,.334,.184)
        z0=z-.026*cyc(z,.287,.509)*cyc(t,.037,.568)+.00511*np.sin(pi*t)*cyc(z,.411,.558)-.00168*np.cos(13*t+21*z)
        v0=np.stack([x,y,z0],2)
        fs=grid(t.size,z.size)
        ob=mesh('Suit • dart',v0.reshape(-1,3),fs if side>0 else [h[::-1] for h in fs],wool,body,smooth=True)
        thick(ob,.0046);subdiv(ob,1)
        line('Suit • piping',v0[:,0],.00192,inset,body,1,bz=False)
        # Narrow notch. The fold has enough relief to carry a moving highlight.
        collar=np.array([[.539,.058,.085,.072,.045],[.517,.07,.155,.12,.078],
                          [.478,.082,.179,.151,.097],[.465,.085,.181,.149,.113],
                          [.461,.085,.184,.126,.128],[.456,.087,.187,.161,.101],
                          [.448,.089,.191,.161,.111],[.389,.107,.188,.152,.112],
                          [.332,.112,.191,.148,.142],[.262,.117,.187,.141,.153],[.154,.123,.176,.128,.165]])
        z2,l2,d2,r2,b2=curve(collar[None],59)[0].T[:,:,None]
        x=side*(l2+(r2-l2)*t)-.00441
        y=-d2*(1.-t)-b2*t-.01221*np.sin(t*pi)-.01166*cyc(z2,.569,.508)
        lift=.0049*np.sin(7*t+z2*21.)
        z3=z2-.0091*t+.0024*np.sin(5*t+z2*10.)
        g=np.stack([x,y+lift,z3],2)
        fs=grid(t.size,z2.size)
        o=mesh('Suit • pointed lapel',g.reshape(-1,3),fs if side<0 else [h[::-1] for h in fs],facing,body,smooth=True)
        thick(o,.00243)
        line('Suit • edge',g[:,-1],.00112,wool,body,1,bz=False)
    # A single dark band supports the knot where the shirt turns under
    # the collar. Its curve follows the throat even when the head turns.
    lathe('Tie • hidden band',[(.474,.075,.104,-.061),(.497,.081,.106,-.064),
        (.513,.082,.11,-.063),(.523,.075,.094,-.054),(.528,.069,.084,-.051),
        (.534,.066,.073,-.04)],tie,body,n=44,soft=1)
    lathe('Starched collar',[(.481,.089,.092,-.062),(.504,.081,.094,-.057),(.516,.072,.086,-.047),
         (.535,.068,.068,-.028),(.556,.061,.067,-.013),(.558,.062,.067,-.014)],backneck,body,n=54,soft=1)
    for side in (-1,1):
        template=np.array([[.567,.049,.051,.057,.038],[.559,.044,.079,.059,.049],
                    [.546,.035,.106,.063,.081],[.535,.026,.126,.066,.098],
                    [.524,.008,.161,.068,.126],[.509,.019,.174,.074,.151],
                    [.488,.042,.186,.082,.166],[.475,.056,.19,.083,.171],
                    [.461,.071,.194,.077,.187],[.458,.074,.195,.075,.193]])
        z,L,D,U,V0=curve(template[None],63)[0].T[:,:,None]
        X=side*(L+(U-L)*t)+.00344+.0072*side*cyc(z,.562,.493)
        Y=-D+(D-V0)*t-.0074*np.sin(t*pi)*cyc(z,.575,.532)
        Z=z+.00161*side-.00381*np.sin(pi*t)-.0281*cyc(z,.491,.565)
        Y-=.0136*cyc(z,.49,.546)
        Z+=.0148*cyc(t,.033,.876)*cyc(z,.513,.526)
        Z-=.0111*cyc(t,1.,.21)*cyc(z,.534,.504)
        Y-=.0071*cyc(z,.491,.526)
        X-=.005*side*cyc(z,.541,.497)*cyc(t,.86,.0)
        p=np.stack([X,Y,Z],2)
        fs=grid(t.size,z.size)
        o=mesh('Collar • point',p.reshape(-1,3),fs if side<0 else [h[::-1] for h in fs],fold,body,smooth=True)
        thick(o,.00148);subdiv(o,1)
        line('Collar • topstitch',p[:,2],.000628,fold,body,1,bz=False)
    def pinch(i,theta,p):
        p.x+=.0025*sin(3*theta+.53*i)+.00041*i
        p.y+=.0026*sin(6*theta+.54*i)
        return p
    lathe('Tie • four in hand',[(.455,.014,.008,-.195),(.463,.017,.012,-.194),
        (.476,.019,.015,-.194),(.493,.029,.014,-.193),(.503,.033,.014,-.19),
        (.512,.033,.012,-.189),(.522,.032,.009,-.181),(.532,.024,.009,-.172)],tie,body,n=40,soft=1,fn=pinch)
    g=np.linspace(0,1.,66)[None,:,None];t=np.linspace(-1.,1.,13)[None,None,:]
    f=a.age[:,None,None]
    width=.022+.023*cyc(g,.0,.881)+.0013*np.sin(7*g)
    flutter=np.sin(.347*f-3.51*g)-.43*np.sin(.823*f-3.43*g)
    x=.0039-.0217*g+width*t+.0325*g**1.79*flutter+.00385*np.sin(9.741*g-.2491*f)
    y=-.1979-.042*g-.0441*g*g+.01113*np.cos(7.13*g-.462*f)*cyc(g,.161,.844)
    y=y+.0061*t*t-.00371*np.cos(5*t-3.83*g)*cyc(g,.261,.034)
    z=.475-.397*g+.029*g**10*abs(t)+.0134*np.sin(g*12.-.342*f)*g*g+.0019*t
    p=np.stack([x,y,z],3)
    o=surface('Tie • running',p,grid(t.size,len(g[0])),tie,body,level=1,step=2)
    thick(o,.0024)


def gusts(a):
    # Separate controls for width and lift on each side as the air catches
    # the longer strands, plus a control for the measured crown height.
    data=np.load(DATA/'wind_18.npz');assert data['uid']==a.data['sha']
    motion=data['motion']
    root=next(o for o in a.skull.children if o.name.startswith('Wind • cropped'))
    rng=np.random.default_rng(3313)
    mats=[mat('Temple • '+c,c,.638,.031,grain=.231,scale=380,bump=.000174) for c in ('070912','101016','151519','191f26','252d33')]
    for side in (-1,1):
        k=0 if side<0 else 2
        n=1468
        u=np.linspace(.0,1.,n)[:,None]
        phase=rng.normal(.0,1.934,(n,1))
        flutter=rng.normal(.0,.00161,(n,1))
        t=np.linspace(0,1,23)[None,:]
        width_tag=rng.random((n,1))
        link=np.cos(18.*width_tag+2.*u)
        X=side*(.038+.004*u+(.046+.003*u)*np.sin(.5*pi*t)+.00141*np.cos(t*8.+phase)+.0031*np.sin(19*u))
        X+=side*(.00292*link+.00263*width_tag)*np.sin(t*.5*pi)
        Y=-.064+.047*u+.063*t**1.61+flutter+.00407*np.sin(24.9*u+2.964*t)
        Z=.109+.0311*u+.00371*np.sin(t*3.8)-(.086-.048*u)*t**2.+.00421*np.sin(9.2*u)+.0021*np.sin(5*t+phase)
        Z+=.0063*link+.00418*np.sin(4.1*t+3.*width_tag)
        Z+=.00241*np.cos(21.*width_tag)+.00421*cyc(u,.61,.94)
        w=(.016+np.sin(pi*t)**.579)*rng.uniform(.000093,.000377,(n,1));w[::7]*=4.72
        v=np.stack([X,Y,Z],2)
        o=fibre_field('Fringe • left gust' if side<0 else 'Fringe • right gust',root,v,w,mats,rng.choice(5,n,p=[.42,.294,.137,.11,.039]))
        v=np.empty(3*len(o.data.vertices),np.float32);o.data.vertices.foreach_get('co',v)
        p=v.reshape(n,23,2,3)
        o.shape_key_add(name='Rest')
        for param in range(2):
            b=o.shape_key_add(name=['Stretch','Lift'][param]);q=p.copy()
            weight=t**1.2*cyc(u,.061,.961)*(.844+.171*link)
            if param==0:
                q[:,:,:,0]+=side*(weight*(.017+.00478*np.cos(16.2*u)))[:,:,None]
                q[:,:,:,1]-=(weight*.022)[:,:,None]
                q[:,:,:,2]+=(weight*.0082)[:,:,None]
            else:
                q[:,:,:,2]+=(weight**.817*(.033+.00441*np.sin(19*u)))[:,:,None]
            b.data.foreach_set('co',q.ravel())
            profile=cyc(motion[:,k],76,110) if not param else cyc(motion[:,k+1],114,135)
            for j,w0 in enumerate(profile):
                b.value=.891*w0
                key(b,j+1,'value')
        # Curved temple roll behind the flying tips. Individual strands
        # originate at the hairline and trace the contour over the ear.
        phi=np.linspace(0.,pi/2,29)[None,:]
        for j in range(2):
            variation=rng.normal(.0,1.,(n,1))
            center=rng.uniform(.0,1.,(n,1))
            Y=-.060+.078*u+(.019+.021*center)*np.sin(phi)+.0021*np.sin(6.*phi+phase)
            offset=(-.006+.014*center+.0015*variation)
            X=side*(.026+.013*u+(.069-.013*u)*np.sin(phi)+offset-.0092*np.sin(phi)**12
                +.00168*np.sin(2.*phi+phase))
            Z=.054+.088*np.cos(phi)-.017*np.sin(phi)**18+.0021*np.cos(7.*phi+phase)+offset
            Z-=.0198*(1.-center)**2+.007*cyc(u,.651,1.)
            Z+=.0047*np.sin(8.73*u)
            w=(.061+np.sin(2*phi)**.58)*rng.uniform(.000086,.000319,(n,1))
            if not j:w*=3.79
            v=np.stack([X,Y,Z],2)
            o=fibre_field('Temples • undercut '+str(side),root,v,w,mats,rng.choice(5,n,p=[.43,.252,.147,.129,.042]),shadow=not j)
            v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v)
            q=v.reshape(n,-1,2,3)
            o.shape_key_add(name='At rest')
            b=o.shape_key_add(name='Pulse')
            q[:,:,:,0]+=side*(.00793*center*np.sin(phi)**1.173)[:,:,None]
            q[:,:,:,2]+=(.00392*center*np.sin(2*phi))[:,:,None]
            b.data.foreach_set('co',q.ravel())
            for frame,amp in enumerate(motion[:,k],1):
                b.value=cyc(amp,83.,116.)
                key(b,frame,'value')
    for o in root.children:
        if not o.name.startswith('Fringe • airborne'):continue
        p=np.empty(3*len(o.data.vertices),np.float32);o.data.vertices.foreach_get('co',p);p=p.reshape(-1,3)
        b=o.shape_key_add(name='Crown • action',from_mix=False)
        p[:,2]+=.0167*cyc(p[:,2],.118,.166)
        b.data.foreach_set('co',p.ravel());b.slider_min=-.644
        for j,value in enumerate(motion[:,4]):
            b.value=np.clip((value-169.)/21.,-.644,.891)
            key(b,j+1,'value')

def bridge(a,grips):
    chest=a.head.parent
    T=np.linalg.inv(grips['camera']@grips['body'])@a.proj
    anchor=np.array([[0.,.002,-.017]],float)[None].repeat(a.N,0)
    location=transform(T,anchor)[:,0]
    z=np.linspace(.0,1.,32)[None,:,None]
    theta=np.arange(48)*pi2/48
    u=np.sin(theta)[None,None,:];c=np.cos(theta)[None,None,:]
    r=.052+.015*cyc(z,.558,.096)+.004*cyc(z,.591,.979)
    w=cyc(z,.212,.926)
    x=u*r+w*location[:,0,None,None]
    y=-c*r*1.168+w*location[:,1,None,None]-.0411*(1-w)
    h=.483+z*(location[:,2,None,None]-.471)+.0031*np.cos(2*theta)[None,None,:]
    h=h+x*.0
    m=mat('Neck • over the collar','30272a',.649,grain=.216,scale=184,bump=.000264)
    y+=.01321*cyc(h,.565,.523)*np.maximum(0.,c)
    o=surface('Neck • effort',np.stack([x,y,h],3),grid(48,32,True),m,chest,level=1,step=1)


def stride(a,d):
    """Replace the free upper limbs with two-link solves in actor-root space."""
    from anatomy import Skeleton,fingers_along
    fit=np.load(DATA/'elbows_18.npz')
    rig=Skeleton.__new__(Skeleton)
    rig.dims={'arm':(.285,.255)}
    root=a.head.parent.parent
    rig.rig=next(o for o in root.children if o.type=='ARMATURE')
    rig.prev={}
    rig.q={b.name:b.bone.matrix_local.to_quaternion() for b in rig.rig.pose.bones}
    assert fit['uid']==d['sha']
    for j,side in enumerate((1,-1)):
        label='L' if side==1 else 'R'
        wrist=next(o for o in root.children if o.name.startswith(label+' • wrist'))
        for f,(p,e,q) in enumerate(fit['local'][:,j],1):
            # After the wrist is no longer visible it returns to the rest
            # cycle. Ease the little finger round the outer corner of the coat.
            if side>0 and not fit['used'][f-1,j]:
                offset=.0326*np.exp(-((q[1]+.102)/.094)**2)*ease(.138-q[2],0.,.051)
                q=q.copy()
                q[0]+=offset
                v=q-p
                q=p+v*min(1.,.535/np.linalg.norm(v))
                h=np.linalg.norm(q-p);v=(q-p)/h
                rad=e-p-np.dot(e-p,v)*v
                shift=(h*h+.285**2-.255**2)/(2.*h)
                e=p+shift*v+unitv(rad)*np.sqrt(.285**2-shift**2)
            rig.pose(f,'arm',side,p,q,(side*.348,.81,-1.),pin=e)
            rise=ease(-q[1],.068,.389)
            reach=ease(q[2],.087,.293)
            forward=V((-side*(.071+.572*rise),-.55-.33*rise,-.876+.98*rise+.441*reach))
            normal=V((side,-.248+.381*rise,.314-.208*rise))
            rot=fingers_along(forward,normal)
            put(wrist,f,V(q),rot)
    # The wool wrinkles along the joint; the smaller white cuff remains
    # a separate pigmented ring underneath it.
    mat0=bpy.data.materials['Soot on worsted']
    from sleeve_drape import overarm
    overarm(a,a.head.parent,mat0)
    for o in root.children:
        if o.name.startswith('Fleece • folds'):
            o.name='Bunched worsted • '+o.name.rsplit(' ',1)[-1]
            o.data.materials[1]=bpy.data.materials['Lapel • rolled edge']
            o.data.materials[2]=mat0
    a.s.render.motion_blur_shutter=.398
