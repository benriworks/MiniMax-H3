"""The last ordinary day. A dolly, a pedestrian flow, a glance and a slipping strap."""
from arcade import *
from close_roof import nape
from resolve import complexion,waterline
from echo import brow_lashes

def neighbours():
    # Each row occupies its own lane. Back-to-camera shoppers pass from one
    # pool of skylight to the next, those facing the lens approach the stalls.
    traffic=[
        (-.806,1.758,180,.854,'m','202632',1.064),
        (-.348,2.778,180,.862,'f','434145',.968),
        (.286,6.44,0,.854,'m','323c46',1.052),
        (-.831,6.35,180,.814,'m','242735',1.065),
        (-.331,7.82,180,.948,'m','344045',1.113),
        (.257,8.82,0,.912,'f','b6b5a9',.939),
        (-.936,9.59,180,.834,'f','412f2b',.957),
        (-.33,11.35,180,.985,'f','383744',.982),
        (.28,11.33,0,.843,'m','1c1e21',1.029),
        (.863,10.782,0,.717,'f','665251',.934),
        (-.874,12.95,180,.799,'m','4b535d',1.016),
        (.888,13.03,0,.724,'m','504339',1.044),
        (-.367,14.037,180,.815,'m','292f3a',1.056),
        (.275,15.03,0,.907,'m','4e4b42',1.069),
        (-.87,16.27,180,.915,'f','918680',.983),
        (-.273,16.82,180,.828,'f','a7b2b1',.967),
        (.854,16.925,0,.899,'f','877363',.973),
        (.316,18.203,0,.869,'m','856550',1.077),
        (.874,19.153,0,.918,'m','887371',1.089),
        (-.93,20.811,180,.869,'m','434142',1.059),
        (-.264,20.924,180,.843,'m','242634',1.067),
        (.212,21.047,0,.764,'f','c4baac',.949),
        (.327,23.736,0,.975,'m','425159',1.071),
        (.873,22.592,0,.873,'f','23252c',1.01),
        (-.73,24.76,180,.923,'m','332f30',1.056)]
    for i,(x,y,yaw,speed,g,c,sz) in enumerate(traffic):
        cloth=texcloth('Winter wear '+c,c,.64,71)
        a=Walker(i+41,gender=g,coat=cloth,scale=sz,bag=i in (5,7,13,16,23))
        a.torso.scale.x=1.053
        a.face.scale=(1.083,)*3
        if i in (0,2,3,5,8,12):
            lathe('Collar',[(.438,.143,.129),(.499,.121,.116),(.539,.113,.099),(.57,.109,.096),(.58,.09,.082)],cloth,a.body,soft=1)
        if i in (0,3,4,7):
            b=empty('Crossbody messenger bag',(-.193,.169,-.022),a.body,(5,13,-17))
            m=texcloth('Soft leather','202f3e' if i==0 else '2a2428',.743,72)
            box('Satchel',(0,0,0),(.298,.113,.305),m,b,.053)
            box('Flap',(0,.057,.03),(.292,.035,.178),m,b,.021)
            line('Belt',[(-.27,.162,.116),(-.214,.104,.24),(-.152,-.015,.498),(-.12,-.09,.453),(-.19,-.153,.159),(-.263,.094,.095)],.019,m,a.body)
        if i==0:
            for k in a.shoes.values():
                loafer=k.root.children[0];loafer.data.materials[1]=asmat('868b8f')
        walk(a,x,y,yaw,.136+i*.43,speed,step=3 if i<6 else 5,seed=i+44)
    for i,(x,y,yaw,c,g) in enumerate([(1.15,3.612,72,'393838','m'),(.732,4.189,89,'29323a','f'),
           (1.23,6.124,96,'ab9874','f'),(1.182,.066,118,'2c3636','m'),
           (-1.329,5.39,-107,'cfcbc3','f'),(-1.331,-.461,-91,'40464a','m'),
           (-1.39,8.868,-97,'453a35','m'),(1.23,27.572,74,'614045','f')]):
        m=texcloth('Customer '+c,c,.66,81)
        a=Walker(109+i,gender=g,bag=i in (0,2),coat=m,scale=[1.047,.973,.981,1.009,.931,1.032,1.075,.93][i])
        if i in (1,4):
            lower=texcloth('Wool skirt '+str(i),'9a8570' if i==4 else '292822',.59,66)
            lathe('Pleats',[(-.601,.238,.287,-.058),(-.588,.253,.296,-.069),(-.299,.232,.262,-.067),(-.124,.205,.218,-.046),(.045,.174,.156)],lower,a.body,soft=1,
                 fn=lambda i,t,p:p+V((.008*cos(13*t)*cos(t),.009*cos(13*t)*sin(t),.008*sin(3*t))))
        if i==4:
            for k in (-1,1):
                trouser=a.rig.objects['leg',k]
                for vertex in trouser.data.vertices:
                    z=vertex.co.z
                    factor=.041+.79*ease(z,.491,.571)
                    vertex.co.x*=factor;vertex.co.y*=factor
                trouser.material_slots[0].material=texcloth('Stockings','654736',.612,73)
            walk(a,-1.314,5.176,0,.726,1.194,seed=i,stride=.739)
        else:idle(a,(x,y,0),yaw,seed=i)
    # Behind the service counter.
    for i,y in enumerate([-4.173,.201,4.55,8.639,12.347,16.922]):
        s=(-1)**i
        idle(Walker(130+i,gender='f' if i in (0,1,3) else 'm'),(s*2.587,y,0),-90*s,i)

def tread(ph,stride,sole,s):
    u=(ph+(.5 if s<0 else 0))%1
    # The heel arrives first, then a metatarsal pivot and toe-off. Translate
    # the ankle horizontally by the projection around the pivot, too.
    ang=path(u,(0,-14),(.078,0),(.354,0),(.47,8),(.555,26),(.61,49),(.675,54),(.764,31),(.823,8),(.937,-19),(1,-14))
    pitch=R(ang);yaw=s*5.16
    y0=-.268*stride
    def roll(theta):
        pivot=.049 if theta<0 else -.158
        return pivot*(1-cos(theta))-.0815*sin(theta)
    w=.591
    z=0.;x=s*.049
    if u<w:y=y0+stride*u+roll(pitch)
    else:
        y,z,splay=path(u,(w,(y0+stride*w+roll(R(41.4)),0,0)),
                    (.656,(.303*stride,.052,.012)),(.742,(.149*stride,.057,.016)),
                    (.84,(-.089*stride,.021,.01)),(.925,(y0-.022,.026,.006)),(1,(y0+roll(R(-14)),0,0)))
        x+=s*splay
    q=Q((ang,0,yaw))
    high=-np.min(sole@np.array(q.to_matrix()[2]))+.00084
    return (x,y,high+z),q,(s*.103,-1,0)

class Sling(Satchel):
    def __init__(self,a):
        super().__init__(a)
        m=texcloth('Navy • stitched panel','13283f',.528,63)
        edge=texcloth('Piping • satchel','1d334c',.513,152)
        self.root.scale=(.944,1.03,.993)
        box('End pouch',(0,-.19,-.015),(.173,.083,.165),m,self.root,.036)
        for s in [-1,1]:
            line('End piping',[(s*.073,-.19,-.073),(s*.075,-.229,.012),(s*.062,-.222,.061),(s*.048,-.195,.088)],
                 .0061,edge,self.root)
            box('Zip pull',(.01*s,-.235,.023),(.01,.007,.042),'444954',self.root,.003,(0,14*s,0))
        # A smooth strap cross-section. Its middle passes through the first web
        # space while the hand slides towards the shoulder.
        for s,ps in self.straps:
            ps[0].id_data.bevel_depth=.018
    def lift(self,f,ph,m):
        t=timeat(f)
        q=sin(ph*pi2+.217);v=cos(ph*pi2-.518)
        pull=path(f,(1,0),(32,.037),(41,.14),(50,.714),(58,.987),(63,1.),(69,.936),(76,.637),(90,.208),(98,.118),(120,.148))
        inertia=path(f,(1,0),(40,.048),(54,1),(62,.919),(71,.79),(81,.479),(95,.181),(120,.176))
        p=V((- .239-.007*v-.004*inertia,-.061+.023*q+.047*inertia,.064+.036*inertia+.009*cos(ph*2*pi2)))
        rot=Q((21+q*5-2.8*inertia,7+3*v,-23+v*4))
        put(self.root,f,p,rot)
        hand=V(path(pull,(0,(-.093,-.179,.394)),(.37,(-.113,-.149,.44)),(.73,(-.131,-.112,.482)),(1,(-.141,-.024,.524))))
        hand.x+=.006*sin(ph*pi2+.741);hand.z+=.004*q
        for s,ps in self.straps:
            grip=hand if s==-1 else V((-.199,.155,.363))
            c=p+rot@V((0,s*.171,.151))
            first=V((-.142,.027,.517))
            nxt=V(mix((-.149,-.089,.477),(-.158,.011,.528),pull)) if s<0 else V((-.162,.106,.482))
            center=V(mix(grip,c,.488))+V((-.032 if s<0 else -.014,.057 if s<0 else .008,.009))
            for point,co in zip(ps,[first,nxt,grip,center,c,c+rot@V((0,.011*s,-.042))]):
                point.co=co;key(point,f,'co')
        palm=fingers_along((.604-.521*pull,.233+.647*pull,.794-.283*pull),(-.394-.69*pull,-1.+.648*pull,.194+.649*pull))
        wrist=hand-palm@V((-.002,-.076,-.023))
        pole=(-.218-.125*pull,-.564-.382*pull,-1.027+.714*pull)
        m['arms'][-1]=(m['hip']+m['torso']@wrist,m['torso']@palm,[.79,.816,.845,.827,.805],.029,pole)
        return pull


def crowded():
    sky('9ab6c8',.361)
    with group('Commercial arcade | before'):
        arcade()
    with group('Customers and neighbours'):neighbours()
    with group('凪 | 3日前'):
        a=Actor(wind=.339,mud=False)
        a.face.scale=(1.017,)*3
        nape(a);complexion(a);waterline(a);brow_lashes(a)
        bag=Sling(a)
        for u in a.hands.values():u.root.scale=(.849,)*3
    soles={int(k):v*.001 for k,v in np.load(SOURCE/'soles.npz').items()}
    track=jget(SOURCE/'acting-13.json')
    for o in a.body.children:
        if o.name.startswith('Neck'):
            m=mat('Shade • neck','a48670',.78,grain=.108,scale=88,bump=.00027)
            o.material_slots[0].material=m
    cam=camera((0,-4.27,1.47),(0,0,1),35.1,fstop=3.567)
    keylight=area('Eye light',(-1.879,-2.907,3.61),(0,0,1.16),'f4f2eb',134,2.7)
    edge=area('Shop light',(1.89,1.567,2.91),(0,0,1.26),'ffce98',95,1.7)
    fr=[-4.8,16.61,36.89,56.4,75.43,92.54,109.09,125.14]
    def phase(f):return .5+.5*np.interp(f,fr,np.arange(len(fr)))
    for f in Set.frames(1):
        rx,ry,rz,u,d,h,gx,gy,gap,ap=track['keys'][f-1]
        t=timeat(f);stride=1.103;ph=phase(f)
        y=-stride*(ph-phase(1))
        turn=sat((rz+1.)/57.)
        m=gait(ph,False,stride,.66)
        m['hip'].z=.859-.014*cos(2*(ph-.054)*pi2)
        m['hip'].x=.012*sin(pi2*(ph-.016))
        m['feet']={s:tread(ph,stride,soles[s],s) for s in [-1,1]}
        lean=2.172+2.46*turn+1.15*cos(ph*pi2*2-.424)
        twist=4.7*turn+3.78*cos(ph*pi2+.578)
        m['torso']=Q((lean,-.824+1.16*cos(ph*pi2),twist))
        pull=bag.lift(f,ph,m)
        shoulder=m['hip']+m['torso']@V((.175,0,.431))
        low=V(( .047+.009*sin(ph*pi2),-.042+.058*cos(ph*pi2+.12),-.501))
        m['arms'][1]=(shoulder+low,fingers_along((.007,.025+.071*cos(ph*pi2),-1),(.631,-.673,.01)),[.43,.29,.335,.384,.358],.057,(.18,1,-.32))
        basis=Q((-6.498,0,0))
        blink=ease(ap,7.045,5.189)*(.738 if 25<f<78 else 1)
        a.pose(f,(0,y,0),neck=(.001,-.033,.62),
            head=m['torso'].inverted()@basis@Q((rx,ry,rz)),
            look=(gx,gy),blink=blink,jaw=sat((gap-.74)/17.2),brow=.102+turn*.145,**m)
        depth=path(f,(1,4.028),(26,3.999),(60,4.052),(85,3.974),(120,3.836))
        rel=V((u,d,h))*(depth/d)
        c=a.wp((0,0,0))-basis@rel
        shoot(cam,f,c,c+basis@V((0,1,0)),track['fov'],a.wp())
        put(keylight,f,(-1.879,y-2.907,3.61));put(edge,f,(1.89,y+1.567,2.91))
    a.report()
    mark('Look to the stall',.92);mark('Pull the strap',1.829)
    aerial('8c959e',18,74,.321)
    Set.scene.view_settings.exposure=-.361
