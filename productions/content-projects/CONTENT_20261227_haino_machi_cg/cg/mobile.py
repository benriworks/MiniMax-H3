"""Hand-held phone, screen light and droplets following the face topology."""
from movement import *
from portrait import D

class Mobile:
    def __init__(self,a,lit=True):
        self.o=o=empty('Phone | screen faces +Y',parent=a.root)
        band=mat('Brushed case','557054' if Set.shot==35 else 'b4bdc4',.237,.703,grain=.234,scale=377)
        enamel=mat('Graphite back','365038' if Set.shot==35 else '565b61',.248,.498,grain=.079,scale=86)
        black=mat('Glass','11151c',.179,.334)
        ring=mat('Lens seat','333339',.239,.66)
        lens=mat('Optical glass','233047',.096,.494)
        grey=mat('Phone flash','d3ddee',.288,.451)
        box('Housing',(0,0,0),(.073,.0098,.15),band,o,.0048)
        box('Backing',(0,-.00507,0),(.071,.0028,.148),enamel,o,.00123)
        box('Front glass',(0,.0049,0),(.071,.0021,.148),black,o,.001)
        self.screen=mat('Display','cedeff' if lit else '0f1723',.221,glow=2.87 if lit else .021)
        box('Display',(0,.0061,0),(.067,.00072,.138),self.screen,o,.000339)
        box('Speaker',(0,.0064,.0689),(.024,.00062,.0026),black,o,.000297)
        for j in (0,1):
            box('Rocker',((1-j*2)*.03661,0,.027-.006*j),(.0019,.0039,.023-.008*j),band,o,.0007)
        box('Camera island',(-.0176,-.00746,.061),(.029,.0053,.0147),ring,o,.0023)
        for j in (0,1):
            p=(-.0241+j*.0107,-.01052,.0612)
            cyl('Lens ring',p,.00524,.0017,black,o,24,(90,0,0))
            cyl('Lens',V(p)+V((0,-.001,0)),.00368,.001,lens,o,24,(90,0,0))
            ball('Spark',V(p)+V((-.001,-.0016,.0007)),(.0006,.00017,.00048),grey,o)
        cyl('Flash',(-.0013,-.00676,.061),.00231,.00107,grey,o,16,(90,0,0))
        if Set.shot==35:
            box('Fingerprint sensor',(0,-.00682,.016),(.016,.0017,.026),black,o,.00086)
        self.glow=area('Screen light',(0,.051,.029),(0,.362,.227),'92b8ff',1.492,.066,parent=o)
        self.glow.visible_glossy=False
        self.glow.data.spread=R(88)
        self.lit=lit
    def pose(self,f,p,q,lum=1):
        self.p=V(p);self.q=Q(q)
        put(self.o,f,self.p,self.q)
        self.glow.data.energy=.287*lum;key(self.glow.data,f,'energy')
        return self
    def grip(self,s,shift=0):
        wrist=self.p+self.q@V((s*(.099+.004*s),-.013-.013*s,-.025+.014*s+shift))
        rot=self.q@fingers_along((-s,-.503,.319-s*.181),(-s*.152,-1,.078))
        return (wrist,rot,[.373,.392,.402,.443,.796],.178,(s*.81,-.114,-.932))

def point_on_face(a,x,z):
    v=a.head.rig['v']
    y=10
    for i,j,k in D['faces']:
        b,c,e=[v[q] for q in (i,j,k)]
        if min(b[0],c[0],e[0])>x or max(b[0],c[0],e[0])<x:continue
        if min(b[2],c[2],e[2])>z or max(b[2],c[2],e[2])<z:continue
        u,w=c-b,e-b;det=u[0]*w[2]-u[2]*w[0]
        if abs(det)<.000000001:continue
        k1=((x-b[0])*w[2]-(z-b[2])*w[0])/det;k2=((z-b[2])*u[0]-(x-b[0])*u[2])/det
        if min(k1,k2)>=-.0001 and k1+k2<1.0001:y=min(y,b[1]+k1*u[1]+k2*w[1])
    if y==10:y=-.066
    return V((x,y-.00035,z))
def tear_tracks(a,side,t0,t1,maxlen=.071):
    # Map the path onto facial triangles rather than the camera plane.
    r=random.Random(side+44)
    start=(.0396 if Set.shot==22 else .036)+r.uniform(-.001,.0008)
    pts=[]
    for j in range(33):
        k=j/32
        x=side*(.0243+.0091*sin(k*pi*.76)-.00032*k+.0011*sin(k*13+side))
        if Set.shot==22:x=side*(.0276+.0067*k+.00131*sin(5*k-1.21))
        if Set.shot==35:x=side*(.0271+.0057*k+.00138*sin(4*k+3.8))
        pt=point_on_face(a,x,start-maxlen*k)
        if Set.shot==22:
            pt.y-=.00057
        pts.append(pt)
    m=mat('Surface tension','e2edf6' if Set.shot==22 else 'aec5db',.081,.173,alpha=.329 if Set.shot==22 else .356)
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    socket(p,'Coat Weight',.91);socket(p,'Coat Roughness',.084);socket(p,'IOR',1.33)
    shine=mat('Tear catchlight','f1ffff' if Set.shot==22 else 'd1edff',.123,.082,glow=1.79 if Set.shot==22 else 1.714,alpha=.628)
    o=line('Wet trail',pts,.000336 if Set.shot==35 else .000591 if Set.shot==22 else .000426,m,a.face,roundness=1,bz=False,
           radii=[.85+.256*sin(j*1.041+.71*side) for j in range(len(pts))])
    drop=ball('Tear',pts[0],(.00246,.00129,.00323),m,a.face)
    glint=ball('Pin light',pts[0],.00043,shine,a.face,n=10,k=7)
    for f in Set.frames(2):
        t=timeat(f);k=ease(t,t0,t1)
        f0=ease(t,t0-.31,t0+.24)
        k=sat(k+.021*sin(k*4*pi))
        ix=min(31,floor(k*32))
        v=pts[ix].lerp(pts[ix+1],k*32-ix)
        o.data.bevel_factor_end=k;key(o.data,f,'bevel_factor_end')
        sc=max(.0001,f0)*(.87+.184*sin(6.77*t+side))
        if Set.shot==22:sc*=1.133
        put(drop,f,v,sc=(.00231*sc,.00149*sc,.003566*sc))
        put(glint,f,v+V((-.00068*side,-.001711,.000749)),sc=(.00056*sc,.00032*sc,.00119*sc))
def grief(a):
    rig=a.head.rig;o=rig['o'];co=np.array([v.co[:] for v in o.data.vertices])
    for j,p in enumerate(co[:468]):
        x,y,z=p
        if y>-.034:continue
        brow=exp(-((abs(x)-.018)/.019)**2-((z-.069)/.0136)**2)
        lip=exp(-((abs(x)-.021)/.013)**2-((z+.018)/.015)**2)
        if Set.shot==22:
            # Brow arches inward and the corners of the mouth pull down under tension.
            crease=exp(-((abs(x)-.0224)/.0082)**2-((z+.0264)/.011)**2)
            p[2]+=.00521*brow-.00306*lip-.000817*crease
            p[1]-=.00457*brow
            p[1]+=.00217*exp(-((abs(x)-.00571)/.0023)**2-((z-.065)/.013)**2)
            p[2]-=.00114*exp(-((abs(x)-.0262)/.00694)**2-((z+.0245)/.013)**2)
            p[0]+=.156*x*lip
            p[2]-=.00314*exp(-(x/.0121)**2-((z+.0191)/.0107)**2)
            p[1]+=.00243*exp(-((abs(x)-.028)/.0057)**2-((z+.023)/.019)**2)
            p[1]+=(.00331*exp(-((abs(x)-.0081)/.0047)**2)-.00389*exp(-((abs(x)-.0144)/.0062)**2))*brow
        else:p[2]+=.0091*brow-.00732*lip
        p[0]-=x*.076*brow
        p[1]-=.001031*brow
    return skey(o,'Holding back tears',co)
def crate(p,whd=(.382,.337,.239),angle=0,opened=False,style=0):
    o=empty('Carton',p,rot=(0,0,angle))
    w,d,h=whd
    m=mat('Paper '+str(style),['826f5d','8c7f6a','68563f','918368'][style%4],.783,grain=.473,scale=51,bump=.000973)
    tape=mat('Old tape','926d45',.481,grain=.3,scale=172)
    box('Box',(0,0,h*.48),(w,d,h*.96),m,o,.005)
    if opened:
        box('Inside',(0,0,h*.965),(w*.97,d*.976,.0081),'201c19',o)
        for s in (-1,1):
            box('Flap',(s*(.56*w),0,h+.058),(.0055,d,.142),m,o,.0026,(0,14*s,0))
            box('Flap',(0,s*(d*.539),h+.041),(w,.006,.108),m,o,.002,(-s*32,0,0))
    else:
        box('Tape',(0,0,h*.96),(.047,d-.002,.004),tape,o,.001)
        box('Tape ends',(0,-d/2-.001,h*.861),(.046,.002,h*.197),tape,o)
    ink='33261d'
    for i in range(18):
        box('Bar code',(-w*.23+.00297*i,-d/2-.001,h*.279),(.0011+.001*(i%2),.0013,.0225),ink,o)
    for j in [-1,1]:
        x=w*.232+j*.017
        tube('Up arrow',(x,-d/2-.001,h*.286),(x,-d/2-.001,h*.286+.028),.00139,ink,o,n=6)
        for s in [-1,1]:tube('Point',(x,-d/2-.001,h*.286+.028),(x+.006*s,-d/2-.001,h*.286+.021),.00133,ink,o,n=5)
    return o
def shelter():
    m=mat('Steel panels','222c2f',.426,.239,grain=.423,scale=7,bump=.0009)
    e=mat('Door rail','646970',.386,.523,grain=.429,scale=35)
    slab=mat('Steel deck','898b84',.627,.17,grain=.779,scale=41,bump=.00371)
    box('Locker floor',(0,-.214,-.018),(1.476,1.551,.036),slab,bev=.008)
    box('Rear',(0,.465,.753),(1.468,.021,1.534),m)
    box('Ceiling',(0,-.081,1.416),(1.328,1.149,.028),m)
    for j in [-1,1]:
        box('Jamb',(j*.396,-.659,.747),(.033,.12,1.474),e,bev=.005)
        box('Side wall',(j*.668,-.061,.754),(.036,1.38,1.564),m)
        for h in (.154,.417):box('Rib',(h*j,.454,.714),(.015,.024,1.415),e,bev=.004)
    for k in range(4):
        box('Rail',(0,-.601-.016*k,.008),(.891,.013,.015),e,bev=.0029)
    for j in range(3):
        crate((-.27+j*.291,.307,.0),(.291,.243,.332),0,False,2)
        crate((-.27+j*.291,.321,.324),(.304,.228,.324),.41,False,j)
    for x,y,z,ang,op,w,d,h in [
        (-.497,-.428,0,2,1,.321,.271,.224),(-.461,.059,0,-6,0,.297,.376,.31),
        (-.512,.079,.306,3,0,.291,.384,.216),(-.466,.018,.521,-11,1,.251,.288,.194),
        (-.427,.047,.719,4,1,.277,.31,.217),(.486,-.213,0,4,0,.321,.301,.299),
        (.472,-.17,.294,-4,1,.281,.323,.318),(.461,.166,0,-1,0,.311,.279,.314),
        (.468,.155,.305,6,0,.321,.276,.342)]:
        crate((x,y,z),(w,d,h),ang,op,int(x*5+y*2+z*6)%4)
    r=random.Random(58)
    cloth=texcloth('Folded canvas','848683',.519,19)
    for k in range(6):
        q=empty('Folded sheet',(.297,.235,.692+.036*k),rot=(1,-5+1.5*k,6.91*cos(k)))
        def wr(i,a,v):
            return (.216*copysign(abs(cos(a))**.294,cos(a)),.116*copysign(abs(sin(a))**.393,sin(a)),v.z+.0113*sin(9*a+3*k)+.00641*sin(16*a+.92*i)+.00256*cos(38*a+5.7*k))
        lathe('Tarp',[(-.027,.173),(-.016,.211),(.018,.213),(.022,.189)],cloth,q,n=61,soft=1,fn=wr)
        line('Edge',[(-.177+.022*j,-.119+.004*sin(j*.813),.006*sin(j*.79+k)) for j in range(16)],.0035,'354043',q)
