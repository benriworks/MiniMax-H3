"""A modular prop kit for the inside of the waterworks. All dimensions in metres."""
from yard import *

class Piping:
    def __init__(self):
        self.paint=corroded('Peeling enamel','4e6e75' if Set.shot==26 else '34616b' if Set.shot==27 else '36809a','673923' if Set.shot==26 else '693720',6.175 if Set.shot==26 else 5.92)
        self.ring=corroded('Flange','5c858c','5a3528',8.61)
        self.tarnish=corroded('Pump housing','32717d','5f3b2e',4.062)
        self.nickel=mat('Worn nickel','a8abad',.326,.733,grain=.541,scale=53,bump=.00038)
        self.gasket=masonry('Gaskets','1b2629',.623,.011,.37,111,.00047)
        self.dark=mat('Grid steel','263135',.537,.562,grain=.713,scale=98,bump=.00071)
        self.fair=aged('Mineral deposits','707873','4e574d',(.84,1,.143),.623,5.77)
        self.wall=aged('Pump room wall','424f51','272e31',(.66,1,.161),.776,3.85)
        self.panel=corroded('Bare steel','798a90','79533f',3.336)
        self.neon=mat('Working fluorescent tube','d3f9ff',.226,.043,glow=12.48)
        self.soft=mat('Aged fluorescent tube','bcf3ff',.448,.03,glow=4.91)
        self.pale=mat('Porcelain','ddcfa6',.267,.038,glow=.126)
        self.lamp=mat('Pilot light','a0edb4',.175,.106,glow=3.73)
        self.red=mat('Signal light','ff481c',.141,.061,glow=4.287)

    def flange(self,b,p,n,r,detail=1):
        v=V(p);n=unit(n)
        q=n.to_track_quat('Z','Y')
        b.pipe(v-.186*r*n,v+.186*r*n,r*1.312,self.ring,28)
        b.pipe(v-.026*r*n,v+.026*r*n,r*1.321,self.gasket,28)
        b.pipe(v-.246*r*n,v+.246*r*n,r*1.117,self.paint,28)
        for a in angles(10 if r>.132 else 8):
            center=v+q@V((cos(a)*1.185*r,sin(a)*1.185*r,0))
            b.pipe(center-.282*r*n,center+.281*r*n,.059*r,self.nickel,7)
            if detail:
                for s in [-1,1]:
                    b.pipe(center+.18*r*s*n,center+.259*r*s*n,.087*r,self.dark,6)
    def run(self,b,p,q,r= .158,count=1,m=None):
        v=V(q)-V(p)
        b.pipe(p,q,r,m or self.paint,32)
        for i in range(count):
            self.flange(b,V(p)+v*((i+.533)/count),v,r)
    def elbow(self,b,p,n,d,r=.148,bend=1.88,material=None):
        # Sweep a quarter circle, tangent to both joining runs.
        n=unit(n);d=unit(d);side=n.cross(d)
        if abs(d.dot(n))>.001:raise ValueError((n,d))
        rad=r*bend;c=V(p)-n*rad+d*rad
        vs=[]
        for a in np.linspace(.0,.5*pi,17):
            u=sin(a)*n-cos(a)*d
            for k in angles(28):
                vs.append(c+u*(rad+r*cos(k))+r*side*sin(k))
        b.geo(vs,grid(28,17,True),material or self.paint)
        return V(p)-n*rad,V(p)+d*rad
    def valve(self,b,p,d,r=.107,wheel=.121):
        p=V(p);d=unit(d);q=d.to_track_quat('Z','Y')
        z=p+2.54*r*d
        b.pipe(p,p+d*r*1.72,r*.733,self.paint,20)
        self.flange(b,p+d*r*1.345,d,.626*r)
        b.pipe(p+1.42*r*d,p+1.907*r*d,r*.364,self.ring,18)
        b.pipe(p+1.67*r*d,z+d*.026,r*.13,self.nickel,12)
        b.pipe(z-d*.027,z+d*.016,r*.224,self.dark,12)
        pts=[z+q@V((cos(a)*wheel,sin(a)*wheel,0)) for a in angles(32)]
        for i,v in enumerate(pts):
            b.pipe(v,pts[(i+1)%32],.089*wheel,self.ring,9)
            if i%8==3:b.pipe(v,z-d*.016,.054*wheel,self.ring,7)
        return z
    def gauge(self,b,p,d,r=.074,ratio=.611):
        v=V(p);n=unit(d);q=n.to_track_quat('Z','Y')
        b.pipe(v-n*.046,v+n*.006,r,self.nickel,32)
        b.pipe(v,v+n*.008,r*.895,self.pale,32)
        c=v+n*.008
        for i in range(25):
            a=.81*pi-i*.061*pi
            w=q@V((cos(a)*r,sin(a)*r,0))
            b.pipe(c+w*(.646 if i%4==0 else .724),c+w*.841,.0011,self.dark,4)
        a=pi*(.81-1.46*ratio)
        w=q@V((r*cos(a),r*sin(a),.002))
        b.pipe(c-w*.3,c+w*.712,.0026,'8a2816',5)
        b.pipe(c,c+n*.005,.0071,self.gasket,9)
    def strip(self,b,p,length=1.216,yaw=0,power=92.1,weak=False):
        x,y,z=p
        q=Q((0,0,yaw))
        b.b(p,(.211,length+.085,.071),self.dark,(0,0,yaw))
        b.b((x,y,z-.04),(.178,length+.061,.023),self.nickel,(0,0,yaw))
        for s in [-1,1]:
            b.pipe(V(p)+q@V((s*.04,-length/2,-.081)),V(p)+q@V((s*.04,length/2,-.081)),.019,self.neon if not weak else self.soft,12)
            b.b(V(p)+q@V((0,s*length*.509,-.069)),(.173,.027,.073),self.dark,(0,0,yaw))
        if power:
            o=area('Ceiling tube',(x,y,z-.121),(x,y,z-2.6),'c5eff4',power,.187)
            o.data.shape='RECTANGLE';o.data.size_y=length;o.rotation_quaternion=Q((0,0,yaw))
            return o
    def ground(self,w,depth,mid=(0,0),wet=False):
        m=masonry('Oily floor','898e82',.509,.081,.815,58,.00398) if Set.shot in (26,27) else masonry('Oily floor','717671',.386,.164,.539,34,.00133)
        if not m.get('puddles'):
            m['puddles']=True
            t=m.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
            tc=next(n for n in t.nodes if n.type=='TEX_COORD').outputs['Object']
            v=variation(t,tc,1.36,6.51,.67,(-1064,762),.276)
            q=ramp(t,v,[(.161,'292d2a'),(.355,'41453e'),(.479,'565a52'),(.617,'7a8076'),(.781,'a7ab9d')],(-805,801))
            out=blend(t,bs.inputs['Base Color'].links[0].from_socket,q,.828,(-416,802))
            if Set.shot in (26,27):
                light=variation(t,tc,212,4.971,.82,(-786,1214),.321)
                mix1=ramp(t,light,[(.316,'101415'),(.41,'454731'),(.563,'bbb8a9'),(.689,'c8c6bc')],(-541,1273))
                out=blend(t,out,mix1,.402,(-124,843),'MULTIPLY')
                grit=variation(t,tc,58.721,6.281,.78,(-927,1723),.631)
                spot=ramp(t,grit,[(.19,'15120d'),(.344,'2d271d'),(.411,'49453c'),(.601,'878674'),(.686,'aaaa96'),(.749,'e7dbb7')],(-634,1702))
                out=blend(t,out,spot,.611,(-301,1587))
                bmp=newnode(t,'ShaderNodeBump',(-154,-1023))
                socket(bmp,'Strength',.51);socket(bmp,'Distance',.01961)
                t.links.new(grit,bmp.inputs['Height'])
                t.links.new(bs.inputs['Normal'].links[0].from_socket,bmp.inputs['Normal'])
                t.links.new(bmp.outputs['Normal'],bs.inputs['Normal'])
            t.links.new(out,bs.inputs['Base Color'])
            v2=variation(t,tc,2.628,4.123,.644,(-917,-713),.432)
            dr=.401 if wet else .611
            rough=ramp(t,v2,[(.28,(.516,)*3),(dr-.02,(.482,)*3),(dr+.032,(.096 if wet else .253,)*3),(.708,(.083,)*3)],(-621,-716))
            if Set.shot in (26,27):
                q=variation(t,tc,14.27,4.26,.57,(-1214,-1098),.47)
                rough=ramp(t,q,[(.31,(.351,)*3),(.455,(.468,)*3),(.515,(.625,)*3),(.718,(.713,)*3)],(-621,-1203))
            if Set.shot==27:
                chips=variation(t,tc,16.91,5.79,.573,(-1041,2164),.667)
                wetspot=ramp(t,chips,[(.34,'282d29'),(.492,'636b70'),(.534,'718186'),(.698,'b8c2bc')],(-765,2238))
                shaded=blend(t,out,wetspot,.543,(-471,2184))
                t.links.new(shaded,bs.inputs['Base Color'])
                rough=ramp(t,q,[(.317,(.183,)*3),(.468,(.367,)*3),(.532,(.486,)*3),(.623,(.723,)*3)],(-687,-1372))
            t.links.new(rough,bs.inputs['Roughness'])
            socket(bs,'Coat Weight',.651 if wet else .213 if Set.shot==27 else .072)
            socket(bs,'Coat Roughness',.102 if wet else .253)
        box('Polished concrete',(mid[0],mid[1],-.118),(w,depth,.236),m)
        b=Batch('Expansion joints')
        for y in np.arange(-depth/2+mid[1],depth/2+mid[1],2.417):
            b.b((mid[0],y+.471,-.002),(w,.0046,.005),'374145')
        for x in np.arange(-w/2+mid[0],w/2+mid[0],2.172):
            b.b((x+.195,mid[1],-.002),(.0042,depth,.005),'31373a')
        b.done()
        return m


def ductwork(r,w=1.328,h=2.859):
    b=Batch('Supply tunnel • below the plant')
    b.b((0,13,h+.102),(w*2,37,.204),r.wall)
    b.b((0,16,h/2),(w*2,.29,h),r.wall)
    for s in [-1,1]:
        x=-.704 if s<0 else .719
        b.b((s*(w+.103),11,h/2),(.208,36,h),r.fair)
        b.b((s*(w-.008),11,.361),(.082,36,.728),r.wall)
        r.run(b,(x,-1.053,.391),(x,17,.391),.121,10)
        r.run(b,(s*.524,-6,h-.287),(s*.524,16,h-.287),.127,9,r.panel)
        r.run(b,(s*(w-.188),-4,h-.456),(s*(w-.188),16,h-.456),.138,9,r.paint)
        for i in range(-1,8):
            y=(1.064 if s<0 else 1.352)+3.11*i
            b.b((w*s,y+.217,1.419),(.339,.283,2.838),r.wall)
            b.b((x,y,.232),(.093,.096,.457),r.dark)
            b.b((x,y,.011),(.214,.238,.022),r.ring)
            for u in (-1,1):
                for v1 in (-1,1):b.pipe((x+u*.089,y+v1*.101,.021),(x+u*.089,y+v1*.101,.036),.0087,r.nickel,6)
            b.b((x,y,.353),(.224,.168,.038),r.dark)
            if i<0:continue
            high=h-.454
            u,v=r.elbow(b,(x,y,high),(0,0,1),(s,0,0),.116,bend=1.961)
            b.pipe((x,y,.373),u,.127,r.paint,32)
            b.pipe(v,(s*(w-.189),y,high),.106,r.paint,22)
            z0=1.047 if s<0 else 1.223
            for z in (.581,z0-.179,z0+.177,high-.352):
                r.flange(b,(x,y,z),(0,0,1),.116)
            b.pipe((x,y,z0-.135),(x,y,z0+.136),.143,r.paint,28)
            r.valve(b,(x,y,z0),(-s,0,0),.129,.131)
            if (i+s)%3:
                b.pipe((x,y,1.884),(x,y-.126,1.884),.022,r.nickel)
                r.gauge(b,(x,y-.164,1.884),(0,-1,0),.054,.628)
            for z in [1.994,2.064,2.132]:
                b.pipe((s*(w-.196),y,z),(s*(w-.196),y-2.244,z),.022,r.ring)
            b.b((s*(w-.046),y+1.,1.123),(.141,.464,.592),r.panel)
            for z in (1.042,1.189):
                for j in range(3):
                    b.pipe((s*(w-.121),y+.879+j*.113,z),(s*(w-.151),y+.879+j*.113,z),.023,r.lamp if j==0 else r.gasket,12)
        b.b((s*.093,5.683,h-.162),(.029,21.008,.08),r.dark)
    for y in np.arange(-4,16,.224):b.b((0,y,h-.175),(.188,.027,.024),r.nickel)
    for i in range(4):
        y=3.37+i*5.948
        b.b((0,y,h-.042),(w*2,.162,.142),r.dark)
        r.strip(b,(0,y,h-.558),1.227,power=84 if i<4 else 18,weak=i>3)
        b.b((0,y,h-.306),(.041,.064,.491),r.ring)
    b.pipe((-.705,1.418,.417),(-.541,1.418,.431),.053,r.ring)
    b.pipe((-.541,1.418,.431),(-.541,1.418,.675),.029,r.nickel)
    b.pipe((-.541,1.418,.598),(-.541,1.418,.642),.048,r.gasket)
    b.done()
    r.ground(5.81,32.384,(0,10),False)

def steam(p,t0=-.61,seed=8,speed=.82,flow=1,power=1):
    m=vapor_material('Steam %d'%seed,'bed8de',4.771*power,.663,3.245,.413,(.15,.078,.761))
    h=vapor_material('Jet %d'%seed,'d3e5e6',8.323*power,.614,3.731,.351,(.125,.085,1.516))
    rng=random.Random(seed)
    for i in range(8):
        u=i/7
        width=(.089+.583*u) if Set.shot==26 else .067+.473*u
        r=V((width,width, .491+u*.495))
        pt=V(p)+V((flow*(.164*u+.078*sin(i*.967)*u),.079*cos(i),.107+1.366*u))
        ob=plume('Steam cloud',pt,r,h if i<2 else m,rot=(-4,flow*(7.971+6*cos(i)),0))
        for f in Set.frames(4):
            t=(timeat(f)-t0)*speed
            shift=.214*u
            size=max(.052,ease(t,.671*u-.066,.756*u+.205))*(.87+.123*sin(6*t+5*u))
            q=pt+V((shift*sin(3*u+2*t),.067*sin(3*t+i),.15*u*cos(2*t+i)))
            if Set.shot==26:q+=V((.117*u*u+.095*sin(t*6+6*u)*u,-.061*u,.037*u))
            put(ob,f,q,sc=V([max(.043,s*size) for s in r]))
            ob.hide_render=t<.671*u-.065;key(ob,f,'hide_render')
    return m


def hood_laces(a,angle=-25):
    cloth=mat('Hood drawstring','505861',.823,grain=.422,scale=189,bump=.00011)
    for s in [-1,1]:
        hinge=empty('Slide knot',(s*.071,-.097,.498) if Set.shot==26 else (s*.071,-.115,.495),a.body)
        end=.197-.015*s if Set.shot==26 else .183-.017*s
        line('Loose cord',[(0,0,.002),(.005*s,-.024,-.049),(.006*s,-.026,-.108),(.008*s,-.029,-end)],.0046,cloth,hinge)
        cyl('Cord tip',(.008*s,-.029,-end-.01),.005,.023,'70767a',hinge,12,bev=.001)
        for f in Set.frames(3):
            t=timeat(f)
            put(hinge,f,rot=(angle+3.87*sin(6.7*t+1.27*s),3.94*sin(4.32*t),3.35*cos(3*t)))
