"""C16. Camera calibrated to the steel, four static contact patches, then the climb."""
from arcade_walk import *
from fog_material import advection
from gutter import patina

class Iron:
    def __init__(self):
        self.cam=jget(SOURCE/'stairs.json')
        self.actor=jget(SOURCE/'climb.json')
        self.x=self.actor['offset']
        self.h=self.cam['rise'];self.t=self.cam['going'];self.w=self.cam['width']
        self.u=self.x-self.w*.5
        self.z=self.h*14;self.d=self.t*13
        self.steel=patina('Zinc and oxide',['1d1412','7a8083','8a9190','b1babc'],.49,68.,.38,.00089)
        self.grit=patina('Diamond plate',['1c1d21','3c4140','6d7578','919a96'],.495,98.7,.52,.00141)
        self.cap=masonry('Seam • steel','62676a',.427,.592,.663,213,.0012)
    def rail(self,y):
        return self.h*(y/self.t+.5)+self.cam['rail']+.0575
    def flight(self,j):
        # One upright per half-tread, nose folds and return, double stringer.
        x=self.x-j*(self.w+.054)
        t=self.t if j==0 else .274
        b=Batch('Steel • stair '+str(j+1))
        detail=Batch('Checker plate '+str(j+1))
        y0=j*self.d;z0=j*self.z;sg=1-2*j
        N=14 if j==0 else 9
        VZ=self.h/t
        H=self.h*N
        WL=self.w
        L=N*t
        start=y0-sg*t*.5;end=y0+sg*(N-.5)*t
        for k in range(N):
            y=y0+sg*k*t;z=z0+(k+1)*self.h
            b.b((x,y,z-.014),(WL-.014,t-.001,.023),self.grit)
            b.b((x,y-sg*(t/2-.0236),z-.0113),(WL-.028,.043,.021),self.steel)
            b.b((x,y-sg*(t/2-.0051),z-.032),(WL-.022,.012,.057),self.steel)
            for b1 in [-1,1]:
                b.b((x+b1*(WL*.5-.028),y,z-.055),(.034,t*.854,.079),self.grit)
            if j==0:
                for i in range(25):
                    for m in range(7):
                        s=1-2*((i+m)%2)
                        detail.b((x-.384+.032*i,y+(m-3)*.032,z-.0022),(.034,.0055,.0043),self.cap,(0,0,s*43))
                for i in range(38):
                    detail.b((x-.388+.021*i,y-t*.5+.019,z-.001),(.006,.026,.0018),self.cap,(0,0,28))
        theta=sg*degrees(atan(VZ));length=hypot(L,H)
        for s in [-1,1]:
            u=x+s*.5*WL
            b.b((u,(start+end)*.5,z0+H*.5+.032),(.041,length+.123,.131),self.steel,(theta,0,0))
            b.b((u,(start+end)*.5,z0+H*.5+.104),(.052,length+.087,.014),self.cap,(theta,0,0))
            for k in range(N):
                y=y0+sg*k*t;z=z0+(k+.5)*self.h
                for i in [-1,1]:
                    v=y+.037*i
                    b.pipe((u-.025,v,z+.024+sg*VZ*.037*i),(u+.025,v,z+.024+sg*VZ*.037*i),.012,self.cap,8)
            if j==0 and s==1:continue
            top=self.cam['rail']+.0575
            b.b((u,(start+end)*.5,z0+H*.5+top),(.041,length+.052,.053),self.steel,(theta,0,0))
            for k in range(2*N+1):
                y=start+sg*k*.5*t;z=z0+k*.5*self.h
                a=.038 if k%8==0 or k==2*N else .017
                b.b((u,y,z+(top+.019)*.5),(a,a+.003,top+.001),self.steel)
        if j==1:
            b.pipe((x+WL*.5,start,z0+top),(x+WL*.5+.048,start,z0+top),.022,self.steel,12)
        b.done(.0023)
        if j==0:detail.done()
        self.deck(j,end,z0+H,sg)
    def deck(self,j,end,z,sg):
        b=Batch('Landing '+str(j+1))
        cx=self.u-.027
        span=self.w*2+.054
        steel=self.steel
        y=end+sg*.565
        for k in range(28):
            b.b((cx,y+(k-13.5)*.04,z-.0226),(span-.016,.012,.026 if j else .045),self.grit)
        for k in range(-11,12):
            b.b((cx+k*.077,y,z-.035),(.014,1.124,.035 if j else .065),self.grit)
        for s in (-1,1):
            v=y+.565*s;u=cx+s*(span/2+.009)
            b.b((cx,v,z-.081),(span+.054,.04,.159),steel)
            b.b((u,y,z-.068),(.053,1.163,.129),steel)
            if not j:b.pipe((cx-span*.5,v,z-.098),(1.088,v,z-1.299),.037,steel)
            if s==sg:
                b.b((cx,v,z+.943),(span+.026,.041,.057),steel)
                for k in range(-7,8):
                    b.b((cx+k*.128,v,z+.455),(.021,.021,.962),steel)
            if s<0:
                for k in range(-4,5):
                    b.b((u,y+k*.14,z+.461),(.026,.026,.924),steel)
                b.b((u,y,z+.945),(.043,1.16,.054),steel)
        b.done(.002)

def texture(iron):
    r=random.Random(1472)
    b=Batch('Soot • pipes and wires')
    cap=iron.grit
    # Damp expansion joints, blistered aluminium conduit and casting holes.
    for j in range(7):
        z=j*1.232
        b.b((1.064,3.07,z),(.012,12.638,.004),'252527')
        for y in (-.28,.133,3.528,3.935,5.903):
            for dz in (.251,.972):
                b.pipe((1.057,y,z+dz),(1.066,y,z+dz),.013,'242322',10)
    for y in (-.479,3.735,5.878):
        b.b((1.066,y,3.24),(.008,.006,7.772),'242424')
    b.pipe((1.03,3.872,3.92),(1.03,-2.938,3.92),.0158,cap)
    for y in (-1.1,-.639,.793,1.576,2.917,3.623):
        b.pipe((1.066,y,3.92),(1.024,y,3.92),.026,iron.steel)
    line('Conduit return',[(1.029,3.786,3.92),(1.029,3.917,3.885),(1.028,3.945,3.786),(1.025,3.958,2.398)],.016,cap)
    m=mat('Baked street lamp','fffedf',glow=24.)
    for k in range(5):
        y=2.31+3.486*k
        b.pipe((-1.78,y,2.46),(-1.412,y,2.46),.038,cap)
        b.b((-1.397,y,2.423),(.208,.196,.067),cap)
        ball('Globe',(-1.397,y,2.374),(.065,.065,.089),m)
        point('Wall lamp',(-1.394,y,2.32),'f5ffd4',6.93,.094)
    for k in range(390):
        x=r.uniform(-1.732,1.035);y=r.uniform(-1.41,5.32)
        size=r.uniform(.002,.0135)
        b.b((x,y,-.0008),(size,size*.835,.004),r.choice(['252423','393a37','666861','121211']),(0,0,50*k))
    b.done(.00064)
    # A last pool of daylight seen between the stairs and an alley wall.
    wall=aged('Red brick','826358','39231e',(.3,.37,.23),scale=12.3)
    box('Back of the factory',(-.061,17.16,5.061),(3.8,.306,10.122),wall)
    b=Batch('Distant windows')
    for z in [1.06,3.796,6.206,8.613]:
        for x in [0.,-1.456,1.443]:
            b.b((x,16.98,z),(.949,.096,1.542),'4a4746')
            b.b((x,16.912,z),(.803,.071,1.407),r.choice(glass()))
            b.b((x,16.827,z),(.033,.059,1.394),'474747')
    b.done()
    area('Backlight',(-1.34,8.621,4.68),(-1.449,2.19,.57),'e1edf6',111,2.033)
    area('Street in the distance',(-.984,13.621,8.43),(-.32,17.13,3.824),'fbead1',548,2.862)


def fumes():
    a=advection('sm02',(0,0,0),17.486,.854,place=(.204,-2.347,-.043),shape=(6.382,5.19,6.78),spin=45.25)
    for f in Set.frames(4):
        t=timeat(f)
        put(a,f,(.328-.034*t,-2.839-.034*t,-.052+.042*sin(2.46*t)),(0,0,43.27+.995*t))
    m=vapor_material('Gas beneath the staircase','dce8a4',3.817,.458,4.528,.431,(.28,-.237,.236))
    high=vapor_material('Drifting','e6eab4',2.582,.479,3.129,.459,(-.197,-.236,.286))
    for i,(x,y,z,dx,dy,dz) in enumerate([(.34,-.843,.076,1.788,1.517,.692),(-1.318,.356,.36,2.038,1.877,1.105),
            (-.718,1.488,.334,2.577,1.915,1.223),(1.059,1.607,.113,2.087,3.195,1.187),(.898,3.651,.339,2.74,3.695,1.871)]):
        o=plume('Gas • floor',(x,y,z),(dx,dy,dz),m if i in [0,1,3] else high)
        for f in Set.frames(6):
            t=timeat(f)
            u=ease(t,0,4.86)
            put(o,f,(x+.067*t*cos(.461*t+i),y-.217*t,z+.023*t+.029*cos(4.03*t)),
                (0,0,11*i+8.991*u),V((dx,dy,dz))*(.974+u*.298))
    area('Raking light',(-1.557,2.58,1.732),(-.11,-.08,.189),'d1e3bf',28,1.579)

def on_strap(bag,f,ph,throw,spin,turn):
    bob=sin(pi2*ph)*throw
    swing=cos(ph*pi+.68)*throw
    p=V((-.248-.015*swing-.003*throw,.117+.142*throw+.037*swing,.082-.056*throw+.037*bob))
    p+=V((.108,.078,.03))*spin
    rot=Q((-31+9*swing+14*spin,-8+6*bob,-28-32*spin-26*throw+7*swing-17*turn))
    put(bag.root,f,p,rot)
    for s,ps in bag.straps:
        ring=p+rot@V((0,s*.173,.146))
        first=V((-.139,.012,.517))
        if s<0:
            nxt=V((-.156,-.081,.49))
            base=V((-.218,-.112,.398))
            mid=base.lerp(ring,.507)+V((-.021,.038,.01))
        else:
            nxt=V((-.151,.099,.485));base=V((-.155,.141,.392))
            mid=base.lerp(ring,.496)+V((-.011,.008,-.009))
        for pt,co in zip(ps,[first,nxt,base,mid,ring,ring+rot@V((0,s*.009,-.041))]):
            pt.co=co;key(pt,f,'co')

def animation(iron):
    a=Actor(wind=.206,hood=True,mud=False)
    a.scale=iron.actor['scale']
    a.root.scale=(a.scale,)*3
    a.hood.root.scale=(1.038,1.024,1.011)
    for o in a.hands.values():o.root.scale=(.898,)*3
    nape(a);complexion(a);brow_lashes(a)
    # Keep the throat within the hood in the over-the-shoulder pose.
    for o in a.body.children:
        if o.name.startswith('Neck'):
            o.scale.x=.883;o.scale.y=.626;o.location.y=.002
        if o.name.startswith('Kangaroo pocket') or o.name.startswith('Left piping'):o.location.y+=.024
    for o in a.torso.data.polygons:o.material_index=0
    for o in list(bpy.data.objects):
        if o.name.startswith('Turned-up hem'):
            for v0 in o.data.vertices:v0.co.z-=.046
        if o.name.startswith('Ankle') and o.type=='MESH':
            for v0 in o.data.vertices:v0.co.z-=.049*ease(v0.co.z,.794,.688)
            o.material_slots[0].material=mat('Cool ankle','c29e87',.81,glow=.127)
    a.hood.root.scale.x=1.107
    bag=Sling(a)
    cam=camera((0,-2.81,1.319),(.013,1,1.34),61,fstop=6.736)
    shaft=degrees(atan(iron.h/iron.t))
    for f in Set.frames(1):
        x,y,z,yaw,ph,w,st,*legs=iron.actor['keys'][f-1]
        pos=V((x,y,z));rot=Q((0,0,yaw))
        def actor(v):return rot.inverted()@(V(v)-pos)/a.scale
        turn=ease(f,85,98)*ease(f,113,102)
        spin=ease(f,18.5,10.6)
        glance=ease(f,15.51,9.3)
        stride=ease(f,12.,24.)
        release=ease(f,86.2,93.52)
        tuck=ease(f,17.1,29.56)
        v=cos(pi*(ph-.244));q=sin(pi*ph)
        body=Q((17.4+6.68*stride-7.4*spin-9.16*turn+2.*cos(pi2*ph)*stride,
            4.73*v*stride-4.07*spin+7.16*turn,57.5*spin+7.12*v*stride+17.173*turn))
        head=Q((-6.5+19.62*glance+1.49*q*stride,-2.8+3.71*glance-2.14*v*stride,
              82.81*glance+11.461*turn-4.7*v*stride))
        feet={}
        for i,s in enumerate([-1,1]):
            p=legs[i*6:(i+1)*6]
            feet[s]=(actor(p[:3]),rot.inverted()@Q(p[3:]),(s*(.138+.126*turn)-.432*st,-1,-.184))
        # Cover mouth, then use the free arm for balance.
        fix=body@head
        qr=fix@fingers_along((1,.15,.29),(-.231,-1.,.047))
        neck=V((.003*spin,-.021,.621+.027*spin))
        mouth=body@neck+fix@V((-.001,-.122,-.044))
        wr=mouth-qr@V((.003,-.078,-.017))
        right=V((-.27+.021*q,-.251+.28*v,.234-.104*v))
        arms={-1:(wr.lerp(right,tuck),interp(qr,relaxed(-1),tuck),.191+.536*tuck,.019,(-.677,-.215+.998*tuck,-.845))}
        # The rail under the palm is fixed in the world. Animate along its tangent.
        gy=min(iron.d+iron.t*.43,y+.247+.095*q*stride+.031*spin)
        rail=V((iron.u,gy,iron.rail(gy)))
        rotX=Q((shaft,0,0))
        glove=rotX@Q((0,0,-90))
        grip=actor(rail+rotX@V((.06099,0,.0466+.171*ease(f,83.5,87.4))))
        wrist=V((.176+.014*turn,-.247-.172*v,.224+.143*v))
        wrist=wrist.lerp(V((.153,-.31,.498)),ease(f,88.,94.7)*ease(f,112.,107.))
        arms[1]=(grip.lerp(wrist,release),interp(rot.inverted()@glove,relaxed(1),release),
            [.637,.632,.585,.4958,.487],.065,(-.526+.487*release+.29*spin,1.-.71*release,-.874+.244*release))
        on_strap(bag,f,ph,stride,spin,turn)
        put(a.hood.root,f,neck-V((0,0,.005)),interp(head,(0,-1,78.*glance),.173))
        a.pose(f,pos,rot,hip=(0,0,0),torso=body,head=head,neck=neck,feet=feet,arms=arms,hood=0,
               jaw=.188,brow=.761-.169*stride,blink=blinkat(timeat(f),.436,2.78,3.92),look=(-.054*glance,-.068*glance))
        cx,cy,cz,rx,ry,rz,d=iron.cam['keys'][f-1]
        eye=V((cx,cy,cz))
        put(cam,f,eye,Q((rx,ry,rz))@Q((90,0,0)))
        cam.data.lens=d*.05
        cam.data.dof.focus_distance=(a.wp()-eye).length
        key(cam.data,f,'lens');key(cam.data.dof,f,'focus_distance')
    a.report()

def climb():
    i=Iron()
    with group('The two flights'):
        texture(i)
        i.flight(0);i.flight(1)
    with group('Smoke'):fumes()
    with group('Her escape'):
        animation(i)
        area('Gap between buildings',(-1.196,-1.382,3.012),(.426,.73,1.167),'edf6ff',73,2.424)
    mark('Looking down',0.045);mark('Off the mark',.54);mark('On the landing',3.717)
    aerial('bfc4c5',4.672,24.86,.471)
    Set.scene.view_settings.exposure=-.283
