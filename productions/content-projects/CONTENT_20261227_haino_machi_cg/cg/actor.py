"""Hero action controls. Actor-space positions are relative to the ground origin."""
from wardrobe import *

HIP=.866
ANK=.079
class Actor:
    def __init__(self,who='nagi',mask=False,wind=.35,mud=None,hood=False,pack=False,fine=True,armed=False):
        self.who=who
        if mud is None:mud=Set.shot not in (13,14,15,16)
        self.strong=who in ('doctor','soldier','runner','sick','sick2')
        self.scale={'doctor':1.052,'soldier':1.073,'anchor':1.017,'runner':1.088,'sick':1.022,'sick2':1.073}.get(who,1)
        self.width=.969 if who=='doctor' and Set.shot>=27 else 1.1 if self.strong else 1
        jacket,lining,jeans=fabric(who)
        self.root=empty('Motion • '+who)
        self.root.scale=(self.scale,)*3
        self.body=empty('Chest • pitch, roll, twist',(0,0,HIP),self.root)
        self.torso=bodymesh(self.body,who,jacket,lining,jeans)
        self.rig=Skeleton(self.root,jacket,jeans,self.strong,fine)
        self.shoes={s:Shoe(s,self.root,'soldier' if self.strong else 'sneaker',fine) for s in [-1,1]}
        self.hands={s:Hand(s,self.root,('mitt' if Set.shot not in (13,16,22,23,24) else 'civilian') if who=='nagi' else who,fine) for s in [-1,1]}
        self.hood=None;self.head=None;self.pack=None
        if who=='soldier':
            self.face=helmet(self.body);vest(self.body)
            sk=jacket
        else:
            self.head=Head(who,self.body,mask,wind,fine,mud)
            self.face=self.head.root
            sk=self.head.sk
        if who=='nagi':
            self.hood=Hood(self.body,jacket,lining,hood)
            if pack:self.pack=backpack(self.body)
            if Set.shot in (9,10,11,12):
                from harness import collar
                collar(self)
        if who=='anchor' or (who=='doctor' and Set.shot<27):formal(self.body,who=='doctor',who=='anchor')
        if who=='doctor' and Set.shot>=27:
            self.face.scale=(1.122,1.121,1.117)
            self.torso.scale.x=.899
            self.torso.scale.y=.963
            from silver import coat
            coat(self.body,jacket)
        if who in ('runner','sick','sick2'):
            formal(self.body,infected=who!='runner')
            if who=='runner':
                line('Tie',[(0,-.089,.519),(.002,-.155,.401),(.013,-.182,.254),(.012,-.205,.13),(-.003,-.244,.079)],.026,'101119',self.body,1,True,False,[.72,.75,1.01,1.1,.098])
                box('Knot',(0,-.121,.479),(.059,.032,.065),'141a1f',self.body,.014,(-15,0,0))
            if who=='sick2':
                lathe('Raincoat',[(-.292,.219,.155),(-.27,.214,.148),(-.096,.192,.146),(.035,.18,.138),(.168,.157,.121)],jacket,self.body,soft=1)
        self.armed=rifle(self.root,who!='soldier') if armed else None
        if Set.shot in (4,7,9,11,13,16,22,35) or (Set.shot==8 and who=='nagi'):
            def tendon(i,a,v):
                x,y,z=v
                if Set.shot in (4,7,8,9,11,35):
                    v.y+=.0117*ease(z,.40,.48)+.019*ease(z,.51,.628)+.00531*exp(-((z-.54)/.056)**2)
                    v.x*=1+.196*exp(-((z-.461)/.047)**2)
                    v.x+=.013*ease(z,.431,.625)
                    v.y-=.0083*exp(-((z-.49)/.046)**2-((abs(x)-.032)/.013)**2)
                    v.y+=.00181*cos(z*231+4*a)
                    v.z-=.00627*cos(a*2+.113)*exp(-((z-.514)/.071)**2)
                if y<-.066:
                    d=(abs(x)-(.019+.029*ease(z,.437,.564)))
                    v.y-=.0067*exp(-(d/.0086)**2)*sin(pi*sat((z-.416)/.171))
                    v.y+=.0021*cos(157*z)*exp(-(x/.017)**2)
                return v
            throat=mat('Soft shadow • neck','8b6f5b' if Set.shot==35 else '9e7d6c' if Set.shot in (13,16) else 'a87c6c' if Set.shot in (9,11) else '98684c' if Set.shot in (4,7,8) else 'ad9081',.642,grain=.181 if Set.shot==35 else .226,scale=184 if Set.shot==35 else 134,bump=.00053)
            lathe('Neck',[(.413,.066,.068,-.029),(.441,.059,.063,-.034),(.466,.054,.062,-.041),
                    (.484,.052,.060,-.046),(.506,.05,.055,-.049),(.527,.048,.052,-.051),
                    (.543,.047,.051,-.053),(.557,.046,.049,-.056),(.579,.045,.049,-.059),
                    (.627,.052,.056,-.064),(.667,.046,.06,-.062)],throat,self.body,n=52,fn=tendon,soft=2)
        elif Set.shot in (33,34) and self.who=='doctor':
            aged=mat('Silhouette below chin','8c7362',.764,grain=.814,scale=195,bump=.00146)
            lathe('Neck',[(.458,.065,.067,-.018),(.511,.062,.067,-.036),(.553,.053,.066,-.052),(.576,.05,.054,-.067),
                (.59,.052,.059,-.074),(.622,.06,.066,-.081),(.669,.047,.06,-.081)],aged,self.body,n=48,soft=2)
        else:lathe('Neck',[(.44,.059,.063),(.493,.057,.065),(.524,.047,.054,-.005),(.578,.042,.052,-.010),
                        (.631,.048,.055,-.013),(.659,.035,.045,-.013)],sk,self.body,soft=2)
        self.elbows={};self.maxext={'leg':1.,'arm':1.};self.warnings=[]
    def toworld(self,p):return self.pos+self.r@(self.scale*V(p))
    def local(self,p):return self.r.inverted()@(V(p)-self.pos)/self.scale
    def torso_at(self,p):return self.hip+self.trot@V(p)
    def face_at(self,p=(0,-.075,.044)):return self.torso_at(self.neck+self.hrot@V(p))
    def wp(self,p=(0,-.075,.044)):return self.toworld(self.face_at(p))
    def hand_at(self,s):return self.torso_at((.175*s*self.width,0,.431))
    def pose(self,f,pos=(0,0,0),rot=(0,0,0),hip=(0,0,HIP),torso=(0,0,0),head=(0,0,0),
             feet=None,arms=None,blink=0,jaw=.1,look=(0,0),brow=0,closed=0,hood=1,neck=(0,-.019,.621),
             weapon=None,run=0):
        self.pos=V(pos);self.r=Q(rot)
        self.hip=V(hip);self.trot=Q(torso);self.hrot=Q(head)
        self.neck=V(neck)
        put(self.root,f,self.pos,self.r)
        put(self.body,f,self.hip,self.trot)
        put(self.face,f,self.neck,self.hrot)
        if self.hood:self.hood.state(f,hood)
        if self.head:self.head.expression(f,blink,jaw,look,brow,closed)
        if self.armed and weapon:
            p,q=weapon;q=Q(q);p=V(p)
            put(self.armed,f,p,q)
            if arms is None:
                arms={-1:(p+q@V((-.062,.032,-.047)),q@Q((-24,-72,15)),[.16,.77,.86,.9,.66],.07,(-.45,.63,-1)),
                       1:(p+q@V((.047,-.206,.004)),q@Q((-12,152,-20)),.68,.04,(.35,.4,-1))}
        for s in [-1,1]:
            v=self.hip+V((s*.079,0,0))
            p,q,pole,pin=((list(feet[s])+[None,None,None,None])[:4] if feet and s in feet else ((s*.12,.012,ANK),(0,0,s*6),None,None))
            k,ext=self.rig.pose(f,'leg',s,v,p,pole or (s*.095,-1,0),pin)
            put(self.shoes[s].root,f,p,Q(q or (0,0,0)))
            self.watch(f,ext,'leg',s)
            v=self.hand_at(s)
            if hasattr(self,'shoulders'):v=self.shoulders[s]
            if Set.shot==4:v+=self.trot@V((-.022*s,-.012,.019))
            if Set.shot==22:v+=self.trot@V((-.009*s,-.044,-.021))
            if arms and s in arms:
                target=arms[s]() if callable(arms[s]) else arms[s]
                p,q,curl,spread,pole,pin=(list(target)+[None]*6)[:6]
            else:
                p=v+V((s*.061,-.096,-.498));q=curl=spread=pole=pin=None
            if Set.shot in (31,32,33) and self.who=='nagi':
                # A small scapular glide keeps the sleeve joint inside the shoulder
                # during the long diagonal reach. It has no effect on planted hand keys.
                reach_dir=V(p)-v
                v+=reach_dir.normalized()*min(.046,max(0,reach_dir.length-.536))
            k,ext=self.rig.pose(f,'arm',s,v,p,pole or (s*.43,1,-.63),pin)
            self.elbows[s]=k
            self.hands[s].pose(f,p,Q(q or relaxed(s)),.25 if curl is None else curl,.19 if spread is None else spread)
            self.watch(f,ext,'arm',s)
        return self
    def watch(self,f,ext,limb,s):
        self.maxext[limb]=max(ext,self.maxext[limb])
        if ext>1.08:self.warnings.append((f,limb,s,round(ext,3)))
    def report(self):
        print('IK',self.who,{a:round(b,3) for a,b in self.maxext.items()},len(self.warnings),self.warnings[:3],flush=True)
        self.root['reach check']=str(self.maxext)
    def stand(self,f,pos=(0,0,0),rot=(0,0,0),**kwargs):return self.pose(f,pos,rot,**kwargs)
def blinkat(t,*moments):
    return max([0]+[ease(t,u-.080,u)*ease(t,u+.126,u+.012) for u in moments])
