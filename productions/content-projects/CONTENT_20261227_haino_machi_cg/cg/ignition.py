"""C10. Time-dilated sparks, ash curling above the roof and the reflected flash."""
from effects import *
from town import masonry

def hit(p,t0,size,seed):
    rng=random.Random(seed)
    p=V(p);n=Set.N
    spark=mat('Incandescent metal','ffb95f',.4,.15,glow=6.73)
    hot=mat('Ignition','ffdc88',.3,.011,glow=8.83)
    amber=mat('Cooling fragments','ef7623',.751,.123,glow=3.43)
    graphite=masonry('Fractured tar','373539',.692,.239,.34,62,.0025)
    light=point('Radiant heat',p+V((0,0,.063)),'ff9921',31,.06)
    flash=ball('Spark core',(0,0,0),1,hot,n=18,k=7)
    stain=ball('Impact on felt',p,1,'13171a',n=24,k=8)
    def power(f):
        t=f-t0
        return path(t,(-1,0),(0,.76),(2,.99),(5,1.),(15,.723),(26,.35),(34,.141),(40,.038),(53,.0))
    def frames(a,b,step):return sorted({1,n,*range(max(1,a),min(n,b+1),step),max(1,min(n,b))})
    for f in frames(t0-1,t0+62,1):
        t=f-t0;v=power(f)
        pulse=(1+.035*sin(.861*t+1.481)+.031*cos(3.65*t))*v
        light.data.energy=84.1*pulse*size**2;key(light.data,f,'energy')
        put(flash,f,p+V((-.0009*t,.0,.031)),sc=V((.058,.057,.092))*(.000026+pulse*size))
        put(stain,f,p+V((0,0,.001)),sc=V((.058,.051,.0037))*(.0001+ease(t,-1,.0)))
    for i in range(36):
        v=V((rng.gauss(-.076,.091),rng.gauss(.013,.031),rng.uniform(.061,.376)))
        streak=lathe('Bright fan',[(0,.0035),(.362,.00182),(.847,.00123),(1,.0001)],
                     hot if i%3 else spark,loc=p,n=5)
        for f in frames(t0-1,t0+49,1):
            u=max(.00001,power(f))**.977*size*(.464+.173*cos(.413*(f-t0)+i))
            put(streak,f,p+V((-.0017*(f-t0),0,.022)),(v+V((.012*sin(i+f*.061),0,.011*cos(i*4.-f*.2)))).to_track_quat('Z','Y'),
                (.673*u,.766*u,v.length*u))
    for k in range(438):
        # A hot fragment cools, decelerates and can skip once before it comes to rest.
        a=rng.uniform(0,2*pi)
        speed=rng.uniform(.632,2.351)*size
        vel=V((speed*cos(a)-.691,speed*sin(a)*.582,rng.uniform(.541,3.331)*size))
        init=t0+rng.choices([0,rng.uniform(0,39)],weights=[5,4])[0]
        diameter=rng.uniform(.00148,.00431)*size
        span=rng.uniform(.151,.434) if k%7 else rng.uniform(.591,.846)
        h=vel.z/4.905
        m=amber if k%3==0 else hot if k%4==0 else spark
        part=lathe('Flying ember',[(0,.4),(.22,.9),(.8,.78),(1,.065)],m,loc=p,n=5)
        for f in sorted({*frames(floor(init)-1,ceil(init+span*123)+2,3),max(1,ceil(init))}):
            t=max(0,(f-init+9.2)/104.)
            gain=ease(f,init-.88,init+.036)*(1-ease(t,span*.431,span))
            q=min(t,h);v=t-q
            centre=p+vel*(.516*(1-exp(-1.91*(q+.463*v))))
            centre.z=max(0,q*(vel.z-4.905*q))+max(0,v*(.369*vel.z-4.905*v))+.0034
            d=V((vel.x*exp(-1.91*t),vel.y*.822,
                 vel.z-9.81*t if t<h else .369*vel.z-9.81*v))
            sc=diameter*max(.00002,gain);length=max(sc*1.73,min(.055,d.length*.0098)*gain)
            put(part,f,centre,d.to_track_quat('Z','Y'),(sc,sc,length))
    for i in range(32):
        o=box('Asphalt grit',p,(1,1,1),graphite)
        a=rng.random()*2*pi;v=rng.uniform(.257,1.611)
        z=rng.uniform(.16,2.336);r=rng.uniform(.0041,.022)
        for f in frames(t0-1,t0+82,4):
            t=min(z/4.905,max(0,(f-t0)/111))
            loc=p+V((cos(a)*v*t,sin(a)*v*t,max(0,t*(z-4.905*t))+.0031))
            put(o,f,loc,(731*t,981*t,a*165),V((r,r*.771,.007))*max(.0002,ease(f,t0-1,t0)))
    # Hot grit skitters along the membrane. Smaller fragments keep a visible
    # afterglow at the end of the slow-motion section.
    for h in range(37):
        part=ball('Glowing grit',p,.0038,spark if h%3 else amber,n=6,k=4)
        speed=rng.gauss(-.039,.177);start=t0+rng.randint(2,27)
        for f in frames(start-1,n,4):
            b=max(.001,(f-start)/74.)
            pos=p+V((speed*b,.121*sin(h)*b,.004+abs(sin(b*pi*3.73+h))*.056*exp(-3.67*b)))
            put(part,f,loc=pos,sc=.0038*max(.00001,ease(f,start-1,start+3)*(1-ease(f,start+34,start+96+h))))
    for k in range(4):
        m=vapor_material('Hot dust • %d-%d'%(seed,k),'9caabd',4.56-k*.593,.22,5.11,.429,(-.19,.017,.15))
        cloud=plume('Dust',p,(.01,.01,.01),m)
        b=rng.uniform(.611,1.022)
        for f in frames(t0-1,n,5):
            t=f-t0
            u=ease(t,-.8,33+8*k);v=ease(t,0,86.)
            z=.058+.067*k*u+.171*v
            loc=p+V((-.006*k-.133*v-.183*v*k*.31+.237*cos(k*4.13)*u,.072*sin(k*5.1),z))
            scale=size*b*max(.0001,(.41*u+.697*ease(t,-1,55.))*(1-.656*ease(t,58.,153.)))
            put(cloud,f,loc,(-13.+7*k,-11-11*k*v,6.11*k),V((.911,.731,.677+.189*k))*scale)

def sparks():
    # A pre-existing puff hangs above the first chip when the shot opens.
    for k in range(3):
        m=vapor_material('Earlier dust %d'%k,'adbace',7.31,.249,4.11,.427,(.018,.049,.116))
        u=plume('Earlier burst',(-2.331,.11,.117),(.59,.391,.521),m)
        for f in Set.frames(5):
            v=ease(f,1,119)
            p=V((-2.229+.097*k+.151*v,.067+.096*sin(k*2.5),.128+.086*k+.355*v))
            put(u,f,p,rot=(7,16+8*k,0),sc=V((.491,.433,.616))*(1.-.685*v))
    with group('First impact • already cooling'):hit((-2.523,.063,.003),-30,1.021,165)
    with group('New impact • 46s + 22 frames'):hit((-1.371,-.238,.0017),47,1.,377)
