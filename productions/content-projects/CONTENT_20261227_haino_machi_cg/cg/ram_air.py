from movement import *
from effects import *
from quarter import establish

def crumple(u,v,p):
    # Keep the fabric gathered while the lines run out. A wave moves
    # from the centre to the wing tips as air enters the cells.
    dz=p.z-(-.982*u*u+.089*cos(1.8*v)-.113*v)
    width=.901+.085*sin(v*2.596+u*.772)+.016*sin(21*u-17*v)
    zz=-.215*u**2-.107+.174*v+dz*1.321
    zz+=.069*sin(16*u+2.27*v)+.024*sin(34*u+18*v)
    y=p.y*.825+.097*sin(3.14*u)+.012*cos(11*v+42*u)
    return V((p.x*width,y,zz))
def bundled(f):return 1-ease(f,50,76)
def canopy():
    from portrait import skey
    wing=empty('Ram-air canopy • 15 cells')
    top=mat('Canopy • slate','505562',.633,.079,grain=.53,scale=14,bump=.0017,luster=.19)
    lower=mat('Under-wing','3c4548',.576,.045,grain=.59,scale=28,bump=.00073)
    trim=mat('Canopy stitching','616879',.86)
    inner=mat('Cell intakes','23272c',.94)
    def base(u,v):
        return V((2.390*sin(1.187*u),v*(1.027-.242*u*u)+.26*u*u,-.982*u*u+.089*cos(1.8*v)-.113*v))
    lines=[]
    for i in range(15):
        u0=i/7.5-1;u1=(i+1)/7.5-1
        vv=[];packed=[];ff=[];mm=[];verts=24
        for v in np.linspace(-1,1,15):
            for a in angles(verts):
                u=(u0+u1)/2+.497*(u1-u0)*copysign(abs(cos(a))**.467,cos(a))
                z=(.152+.112*cos(v*1.267))*(1-.218*u*u)
                p=base(u,v)
                p.z+=z*copysign(abs(sin(a))**.599,sin(a))
                p.z+=.0053*sin(18*u+v*24)*sin(3*a)
                vv.append(p)
                packed.append(crumple(u,v,p))
        for j,q in enumerate(walls(15,verts)):
            ff.append(tuple(reversed(q)));mm.append((0 if j%verts<verts/2 else 1) if j<14*verts else 2)
        o=mesh('Cell %02d'%(i+1),vv,ff,[top,lower,inner],wing,smooth=True,mid=mm)
        k=skey(o,'Air fills cells',packed)
        for f in [1,*range(44,81),120]:
            k.value=bundled(f);key(k,f,'value')
        subdiv(o,1)
    for i in range(16):
        u=i/7.5-1
        for v in [-.522,.488]:
            full=base(u,v)+V((0.,0.,-.097))
            lines.append((1 if i>7 else -1,full,crumple(u,v,full)))
    return wing,lines



def ripcord(a):
    o=empty('Red toggle',(-.003,-.064,-.023),a.hands[-1].root)
    fire=mat('Ripcord red','b9251b',.379,.139,glow=.141)
    box('Release',(0,0,0),(.069,.025,.021),fire,o,.005)
    line('Release loop',[(-.021,.0,.0),(-.021,-.053,.009),(.014,-.058,.001),(.022,.0,.0)],.0067,fire,o)
    tube('Safety pin',(-.011,-.012,.0),(.021,-.012,.0),.0031,'e3c5ad',o,10)
    return o

def reserve(a):
    # Lower tie. The bottom of the pack retains the short red web.
    x=empty('Waist belt',(0,0,.124),a.body)
    for s in (-1,1):
        line('Waistband',[(s*.141,.104,-.016),(s*.157,.083,-.026),(s*.168,.017,-.028),
                          (s*.146,-.081,-.022),(s*.092,-.097,-.024)],.017,'0d131b',x)
        hoop('Side clip',(s*.164,.045,-.022),.023,.0031,'82949f',x,(16,94,43))
        box('Red tail',(s*.033,.19,-.139),(.068,.022,.023),'92231b',x,.006)

def attach(a):
    wing,cells=canopy()
    nylon=mat('Lines • braid','1c222d',.526,.145)
    tube=mat('Risers • nylon','141820',.739,.048)
    cords=[make_line('Line • %02d'%i,nylon) for i in range(len(cells))]
    risers={(s,k):make_line('Riser',tube) for s in (-1,1) for k in (-1,1)}
    # Seven adjacent sections of slider fabric, stretched between rings.
    sections=[box('Slider • cloth',(0,0,0),(1,.087,.059),'444b54',bev=.016) for i in range(7)]
    rings={s:hoop('Slider grommet',(0,0,0),.027,.00323,'90939b',rot=(0,93,0)) for s in (-1,1)}
    control={s:make_line('Brake thread','0b1319') for s in (-1,1)}
    brake={s:box('Brake handle',(0,0,0),(.077,.019,.022),'37291e',a.hands[s].root,.0045) for s in (-1,1)}
    return wing,cells,cords,risers,sections,rings,control,brake

def link(a,rig,d,f):
    wing,cells,cords,risers,sections,rings,control,brake=rig
    W=V(d['wing']);R0=Matrix(d['wingRotation']).to_quaternion();sc=V(d['span'])
    put(wing,f,W,R0,sc)
    r=ease(f,44,49)
    p=ease(f,48,61);air=ease(f,47,71)
    free=ease(f,66,81)
    hubs={}
    for s in [-1,1]:
        start=a.toworld((s*.122,.087,1.333))
        apex=W+R0@V((-s*.157*sc.x,0,-.216*sc.z))
        vector=apex-start
        # Two branches of each riser take the near and far lines.
        reach=path(f,(44,.003),(49,.313),(54,.366),(67,.456),(81,.619),(90,.601),(120,.587))
        L=min(.801*vector.length,reach)
        offset=V((-.081*s,.017,.012*s))*r
        hub=start+vector.normalized()*L+offset
        hubs[s]=hub
        for k in [-1,1]:
            a0=a.toworld((s*.131,.089+.047*k,1.329))
            end=hub+V((-.032*s*k,.027*k,.017*k))*r
            line_between(risers[s,k],a0,end,f,max(.00001,(.0127+.002*p)*r))
        hand=a.toworld(a.hands[s].current+Matrix(d['hands'][0 if s>0 else 1]['hand']).to_quaternion()@V((0,-.059,-.027)))
        line_between(control[s],hand,W+R0@(V((-s*1.973,-.414,-.776))*sc),f,
                     max(.00001,.0046*ease(f,68,79)))
        put(brake[s],f,(0,-.056,-.027),sc=max(.00001,free))
    for (side,x,folded),cord in zip(cells,cords):
        point0=x.lerp(folded,bundled(f))
        line_between(cord,hubs[-side],W+R0@(point0*sc),f,max(.00001,.00293*r))
    slide=ease(f,83,92)
    u=max(.001,r*(1.-slide))
    path0=[]
    for i in range(8):
        v=i/7
        p=hubs[1].lerp(hubs[-1],v)
        p.z-=(.028+.034*cos(timeat(f)*5.432))*sin(pi*v)*r+.011*sin(v*22.4)*r
        path0.append(p)
    for i,o in enumerate(sections):
        lo,hi=path0[i:i+2];delta=hi-lo
        q=delta.to_track_quat('X','Z')
        put(o,f,(lo+hi)*.5,q,(delta.length*1.151*u,u,u))
    for s in (-1,1):
        put(rings[s],f,hubs[s],sc=u)

def deploy():
    source=jget(SOURCE/'descent.json')
    c=camera((0,0,0),(.1,1,-.77),source['angle'],fstop=11.5)
    cam=Matrix(source['camera']).to_quaternion()
    c.rotation_mode='QUATERNION'
    c.rotation_quaternion=cam@Q((90,0,0))
    establish(source['wall'])
    with group('Nagi • red handle'):
        a=Actor(wind=1.341,pack=True,mud=False)
        from close_roof import nape
        nape(a)
        dishevel(a)
        a.shoulders={}
        reserve(a)
        toggle=ripcord(a)
        line0=make_line('Release lanyard','321811')
    with group('Opening canopy'):
        rig=attach(a)
    mark('Ripcord',.193);mark('Harness opens',44/24.)
    mark('Line stretch',55/24.);mark('Transfer to brakes',74/24.);mark('Glide',91/24.)
    case=bpy.data.objects['Pack • canopy']
    for f in Set.frames(1):
        d=source['frames'][f-1]
        P=V(d['pos']);Q0=Matrix(d['q']).to_quaternion()
        head=Matrix(d['head']).to_quaternion()
        feet={};arms={};h=V((0,0,HIP))
        for i,s in enumerate([1,-1]):
            foot=d['feet'][i];hand=d['hands'][i]
            a.shoulders[s]=h+V(hand['root'])
            hold=.134+.699*ease(f,65,82)
            if s==-1:hold+=.803*(1-ease(f,45,57))
            arms[s]=(h+V(hand['wrist']),Matrix(hand['hand']).to_quaternion(),hold,.164,hand['pole'],h+V(hand['elbow']))
            feet[s]=(h+V(foot['ankle']),Matrix(foot['shoe']).to_quaternion(),None,h+V(foot['knee']))
        a.pose(f,P-Q0@h,Q0,hip=h,neck=(0,-.026,.621),arms=arms,feet=feet,head=head,brow=.67)
        pack=ease(f,44,53)
        put(case,f,(0,.193-.033*pack,.231),sc=(.93-.09*pack,.828-.332*pack,.88-.082*pack))
        on=max(.0001,1-ease(f,43,49))
        put(toggle,f,sc=on)
        b=a.toworld(a.hands[-1].current+Matrix(d['hands'][1]['hand']).to_quaternion()@V((0,-.083,-.022)))
        line_between(line0,b,a.toworld((-.122,-.145,1.316)),f,.00571*on)
        link(a,rig,d,f)
        c.data.dof.focus_distance=(P+Q0@V((0,0,.207))).dot(cam@V((0,1,0)))
        key(c.data.dof,f,'focus_distance')
    a.report()


def dishevel(a):
    """The viewer sees Nagi's crown from above until the strap catches."""
    from portrait import skey
    rng=random.Random(952)
    colours=[mat('Velvet • '+c,c,.412,.077,luster=.033) for c in ['141720','0b1015','0c1219','171b22','141414']]
    a.face.scale=(1.081,1.091,1.058)
    verts=[];gathered=[];fs=[];inks=[]
    for strand in range(99):
        ph=rng.uniform(-pi,pi)
        y0=rng.uniform(.172,1.293)
        side=rng.uniform(.011,.059)*sin(ph)
        length=rng.uniform(.071,.137)
        curl=rng.uniform(.001,.023)
        mass=rng.uniform(.85,1.22)
        for j in range(27):
            t0=rng.uniform(-.028,.028)
            p0=ph+rng.uniform(-.039,.039)
            loft=rng.uniform(-.006,.007)
            w=rng.uniform(.000075,.000281) if j>5 else rng.uniform(.00069,.002236)
            l=length*rng.uniform(.851,1.277)
            pl=rng.choice([0,0,0,1,1,2,3,4])
            for i in range(18):
                u=i/17
                p=p0+.476*u
                t=y0+t0+u*.965
                b=V((sin(p)*.091*sin(t)-.006*cos(t),-cos(p)*.108*sin(t)+.013,.047+.125*cos(t)))
                # Force builds over the nape then drops away in the flare.
                v=b+V((side+.016*sin(u*6.56+ph),l+.036*cos(u*4+ph),.098*mass+.009*cos(ph)))*u**1.584
                v.z+=loft+.011*sin(u*6.471+t0)*u
                v.x+=u*u*mass*.036*sin(ph+u*3.161)
                v.z+=(.091 if strand%4==1 else .044)*u*u
                v.y-=.017*sin(u*8.214+ph)*u
                v.y+=curl*u+.003*sin(ph+u*12.)
                g=b+V((side*.611,.049+.016*sin(u*5.481+ph),.023*mass+loft))*u
                tangent=V((cos(p),sin(p),.416*sin(pi*u)))*(w*(1.-u**1.157))
                k=len(verts)
                verts.extend([v+tangent,v-tangent]);gathered.extend([g+tangent,g-tangent])
                if i:
                    fs.append((k-2,k,k+1,k-1));inks.append(pl)
    hair=mesh('Overhead • crown',verts,fs,colours,a.face,smooth=True,mid=inks)
    key0=skey(hair,'Harness takes weight',gathered)
    for f in Set.frames(2):
        key0.value=sat(.16+.08*sin(f*.472)+.716*ease(f,49,77))
        key(key0,f,'value')
