"""Elastic braid, shadowed steel D-rings, moulded cartridge lips and bridge rivets."""
from cvplayer import *

def webbing(a,m,strap,j):
    # Analytic centre of the existing fit, including the bend past the concha.
    side=1 if j>=2 else -1
    up=j%2==1
    pos=np.asarray([q.co[:] for q in strap.data.vertices]).reshape(-1,6,3)
    center=pos.mean(1)
    length=len(center)
    s=np.linspace(0,1,length)[:,None]
    effect=cyc(s,.19,.037)
    center[:,0:1]+=side*(effect*.0041+.0011)
    center[:,2:3]+=effect*(.0055 if up else -.0038)
    center[:,1:2]+=effect*.00408
    if not up:
        center[:,2:3]-=.0047*cyc(s,.24,.581)
        center[:,0:1]+=side*.00196*cyc(s,.12,.315)*cyc(s,.867,.49)
    if side>0:
        center[:,0]-=.0119*cyc(s[:,0],.69,.417)
        center[:,1]-=.00354*cyc(s[:,0],.69,.417)
    center[:2]=center[:2]*.28+np.array([side*(.0549 if side<0 else .0425),-.021 if side<0 else -.027,.0025 if up else -.0128])*.72
    for _ in range(2):center[1:-1]=center[1:-1]*.648+(center[:-2]+center[2:])*.176
    width=np.linspace(-1.,1.,25)
    D=unitv(np.gradient(center,axis=0))
    outside=np.stack([side*np.ones(length),-D[:,0]*side*.526,np.zeros(length)],1)
    W=unitv(np.cross(outside,D))*side
    N=unitv(np.cross(D,W))*side
    w=.00587 if up else .00621
    def point(t):
        return center+N*(.00167+.00101*(1-t*t))+W*(w*t)
    pts=np.stack([point(t) for t in width],1)
    pts+=N[:,None,:]*.000123*np.cos(20*pi*width)[None,:,None]
    tex=mat('Compressed elastic','242e32',.517,.163,.114*a.gain,grain=.489,scale=1889,bump=.00057,luster=.056)
    shadow=mat('Elastic • backing','101d23',.772)
    braid=mat('Warp • refraction','2e4143',.44,.073,.099*a.gain,grain=.379,scale=1058,bump=.000134)
    wht=mat('Edge of the braid','496668',.325,.154,.116*a.gain)
    cover=mesh('Elastic • wrap',pts.reshape(-1,3),grid(len(width),length),tex,m,smooth=True)
    shell=mesh('Elastic • lining',(pts-.00119*N[:,None,:]).reshape(-1,3),grid(len(width),length),shadow,m,smooth=True)
    thick(shell,.00144)
    for ix,t in enumerate(np.linspace(-.956,.956,13)):
        curve=point(t)+N*.000209
        line('Raised warp',curve,.000167 if ix in (0,12) else .000091,braid,m,1,bz=False)
    # One run of machine stitches around each hem, in actual 3-D.
    b=Batch('Double lockstitch',m)
    for margin in (-.873,.873):
        coords=point(margin)+N*.000312
        dist=np.cumsum(norm(np.diff(coords,axis=0)))
        dist=np.r_[0.,dist]
        def loc(x):return np.array([np.interp(x,dist,v) for v in coords.T])
        for x in np.arange(.003,min(.149,dist[-1]),.00131):
            b.pipe(loc(x),loc(x+.000857),.000111,wht,5)
    b.done(smooth=True)
    if up:
        # Interleaved elastic ends and a crimp sleeve with three transverse channels.
        crimp=mat('Spring clip edge','90bac4',.266,.699,.187*a.gain)
        b=Batch('Stamped end',m)
        for h in (4,5):
            p=center[h]+N[h]*.00388
            for k in range(3):
                loc=p+D[h]*(k-1)*.000491
                b.pipe(loc-W[h]*w*1.048,loc+W[h]*w*1.048,.000289,crimp,8)
        b.done(smooth=True)

def lock(a,m,side):
    centre=V((-.0515,-.0246,-.00423) if side<0 else (.0393,-.0306,-.00423))
    wide=V((side*.512,.859,-.038)).normalized()
    tall=V((side*.025,.029,.999)).normalized()
    normal=side*wide.cross(tall).normalized()
    def at(u,v,d):return centre+.001*(wide*u+tall*v+normal*d)
    black=mat('Strap • opening','081416',.74)
    satin=mat('Phosphated buckle','46565b',.347,.538,.147*a.gain,grain=.183,scale=1617,bump=.000071)
    bright=mat('Bright metal • edge','8ca2a6',.27,.714,.299*a.gain)
    def roundrect(w,h,b,c=0):
        pts=[]
        for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for f in range(11):
                phi=pi*.5*(i+f/10.)
                x=(w-b)*u+cos(phi)*b+c
                y=(h-b)*v+sin(phi)*b
                waist=1.-.316*exp(-(y/6.834)**2)*ease(-x,.0,8.)
                pts.append((waist*x+.0172*y*y-.272,y))
        return pts
    edge=roundrect(9.692,15.074,7.497)
    hole=roundrect(3.777,10.1,3.31,-.93)
    outline=[at(u,v,.0) for u,v in edge]
    mesh('Recess • under plate',outline,[tuple(range(len(edge)))],black,m)
    v=[at(x,z,3.631) for x,z in edge]+[at(x,z,3.724) for x,z in hole]
    fs=grid(len(edge),2,True)
    metal=mesh('Slotted plate',v,fs,satin,m)
    thick(metal,.001219);bevel(metal,.000478,3)
    for a0,thick0,light in ((edge,.00036,bright),(hole,.00034,satin)):
        line('Hardened edge',[at(x,z,3.87) for x,z in a0],thick0,light,m,2,bz=False,loop=True)
    for h in (-1,1):
        pts=[at(x,5.78*h,z) for x,z in [(1.94,3.6),(2.1,4.6),(4.,5.3),(7.5,5.55),(10.,5.),(12.,3.68)]]
        tape=mat('Return • webbing','263437',.588,.146,.146*a.gain,grain=.371,scale=1882,bump=.000279)
        for u in np.linspace(-4.37,4.37,14):
            path=[p+.001*float(u)*tall for p in pts]
            line('Turn of webbing',path,.000481,tape,m,1,bz=True)
def hardware(a,m):
    straps=sorted((o for o in m.children if o.name.startswith('Woven elastic')),key=lambda x:x.name)
    assert len(straps)==4
    for obj in list(m.children):
        if obj.name.startswith(('Folded steel terminal','Band stitching','Harness clip')):hide(obj)
        if obj.name.startswith('Filter assembly'):
            lining=mat('Cartridge surround','435761',.325,.143,grain=.164,scale=317,bump=.000271)
            edge=mat('Rim of the filter','90adb1',.33,.34,.061*a.gain)
            dirt=mat('Dust seal','11272a',.714)
            for rad,y,h,ma in [(16.55,-11.2,1.46,lining),(16.21,-13.21,.538,dirt),
                               (15.42,-14.54,.376,edge),(13.823,-17.691,.344,edge)]:
                hoop('Rolled valve lip',(0,y*.001,0),rad*.001,h*.001,ma,obj,(90,0,0),79)
            for k in range(36):
                q=pi2*k/36
                box('Filter • knurl',(.01654*sin(q),-.01456,.01654*cos(q)),(.00061,.00176,.00076),
                    lining,obj,.000183,rot=(0,degrees(q),0))
    for s in (-1,1):lock(a,m,s)
    for j,o in enumerate(straps):
        webbing(a,m,o,j)
        hide(o)
    # Real rivet heads with dark seats; the side of the clip lifts them clear of the rubber.
    for o in list(m.children):
        if not o.name.startswith('Dimple'):continue
        p=V(o.location)
        v=V((copysign(.627,p.x),-.81,.362)).normalized()
        seat=mat('Rivet seat','36474b',.417,.524,.05*a.gain)
        cap=mat('Rivet • steel','c9d9d2',.208,.682,.495*a.gain)
        ball('Rivet shadow',p+.00111*v,(.00151,.00113,.00142),seat,m,n=18,k=12)
        ball('Bright rivet',p+.00154*v,(.00124,.00105,.00112),cap,m,n=18,k=12)
