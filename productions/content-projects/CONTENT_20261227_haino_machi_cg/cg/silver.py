"""The scientist in close-up. Receding hairline, swept locks, fine flyaways and an aged brow."""
from atmos import *
from anatomy import texcloth

def brushed(head,wind):
    rng=random.Random(810)
    anchor=empty('Swept white hair',(0,0,0),head)
    palette=['373636','545856','636864','7f8178','858783','a3a29a','b5b7b3','c7cbc6','ddddda','edeeea']
    m=[mat('Salt and pepper '+c,c,.483,.059,grain=.118,scale=227,luster=.065) for c in palette]
    def scalp(a,t,extra=0):
        # t=0 is the hairline. The hair wrapped around the sides has its own taper.
        g=cos(a);s=sin(a)
        edge=.012+.044*g+.053*smooth((g-.14)/.842)+.0031*cos(8*a+.65)+.0034*sin(11*a)
        theta=acos(max(-.999,min(.999,(edge-.041)/.118)))*(1-t)
        x=(.0841+extra)*s*sin(theta)-.007*t*t
        y=.0092-(.1051+extra)*g*sin(theta)+.004*t*t
        z=.041+(.118+extra)*cos(theta)
        return V((x,y,z))
    cap=[scalp(a,t,-.0002) for t in np.linspace(.071,.999,24) for a in angles(96)]
    subdiv(mesh('Roots',cap,grid(96,24,True),m[1],anchor,smooth=True),1)
    jet=empty('Fine hair from the hairline',(0,0,0),anchor)
    # Each lock is a family of hairs tangent to the same curl, with root and tip variation.
    for is_fine in [False,True]:
        v=[];fs=[];ids=[]
        def strand(origin,dx,dy,dz,w,shade,ph,fizz,norm):
            n=17 if is_fine else 14
            side=V(norm).normalized()
            for k in range(n):
                u=k/(n-1);w0=sin(pi*u)
                drift=fizz*(u**.69)
                p=origin+u*dx+w0*dy+dz*(u*u)
                p.x+=drift*(.0067*sin(7*u+ph)+.0028*cos(15*u-ph))
                p.y+=drift*(.0061*cos(9*u+ph)+.0016*sin(18*u+ph*.64))
                p.z+=drift*(.0062*sin(9*u+ph*1.419)+.0036*cos(15*u+ph*1.28))
                if Set.shot==28:
                    p.x-=.527*copysign(max(0.,abs(p.x)-.094),p.x)
                    p.y-=.687*max(0.,p.y-.103)
                    p.z+=.796*max(0.,-.0124-p.z)+.00562*ease(p.z,.018,.109)*ease(p.x,.082,-.081)
                    p.y-=.00479*ease(p.z,.074,.112)*ease(p.y,.053,-.067)
                if Set.shot==27:
                    p.y-=.87*max(0.,p.y-.076)
                    p.z-=.391*max(0.,p.z-.161)
                off=side*(w*(.019+.981*(1-u**2.34)))
                j=len(v);v.extend((p-off,p+off))
                if k:fs.append((j-2,j,j+1,j-1));ids.append(max(0,round(shade*(.133+.867*smooth((u-.057)/.446)))))
        # A receding front, brushed back and over the temples. Roots overlap the edge of the skull.
        for lock in range(291):
            a=2.93*lock/290-1.465
            base=rng.uniform(.031,.418) if lock%3 else rng.uniform(-.099,.128)
            right=1 if a>-.181 else -1
            ph=rng.random()*pi2
            lx=.047*sin(a*1.58)+.014*sin(5*a)+.022*cos(ph)-.005
            dy=rng.uniform(.052,.128)
            dz=.045-.032*abs(a)+.007*sin(ph)
            h=rng.uniform(.017,.033)*(1.07-.192*abs(a))
            kink=rng.uniform(-.018,.027)
            shade=rng.randrange(3,8)
            for j in range(32 if is_fine else 9):
                fly=is_fine and rng.random()<.104
                u=a+rng.gauss(0,.023)
                t=base+rng.uniform(-.034,.028)
                if Set.shot>=30:t+=.124*max(0,cos(u*1.591))
                o=scalp(u,t,rng.uniform(-.002,.0038))
                size=rng.uniform(.758,1.143)
                wid=rng.uniform(.000041,.000153) if is_fine else rng.uniform(.000136,.000532)
                height=h+rng.uniform(-.0048,.0063)+(.021 if fly else .001)+.0041*sin(a*4)
                r=ph+rng.uniform(-.714,.822)
                dx=V((lx,dy,dz+.009*sin(a*3)))*size
                hump=V((.0104*cos(5*a+r),-.022+.013*sin(ph),height))*size
                end=V((kink*right,.017,-.041-.013*base))*size
                idx=min(9,max(1,shade+rng.choice([-1,0,0,0,1,2])+(1 if fly else 0)))
                if t<.075 and not is_fine:idx=max(1,idx-2)
                strand(o,dx,hump,end,wid,idx,r,(2.03 if fly else 1.009 if is_fine else .719),
                       (1,.281*sin(4*u),.659*sin(6*u+r)))
        # Wisps grazing the forehead soften the silhouette over dark roots.
        if is_fine:
            for _ in range(1113 if Set.shot==28 else 310):
                a=rng.uniform(-1.03,1.03)
                o=scalp(a,rng.uniform(.025,.378),rng.uniform(-.0014,.0096))
                h=rng.uniform(.0131,.0227)
                q=V((rng.gauss(-.003,.009),-.021+rng.uniform(-.004,.006),-.023+rng.gauss(0,.009)))
                hump=V((.009*a,-h,h*.439))
                strand(o,q,hump,V((.001,.014,.001)),rng.uniform(.000044,.000092),
                       rng.choice([1,2,2,3,4,4,5,7]),rng.uniform(0,pi2),.504,(1,.25,.16))
        # A curtain falls over the ear and tapers to the nape.
        for lock in range(255):
            a=.732+(pi2-1.464)*lock/254
            f=cos(a);s=sin(a);ph=rng.uniform(0,pi2)
            shade=rng.randrange(2,8)
            side=1 if s>0 else -1
            for i in range(19 if is_fine else 7):
                fly=is_fine and rng.random()<.079
                b=a+rng.uniform(-.03,.03)
                t=rng.uniform(.679,.977)
                p=scalp(b,t,.0021)
                tip=scalp(b+side*(.182+.066*sin(4*b)),.157+rng.uniform(-.02,.063),.0055)
                tip+=V((side*.0038,.014,.004*sin(22*a)+.014*sin(ph)))
                q=scalp(b+.091*side,t*.51,.0138+(.024 if fly else .008)+.008*cos(13*a))
                dx=tip-p
                h=q-(p+tip)*.5
                width=rng.uniform(.000051,.000143) if is_fine else rng.uniform(.000185,.000471)
                idx=max(1,min(9,shade+rng.randrange(-1,3)))
                strand(p,dx,h,V((.003*sin(ph),.004,-.003)),width,idx,ph+rng.uniform(-.61,.69),
                       2.026 if fly else .801,(f,.31+s,.669*cos(3*a+ph)))
        groom=mesh('White flyaways' if is_fine else 'Swept locks',v,fs,m,jet if is_fine else anchor,smooth=True,mid=ids)
        if is_fine:groom.visible_shadow=False
        if Set.shot==27:groom.scale=(.921,.995,.977);groom.location.z=.0018
        if Set.shot>=30:groom.scale=(.888,.956,.961);groom.location.z=.0026
    for f in Set.frames(3):
        t=timeat(f)
        put(jet,f,rot=(wind*1.76*sin(4.61*t),wind*2.11*cos(t*4.417),wind*1.18*sin(t*3.879)))
    return jet

def aged_face(a):
    # Skin pigments share a common object-space mask with the brow creases.
    o=a.head.rig['o'];m=o.data.materials[0]
    if m.get('freckles'):return
    m['freckles']=1;t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    p=newnode(t,'ShaderNodeTexCoord',(-2117,1027)).outputs['Object']
    freckles=variation(t,p,188.3,4.42,.715,(-1846,1076),.335)
    pigmentation=ramp(t,freckles,[(.174,'2e211b'),(.31,'624631'),(.364,'a27f5e'),(.481,'eee8e3'),(.796,'fff9f1')],(-1571,1182))
    old=bs.inputs['Base Color'].links[0].from_socket
    hue=newnode(t,'ShaderNodeHueSaturation',(-1471,1484));socket(hue,'Saturation',.761);socket(hue,'Value',.883)
    t.links.new(old,hue.inputs['Color'])
    clr=blend(t,hue.outputs[0],pigmentation,.437,(-933,1302),'MULTIPLY')
    t.links.new(clr,bs.inputs['Base Color'])
    if bs.inputs['Normal'].is_linked:
        src=bs.inputs['Normal'].links[0].from_socket
        crease=vectorop(t,'MULTIPLY',p,(1.28,1.3,6.71),(-1964,-1326))
        furrows=variation(t,crease,38.735,5.892,.702,(-1617,-1356),.498)
        g=newnode(t,'ShaderNodeBump',(-217,-1377))
        socket(g,'Strength',.44);socket(g,'Distance',.000732)
        t.links.new(furrows,g.inputs['Height']);t.links.new(src,g.inputs['Normal'])
        t.links.new(g.outputs[0],bs.inputs['Normal'])
    from detail import face_surface
    surface=face_surface(a)
    for k in range(4):
        for light in [0,1]:
            v=[];fs=[]
            for j in range(55):
                u=(j-27)/27;x=u*(.048-.001*k)
                z=.072+.00651*k+.00586*u*u+.0013*cos(11*u+.75*k)+.00053*sin(19*u+k)+light*.00106
                sep=(.000519+.000235*cos(8*u+k))*(1-abs(u)**2)+.000061
                for d in [-1,1]:v.append(surface(x,z+d*sep,.00032))
                if j:i=len(v)-2;fs.append((i-2,i-1,i+1,i))
            col=mat('Furrow • highlight' if light else 'Furrow • shade','f2cf99' if light else '492919',.746,alpha=.218 if light else .391)
            obj=mesh('Forehead wrinkle',v,fs,col,a.face,smooth=True)
            obj.visible_shadow=False


def coat(parent,jacket):
    """Knit roll neck, battered laboratory coat, hanging half-mask with perforated cartridges."""
    under=texcloth('Charcoal roll neck','4a5155' if Set.shot in (30,33,34) else '393d3a',.91,136)
    wool=mat('Raised wool loop','737b7c' if Set.shot in (30,33,34) else '4b504b',.891,grain=.776,scale=343,bump=.00056,luster=.115)
    seam=texcloth('Seam • washed ecru','96886d',.68,111)
    cotton=texcloth('Cotton thread • aged','d6c7a5',.44,104)
    # The tunic below has a chest depth of about 14 cm. The two garments are cut from
    # one curved pattern, so that the lapels never emerge through the pullover.
    heights=[-.061,.016,.061,.118,.174,.228,.281,.334,.372,.419,.453,.482,.503,.524,.543,.555]
    depths=[.147,.158,.145,.135,.13,.135,.143,.158,.159,.147,.137,.123,.115,.096,.092,.089]
    def front(x,z):
        bow=float(np.interp(z,heights,depths))
        w=.177-.037*ease(z,.425,.548)
        r=abs(x)/w
        p=.0035*sin(z*75+6*x)+.0022*cos(85*x-z*32)
        if Set.shot in (33,34):
            p-=.0093*sin(107*z+8*x)*exp(-((z-.14)/.099)**2)+.0048*cos(65*z-16*x)
            p-=.011*ease(z,.021,.153)
        return -bow*sqrt(max(.083,1-r*r))-.008+p
    def gap(z):return (.0068 if Set.shot==28 else .006 if Set.shot==30 else .012 if Set.shot in (33,34) else 0)+float(np.interp(z,[-.065,.01,.104,.234,.337,.429,.516,.54],[.041,.046,.041,.043,.052,.063,.058,.055]))
    def knit(x,z):
        if Set.shot in (30,33,34):
            x*=1.0-.175*ease(z,.473,.544)
            z+=.022*ease(z,.508,.562)*(1-sat(abs(x)/.06)**2)
        z-=.013*ease(z,.503,.554)*(1.0-min(abs(x)/.072,1)**2)
        return (x,front(x,z)-.0023,z+.0048*sin(39*x)*sin(13*z))
    lathe('Rib collar',[(.451,.092,.109,-.018),(.483,.087,.102,-.015),(.512,.071,.086,-.013),
           (.523,.067,.071,-.011),(.531,.067,.075,-.009),(.549 if Set.shot in (30,33,34) else .536,.065,.069,-.01)],under,parent,n=48,soft=2)
    zgrid=list(np.linspace(-.066,.496,73))+[.507,.524,.535,.543,.551,.553]
    vs=[knit(x,z) for z in zgrid for x in np.linspace(-.073,.073,37)]
    o=mesh('Wool front',vs,grid(37,len(zgrid)),under,parent,smooth=True);subdiv(o,1);thick(o,.0029)
    b=Batch('Stockinette',parent)
    g=np.linspace(-.051,.554,117)
    for u in range(-19,20):
        x=.00359*u
        w=min(.000645+.00033*ease(abs(u),11,20),.00085)
        for s in [-1,1]:
            p=None
            for i,z in enumerate(g):
                ox=x+.000447*cos(z*132)+.000873*s*(i%2)
                q=V(knit(ox,z))+V((0,-.0013,0))
                if p is not None:b.pipe(p,q,w,wool,4)
                p=q
    b.done(smooth=True)
    # Seam-allowances, buttons and top stitching follow the coat fronts.
    def coat_y(x,z):
        w=abs(x)/.174
        return front(x,z)-.011-.00544*cos(82*x+sin(z*35))-.0041*sin(16*x-51*z)*w
    def point_at(s,u,z):
        a=gap(z)
        b=.175+.012*sin(14*z+1.96)-.042*ease(z,.428,.522)
        x=s*((1-u)*a+u*b)
        return (x,coat_y(x,z)+.035*u**4,z-.036*u**2*ease(z,.446,.535))
    def seamline(label,ps,shade=seam,rad=.00109):
        coords=[V(p)+V((0,-.0024,0)) for p in ps]
        line(label,coords,rad,shade,parent,0,False)
    stitch=Batch('Stitched edges',parent)
    def dash(ps):
        for p,q in zip(ps,ps[1:]):
            a=V(p)+V((0,-.0028,0))
            b=V(q)+V((0,-.0028,0))
            stitch.pipe(a,a.lerp(b,.543),.000479,cotton,4)
    for s in [-1,1]:
        zs=np.linspace(-.065,.536,66)
        ugrid=np.linspace(0,1,26)
        pts=[point_at(s,u,z) for z in zs for u in ugrid]
        o=mesh('Coat • forepart',pts,grid(len(ugrid),len(zs)),jacket,parent,smooth=True)
        subdiv(o,1);thick(o,.0031)
        seamline('Front edge',pts[::len(ugrid)],jacket,.0024)
        seamline('Front stitch',pts[2::len(ugrid)],seam,.00067)
        dash([point_at(s,.052,z) for z in np.arange(-.031,.53,.0058)])
        if s==-1:
            for z in [.007,.103,.194,.282]:
                x,y,z=point_at(s,.135,z)
                cyl('Bakelite button',(x,y-.003,z),.0084,.005,seam,parent,28,(90,0,-17),.0017)
                cyl('Button',(x,y-.004,z),.0061,.0038,cotton,parent,28,(90,0,-17),.0006)
                for i in [-1,1]:ball('Eyelet',(x+i*.0017,y-.0062,z),(.00091,.00036,.00128),'503e30',parent,n=12,k=7)
        # Notched collar, a continuous edge and a dart at the throat.
        pattern=[(.236,.045,.051),(.253,.045,.056),(.298,.048,.074),(.357,.055,.094),
                 (.414,.06,.103),(.423,.061,.105),(.437,.061,.083),(.441,.061,.083),
                 (.452,.062,.105),(.455,.061,.106),(.495,.058,.1),(.528,.058,.094),(.54,.057,.074)]
        pts=[]
        for z,center,end in pattern:
            z+=(.017 if Set.shot==30 else .013)*ease(z,.238,.494)
            center-=.0149*ease(z,.459,.532)
            if Set.shot==28:center+=.00695;end+=.00983
            for u in np.linspace(0,1,8):
                x=s*(center+u*(end-center))
                y=coat_y(x,z)-.0127-.0058*sin(pi*u)-.009*u*ease(z,.335,.471)+.039*ease(z,.51,.558)
                pts.append((x,y,z))
        o=mesh('Notched cotton lapel',pts,grid(8,len(pattern)),jacket,parent,smooth=True)
        subdiv(o,1);thick(o,.003)
        seamline('Collar fold',pts[::8],jacket,.00217)
        seamline('Lapel topstitch',pts[6::8],seam,.000761)
        ps=pts[7::8]
        seamline('Lapel edge',ps,jacket,.00176)
        for p,q in zip(ps,ps[1:]):
            dash([V(p).lerp(V(q),k) for k in np.linspace(0,1,max(2,int((V(q)-V(p)).length/.0043)))])
    pocket=[]
    for w in np.linspace(0,1,16):
        for v in np.linspace(0,1,18):
            x=.087+.064*v-.005*w
            z=.281+.093*w+.004*v+.009*abs(2*v-1)**6-.0025*sin(v*4+w)
            pocket.append((x,coat_y(x,z)-.0049-.012*w*sin(pi*v),z))
    o=mesh('Patch pocket',pocket,grid(18,16),jacket,parent,smooth=True);subdiv(o,1);thick(o,.003)
    for p in [pocket[::18],pocket[17::18],pocket[:18],pocket[-36:-18]]:seamline('Pocket hem',p,seam,.000867)
    seamline('Pocket mouth',pocket[-18:],jacket,.0022)
    if Set.shot==28:
        opening=pocket[-18:]
        for level in [0,.0018,.00356,.00483]:
            seamline('Pocket interior',[(x,y+.0021+level*.86,z+.0009+level*sin(pi*j/17)) for j,(x,y,z) in enumerate(opening)],'3b3027',.00126)
    stitch.done()
    if Set.shot in (33,34):return
    m=mat('Mask • olive rubber','49514e',.488,.218,grain=.19,scale=88,bump=.00018)
    gasket=mat('Mask • gasket','202628',.58,grain=.266,scale=135)
    rim=mat('Mask • cartridge cap','87918b',.353,.413,grain=.132,scale=132,bump=.000086)
    dull=mat('Mask • painted steel','54666c',.353,.62,grain=.121,scale=212)
    mask=empty('Respirator • lanyard',(0,-.177,.437 if Set.shot==30 else .46),parent,(12,0,0))
    lathe('Bellows',[(-.036,.019,.02),(-.032,.025,.023),(-.02,.028,.024),(.005,.041,.028),(.023,.046,.023),
                    (.029,.046,.022),(.032,.043,.019)],m,mask,soft=2)
    cyl('Outlet',(0,0,-.032),.021,.012,rim,mask,32,bev=.002)
    cyl('Plug',(0,0,-.038),.017,.002,gasket,mask,32,bev=.0005)
    line('Moulded triangle',[(-.012,-.025,-.013),(.012,-.025,-.013),(0,-.029,.007)],.0015,rim,mask,bz=False,loop=True)
    for s in [-1,1]:
        cartridge=empty('Cartridge',(s*.041,-.001,.0),mask,(87,0,s*46))
        for z,r,h,c in [(-.007,.029,.011,gasket),(-.003,.032,.007,dull),(.005,.03,.011,dull),(.012,.029,.006,rim),(.015,.026,.002,gasket)]:
            cyl('Baffle',(0,0,z),r,h,c,cartridge,40,bev=.000911)
        for r in [.004,.009,.014,.019,.024,.0263]:
            hoop('Guard',(0,0,.016),r,.000749,rim,cartridge)
        for ph in angles(23):
            tube('Radial grille',(.003*cos(ph),.003*sin(ph),.0162),(.025*cos(ph),.025*sin(ph),.0162),.00058,rim,cartridge,7)
        line('Mask • tie',[(s*.04,-.186,.452 if Set.shot==30 else .472),(s*.048,-.165,.481),(s*.043,-.123,.502),
                         (s*.045,-.059,.504),(s*.046,.028,.515),(0,.064,.509)],.0038,gasket,parent)


def hand_off(f,key):
    """Right hand. In the pendant's own axes, the grip stays fixed once established."""
    from anatomy import Q,interp
    t=timeat(f)
    close=ease(t,.853,2.306)
    land=ease(t,.351,1.965)
    grip=ease(t,1.428,2.548)
    base=V(key[:3])*.001
    ready=V((-.007,.067,.142+.005*cos(t*5.91)))
    p=V(mix(ready,base,land))
    p.z+=sin(pi*land)*.0121+.014*(land-grip)+.0241*ease(t,.971,1.433)*(1-ease(t,1.681,2.193))
    p.x-=.00691*ease(t,1.25,1.567)*(1-ease(t,1.83,2.206))
    q=interp((16.721,-11.911,-8.831),(key[3:6]),close)
    return p,q

def finger_pose(a,f,key):
    from anatomy import Q,interp
    t=timeat(f);close=ease(t,.781,2.149)
    hold=ease(t,1.628,2.493)
    for i,chain in enumerate(a.hands[-1].fingers):
        for j,ph in enumerate(chain):
            if i==4:
                relaxed=[(28,-9,43),(17,-6,-7),(13,0,-9)][j]
                grasp=key[22+3*j:25+3*j]
                extra=[.6,2.5,6.7][j]+(1-hold)*2.
                splay=(grasp[0]-extra,grasp[1],grasp[2]+1.4)
            else:
                relaxed=([17,17.6,10][j]+1.17*i,0,[6.,0.,-6.,-14.][i] if j==0 else 0)
                grasp=(key[6+i*3+j],0,key[18+i] if j==0 else 0)
                splay=(grasp[0]-.066*grasp[0]-(2.86 if j==0 else 5.477),0,grasp[2]-2.182 if j==0 else 0)
            q=interp(interp(relaxed,splay,close),grasp,hold)
            put(ph,f,rot=q)
