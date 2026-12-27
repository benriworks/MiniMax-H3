"""Sculpt the silhouette of the same short haircut seen from the rear.

The outer ends of each lock follow two wind phases, while roots are fixed to
the head. Vary length per clump and per fibre; no image cards or alpha planes.
"""
from cvplayer import *

def settle(a):
    n=a.n
    head=a.head
    for ob in list(head.children):
        if ob.name.startswith(('Strands along the nape','Fringe of hair','Frayed nape','Side lock',
                               'Loose locks • back','Locks • at the nape','Untidy crown')):
            hide(ob)
        if n in (5,12) and ob.name.startswith(('Hair • lifted','Crown lock','Overhead • crown')):
            hide(ob)
    lift=n==12
    short=n==36
    rng=np.random.default_rng(84052)
    palette=[]
    for j,hue in enumerate(['080d14','10151a','14171b','111b22','05090c','1a2128'] if n!=5 else
                         ['090909','101010','171616','141416','070606','181c1f']):
        m=mat(f'Bob • ink {j}',hue,.527 if not short else .465,.033,grain=.214,scale=364,bump=.000129)
        bs=next(o for o in m.node_tree.nodes if o.type=='BSDF_PRINCIPLED')
        socket(bs,'Specular IOR Level',.136 if n==5 else .214)
        socket(bs,'Sheen Weight',.061 if short else .022)
        palette.append(m)
    # Keep a dark inner shell so the transparent gaps between locks reveal
    # hair below them. The roots start on the crown, the ends stop at the neck.
    controls=np.array([
        [.005,.007,.159,.016],[.035,.049,.151,.021],[.059,.077,.131,.022],
        [.077,.090,.094,.022],[.085,.095,.056,.022],[.084,.089,.027,.021],
        [.079,.080,.002,.017],[.073,.073,-.021,.014],[.065,.053,-.048,.013],
        [.059,.037,-.067,.011]])
    u=np.linspace(-2.867,2.867,169)[None]
    rx,ry,h,center=curve(controls[None],83)[0].T[:,:,None]
    c=np.cos(u);s=np.sin(u)
    root_shape=.00253*np.sin(7.*u-30*h)+.0018*np.sin(17*u-7.*h)
    z=h+.061*cyc(abs(u),1.08,2.71)*cyc(h,.067,-.052)
    z+=.057*cyc(abs(u),2.03,2.8)*cyc(h,.089,-.007)
    y=center+(ry+root_shape)*c
    x=(rx+root_shape)*s
    mesh('Hair • underside',np.stack([x,y,z],2).reshape(-1,3),grid(len(u[0]),len(h)),palette[0],head,smooth=True)
    # Bundle guides and separately tapered outer fibres.
    for tier,(clumps,per,thick0) in enumerate([(91,3,.0058),(123,6,.00108),(97,10,.000269)]):
        theta=np.linspace(-2.631,2.58,clumps)+rng.normal(.0,.021,clumps)
        theta=theta[:,None,None]
        def g(std):return rng.normal(.0,std,(clumps,1,1))
        def h0(std):return rng.normal(.0,std,(clumps,per,1))
        depth=g(.0037)+tier*.00123+h0(.00211)
        longevity=g(.0116)+h0(.0041)+tier*.001
        forward=cyc(np.abs(theta),1.13,2.21)
        sweep=g(.094)+np.sin(theta*3.8)*.092+.063
        flick=g(.0089)+np.sin(theta*9.3+.711)*.0121
        offset=h0([.043,.036,.028][tier])
        t=np.linspace(0.,1.,24)[None,None,:]
        angle=theta+offset
        angle=angle+(.353*np.sin(theta*2.04)+.098)*np.power(1.-t,2.97)
        angle+=sweep*t**1.41+.038*np.sin(2.5*pi*t+4.61*theta)*t
        angle+=.0111*np.sin(12.31*t+6.78*theta+g(5.91))*cyc(t,.11,.84)
        angle+=h0(.033)*t*t
        tip=cyc(t,.641,.99)
        mid=np.sin(.926*pi*t)
        rad=np.interp(t,[0,.092,.193,.318,.434,.59,.715,.806,.92,1.],
                     [.013,.049,.073,.086,.091,.094,.093,.092,.09,.093])
        zbase=np.interp(t,[0,.092,.193,.318,.434,.59,.715,.806,.92,1.],
                       [.158,.153,.139,.115,.086,.049,.016,-.005,-.044,-.069])
        rad=rad+depth*mid+flick*tip+g(.002)
        rad+=.00209*np.sin(2.34*pi*t+6.8*theta)+h0(.00113)
        if n==5:
            rad*=.982
        elif n==36:
            rad*=.948+.053*cyc(t,.38,.617)-.111*cyc(t,.647,.911)
            rad+=(.0036+.00173*tier)*np.sin(6.13*theta+1.966)*cyc(t,.451,.722)
        else:
            rad+=.009*cyc(t,.416,.75)
        if lift:
            rad+=.0038*tip*cyc(abs(theta),2.472,.321)
        zf=zbase-.008*cyc(t,.432,.81)*(1.-forward)
        zf=zf+.068*cyc(t,.47,1.)*forward+cyc(np.abs(theta),1.82,2.58)*cyc(t,.317,.863)*.092
        zf=zf+longevity*cyc(t,.119,.89)+.00321*np.sin(3.*pi*t+theta*5.2)*mid
        zf+=g(.0022)+h0(.000711)
        if short:zf+=.0067*cyc(t,.43,.891)+.007*np.cos(8.*theta)*cyc(t,.66,.807)
        if n==5:zf+=.0168*cyc(t,.529,.851)
        # The twisted tip reads as separate curved locks in silhouette.
        x=rad*np.sin(angle)+.0043*np.sin(2.4*pi*t+theta*2.66)*mid
        y=.016+(rad*1.12)*np.cos(angle)+.00183*np.sin(6.32*t-.91*theta)
        y+=.00861*np.sin(3.71*theta-.63)*t*t
        z=zf.copy()
        if lift:
            wind=cyc(t,.324,1.)
            back=cyc(abs(theta),2.61,.811)
            rise=cyc(t,.297,1.)**1.83
            y+=wind*(.017+.017*np.sin(9.33*theta))*back
            z+=rise*(.059+.029*np.cos(theta*5.26)+g(.0143))*back
            x+=.0136*np.sin(6.*theta+wind)*wind
            z+=.0081*cyc(t,.537,.167)+.005*cyc(t,.023,.101)*cyc(t,.391,.23)
            extra=(.0043+g(.00357))*cyc(t,.0,.144)*cyc(t,.699,.45)
            x+=extra*np.sin(angle)
            y+=extra*np.cos(angle)
            y+=.015*rise*np.sin(theta*6.57+.209)*back
            z+=.022*rise*np.sin(theta*10.807+1.696)*back
        if n==5:
            y-=.018*cyc(t,.49,.99)*cyc(abs(theta),1.41,.381)
            z+=.0137*cyc(t,.47,.931)
        if not lift:
            # Lift a sparse fan of wisps over the ears. Draw in the nape.
            curl=cyc(t,.581,.89)*cyc(np.abs(theta),.84,1.25)*cyc(np.abs(theta),2.02,1.69)
            x+=np.sin(theta)*(.0088+.0048*tier+.0076*np.sin(13.*theta))*curl
            y+=.0072*np.sin(21.*theta)*curl
            z+=.0172*curl
            z+=.0038*np.sin(4*theta+2.11)*cyc(t,.43,.198)
            z-=.00771*cyc(t,.137,.0)*np.exp(-np.square(theta/.37))
        if not lift:
            high=cyc(z,.064,.123)*cyc(-y,-.015,.052)
            # Sweep the temple locks under the crown instead of brushing
            # them vertically into the skyline.
            z-=.066*high*cyc(t,.142,.594)
            x*=1.-.086*high
        Co=np.stack((x,y,z),3).reshape(-1,t.size,3)
        # Build elliptical closed sections with a normal that follows the
        # scalp instead of a camera-facing ribbon.
        A=angle.reshape(-1,t.size)
        outward=np.stack([np.sin(A),np.cos(A),np.zeros_like(A)],2)
        tangent=unitv(np.gradient(Co,axis=1))
        lateral=unitv(np.cross(outward,tangent))
        radial=np.cross(tangent,lateral)
        width=thick0*(.94+h0(.162))*np.interp(t,[0,.143,.329,.682,.873,.958,1],[.223,.776,1.,.923,.589,.316,.022])
        width=width.reshape(-1,t.size)
        cols=5 if not tier else 3
        phi=np.arange(cols)*pi2/cols
        v=Co[:,:,None,:]+width[:,:,None,None]*(np.cos(phi)[None,None,:,None]*lateral[:,:,None,:]+
             (.409 if tier==0 else .73)*np.sin(phi)[None,None,:,None]*radial[:,:,None,:])
        tris=np.array(grid(cols,t.size,True),int)
        fs=(tris[None]+np.arange(len(Co))[:,None,None]*t.size*cols).reshape(-1,4)
        mid=np.repeat(rng.choice(len(palette),len(Co),p=[.24,.24,.14,.113,.205,.062]),len(tris))
        ob=mesh(['Bob • core','Bob • threads','Bob • flyaways'][tier],v.reshape(-1,3),fs,palette,head,smooth=True,mid=mid)
        ob.shape_key_add(name='Rooted • still')
        for k in range(2):
            key0=ob.shape_key_add(name=['Ripple','Sway'][k],from_mix=False)
            amp=(.008 if short else .0176 if lift else .0097)*np.power(t,2.7)
            phase=theta+np.sin(theta*4.52+k*.87)*1.715+offset+g(.37)+k*1.931
            flight=amp[:,:,:,None]*np.stack((.61*np.sin(phase),.73*np.cos(phase),.42*np.sin(phase*1.43)),3)
            if lift:
                flight[:,:,:,1]+=(-.017 if k==0 else .011)*rise*back
                flight[:,:,:,2]+=(.044 if k==0 else .023)*rise*back
            key0.data.foreach_set('co',np.asarray(v+flight.reshape(len(Co),t.size,1,3),dtype='f').ravel())
            key0.slider_min=-1.
            for f in a.age:
                p=.676*sin(f*(.387 if short else .224 if lift else .162)+k*1.649)+.279*sin(f*.443+k*3.142)
                if lift and k==0:p=.43*p+.536*np.sin(.111*f-1.747)
                if n==5:p=.51*p+.36*exp(-((f-85.)/6.63)**2)
                key0.value=p
                key(key0,int(f),'value')
        ob['bundles']=clumps
        ob['strands']=len(Co)
    # A few broad locks break into tapering curves rather than straight ends.
    if n in (5,36):
        for sign in (-1.,1.):
            for j in range(116):
                angle=rng.uniform(.8,1.62)*sign
                start=.086+rng.uniform(.0,.0101)
                k=sin(angle);h=cos(angle)
                r=rng.uniform(.0011,.0047) if j<31 else rng.uniform(.000231,.000767)
                tip=rng.uniform(.097,.123) if j<31 else rng.uniform(.103,.135)
                end=rng.uniform(-.036,.018)
                off=rng.uniform(.006,.032)
                xx=(.0088 if j%3 else -.0067)
                y=(.107*h+.013)
                line('Bob • loose ends',[(.065*k,.079*h+.018,.108),(k*start,y,.075),
                    (k*(start+xx),y+.003,.047),(k*(tip-.0087),y+off,end+.014),
                    (k*tip,y+off+.0091,end+.0011)],r,palette[j%5],head,1,True,False,[.36,.981,.811,.425,.018])
    a.s.frame_set(1)
