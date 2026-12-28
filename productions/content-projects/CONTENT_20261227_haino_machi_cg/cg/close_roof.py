"""C04, C07 and C09. Close acting on the roof, in the same north wind."""
from movement import *
from roof import *
from launch import spline
from echo import gathered,cheek_layer,brow_mark,brow_lashes
from resolve import complexion,waterline

def scars(a):
    """Bind only the small scuffed areas to the same vertex indices in every shot."""
    pts=np.asarray(jget(ROOT/'qa/parapet/track-7.json')[33]['points'])
    g=a.head.rig['o'].data
    uv=g.uv_layers.new(name='Right cheek and brow')
    for lp in g.loops:
        if lp.vertex_index<468:
            x,y=pts[lp.vertex_index,:2]
            uv.data[lp.index].uv=(x/405.,1-y/720.)
        else:uv.data[lp.index].uv=(0.,0.)
    g.uv_layers.active_index=0;g.uv_layers[0].active_render=True
    complexion(a);waterline(a);brow_lashes(a)
    cheek_layer(g,uv,'skin-7-0034.png',[(203,302,23,19),(211,328,14,20),(181,316,18,19),
              (219,311,18,14),(202,330,22,11)],
              .963,1.551,.000493)
    return brow_mark(a)

def airlocks(a,period=1.):
    """Wind the loose lock over her left shoulder, with the tips lagging the roots."""
    rng=random.Random(14623)
    c=[mat('Breeze • silk '+x,x,.316,.127,luster=.026) for x in ['101420','161b22','241d1c','090e17']]
    head=a.face
    for k in range(11):
        v=[];lo=[];hi=[];mid=[];fs=[]
        cheek=k<2
        curl=k==2
        side=-1 if k<7 else 1
        w=.000122 if cheek else .000091
        ph=rng.uniform(0,6.28)
        y=-.026+rng.uniform(-.028,.05)
        x=-.044+rng.uniform(-.024,.023)
        for i in range([14,5,37,19,21,17,19,11,21,16,11][k]):
            detail=1 if cheek else .49
            q=rng.uniform(-.00142,.00172)
            z=rng.uniform(-.00146,.0018)
            delta=rng.uniform(.0,.6)
            width=w*rng.uniform(.41,1.91)
            length=rng.uniform(.881,1.051) if cheek else rng.uniform(.794,1.213)
            roll=rng.uniform(.36,1.47)
            for j in range(36):
                t=j/35;u=t*length
                if cheek:
                    pos=V((-.076+.062*u*u+.0119*u**4,-.046-.070*u+.014*u*u,.068-.0844*u+.0383*u*u))
                    pos.z+=.00821*k*sin(4.643*u)+.003*cos(u*5+delta)
                    pos.y+=.019*exp(-((u-.06)/.193)**2)-.008*sin(u*pi)
                    pos.x+=q;pos.z+=z*cos(u*2.91+delta)
                    pos.y+=.0049*u*k
                    high=V((.003,-.00129,.0137+.0092*sin(u*6.387+ph)))
                    low=V((-.0027,-.0039,-.0126+.0114*cos(u*5.49+ph)))
                    cross=V((.671*(1-u),.174,.68+.33*u))
                elif curl:
                    pos=V((-.006-.138*u+.014*cos(6.4*u),-.054+.021*sin(6.54*u)+.042*u,
                           .131+.042*sin(u*4.69)+.0201*u+.0218*u*u))
                    pos+=V((q*2.75,q*1.86,z*2.14))*sin(4.77*u+.151)+V((0,0,z))
                    high=V((.033*sin(3.179*u),-.018*cos(4.3*u),.043*cos(u*4.351)))
                    low=V((.0167,-.021*sin(3.1*u),-.091-.0229*cos(4.574*u)))
                    cross=V((.394,.62,.63))
                else:
                    pos=V((side*(.065+.024*sin(2.41*u)+.0056*sin(8*u+ph)),y+.073*u+.008*sin(3.617*u+ph),
                           .091+.021*cos(ph)+.019*sin(6*u+ph)-.155*u))
                    if k in (4,5,8,10):pos+=V((.0073*side,.056,-.04))
                    pos+=V((q*1.6,2*z,q*3.12))*cos(5.17*u+.8)+V((0,q,z))
                    high=V((-.013+.0182*cos(4*u+ph),.039+.037*cos(5*u+ph),.048*cos(u*3.41+ph)))
                    low=V((-.012+.013*sin(4*u+ph),.003+.021*sin(3*u+ph),.019*sin(3.67*u+ph)))
                    cross=V((.819,.57,.153))
                for sign in (-1,1):
                    p=pos+cross*(width*sign*(1-t**3))
                    w0=t**1.432
                    v.append(p);hi.append(p+high*w0);lo.append(p+low*w0)
                if j:
                    i0=len(v)-4;fs.append((i0,i0+1,i0+3,i0+2));mid.append(i%4)
        obj0=mesh('Lock crossing the cheek' if cheek else 'Loose crown curl' if curl else 'Strays at the nape',v,fs,c,head,smooth=True,mid=mid)
        loft=skey(obj0,'Lift',hi);back=skey(obj0,'Slip',lo)
        for f in Set.frames(2):
            t=timeat(f)*period
            y=(.438*sin(7.51*t+ph)+.165*cos(13.43*t+ph)+.3*cos(3.918*t-.209))
            if cheek:y=path(t,(0,.474),(.653,.159),(.99,.931),(1.361,.842),(1.7,-.386),(2.2,-.483),(3.313,-.634),(5,-.336))+.095*sin(10.32*t+ph)
            elif curl:y=path(t,(0,-.976),(.793,-.653),(1.099,.42),(1.482,.713),(1.861,-.4),(2.198,-.937),(5,-1))+.094*sin(9.27*t)
            loft.value=max(0,y);back.value=max(0,-y)
            key(loft,f,'value');key(back,f,'value')

def cuff_pose(a,cuffs,f,arms):
    for s,cuff in cuffs.items():
        wrist,grip=arms[s][:2]
        direction=unit(V(wrist)-a.elbows[s])
        q0=Q(grip)
        normal=q0@V((0,-1,0))
        spin0=normal.rotation_difference(direction)@q0
        put(cuff,f,V(wrist)-direction*.00062,spin0,sc=(1.04,1.22,1.04))

def sweater(a):
    """Seamed raglan shoulders turn into a dropped hood behind the nape."""
    before=set(Set.scene.objects)
    cuffs=gathered(a)
    a.torso.scale=(.987,.939,.955)
    for ch in set(Set.scene.objects)-before:
        if ch.parent==a.body and ch.name.startswith(('Folds of','Bound edge','Yoke seam','Grey thread','Hood • narrow','Shoulder seam','Inner hood','Hood • behind')):ch.hide_render=True
    fabric=a.torso.data.materials[0]
    lining=texcloth('Hood lining','282c35',.789,175)
    seam=texcloth('Seam • flat fell','373943',.83,103)
    thread=texcloth('Twin needle','777775',.88,215)
    def hem(s,u,t):
        # u runs from the overlapping drawstring channel into the centre back.
        v=u*pi;h=sin(v)**.574
        rear=ease(u,.34,.914)
        fold=.0043*cos(13.781*u+5.112*t)+.0034*sin(15.176*u-7.38*t)
        top=.484+.066*sin(pi*u)**.938-.0057*sin(7.371*u)+.0071*s*h
        bottom=.436-.094*rear+.027*h+.010*h*s
        z=mix(top,bottom,t)+.013*sin(7.81*t-3.17*u)*sin(pi*t)+.7*fold
        y=.041-.155*cos(v)+.0261*h
        x=.112*h+.024*rear*h+.058*t*h+.0137*h*sin(9.33*t-3.43*u)+fold*h
        y+=.0161*sin(7.73*t+u*3)-.0257*t+.0127*rear*sin(5.13*t)
        y+=.0177*h*sin(11.42*t-6.139*u)+.0183*cos(6.11*u)*sin(t*pi)*h
        y-=.008*ease(t,.781,1.)
        x+=.0167*exp(-((u-.416)/.29)**2)*sin(t*pi)
        z+=.0198*cos(v)*ease(u,.4,.921)+.012*cos(6.14*t+.744)*h-.004*t+.0046*sin(11.41*u+3*t)*h
        x*=1.-.188*ease(t,.681,.997)
        return V((s*x,y,z))
    for s in (-1,1):
        ps=[hem(s,u,t) for t in np.linspace(0,1,33) for u in np.linspace(0,1,82)]
        m=mesh('Dropped hood • canvas',ps,grid(82,33),fabric,a.body,smooth=True)
        subdiv(m,1);thick(m,.00728)
        line('Drawstring channel',ps[:82],.00566,fabric,a.body,roundness=3,bz=False)
        for w in (.021,.069):
            line('Lockstitch',[hem(s,u,w)+V((s*.0021,0,.0031)) for u in np.linspace(.083,.987,128)],.000612,thread,a.body,roundness=1,bz=False)
        ps=[hem(s,u,0).lerp(V((.082*s*sin(u*pi),.002-.071*cos(u*pi),.443)),t)+V((.002*sin(u*pi),-.012*hypot(u,.5),.002))*sin(t*pi) for t in np.linspace(0,1,11) for u in np.linspace(0,1,82)]
        m=mesh('Cowl • facing',ps,grid(82,11),lining,a.body,smooth=True)
        subdiv(m,1);thick(m,.0021)
    for o in set(Set.scene.objects)-before:
        if o.parent==a.body and o.name.startswith('Sweater • yoke'):o.scale=(.903,.891,.904)
    return cuffs

def glance():
    roofs(two=False)
    dome('neighbourhood',(-.512,.87,.021),.829)
    sun((-.5,.812,.486),'88b2e3',2.611,12.578)
    sun((.192,.936,.183),'ffe6c6',1.883,11)
    aerial('707985',23,259,.468)
    pos=V((2.101,-.907,0))
    with group('Nagi • the decision'):
        a=Actor(wind=1.368,mud=False)
        cuffs=sweater(a)
        shoulder=Seam(a)
        nape(a)
        scars0=scars(a);airlocks(a)
    focus=pos+V((0,.063,1.523))
    area('Twilight key',focus+V((.38,-.93,.41)),focus,'9ab7e6',8.078,.918)
    area('Sunset on the cheek',focus+V((.898,.743,.114)),focus,'ffcd9a',4.959,.389)
    area('Wind light',focus+V((-.412,.786,.434)),focus,'c1e8ff',6.918,.821)
    c=camera((2,-.39,1.51),focus,38,fstop=8.44)
    mark('Look back',.31);mark('Watch the exit',1.534);mark('Choose a route',3.491);mark('Lips close',4.546)
    cfg=jget(SOURCE/'acting-7.json')
    for f in Set.frames(1):
        t=timeat(f);b=sin(4.731*t)
        rx,ry,rz,x,d,h,yaw,pitch,gap,eyeOpen=cfg['keys'][f-1]
        heroRot=Q((0,0,163))
        camBasis=Q((-6.243,0,52.47))
        torso=Q((8.7+.68*b,-1+.253*sin(t*3),-10+1.732*cos(t*2)))
        head=torso.inverted()@heroRot.inverted()@camBasis@Q((rx,ry,rz))
        # Fingertips held just clear of one another in front of her chest.
        w=V((.016,-.278,1.066+.007*b+.004*ease(t,2,4)))
        arms={-1:(w+V((-.115,.018,-.026)),fingers_along((.767,-.47,.752),(-.981,-.372,.679)),[.462,.615,.687,.758,.451],.091,(-.364,.219,-1)),
               1:(w+V((.116,-.02,.037)),fingers_along((-.855,-.54,.018),(.132,-.433,1)),[.372,.558,.652,.71,.473],.107,(.38,.18,-1))}
        brow=.137+.318*ease(t,2.784,4.792)
        for part in scars0:part.value=brow;key(part,f,'value')
        a.pose(f,pos,heroRot,torso=torso,head=head,arms=arms,neck=(.004,-.036,.612),
           jaw=sat((gap-.92)/10.388),closed=1.-ease(gap,.978,3.741),
           look=(np.clip(yaw,-18.4,25.12),pitch),blink=.031,brow=brow)
        cuff_pose(a,cuffs,f,arms)
        if f in [1,14,27,40,53,66,79,92,105,120]:shoulder.record(a,f)
        cp=a.wp((0,0,0))-camBasis@V((x,d,h))
        shoot(c,f,cp,cp+camBasis@V((0,1,0)),cfg['fov'],a.wp((-.021,-.08,.044)))
    shoulder.bake()
    a.report()


class Seam:
    """A joined shoulder cap that settles over the sleeve as the elbow moves."""
    def __init__(self,a):
        self.a=a;self.poses=[]
        self.mats=[a.torso.data.materials[0],texcloth('Cover stitch • marl','3a3a43',.83,119),texcloth('Purl','69696c',.68,234)]
    def record(self,a,f):
        side=-1.
        end=a.trot.inverted()@(a.elbows[-1]-a.hip)
        vec=end-V((-.175,0,.431))
        # Smooth sleeve head with the lower edge following the elbow.
        knots=[(0,.037,.002,.512,.036,.069),(.075,.065,.003,.503,.073,.079),
                (.193,.096,.004,.491,.088,.089),(.25,.129,.004,.476,.081,.094),
                (.335,.151,.008,.45,.085,.103),(.467,.169,.009,.404,.088,.098),
                (.59,.175,.007,.374,.087,.089),(.73,.175,.005,.343,.085,.083),
                (.83,.175,.003,.304,.083,.081),(.95,.175,.001,.261,.076,.075),(1,.175,.0,.238,.065,.059)]
        L=52;W=64
        v=[];ids=[]
        for u in np.linspace(0,1,L):
            x,y,z,rx,ry=spline(u,knots)
            k=ease(u,.32,1)*.741
            for theta in angles(W):
                sin0=sin(theta);cos0=cos(theta)
                w=(.0024*sin(11*theta+3*u)+.0022*sin(theta*8.-u*12.4)+.0026*cos(3.63*theta+27*u))
                w+=.0036*sin(43*u-.819*cos(3*theta))*exp(-((u-.786)/.192)**2)
                w-=.0038*exp(-((u-.659-.015*cos(theta))/.034)**2)
                w-=.0016*exp(-((sin(theta)-.233)/.0532)**2)
                r=V((-x-(rx+w)*cos0,y+(ry+w)*sin0,z-.0072*cos0+.0147*sin0+.0054*sin(3*theta+4*u)))
                r+=V((vec.x,vec.y,vec.z+.264))*k
                v.append(r)
        faces=grid(W,L,True);ids.extend([0]*len(faces))
        for j,params in enumerate([(.0018,.00168,-.161),(.000646,.00122,-.229),(.000713,.00125,-.064),(.0018,.00203,.414),(.000612,.00234,.429)]):
            w,dep,d=params
            start=len(v);count=0;az=0
            for i in range(L if j<=2 else W+1):
                if j<=2:
                    t=(d-.142*sin(i*.067)+.42*(1-i/L)**3)*W/pi2%W
                    t0=int(t)
                    p=v[W*i+t0].lerp(v[W*i+(t0+1)%W],t%1)
                    out=V((-.991,-.133,.0));cross=V((-.133,.991,.0))
                else:
                    th=pi2*i/W;t=(d+.0147*cos(th))*(L-1)
                    t0=int(t)
                    p=v[W*t0+(i%W)].lerp(v[W*(t0+1)+(i%W)],t%1)
                    out=V((-cos(th),sin(th),.071));cross=V((0,0,1))
                for a0 in angles(8):v.append(p+out*(dep*.5+dep*sin(a0))+cross*w*cos(a0))
                count+=1
            extra=grid(8,count,True)
            faces.extend([tuple(k+start for k in row) for row in extra]);ids.extend([1 if j in (0,3) else 2]*len(extra))
        self.poses.append((f,v))
        self.geom=(faces,ids)
    def bake(self):
        from portrait import skey
        faces,ids=self.geom
        o=mesh('Sleeve • joined shoulder',self.poses[0][1],faces,self.mats,self.a.body,smooth=True,mid=ids)
        subdiv(o,1)
        for i,(f,v) in enumerate(self.poses[1:],1):
            k=skey(o,'Fold %03d'%f,v)
            for j in range(max(0,i-1),min(i+2,len(self.poses))):
                k.value=float(i==j);key(k,self.poses[j][0],'value')

def nape(a):
    """Loose damp hair continues down behind the ear. Roots stay on the skull."""
    from portrait import skey
    rng=random.Random(7658)
    mats=[mat('Damp locks • '+str(i),c,.366,.12,luster=.023) for i,c in enumerate(['0e111b','131619','161b23','101119'])]
    for side in (-1,1):
        verts=[];alt=[];faces=[];mi=[]
        for k in range(26):
            az=rng.uniform(-.309,1.216)
            wid=rng.uniform(.021,.29);l=rng.uniform(.154,.211)
            if k in (0,1,2,3,4):l+=.013
            ph=rng.uniform(0,pi2)
            for j in range(52):
                t0=rng.uniform(-.029,.029)
                aa=az+wid*(j/52-.5)+t0
                spread=rng.uniform(-.003,.003)
                w=rng.uniform(.000068,.000257) if j>8 else rng.uniform(.000396,.001714)
                h=rng.uniform(.899,1.094)*l
                if aa<-.129:h*=.898
                xi=rng.uniform(-.012,.014)
                for i in range(19):
                    t=i/18;q=aa+.061*sin(t*4.81+ph)
                    x=cos(q)*(.0715+.0161*sin(3.939*t)+spread)
                    y=sin(q)*(.092+.0137*sin(3.89*t))-.003*t
                    x+=.004*sin(8.314*t+ph)+xi*t*t+.014*t**3
                    y+=.0062*sin(4.713*t+ph)+.0111*t*t+.0058*cos(t*7.67+aa)
                    z=.11-.0059*sin(aa*2)+.004*sin(t*5+ph)-h*t
                    p=V((side*x,y,z))
                    free=p+V((.0149*cos(5.274*t+ph),.034*cos(4.214*t+ph),.0136*sin(4.397*t+ph)))*t*t
                    for sign in (-1,1):
                        v=V((side*sin(q),-cos(q),.081))*w*(1.-.969*t**4)*sign
                        verts.append(p+v);alt.append(free+v)
                    if i:
                        n=len(verts)
                        faces.append((n-4,n-3,n-1,n-2));mi.append(j%4)
        o=mesh('Locks • at the nape',verts,faces,mats,a.face,smooth=True,mid=mi)
        k=skey(o,'Crosswind',alt)
        for f in Set.frames(2):
            t=timeat(f);k.value=.587+.202*sin(8.72*t)+.153*cos(4.061*t+.24*side)
            key(k,f,'value')
