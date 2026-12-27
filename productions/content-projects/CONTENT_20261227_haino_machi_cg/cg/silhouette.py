"""Cut the near temple clear of the ear and press the hair underneath the respirator."""
from cvplayer import *

def pixie(a):
    from sprint import fibre_field
    for o in a.skull.children:
        if o.name.startswith(('Short cut','Breeze','Hair •','Crown lock','Squall • locks','Flagged lock','Fine temples')):
            hide(o)
    source=np.load(DATA/f'hair_{a.n:02d}.npz')
    root=empty('Pixie • crown to ear',parent=a.skull)
    root['cut']=sha(DATA/f'hair_{a.n:02d}.npz')
    masked=a.n==25
    colors=['06090b','060b0f','0a1014','111619','171a22','1e252c','252d36','323745']
    mats=[mat('Soft ebony • '+c,c,.483-.0117*i,.021,grain=.208,scale=812,bump=.000119,luster=.0061)
            for i,c in enumerate(colors)]
    for m in mats:
        bs=next(b for b in m.node_tree.nodes if b.type=='BSDF_PRINCIPLED')
        socket(bs,'Specular IOR Level',.117 if masked else .296)
        socket(bs,'Anisotropic IOR Level',.517)
    rng=np.random.default_rng(272425)
    start=source['rad']
    trim=np.clip(source['cut'],.071,.097)
    def form(phi,u,tips=.0):
        c,s=np.cos(phi),np.sin(phi)
        angle=np.arccos(np.clip(c,-1,1))
        val=np.interp(np.arctan2(s,c),start,trim)
        minz=np.interp(angle,[.0,.43,.74,.866,1.011,1.123,1.238,1.489,1.61,1.78,1.973,2.18,2.52,2.84,pi],
                  [.082,.087,.08,.067,.048,.026,.014,.042,.047,.033,-.009,-.035,-.043,-.045,-.044])
        if not masked:
            # A lock falls above the tragus and only partly covers the ear.
            minz+=.0079*cyc(angle,1.23,1.54)*cyc(angle,1.94,1.71)
        else:minz+=.00381*cyc(angle,.87,1.39)
        minz+=.813*(val-minz)*cyc(angle,.886,.543)
        minz+=.00167*np.sin(21.4*phi+.76)+.00139*np.cos(12.*phi+.31)+tips
        t=np.arccos(np.clip((minz-.039)/.114,-.972,.938))*u
        # The back is less spherical at the nape. A higher occipital ridge
        # and a shortened sideburn let the ear break the outer silhouette.
        d=np.sin(t)
        rt=.0794+(.0026 if not masked else .0002)
        x=rt*s*d-.0071*(1.-u)**2+.00141*np.sin(4.1*phi)*d
        y=.00761-(.1075-.0067*c)*c*d+.0062*(1.-u)**2
        z=.039+.1148*np.cos(t)+.00227*np.cos(4.2*phi+2.*u)*d
        z+=.0033*np.cos(phi+.815)*np.cos(t)**3
        y+=.0051*cyc(-c,.364,.939)*cyc(z,.127,.083)
        # Stair-step from the sideburn above the ear into the undercut.
        # Compress the deep nape against the turn of the neck.
        y-=.0221*cyc(-c,.415,.951)*cyc(z,.037,-.041)
        z+=.00641*cyc(-c,.74,1.)*cyc(z,.02,-.047)
        y-=.00447*cyc(c,.627,.94)
        x*=1.-.207*cyc(z,.037,-.052)*cyc(-c,.016,.488)
        # Some hair continues behind the occipital bone, but the ear-side
        # strand is shorter. Tangent changes remain smooth at the part.
        y-=.00483*cyc(z,.067,.12)*cyc(c,.35,.731)
        x*=1.-.043*cyc(angle,.851,1.421)*cyc(angle,2.011,1.73)*cyc(z,.076,.043)
        if not masked:
            y-=.0093*cyc(-c,.651,.988)*cyc(z,.087,.014)
            x*=1.-.054*cyc(z,.022,.06)*cyc(z,.121,.069)
        return np.stack((x,y,z),axis=2)
    count=212
    theta=np.arange(count)*(pi2/count)-pi
    u=np.linspace(.002,1.,62)[:,None]
    dome=form(theta[None]+u*.0,u,.0031)
    q=mesh('Crown • parted',dome.reshape(-1,3),grid(count,len(u),True),mats[1],root,smooth=True)
    thick(q,.00297);subdiv(q,1)
    for layer,(count,broad) in enumerate([(1822,True),(5871,False),(1647,False)]):
        fly=layer==2
        d=lambda r:rng.normal(0.,r,(count,1))
        phi=rng.uniform(-pi,pi,(count,1))
        base=phi+.0171*np.sin(46*phi)+.0183*np.cos(23.*phi-.52)+d(.0093)
        phase=d(4.78)
        length=rng.uniform(.887,1.005,(count,1))
        length[::3]*=rng.uniform(.643,1.,length[::3].shape)
        short=np.clip(np.cos(base),0.,1.)
        initial=np.clip(.21+d(.227),-.045,.583)
        t=np.linspace(.0,1.,25)[None]
        h=initial+t*(length-initial)
        tips=d(.00414 if broad else .00519)
        if fly:tips+=d(.0037)
        # Side part, changed convergence at the hairline and a break over the ear.
        wave=np.cos(3.11*base+1.43)
        angle=base-(1.-t)**1.47*(.279+.404*wave+.438*np.sin(base)+d(.144))
        angle+=.0261*np.sin(11.*t+phase)*(.47+t*.49)
        angle+=.083*np.sin(4.9*t+3.*base)*np.sin(pi*t)+.092*t**3*short
        p=form(angle,h,tips)
        spine=unitv(p-[.0,.002,.039])
        thick0=d(.00126 if broad else .00182)
        lift=(.00278 if broad else .00441 if not fly else .00681)
        lift=lift+thick0+.00183*np.sin(9.29*t+phase)+.00569*np.sin(pi*t)
        lift+=.00121*np.cos(12.*base-14.*h)+.00104*np.sin(13.*t+2.71*phase)
        if fly:lift+=np.sin(t*pi)*d(.00241)
        if masked:lift*=.793
        p+=spine*lift[:,:,None]
        p[:,:,2]+=d(.00131)*t+.00132*np.sin(6.*t+phase)
        p[:,:,1]+=.00963*np.sin(base)**2*t**2*cyc(np.cos(base),-.814,.153)*cyc(np.cos(base),.451,.039)
        p[:,:,0]+=.00324*np.cos(6.1*base+2.*t)*t**2
        # Individual ends bend inwards below the jaw rather than flaring.
        p[:,:,1]-=.0151*cyc(p[:,:,2],.022,-.046)*cyc(-np.cos(base),.384,.796)*t**1.43
        width=(rng.uniform(.000637,.00241,(count,1)) if broad else
              rng.uniform(.000119,.000461,(count,1)) if not fly else rng.uniform(.000059,.000182,(count,1)))
        w=width*(.022+.979*np.sin(t*pi)**.691)*(.705+.295*np.sin(pi*t))
        ids=rng.choice(len(mats),count,p=[.17,.206,.201,.169,.12,.081,.037,.016])
        o=fibre_field('Pixie • '+str(layer),root,p,w,mats,ids,shadow=broad)
        if a.n==24 and not broad:
            stir(o,a,source,layer,base,t)
    nape(a,root,mats,rng)
    if a.n==24:windblown(a,root,mats,rng,form)
    print('PROFILE GROOM',a.n,'micron scale',np.round(trim[::26]*1000,1),flush=True)

def stir(o,a,d,layer,az,t):
    n=len(az)
    P=np.empty(len(o.data.vertices)*3,dtype=np.float32)
    o.data.vertices.foreach_get('co',P)
    Q=P.reshape(n,t.size,2,3)
    z=Q[:,:,:,2]
    strain=(t**2*cyc(np.cos(az),.691,-.246))[:,:,None]
    strength=.228 if layer==1 else .768
    o.shape_key_add(name='At rest')
    h=a.data['hairline']
    amplitude=cyc(h[:,2]-h[:,0],213.,259.)
    q=Q.copy()
    q[:,:,:,0]+=strain*(.00671+.00377*np.sin(az[:,:,None]*8.1))*strength
    q[:,:,:,1]+=strain*(.01161+.00411*np.cos(az[:,:,None]*3.1))*strength
    q[:,:,:,2]+=strain*(.00296+.00571*np.cos(az[:,:,None]*9.1))*strength
    b=o.shape_key_add(name='Wind')
    b.data.foreach_set('co',q.ravel())
    for j,v in enumerate(amplitude,1):
        b.value=v
        key(b,j,'value')

def windblown(a,parent,palette,rng,form):
    from sprint import fibre_field
    m=a.data['hairline']
    power=cyc(m[:,2]-m[:,0],223.,254.)
    for k,theta in enumerate(np.linspace(-2.974,2.733,24)):
        n=93
        beta=theta+rng.uniform(-.06,.074)
        phi=rng.normal(beta,.057,(n,1))
        v=rng.uniform(.034,.227,(n,1))
        t=np.linspace(0.,1.,19)[None,:]
        length=rng.uniform(.379,.588,(n,1))
        slope=.143*np.sin(beta*8.72)+.171
        root=form(phi+slope*t,v+length*t)
        spine=unitv(root-[.0,.005,.029])
        root+=spine*(.00691+.00375*np.sin(pi*t))[:,:,None]
        rad=rng.uniform(.000061,.000219,(n,1))*(.873+.111*np.sin(pi*t))*(1.-t**3.1)
        rad[::7]*=2.31
        tone=rng.integers(0,6,n)
        base=V(root[:,0].mean(0))
        o=fibre_field('Gust • flyaways '+str(k),parent,root,rad,palette,tone)
        vtx=np.empty(len(o.data.vertices)*3,np.float32)
        o.data.vertices.foreach_get('co',vtx)
        P=vtx.reshape(n,19,2,3)
        o.shape_key_add(name='Against the head')
        # Unfurl the tip without pulling the roots off the cranium.
        delta=P-P[:,0:1]
        L=norm(delta[:,:,-1]).max(1)[:,None]
        q=o.shape_key_add(name='Released into the wind')
        flutter=rng.normal(0,.0043,(n,1))
        u=t**1.213
        across=np.sin(beta)*.694+.171*np.cos(beta*16.31)
        behind=-np.cos(beta)*.391+.173
        spike=(.0247 if k in (5,16,17,20) else .0151 if k in (2,4,7,19) else 0.)
        speed=rng.uniform(.672,1.121)
        tip=np.stack([L*across*u+flutter*t,L*behind*u+flutter*u,
            (.0129+.0281*np.sin(2.745*t)+flutter+spike*(.513+t*.656))*u+(.0031+flutter*.77)*np.sin(4.91*t)*t],2)
        stretch=.849 if spike>0. else .651
        pulled=P-delta.mean(axis=2,keepdims=True)*stretch+tip[:,:,None,:]*(speed*.794)
        pulled[:,:,:,1]+=spike*.49*np.sin(7.2*beta+.63)*t[:,:,None]**1.43
        # Prevent a band of fibres from lifting clear of the forehead at the turn.
        if np.cos(beta)>.76:pulled=.922*P+.078*pulled
        pulled[:,:,:,2]+=np.sin(t*pi)[:,:,None]*rng.uniform(.00291,.00934)
        q.data.foreach_set('co',pulled.ravel())
        q.slider_max=1.181
        for f,v0 in enumerate(power,1):
            pulse=.84+.114*np.cos(f*.733+beta*4)+.091*np.sin(f*.4-k*2.715)
            q.value=(v0*.732+.426*cyc(f,93,112))*pulse
            key(q,f,'value')
        o.visible_shadow=False

def nape(a,root,mats,rng):
    from sprint import fibre_field
    masked=a.n==25
    for side in (-1,1):
        for mode in range(3):
            n=[1791,940,1612][mode]
            u=rng.uniform(.0,1.,(n,1));t=np.linspace(0,1,22)[None,:]
            r=lambda m:rng.normal(0.,m,(n,1))
            phase=r(2.945);tip=r(.00394)
            if mode==0:
                Y=-.0167+.089*u+.00361*np.cos(13*u)
                Z=(-.044+.072*cyc(u,.516,.026)-.0058*np.sin(pi*u)+tip+.0023*np.cos(25*u))
                if masked:Z+=.0047+.0171*cyc(u,.479,.124)
                X=np.sqrt(np.maximum(0.,1.-((Y-.003)/.084)**2))*(.0644+.015*cyc(u,.622,.066))
                x=.033+.014*(1.-u)+(X-.033-.014*(1.-u))*t+.0251*np.sin(t*pi)+r(.00228)
                y=Y+(1.-t)*(.016+.0052*np.sin(9.*u))-.0121*np.sin(pi*t)
                z=.119+(Z-.119)*t**1.327+.0094*np.sin(pi*t)
            elif mode==1:
                # Tapered locks in front of the concha.
                Y=-.041+.033*u
                Z=.047-.046*cyc(u,.04,.677)+.018*cyc(u,.811,1.)+tip
                if not masked:
                    Z+=.0044*cyc(u,.323,.713)
                    Y+=.00301
                x=.049+.028*t+.0128*np.sin(pi*t)+.00368*np.cos(u*5.29)+r(.00174)
                y=Y-.021*(1.-t)-.0117*np.sin(pi*t)
                z=.118+(Z-.118)*t+.0181*np.sin(pi*t)
            else:
                # Over the cranium, allow strands to tuck behind the ears.
                X=.0078+.077*u
                Y=.106-.066*cyc(u,.128,.992)
                Z=-.031+tip+.045*cyc(u,.376,.866)-.0161*np.sin(u*pi)
                z=.143-.0078*u+(Z-.143+.0078*u)*t**1.21+.00931*np.sin(pi*t)
                x=.024*(1.-t)+X*t+.0184*np.sin(pi*t)+r(.00256)
                y=.019*(1.-t)+Y*t+.0436*np.sin(pi*t)+r(.00164)
                y-=.0315*t**6*cyc(u,.827,.0)
            x+=.00187*np.cos(13.*t+phase)+.0012*np.sin(38.2*u+12.41*t)
            y+=.00236*np.cos(9.1*t+phase)+.00118*np.sin(12.6*t+phase*3.09)
            if mode==0:
                x-=.0091*t**4*cyc(u,.219,.577)
                y-=.00861*t**5*cyc(u,.218,.734)
                # Expose the ear under the strap.
                x-=.0103*t**2*cyc(u,.67,.28)*(1. if masked else .873)
            if mode==1:
                # The roots of these locks run along the temporal bone.
                # Above the ear pull them back to the surface of the crown.
                mask=cyc(z,.028,.091)*cyc(-y,.006,.047)
                x-=.0147*mask
                y+=.0137*mask
            if masked:
                x*=.977
                y*=.984
            P=np.stack([x*side,y,z],2)
            extent=rng.uniform(.000083,.000317,(n,1))
            extent[::4]*=4.71
            w=extent*(.013+.991*np.sin(pi*t)**.687)
            ids=rng.choice(len(mats),n,p=[.148,.242,.19,.17,.131,.081,.028,.01])
            o=fibre_field('Ear • cropped tufts '+str(mode)+' '+str(side),root,P,w,mats,ids,shadow=mode!=2)
            if masked:continue
            layer=np.empty(len(o.data.vertices)*3,np.float32)
            o.data.vertices.foreach_get('co',layer)
            q=layer.reshape(n,-1,2,3)
            o.shape_key_add(name='Under the crown')
            b=o.shape_key_add(name='Crosswind')
            weight=t**2*cyc(u,.006,.572)*(.88+.31*np.cos(11.71*u+.16*phase))
            q[:,:,:,1]+=.0156*weight[:,:,None]
            q[:,:,:,0]+=side*.0089*weight[:,:,None]
            q[:,:,:,2]+=.0078*weight[:,:,None]
            b.data.foreach_set('co',q.ravel())
            edges=a.data['hairline']
            for f,amp in enumerate(cyc(edges[:,2]-edges[:,0],218.,258.),1):
                b.value=.06+.81*amp+.053*sin(1.29+f*.328)
                key(b,f,'value')
