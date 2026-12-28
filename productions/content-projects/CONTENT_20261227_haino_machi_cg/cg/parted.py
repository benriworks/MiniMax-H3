"""Close view of Nagi's sweatshirt during the last change of grip.

The shoulder and loose chest are a continuous ring mesh. The inset at the
neck is cut on the bias, its raised border rolls over a darker facing.
Local control rows are measured in millimetres.
"""
from cvplayer import *
from atmos import blend,variation,ramp

def fleece(a,m):
    t=m.node_tree;bs=next(v for v in t.nodes if v.type=='BSDF_PRINCIPLED')
    base=bs.inputs['Base Color'].links[0].from_socket
    tex=newnode(t,'ShaderNodeTexCoord',(-1728,1966)).outputs['Object']
    strand=variation(t,tex,1842.,2.41,.486,(-1508,1900))
    patch=variation(t,tex,71.17,3.18,.478,(-1508,1321))
    weave=blend(t,strand,patch,.152,(-1248,1900))
    blacks=ramp(t,weave,[(.219,'111923'),(.39,'243039'),(.47,'404950'),(.538,'55616c'),(.639,'68757a'),(.772,'8e9999')],(-891,1923))
    yarn=blend(t,base,blacks,.231,(-561,1919))
    t.links.new(yarn,bs.inputs['Base Color'])
    for no in t.nodes:
        if no.type=='BUMP':socket(no,'Strength',.278)
    socket(bs,'Sheen Weight',.061)
    socket(bs,'Sheen Tint',color('667583'))
    socket(bs,'Specular IOR Level',.213)
    socket(bs,'Roughness',.744)
    socket(bs,'Emission Strength',.0037*a.gain)

def blouse(a,body,d,m,welt,thread):
    # The upper radius becomes oval at the shoulder and tapers into the
    # ribbed neck binding. The near shoulder carries the weight of the arm.
    control=np.array([
        (-38,136,119,119),(0,139,129,126),(57,143,126,128),
        (163,145,123,131),(249,145,125,128),(302,148,132,119),
        (336,151,132,114),(362,158,131,118),(389,168,129,123),
        (418,181,126,132),(444,195,120,138),(461,199,112,141),
        (480,193,103,131),(499,172,93,118),(516,127,82,98),
        (528,85,71,69),(531,55,63,53)],float)/1000.
    W,H=214,107
    z,r,front,back=curve(control[None],H)[0].T[:,:,None]
    angle=pi2*np.arange(W)/W
    x=np.sin(angle)[None,:];ny=np.cos(angle)[None,:]
    q=np.where(ny>0.,front,back)
    lift=cyc(z,.378,.479)
    u=x*r
    u-=.0061*lift
    v=-q*ny-.0058*lift
    v-=.009*lift*cyc(-x,.23,.83)
    frontmask=cyc(ny,.012,.583)
    near=cyc(-x,.206,.968)
    h=z-.0171*lift*cyc(ny,.134,.979)-.01541*lift*near
    t=cyc(h,.241,.365)*cyc(h,.531,.484)
    # Long folds have a curved centre line and die out just below the chest.
    def pleat(a0,b,c,o,w):
        w1=(u-(a0+b*(h-.364)+c*np.sin(20.*h+o)))/w
        return np.exp(-w1*w1)-.763*np.exp(-.351*(w1-1.179)**2)
    comp= .0073*pleat(-.101,-.303,.0034,.311,.0083)
    comp+=.0044*pleat(-.08,-.249,.0052,.716,.0138)
    comp-=.0051*pleat(-.046,-.318,.0049,.525,.0101)
    comp+=.0039*pleat(.0015,-.187,.0031,1.862,.0097)
    comp+=.0051*pleat(.046,.182,.00413,3.623,.0143)
    comp-=.0066*pleat(.081,.268,.0034,2.231,.0117)
    comp+=.0042*pleat(.129,-.221,.0029,.312,.0123)
    comp+=.008*pleat(-.128,.147,.0034,.331,.00974)
    comp+=.0071*pleat(.107,.338,.00427,.847,.00721)
    comp+=.00213*np.sin(51.*u+11.*h+.619*np.sin(41.*h))
    comp+=.00125*np.cos(144.*u-24.*h)*near
    comp-=.00209*np.sin(16.17*angle-11.24*h+.732*np.cos(27.1*h))
    v-=frontmask*t*comp*1.276
    v-=.0094*frontmask*cyc(h,.451,.481)*cyc(np.abs(u),.133,.068)
    v-=.0053*cyc(h,.512,.482)*cyc(h,.401,.449)*cyc(np.abs(u-.038),.118,.063)*frontmask
    # Soft tension and a double needle seam over the dropped shoulder.
    crease=h-(.409+.042*ny+.00315*np.cos(5*angle))
    outside=cyc(np.abs(x),.61,.925)
    slot=.00343*np.exp(-((crease-.001)/.0034)**2)-.00473*np.exp(-((crease+.01)/.0121)**2)
    slot+=.0031*np.sin(133*h-4.77*angle+.861)*cyc(h,.492,.432)
    u-=slot*outside*x;v+=slot*outside*ny
    u+=.00214*np.cos(h*31.+11.*angle)*x
    v-=.00173*np.cos(59*h-7.31*angle)*t
    p=np.stack([u,v,h],axis=-1)
    N=unitv(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
    age=a.age[:,None,None]
    pull=cyc(age,42.,65.)*cyc(age,99.,80.)
    crinkle=np.sin(28.*angle+27.*h+pull*1.973)*t
    shoulder=cyc(h,.336,.451)*near
    breath=np.sin(age*.0837-.432)*.000916
    coords=np.empty((a.N,H,W,3),np.float32)
    coords[:]=p
    coords+=(breath*t+pull*crinkle*.00238)[:,:,:,None]*N
    coords[:,:,:,0]+=.005*shoulder*pull
    coords[:,:,:,1]-=.0121*shoulder*pull
    coords[:,:,:,2]+=.0084*shoulder*pull
    o=surface('Fleece • gathered chest',coords,grid(W,H,True),m,body,level=0,step=5)
    for sign in [-1,1]:
        sel=np.arange(29,82)*sign
        q=crease[:,sel]
        i=np.clip((q<0.).sum(axis=0),1,H-1)
        f=-q[i-1,np.arange(len(sel))]/(q[i,np.arange(len(sel))]-q[i-1,np.arange(len(sel))])
        f=np.clip(f,0.,1.)
        pt=coords[:,i-1,sel]*(1.-f[None,:,None])+coords[:,i,sel]*f[None,:,None]
        for j,ma in enumerate([welt,thread]):
            trace('Fleece • shoulder seam',pt+.00037*N[i,sel]+np.array([0.,0.,j*.0023]),.00073 if j==0 else .000369,ma,body,0,5)
    return o

def opening(a,body,d,m,welt,thread):
    from bespoke import screen
    # Move the seam at the base of the V based on the actual shoulder roll.
    target=np.load(DATA/'wardrobe_35.npz')['measured'][:,0]
    origin=np.array([-.009,-.118,.511])
    port=transform(d['body'],np.broadcast_to(origin,(a.N,1,3)))[:,0]
    base=screen(d,port)
    x=screen(d,port+.001*d['body'][:,:3,0])-base
    z=screen(d,port+.001*d['body'][:,:3,2])-base
    drift=np.linalg.solve(np.stack((x,z),axis=2),(target-base)[:,:,None])[:,:,0]*.001
    drift=np.clip(drift,[-.028,-.024],[.031,.019])
    shadow=mat('Knitted facing • inward','191e24',.876,.0,grain=.657,scale=703,bump=.000391)
    # The seam disappears underneath the front welt on either side.
    W,H=125,37
    facings=[]
    for side in [-1,1]:
        master=np.array([
            [-15,-124,507],[1,-122,513],[25,-118,524],[58,-104,538],
            [91,-84,551],[111,-61,561],[119,-33,560],[116,3,562],
            [112,44,565],[92,81,571],[71,112,569],[37,118,567],[0,121,569]],float)*.001
        master[:,0]*=side
        f0=np.arange(len(master))
        master[:,0]-=.009*cyc(f0,9.,3.)
        if side<0:
            master[:,2]+=.0021*np.sin(f0*1.81)
            master[:,1]-=.00221*cyc(f0,3.,0.)
        else:
            master[:,0]*=.806
            master[:,0]+=.00643*cyc(f0,7.,2.)
            master[:,2]+=.00741*cyc(f0,.76,4.)*cyc(f0,10.,6.)
            master[:,1]+=.00298*cyc(f0,4.,1.)
        u=np.linspace(0,12,W)[None]
        v=np.linspace(0,1,H)[:,None]
        p=curve(master[None],W)[0]
        normal=unitv(side*np.cross(np.gradient(p,axis=0),[.0,.0,1.]))
        rail=np.array([[-36,-23],[-29,-15],[-19,-12],[-12,-8],[-6,-2.6],
                     [-3,-.55],[-1,.22],[.5,.28],[1.8,-.7],[2.3,-2.7],[3.7,-4.5],
                     [5.3,-6.4],[6.7,-8.6],[8.5,-11.5],[9.8,-14.7],[10.3,-17.7],
                     [9.7,-20.8],[8.2,-23.6],[5.2,-25.1],[2.7,-26.1],[.2,-27.6],
                     [-1.1,-29.1],[.1,-30.2],[4.3,-31.1],[7.2,-33.3],[8.5,-35.8],
                     [7.7,-38.3],[5.3,-40.3],[1.7,-41.7],[-2.6,-44.1],[-7.,-49.1],
                     [-11,-55.3],[-18,-61.7],[-31,-67.2],[-43,-72.4]],float)*.001
        r,b=curve(rail[None],H)[0].T[:,:,None]
        front=cyc(u,5.8,1.)
        edge=cyc(u,1.31,.0)
        lower=cyc(v,.2,.89)
        top=cyc(v,.349,.042)
        sidefold=cyc(u,1.,4.5)*cyc(u,12.2,9.9)
        depth=r*(1.+.45*sidefold-.273*edge)
        depth+=.00756*front*cyc(v,.145,.65)
        depth+=.0103*np.sin(2.*u+5.8*v+.42)*sidefold
        depth+=.00317*np.sin(3.09*u+.83*v+side)*cyc(u,.5,3.)*front
        depth+=.0277*cyc(u,2.,5.1)*cyc(v,.076,.791)
        depth+=.0079*cyc(v,.0,.401)*cyc(v,.931,.775)*front
        depth+=.00241*np.sin(1.789*u+19.76*v+.918)*front*lower
        depth-=.00356*np.exp(-((u-1.41-.68*v)/.215)**2)*lower
        depth+=.00473*np.exp(-((u-1.684-.62*v)/.357)**2)*lower
        depth+=.0057*np.sin(2.1*u+4.6*v+.911)*cyc(u,1.6,4.6)
        local=p[None]+depth[:,:,None]*normal[None]
        local[:,:,2]+=b*(1.084+.612*sidefold-.555*edge)
        local[:,:,2]+=.00241*np.cos(1.66*u-2.84*v+.56)*front+.0056*np.cos(3.57*u+6.19*v)*sidefold
        local[:,:,2]-=.0063*lower*cyc(u,1.9,4.67)
        local[:,:,2]+=.0066*np.sin(4.*u+1.412*v)*sidefold
        local[:,:,0]+=side*.0161*lower*cyc(u,6.,4.)*cyc(u,.5,2.7)
        local[:,:,0]-=side*.0184*cyc(u,2.26,.0)*lower
        local[:,:,1]+=.0067*cyc(u,4.3,.92)*lower
        local[:,:,2]+=.0063*cyc(u,2.17,.0)*lower
        local[:,:,2]+=(.0111 if side<0 else .0003)*cyc(u,.11,2.6)*cyc(u,5.85,3.12)
        local[:,:,2]+=.008*cyc(u,4.6,6.1)*cyc(u,9.,7.96)
        local[:,:,2]-=.0056*np.sin(4.*u+1.412*v)*sidefold
        local[:,:,2]-=.0049*np.cos(3.57*u+6.19*v)*sidefold
        local[:,:,2]+=.0098*cyc(u,5.1,2.15)*lower
        local[:,:,0]-=side*.0244*sidefold*cyc(u,10.,8.)*lower
        local[:,:,1]+=.0277*sidefold*cyc(u,10.,8.)*lower
        local[:,:,0]+=side*.0017*np.sin(13.17*v+1.61*u)*lower
        local[:,:,1]+=.00317*np.cos(11.*v+.27*u)*front*lower
        # A single seam spreads sideways from the uppermost point of each facing.
        # Ease the left facing over the right, with a small crimp at the last stitch.
        if side<0:
            local[:,:,1]-=.00329*front
            local[:,:,2]-=.0013*front
        local[:,:,1]-=.00496*np.exp(-((u-.586-.228*v)/.186)**2)*lower
        # Both halves have an identical turned cross-section on the median
        # plane. Its ridge is cut slightly on the bias like the seam below.
        union=np.empty_like(local)
        away=cyc(u,.15,3.467)
        union[:,:,0]=-.009+.00432*lower-.00383*np.sin(v*4.839)+side*(.02217*u+.002394*u*u)
        union[:,:,1]=-.122-.921*r-.0058*lower+.0377*away
        union[:,:,1]+=.0032*np.sin(7.*v+.123)+.003*np.sin(3.*u+2.43*v)
        union[:,:,2]=.511+b*(.575+.464*away)+.01267*u
        union[:,:,2]+=.00284*np.sin(9.5*v+.672)*cyc(v,.331,.802)
        union[:,:,1]+=.00298*np.exp(-((u-.42*v)/.228)**2)*cyc(v,.09,.734)
        union[:,:,1]-=.00523*cyc(u,.195,.958)*cyc(u,3.61,2.17)
        union[:,:,2]+=.00431*cyc(u,.49,2.511)*cyc(v,.66,.195)
        # On the nearer shoulder the drape carries past the viewer.
        if side>0:
            union[:,:,0]-=.00716*cyc(u,1.,2.978)
            union[:,:,1]+=.00576*cyc(u,.496,2.68)
            union[:,:,2]-=.00441*cyc(u,.146,1.945)
        else:union[:,:,2]+=.00612*cyc(u,.285,1.95)
        amount=cyc(u,3.917,1.953)[:,:,None]
        local+=amount*(union-local)
        c=np.broadcast_to(local,(a.N,H,W,3)).copy()
        loft=cyc(u,6.8,.437)
        c[:,:,:,0]+=drift[:,None,None,0]*loft
        c[:,:,:,2]+=drift[:,None,None,1]*loft
        if side>0:
            # The chin tucks into the collar before she raises her head.
            depression=(1.-cyc(a.age,17.,44.))+.273*np.exp(-((a.age-57)/8.27)**2)
            pressure=cyc(u,.441,2.433)*cyc(u,4.62,3.12)*cyc(v,.921,.437)
            c[:,:,:,2]-=(.00587+.0251*depression[:,None,None])*pressure
            c[:,:,:,1]+=(.0021+.0063*depression[:,None,None])*pressure
            c[:,:,:,0]-=.01811*cyc(u,2.4,3.81)*cyc(u,6.19,4.88)
            c[:,:,:,1]+=.0128*cyc(u,1.691,4.16)*cyc(u,6.17,4.883)
            c[:,:,:,2]-=.0061*cyc(u,2.31,3.93)*cyc(u,6.15,5.)
            c[:,:,:,1]-=.00358*cyc(u,3.9,2.33)*cyc(v,.39,.882)*cyc(u,.0,1.82)
            c[:,:,:,1]-=.00977*cyc(u,.723,1.78)*cyc(u,4.16,2.274)*cyc(v,.196,.588)
            c[:,:,:,0]-=.0083*cyc(u,.71,2.3)*cyc(u,3.95,2.45)
        c[:,:,:,2]-=.00893*cyc(u,1.71,.0)*cyc(v,.911,.117)*(1.-cyc(a.age,14.,39.))[:,None,None]
        c[:,:,:,1]-=cyc(a.age,49.,61.)[:,None,None]*cyc(a.age,95.,77.)[:,None,None]*.0046*sidefold
        facings.append(c)
    assert np.max(np.abs(facings[0][:,:,0]-facings[1][:,:,0]))<1.e-7
    full=np.concatenate([facings[0][:,:,::-1],facings[1][:,:,1:]],axis=2)
    width=W*2-1
    # A single mesh crosses the centre join. In the back the seam rolls under.
    for _ in range(6):
        full[:,:,1:-1]=.251*(full[:,:,:-2]+full[:,:,2:])+.498*full[:,:,1:-1]
    fs=[tuple(reversed(f)) for f in grid(width,H)]
    mids=[1]*((width-1)*6)+[0]*((width-1)*(H-7))
    ob=surface('Worn hood • folded yoke',full,fs,[m,shadow],body,mid=mids,level=1,step=5)
    thick(ob,.00129)
    for ix,ink,off,rad in [(7,welt,.000502,.00062),(10,thread,.000136,.000293),
                                   (12,thread,.000126,.000245),(23,welt,.000215,.000449)]:
        p0=full[:,ix,2:-2]
        base=full[:,ix-1,2:-2]-full[:,ix+1,2:-2]
        normal=unitv(np.cross(np.gradient(p0,axis=1),base))
        trace('Turned facing • thread',p0+off*normal,rad,ink,body,k=5)
    print('Turned collar',np.round(np.percentile(drift*1000.,[5,95],axis=0),2),flush=True)

def sew(a,body,d,mats):
    from turning_coat import knit
    root=body.parent
    m,welt,thread=mats
    fleece(a,m)
    for o in list(body.children):
        if o.name.startswith(('Sweatshirt','Sweater • yoke','Crossed hood • fleece','Hood • rib','Shoulder stitch',
                              'Kangaroo pocket','Pocket hem','Pocket facing','Piping','Shoulder • overlock','Hood • narrow facing')):
            hide(o)
    knit(a,body,m,welt,thread)
    for side in 'RL':
        ob=a.s.objects['Sleeve • '+side]
        for p in ob.data.vertices:
            x,y,z=p.co
            angle=atan2(y,x)
            taper=.871+.092*ease(z,.091,.202)
            tuck=ease(z,.223,.369)*ease(z,.529,.439)
            taper-=.079*tuck
            taper+=.074*tuck*sin(136*z+1.381*cos(angle*2.231)+.415*sin(7.*angle))
            taper+=.044*cos(2.*angle+111.*z)*ease(z,.351,.252)*ease(z,.046,.106)
            taper-=.063*ease(z,.441,.546)
            p.co.x*=taper;p.co.y*=taper
        ob.data.materials[0]=m
    blouse(a,body,d,m,welt,thread)
    opening(a,body,d,m,welt,thread)
    pose=body.matrix_world.copy()
    # Raking sidelight grazes the pilled edge of the raised shoulder.
    r=area('Painted wall • cool spill',pose@V((-.479,-.171,.551)),pose@V((-.064,-.094,.416)),'c3f6fd',.962*a.gain,.229)
    r.visible_glossy=False
    q=area('Phone • moving bounce',pose@V((.096,-.304,.512)),pose@V((.0,-.084,.559)),'a9d390',.192*a.gain,.121)
    q.visible_glossy=False
    for k in range(1,a.N+1):
        q.data.energy=(.005+.218*(1.-ease(k,50,72)))*a.gain
        key(q.data,k,'energy')
    a.s.frame_set(1)
