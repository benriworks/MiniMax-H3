"""Small on-screen characters sharing the animated limbs of the principals.
Each actor remains addressable, including in overhead crowd scenes.
"""
from movement import *
from portrait import D,facefile

class Palm:
    def __init__(self,parent,s,m):
        self.root=o=empty('Wrist | secondary',parent=parent)
        ball('Palm',(0,-.048,0),(.039,.067,.023),m,o,n=10,k=7)
        for j in range(4):
            ball('Fingers',((j-1.5)*.016*s,-.110+abs(j-1.4)*.007,-.013),
                 (.0096,.047-.006*abs(j-1),.011),m,o,(27,0,j*1.1),n=8,k=6)
        ball('Thumb',(-.035*s,-.055,-.021),(.016,.039,.015),m,o,(32,0,-24*s),n=8,k=6)
    def pose(self,f,p,q,*args):put(self.root,f,p,q)
class Boot:
    def __init__(self,parent,s,m,white):
        self.root=o=empty('Shoes | secondary',parent=parent)
        sole='a2a099' if white else '13191e'
        rings=[(-.079,.043,.118,-.052),(-.075,.049,.125,-.054),(-.055,.049,.125,-.054),(-.05,.047,.119,-.054),
               (-.031,.048,.117,-.052),(-.021,.049,.114,-.050),(-.010,.044,.104,-.044),(.018,.045,.064,-.009),
               (.026,.045,.059,-.004),(.05,.039,.048),(.084,.034,.042)]
        o1=lathe('Loafer',rings,m,o,n=16,soft=1)
        o1.data.materials.append(asmat(sole))
        for p in o1.data.polygons[:16*2]:p.material_index=1

def extra_head(o,who,sk,feminine,hairtype):
    # Same face basis and projection as the close-up rig. With no blendshapes at this distance.
    src=D[who];pts=np.asarray(src['pts'])
    scale=.063/np.linalg.norm(pts[473]-pts[468])
    v=(pts-.5*(pts[473]+pts[468]))*scale
    v=np.stack([v[:,0],v[:,2]*.94-.074,-v[:,1]+.045],axis=-1)
    a=atan2(v[473,2]-v[468,2],v[473,0]-v[468,0]);x=v[:,0].copy();z=v[:,2]-.045
    v[:,0]=cos(a)*x+sin(a)*z;v[:,2]=-sin(a)*x+cos(a)*z+.045
    f=[tuple(x) for x in D['faces']]
    if np.cross(v[f[0][1]]-v[f[0][0]],v[f[0][2]]-v[f[0][0]])[1]>0:f=[face[::-1] for face in f]
    uv=pts[:468,:2]/[src['width'],src['height']];uv[:,1]=1-uv[:,1]
    name='Background portrait '+who
    mix=.729 if who=='runner' and Set.shot==21 else .883
    tex=bpy.data.materials.get(name) or image_shader(name,facefile(src),'758183' if 'sick' in who else 'cb9176',mix,.72,.022)
    mesh('Face',v[:468],f,tex,o,smooth=True,uv=uv)
    ball('Head',(0,.019,.037),(.08,.088,.116),sk,o,n=18,k=13)
    ball('Chin',(0,-.017,-.004),(.06,.05,.052),sk,o,n=14,k=10)
    for s in (-1,1):
        ball('Ear',(.075*s,.001,.017),(.013,.017,.033),sk,o,n=12,k=7)
        v1=v[468 if s<0 else 473]
        ball('Eyes',(v1[0],v1[1]+.011,v1[2]),(.018,.012,.012),'242527',o,n=12,k=7)
    hair=['1d1719','31272a','19191c','161317','352c25','686057','212225'][hairtype%7]
    lathe('Hair cap',[(.055,.083,.081,.021),(.079,.094,.095,.009),(.103,.095,.101,.006),
                     (.149,.073,.082,.007),(.168,.039,.036,.007),(.169,.008,.012,.009)],hair,o,n=22,soft=1,
            fn=lambda i,a,p:(p.x,p.y,p.z+.009*cos(a*6+i*.8)+(.018 if i==0 else .006)*-sin(a)))
    if feminine and hairtype%3!=0:
        lathe('Bob',[(-.099,.066,.047,.06),(-.093,.089,.073,.045),(-.012,.106,.099,.033),
               (.08,.109,.097,.026),(.144,.07,.061,.026)],hair,o,n=20,soft=1)
        for s in (-1,1):
            ball('Sides',(s*.075,-.023,.013),(.028,.046,.114),hair,o,(6,0,s*-3),n=12,k=9)
    else:
        ball('Nape',(0,.048,.054),(.084,.062,.101),hair,o,n=16,k=10)
        if feminine:ball('Bun',(0,.094,.11),(.060,.055,.061),hair,o,n=14,k=9)
        for s in (-1,1):
            ball('Sideburn',(s*.072,-.011,.067),(.017,.047,.046),hair,o,n=10,k=7)
    if 'sick' in who:
        ball('Mouth',(0,-.062,-.024),(.024,.011,.012),'151114',o,n=12,k=7)

def carry(parent,hand=1,business=False):
    cloth=texcloth('Bags '+str(business),'141c24' if business else '927f61')
    o=empty('Carried bag',parent=parent)
    if business:
        box('Briefcase',(0,0,-.189),(.136,.388,.273),cloth,o,.025)
        for s in [-1,1]:
            box('Zip',(s*.022,0,-.055),(.008,.335,.008),'323238',o,.002)
    else:
        box('Market tote',(0,0,-.201),(.146,.28,.281),cloth,o,.012)
    for s in [-1,1]:
        line('Bag handle',[(s*.052,-.101,-.129),(s*.041,-.064,-.02),(s*.018,-.055,.01),
                 (s*.018,.055,.01),(s*.046,.091,-.055),(s*.052,.119,-.129)],.008,cloth,o)
    return o

class Walker(Actor):
    def __init__(self,i,mode='civilian',gender=None,coat=None,scale=None,bag=False,uniform=False):
        r=random.Random(12+i*317)
        self.who='passer-by '+str(i)
        female=i%5 in (1,3) if gender is None else gender=='f'
        self.scale=scale or r.uniform(*((.908,1.01) if female else (.975,1.116)))
        self.strong=not female;self.width=1.064 if self.strong else 1
        sick=mode=='sick'
        sk=r.choice(['667273','677175','758187']) if sick else r.choice(['b98766','cd9c79','ac765d','dbb191'])
        base=r.choice(['746b62','36403d','cbc3b0','615650','2a3247','b9bbb6','4f565d','796053']
                      if female else ['333744','373e44','48453d','172533','343736','212027','524842','222423'])
        if sick:base=r.choice(['232a28','2b393a','38322b','40443d','494037','29333a'])
        trousers=r.choice(['25262a','191b26','282b30','233548','343939','1c2935'])
        if Set.shot==13 and i==41:trousers='273849'
        if not sick and female and i%2:trousers=r.choice(['71644e','605546','9c866a','7b645b'])
        if Set.shot==21 and not uniform:
            if i==63:trousers='384865'
            if i==42:trousers='344e63'
            if i==248:trousers='314157'
            if i in (241,246,249,250):base=['ab4653','66767e','657989'][i%3]
            if i in (243,245,251):base='716364'
        if Set.shot==13 and i==113:trousers='9a8267'
        if Set.shot==23 and not uniform:
            trousers=['70757b','554d40','353e48','353132','74736b','2b3033','484544'][i-602]
        jacket=coat or texcloth('Jacket '+base,base,.51,69)
        jeans=texcloth('Jeans '+trousers,trousers,.56,67)
        m='18181d' if not female else '292326'
        self.root=empty('Crowd • '+str(i)+' '+mode);self.root.scale=(self.scale,)*3
        self.body=empty('Spine',(0,0,HIP),self.root)
        self.hood=self.head=self.pack=self.armed=None
        self.rig=Skeleton(self.root,jacket,jeans,self.strong,False)
        self.shoes={s:Boot(self.root,s,m,i%4==0 and not sick) for s in (-1,1)}
        self.hands={s:Palm(self.root,s,'202421' if uniform else sk) for s in (-1,1)}
        if Set.shot==21 and i in (63,42,220,248,181) and not uniform:
            for side,hand in self.hands.items():
                for p in hand.root.children:p.hide_render=True
            self.hands={s:Hand(s,self.root,'civilian',False) for s in (-1,1)}
        w=self.width
        def fold(i,a,p):
            return (w*(p.x+.0034*cos(8*a+i*.25)),p.y+.005*sin(a*9+i*1.33),p.z+.006*sin(5*a+i*.67))
        self.torso=lathe('Jacket',[(-.079,.155,.126),(-.063,.184,.148),(-.023,.191,.137),(.015,.165,.132),
               (.066,.174,.128),(.12,.155,.119),(.178,.142,.107),(.243,.161,.111),(.32,.175,.128,-.01),(.386,.179,.135),
               (.44,.198,.122),(.465,.201,.107),(.50,.153,.09),(.513,.112,.085),(.538,.075,.07),(.566,.054,.063)],
               jacket,self.body,n=21,soft=1,fn=fold)
        if Set.shot==21 and not uniform:
            self.torso.scale=(1.072,1.112,1)
            lower=lathe('Jacket • lower edge',[(-.102,.187,.161),(-.089,.194,.165),(-.064,.193,.16),(-.041,.195,.158),
                (.011,.186,.15),(.079,.185,.149),(.189,.149,.126),(.271,.11,.09)],jacket,self.body,n=27,soft=1,fn=fold)
            if i in (42,63,220,248):
                m=texcloth('Edge • '+str(i),'26334a' if i==42 else '926d64' if i==63 else '403b42' if i==220 else '8a8683')
                for s in (-1,1):
                    line('Pocket',[(s*.109,-.141,-.038),(s*.111,-.139,.005),(s*.141,-.102,.101)],.0067,m,self.body)
                lathe('Standing collar',[(.475,.121,.108),(.492,.124,.113),(.523,.111,.109),(.57,.092,.091),(.574,.074,.079)],m,self.body,n=23,soft=1)
                line('Zip binding',[(0,-.176,-.097),(0,-.157,.08),(0,-.13,.173),(0,-.167,.356),(0,-.115,.487),(0,-.094,.562)],.0065,m,self.body)
                box('Pull-tab',(.014,-.128,.482),(.016,.014,.044),'adaca5',self.body,.004)
        if Set.shot!=23 and (not female or r.random()>.4):
            line('Zip',[(0,-.14,-.032),(0,-.114,.17),(0,-.144,.35),(0,-.115,.434),(0,-.084,.504)],.007,'191a1d',self.body)
            shirt=r.choice(['b7b6b3','797970','3e3f49','303334'])
            mesh('Shirt',[(-.087,-.078,.515),(0,-.156,.27),(.087,-.078,.515),
                    (0,-.094,.524)],[(0,1,2,3)],shirt,self.body)
            for s in [-1,1]:
                line('Lapels',[(0,-.163,.269),(.068*s,-.136,.415),(.111*s,-.082,.488),
                        (.06*s,.006,.534)],.023,jacket,self.body,radii=[.12,.84,1,.72])
        if female and i%3!=0 and not sick and Set.shot!=23 and not (Set.shot==13 and i in (110,113)):
            lathe('Skirt',[(-.384,.232,.179),(-.377,.244,.19),(-.192,.231,.161),(.04,.166,.142),(.118,.14,.11)],
                    jeans,self.body,n=26,soft=1,fn=fold)
        if sick and i%3==0:
            lathe('Overcoat',[(-.244,.223,.171),(-.213,.226,.178),(-.026,.175,.131),(.189,.16,.13)],
                    jacket,self.body,n=22,soft=1,fn=fold)
        cyl('Neck',(0,0,.546),.055,.166,sk,self.body,n=14)
        self.face=empty('Head',parent=self.body)
        if uniform:
            self.face=helmet(self.body)
            vest(self.body)
            self.armed=rifle(self.root)
        else:
            person=('sick' if i%2 else 'sick2') if sick else ('anchor' if i%3 else 'nagi') if female else ('runner' if i%6 else 'doctor')
            extra_head(self.face,person,sk,female,i)
            if Set.shot==21 and i in (63,42,220,248,181):
                self.face.scale=(1.108,1.113,1.103)
                if i==42:
                    ball('Wool neck warmer',(0,0,.523),(.129,.116,.073),'644550',self.body,n=20,k=10)
                    for s in (-1,1):
                        line('Side locks',[(.059*s,-.051,.06),(.088*s,-.009,-.036),(.071*s,-.021,-.143)],.028,'352724',self.face,radii=[.85,1,.26])
        self.carry=carry(self.root,1,bag=='business') if bag else None
        self.elbows={};self.maxext={'leg':1.,'arm':1.};self.warnings=[]
    def pose(self,f,*args,**kw):
        super().pose(f,*args,**kw)
        if self.carry:
            wrist=self.hands[1].root.location
            put(self.carry,f,wrist+V((-.012,.037,-.064) if Set.shot==21 else (.033,0,-.078)),(degrees((wrist.y+.084)*.64),-3,0))
        return self

def walk(a,x,y,angle,start=0,pace=.892,run=False,mode='walk',step=3,seed=0,stride=None,lean=None):
    stride=stride or (2.34 if run else 1.12)
    r=random.Random(seed+323)
    diff=r.uniform(.71,1.35);turn=r.uniform(-23,23);tilt=r.choice([-1,1])*r.uniform(8,23)
    for f in Set.frames(step):
        t=timeat(f);ph=start+t*pace
        p=V((x,y,0))+Q((0,0,angle))@V((0,-t*pace*stride*a.scale,0))
        m=gait(ph,run,stride,.86 if not run else .99,lean)
        head=(-4+3*sin(ph*pi2*2),1.9*cos(t*3),3+turn*sin(t*diff))
        if mode=='sick':
            w=sin(t*2*diff+turn);w2=sin(2.5*t+seed+4)
            m['torso']=Q((9+6*w,4*w2,4*sin(2*t)))@m['torso']
            for s in (-1,1):
                per=s*(w2*.15+.28*w)
                shoulder=m['hip']+m['torso']@V((s*.184,0,.431))
                reach=.116+(seed%3)*.065+.153*sin(ph*pi2+.214)*s
                if s==(1 if seed%2 else -1) and seed%5==3:reach+=.198
                if Set.shot==18:reach=.65*reach+.02*sin(4.7*t)
                arm=V((s*((.061 if Set.shot==18 else .089)+.044*w),-reach,-.5+.37*reach**2-.05*per))
                arm=arm.normalized()*.502
                m['arms'][s]=(shoulder+arm,fingers_along((.05*s,-.25,-1),(s,-.23,0)),.26,.58,(s*.6,.57,-.86))
            if Set.shot==18:
                m['torso']=Q((3.118+4.236*w2,[5.872,-6.421,7.567,3.537][(seed-31)%4]+3.159*w,3.629*w2))@m['torso']
            head=((-36 if Set.shot==17 else -14)+7*w,tilt+4*w2,.27*turn+8*w2)
        if getattr(a,'carry',None):
            h=m['arms'][1]
            m['arms'][1]=(V(mix(h[0],(.275,-.036,.778),.74)),relaxed(1),.65,.05,h[4])
        a.pose(f,p,(0,0,angle),head=head,jaw=.62 if mode=='sick' else .16,brow=.43,**m)
def idle(a,p,angle,seed=1,action='talk'):
    for f in Set.frames(6):
        t=timeat(f);u=t*1.94+seed;z=sin(u)
        m=neutral(.134)
        m['torso']=(3+2*z,1.2*cos(2*t),3*cos(u))
        if action=='talk':
            s=-1 if seed%2 else 1
            m['arms'][s]=((s*(.202+.035*z),-.304-.035*cos(u),1.04+.088*sin(2*t+seed)),(13+11*z,43*s,17*s),.27)
        if action=='sit':
            m['hip']=(0,0,.158)
            m['torso']=(-6+3*z,-7,4)
            for s in [-1,1]:
                m['feet'][s]=((s*.214,-.618+.102*s,.095),(-36,0,s*18),(s*.55,.034,1))
                m['arms'][s]=((s*.29,-.11,.154),(60,-12,s*76),.17,.22,(s*.32,.7,-1))
        a.pose(f,p,(0,0,angle),head=(7+6*sin(u*.91)+14*(action=='sit'),2*z,12*cos(u*.826)),**m)
