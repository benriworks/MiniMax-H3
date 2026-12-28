"""Soft parachute pack. Woven binding, D rings and individually driven split buckle."""
from movement import *
from portrait import skey

def nylon():
    return (texcloth('Ripstop • carbon black','121c22',.667,194),texcloth('Flap • secondary','18262d',.563,87),
            texcloth('Binding • graphite','161f24',.525,101),texcloth('Padded load straps','10181b',.541,188),
            mat('Clasp • gunmetal','b5c4ce',.249,.719,glow=.101,grain=.264,scale=133,bump=.0001),
            mat('Harness • flat','0d1519',.416,.416,grain=.451,scale=196,bump=.00026),
            mat('Orange pull tab','c43814',.531,grain=.341,scale=136,bump=.00041))

def bag(parent=None):
    o=empty('Pack • canopy',parent=parent)
    m,flap,trim,web,nickel,clasp,tab=nylon()
    def cushion(i,a,v):
        w=sin(pi*sat((v.z+.26)/.52))
        v.x*=abs(cos(a))**(-.436) if abs(cos(a))>1.e-6 else 1
        v.y*=abs(sin(a))**(-.386) if abs(sin(a))>1.e-6 else 1
        fold=.0053*sin(6*a+3.4*i)+.00379*cos(i*1.35-9*a)
        v.x+=fold*cos(a)*w;v.y+=fold*sin(a)*w
        v.z+=.0094*cos(5*a+i*1.13)*w
        return v
    rings=[(-.26,.112,.057),(-.259,.147,.069),(-.241,.164,.083),(-.21,.177,.097),
           (-.173,.167,.094),(-.132,.172,.099),(-.083,.168,.096),(-.02,.174,.094),(.043,.167,.095),
           (.08,.172,.099),(.146,.167,.097),(.178,.166,.092),(.211,.164,.086),(.236,.156,.08),
           (.249,.148,.074),(.253,.121,.061),(.255,.098,.036)]
    lathe('Canopy • padded case',rings,m,o,n=56,soft=2,fn=cushion)
    box('Cover',(0,.079,.006),(.294,.082,.332),flap,o,.04)
    box('Reserve',(0,.083,-.166),(.291,.058,.118),m,o,.028)
    box('Reinforced back plate',(0,-.074,.018),(.271,.052,.416),m,o,.029)
    for s in (-1,1):
        line('Bound edge',[(s*.114,.073,-.244),(s*.142,.072,-.199),(s*.153,.068,-.116),
             (s*.149,.072,.027),(s*.146,.068,.143),(s*.128,.069,.221),(s*.063,.064,.244)],
             .0076,trim,o)
        line('Zipper',[(s*.041,.022,-.253),(s*.139,.02,-.243),(s*.166,.018,-.19),
             (s*.172,.016,-.069),(s*.168,.014,.046),(s*.166,.012,.153),(s*.133,.01,.249),(0,.012,.256)],
             .0067,trim,o)
        line('Stitch',[(s*.155,.056,-.168),(s*.169,.051,-.116),(s*.164,.048,.011),
             (s*.161,.047,.146),(s*.156,.043,.196)],.00128,'35434a',o)
        line('Shoulder loop',[(s*.095,-.061,.216),(s*.107,-.064,.243),(s*.114,-.056,.201)],.0091,web,o)
        for z in (.116,-.107):
            line('Compression sling',[(s*.057,.117,z*.839),(s*.14,.102,z),(s*.168,.074,z),
                 (s*.171,-.031,z-.025),(s*.144,-.073,z-.036)],.0121,web,o)
            box('Slider',(s*.174,.041,z-.009),(.02,.04,.041),clasp,o,.005,(9.4,0,3*s))
            box('Web tab',(s*.181,.036,z-.01),(.009,.028,.026),trim,o,.003,(9.4,0,3*s))
            box('Cinch rivet',(s*.185,.037,z-.022),(.006,.011,.007),nickel,o,.002)
        line('Reinforced rim',[(0,.112,.163),(s*.083,.111,.16),(s*.122,.109,.146),(s*.137,.112,.061),
                 (s*.137,.112,-.069),(s*.053,.119,-.135),(0,.122,-.153)],.0056,trim,o)
        for z in (-.175,-.156,-.133):
            box('Webbing rail',(s*.161,-.018,z),(.014,.094,.012),web,o,.002,(0,0,-7*s))
        line('Pull / red webbing',[(s*.012,.109,-.201),(s*.114,.109,-.198),(s*.149,.083,-.192),
             (s*.167,.028,-.171)],.00811 if Set.shot in (11,12) else .011,mat('Under webbing','582017',.76) if Set.shot in (11,12) else tab,o)
        ring=hoop('Attachment',(s*.151,-.081,-.167),.017,.00261,nickel,o,(74,-3,s*41))
        box('Reinforcement',(s*.137,-.076,-.19),(.044,.019,.066),trim,o,.004)
    line('Grab handle',[(-.071,-.041,.236),(-.054,-.041,.277),(0,-.041,.286),(.054,-.041,.277),(.071,-.041,.236)],.0113,web,o)
    return o

def ring(parent,s):
    m,flap,trim,web,nickel,clasp,tab=nylon()
    o=empty('D-ring • '+('right' if s<0 else 'left'),parent=parent)
    line('Bright edge',[(-.017,0,.027),(-.031,0,-.008),(-.031,0,-.026),(-.019,0,-.03),
        (0,0,-.029),(.021,0,-.031),(.032,0,-.025),(.029,0,-.006),(.016,0,.027),(0,0,.03)],
         .0031,nickel,o,loop=True)
    tube('Roller',(-.021,0,.022),(.021,0,.022),.0032,nickel,o,n=16)
    box('Keeper',(0,0,.034),(.031,.013,.027),web,o,.005)
    box('Keeper seat',(0,0,-.034),(.046,.008,.014),trim,o,.003)
    for k in (-1,1):
        box('Wear mark',(k*.021,-.003,-.027),(.004,.002,.006),'acb1a2',o,.001)
    return o

def buckle_part(parent,s):
    m,flap,trim,web,nickel,clasp,tab=nylon()
    o=empty('Sternum clip • '+('socket' if s<0 else 'tongue'),parent=parent)
    box('Web loop',(s*.02,0,0),(.018,.018,.031),web,o,.003)
    box('Retainer',(s*.021,-.009,0),(.019,.003,.035),clasp,o,.002)
    if s<0:
        box('Socket',(0,0,0),(.037,.022,.044),clasp,o,.005)
        box('Rib',(-.011,-.011,0),(.004,.006,.036),trim,o,.002)
        for k in (-1,1):
            box('Hole',(.008,-.0095,.016*k),(.011,.006,.005),m,o,.002)
    else:
        box('Tongue',(0,0,0),(.033,.021,.032),clasp,o,.003)
        for z in [-.011,0,.011]:
            box('Barb',(-.019,0,z),(.027,.012,.006),clasp,o,.002)
        box('Release',(.008,-.011,0),(.005,.005,.031),nickel,o,.001)
    return o

def bez(b,t):
    i=max(0,min(len(b)-2,int(t)))
    u=t-i
    p0=b[max(0,i-1)];p1=b[i];p2=b[i+1];p3=b[min(len(b)-1,i+2)]
    return (.5*u)*(p2-p0)+(.5*u*u)*(2*p0-5*p1+4*p2-p3)+(.5*u**3)*(-p0+3*p1-3*p2+p3)+p1

class Strip:
    """A rounded rectangle cross section follows a centripetal path.
    Absolute shape keys prevent dependency on scripted drivers during playback.
    """
    def __init__(self,name,side,n,kind=0,parent=None):
        self.name=name;self.side=side;self.kind=kind;self.parent=parent
        self.n=n;self.span=(n-1)*4+1;self.count=14;self.o=None
        self.t=np.linspace(0,n-1,self.span)
        # Interpolation matrix, so only the controls have to be solved for each frame.
        self.M=np.array([bez(np.eye(n),v) for v in self.t])
        pts=np.array([(cos(a),sin(a)) for a in angles(self.count)])
        self.section=np.sign(pts)*abs(pts)**.572
        self.clear=None;self.cuffs=[]
    def sample(self,controls,ref,wide=1.):
        path=self.M@np.asarray(controls)
        if self.clear:
            centre,radii=self.clear
            d=(path-np.array(centre))/radii
            depth=np.linalg.norm(d,axis=1)
            path+=(d*radii)*(np.maximum(0,1.-depth)/(depth+.00001))[:,None]
        if self.cuffs:
            # Keep the curved section just outside the sleeve. The outermost rows
            # remain anchored at the sewn loops on the back of the bag.
            for _ in range(4):
                path[1:-1]+=.163*(path[2:]+path[:-2]-2.*path[1:-1])
                for a,b,r0,r1 in self.cuffs:
                    d=np.array(b)-a
                    v=np.clip((path-a)@d/(d@d),0.,1.)
                    p=path-a-v[:,None]*d
                    radius=r0+v*(r1-r0)
                    depth=np.linalg.norm(p,axis=1)
                    path[1:-1]+=(p*(np.maximum(0.,radius-depth)/(depth+.00001))[:,None])[1:-1]
        guide=self.M@np.asarray(ref)
        normal=lambda x:x/(np.linalg.norm(x,axis=1)[:,None]+1e-8)
        tangent=normal(np.gradient(path,axis=0))
        if self.kind==0:
            sc=np.interp(self.t/(self.n-1),[0,.133,.292,.453,.603,.74,.82,1],[.017,.027,.032,.033,.029,.018,.012,.012])
            thick=np.minimum(sc*.38,.0076)
        else:sc=(.0138 if self.kind==1 else .0087)*np.ones(self.span);thick=np.minimum(sc*.26,.004)
        u=normal(np.cross(tangent,guide))
        v=normal(np.cross(u,tangent))
        co=path[:,None,:]+wide*(self.section[:,0,None]*(v*sc[:,None])[:,None,:]+
                              self.section[:,1,None]*(u*thick[:,None])[:,None,:])
        return co.reshape(-1,3)
    def frame(self,f,controls,ref,wide=1.):
        co=self.sample(controls,ref,wide)
        if self.o is None:
            m,flap,trim,web,nickel,clasp,tab=nylon()
            faces=walls(self.span,self.count)
            ids=[1 if i%self.count in (1,5,8,12) else 0 for i in range(len(faces))]
            self.o=mesh(self.name,co,faces,[web,trim],self.parent,smooth=True,mid=ids)
            subdiv(self.o,1)
            if not f:return
            b=self.o.shape_key_add(name='At rest')
            self.o.data.shape_keys.use_relative=False
            b.interpolation='KEY_LINEAR'
        else:
            k=skey(self.o,'Frame '+str(f),co)
            k.interpolation='KEY_LINEAR'
        sk=self.o.data.shape_keys
        sk.eval_time=sk.key_blocks[-1].frame
        key(sk,f,'eval_time')

# Coordinates on the shoulder ring. These also drive the chase and jump.
def route(s):
    return np.array([(s*.109,.182,.479),(s*.113,.103,.492),(s*.109,.014,.538),
        (s*.108,-.079,.521),(s*.112,-.133,.457),(s*.112,-.143,.399),(s*.115,-.147,.344),
        (s*.134,-.119,.255),(s*.171,-.077,.178),(s*.176,.021,.135),(s*.153,.165,.089)])
def click(s,f):
    u=ease(f,67.,81.4)
    tighten=ease(f,78.,83.7)
    return V((s*(.0177+.107*(1-u)),-.201+.035*tighten-.006*exp(-((f-95)/5.)**2),
            .401-.016*(1-u)-.009*sin(f*1.015)*u*(1-tighten)))
def chase_load(parent):
    o=empty('Parachute • harness',parent=parent)
    v=bag(o);v.location=(0,.206,.256)
    if Set.shot in (11,12):
        v.scale=(.93,.828,.88);v.location=(0,.193,.231)
    box('Lumbar pads',(0,.116,.241),(.257,.064,.356),nylon()[0],o,.03)
    for s in (-1,1):
        strip=Strip('Shoulder strap',s,11,0,o)
        r=route(s)
        r[0,1]=.144;r[-1,1]=.129
        if Set.shot==12:
            r[7:10,0]*=.914;r[7:10,1]*=.903;r[-2,1]=.086
        strip.frame(None,r,np.tile([1,0,0],(len(r),1)))
        c=ring(o,s);c.location=(s*.123,-.138,.455);c.rotation_euler=deg((-21,9*s,11*s))
        b=buckle_part(o,s);b.location=click(s,119)
        line('Webbing • chest',[tuple(click(s,119)),(s*.079,-.162,.401),(s*.115,-.144,.403)],.013,nylon()[3],o)
    return o


class Wearing:
    def __init__(self):
        self.case=bag()
        self.loops=[Strip('Shoulder webbing • '+s,i,11) for i,s in zip([-1,1],['R','L'])]
        self.tap=[Strip('Chest strap • '+s,i,5,1) for i,s in zip([-1,1],['R','L'])]
        self.tail=[Strip('Loose webbing • '+s,i,5,2) for i,s in zip([-1,1],['R','L'])]
        self.hooks=[ring(None,s) for s in (-1,1)]
        self.snaps=[buckle_part(None,s) for s in (-1,1)]
    def key(self,f,frame):
        hip=V(frame['hip']);q=Matrix(frame['roll']).to_quaternion()
        ctr=V(frame['pack']);b=Matrix(frame['bag']).to_quaternion()
        put(self.case,f,ctr,b)
        for j,s in enumerate((-1,1)):
            palm=V(frame['arms'][j]['hold'])
            # Each hand remains on the top of a loop as the case swings below it.
            lo=ctr+b@V((s*.152,-.076,-.165))
            hi=ctr+b@V((s*.099,-.067,.214))
            shoulder=q@V((s*.123,.006,.542))+hip
            current=[hip+q@V(z) for z in route(s)]
            side=q@V((s*.021,-.052,.0));vertical=V((0,0,1))
            outward=b@V((s*.076,-.121,0))
            grasp=hi.lerp(palm,.441)
            lower=palm.lerp(lo,.571)+outward
            loose=[hi,grasp+vertical*.021,palm-vertical*.032-outward*.032,palm,palm+outward*.333-vertical*.037,
                palm.lerp(lower,.28),palm.lerp(lower,.64),lower,lower.lerp(lo,.434),lo+outward*.52-vertical*.03,lo]
            # Pass over the crown, settle over clavicles, slacken for the pull and cinch.
            u=ease(f,36.,46.)
            carry=ease(f,28.3,36.)*(1-ease(f,44,50.))
            weight=ease(f,41.,45.3)*(1-ease(f,64.4,70.7))
            head=V(frame['neck'])+Matrix(frame['face'])@V((.0,-.017,.048))
            if s>0:
                # The slack falls on the far side of the crown.
                reach=carry*ease(f,27.3,33.)
                lead=hi.lerp(palm,.454)+V((.002,.021,-.016))
                loose[1]=loose[1].lerp(lead,reach*.87)
                loose[2]=loose[2].lerp(lead.lerp(palm,.59),reach*.87)
            else:
                loose[1]=loose[1].lerp(shoulder+V((-.04,0,.167)),.35*carry)
                loose[2]=loose[2].lerp(palm.lerp(loose[1],.23),carry)
            if s>0:
                loose[2]=loose[2].lerp(lead.lerp(palm,.59),reach*.716)
            loose[4]=loose[4].lerp(palm,carry*.83)
            loose[5]=loose[5].lerp(palm+q@V((s*.091,.008,-.078)),carry*.98)
            loose[6]=loose[6].lerp(hip+q@V((s*.333,.147,.451)),carry)
            if s>0:
                loose[5]=loose[5].lerp(head+V((-.094,.207,.166)),reach*.874)
                loose[6]=loose[6].lerp(head+V((-.181,.247,-.017)),reach*.868)
            else:
                upper=V(frame['arms'][j]['origin'])
                avoid=ease(f,24.,32.)*(1-ease(f,40.,45.))
                loose[1]+=V((-.014,.019,.087))*avoid
                loose[5]=loose[5].lerp(upper+q@V((.03,-.081,.046)),avoid)
                loose[6]=loose[6].lerp(upper+q@V((.017,-.082,-.135)),avoid)
            for k in (7,8,9):
                over=hip+q@V((s*(.364-.077*(k-7)),.186+.042*(k-7),.308-.057*(k-7)))
                loose[k]=loose[k].lerp(over,carry)
            points=[loose[i].lerp(current[i],u) for i in range(11)]
            points[0]=hi;points[-1]=lo
            h=hip+q@V((s*.124,-.138,.44))
            pull=palm-h
            for n,k in enumerate([.24,.681,.932,.53,.25]):
                points[3+n]+=pull*weight*k
            points[4]=points[4].lerp(palm,weight)
            points[3]=points[3].lerp(palm,(1.-weight)*ease(f,34.,39.)*(1-ease(f,42.,49.)))
            blur=ease(f,18.,25.)*(1-ease(f,40.,46.))
            self.loops[j].clear=(head,np.array([.123,.141,.132])+np.array([.052,.071,.059])*blur)
            self.loops[j].cuffs=[]
            if blur>0:
                for part in frame['arms']:
                    a,v,w=[np.array(part[k]) for k in ('origin','elbow','wrist')]
                    self.loops[j].cuffs.extend([(a,v,.092*blur,.088*blur),(v,w,.088*blur,.065*blur)])
            self.tap[j].clear=(head,np.array([.165,.174,.186]))
            turn=interp(b,q,ease(f,23,47))
            guide=turn@V((1,0,.0))
            dirs=[guide]*len(points)
            self.loops[j].frame(f,points,dirs,.937+.063*u)
            # Reflecting ring lies on top of the padding.
            handle=points[4]+turn@V((0,-.013,.004))
            handle=handle.lerp(hip+q@V((s*.118,-.194,.473)),ease(f,43.,49.)*(1-ease(f,65.,75.)))
            offset=head-handle
            handle-=unit(offset)*max(0.,.153-offset.length)
            put(self.hooks[j],f,handle,turn@Q((-22,10*s,s*13.65)),.792+.208*u)
            latch=hip+q@click(s,f)
            anchor=points[5]+turn@V((0,-.016,0))
            sway=.023*cos(f*.259+s)*ease(f,9.,21.)*(1.-ease(f,54.,71.))
            offset=head-anchor
            anchor-=unit(offset)*max(0.,.166-offset.length)
            loose=anchor+turn@V((-s*.017+sway,-.031,-.107+.017*sin(f*.356+s)))
            offset=head-loose
            loose-=unit(offset)*max(0.,.169-offset.length)
            tension=ease(f,64.,75.)
            seat=loose.lerp(latch,tension)
            link=seat+turn@V((s*.02,0,0))
            soft=1-tension
            pts=[anchor.lerp(link,v)+turn@V((.017*soft*s*sin(v*pi),-.014*sin(v*pi),0)) for v in np.linspace(0,1,5)]
            vec=turn@unit(V((s*soft,0,1.02-soft)))
            self.tap[j].frame(f,pts,[vec]*5)
            put(self.snaps[j],f,seat,turn@Q((4*soft,-78*s*soft,3*soft)),.93+.07*u)
            pts=[points[8]+turn@V((s*(.006+.023*v+sway*v),-.023-.051*v*sin(f*.221+s),-.206*v)) for v in np.linspace(0,1,5)]
            if f<31:
                pts=[V((v.x,v.y,max(v.z,.0141))) for v in pts]
            self.tail[j].frame(f,pts,[turn@V((.501,.781,.0))]*5)


def collar(a):
    """The bunched hood is inside the two load-bearing straps. The hem
    narrows under each strap and rises where the two sides meet behind the jaw.
    """
    for c in a.hood.root.children:c.hide_render=True;c.hide_viewport=True
    cotton=a.torso.data.materials[0]
    hem=texcloth('Faded edge • cowl','34404c',.689,143)
    lining=texcloth('Knit • shade','212932',.632,132)
    def curve(t,v):
        u=cos(t);l=sin(t);back=max(-u,0);f=max(0,u)
        x=l*(.079+.026*sin(v*pi))+.008*f**5+.0031*cos(3*t+v*5.06)
        y=-.023-(.101+.016*sin(v*pi))*u+.004*sin(9*t+12*v)+.021*back
        y+=max(0,u)**2*.059*ease(v,.497,1)
        z=.548+.006*sin(6*t+v*3)+.012*back-.070*f**2.33-.007*exp(-(l/.123)**2)
        z+=.0125*sin(pi*v*3.+t)+.0053*cos(7.25*pi*v-2*t)
        z-=v*(.071-.027*f)
        return V((x,y,z))
    n=91;k=26
    row=[curve(t,u) for u in np.linspace(0,1,k) for t in angles(n)]
    o=mesh('Hood • shoulder load',row,grid(n,k,True),cotton,a.body,smooth=True);subdiv(o,1);thick(o,.006)
    line('Worn edge',row[:n],.0055,hem,a.body,roundness=2,loop=True,bz=False)
    for s in (-1,1):
        pts=[]
        for u in np.linspace(0,1,14):
            for t in np.linspace(0,3.142,50):
                r=curve(t*s,0)
                v=V((s*.043*sin(t),-.034-.05*cos(t),.448+.033*(1-cos(t))))
                pts.append(r.lerp(v,u)+V((s*.004*cos(t),-.013*cos(t),-.016))*sin(u*pi))
        o=mesh('Knit • facing',pts,grid(50,14),lining,a.body,smooth=True);subdiv(o,1);thick(o,.003)
        line('Seam • facing',[(s*.048,-.129,.456),(s*.022,-.143,.445),(s*.027,-.156,.414),
            (s*.024,-.162,.391),(s*.018,-.157,.368)],.00252,hem,a.body)

def dirt(a):
    """Left cheek, caught briefly on turning back. Vary only the small marks.
    Feather the last centimetre of skin where the portrait meets the jaw."""
    from echo import cheek_layer
    from atmos import blend
    from portrait import OVAL
    batch=jget(ROOT/'qa'/'parapet'/'track-9.json')
    points=np.array(next(row['points'] for row in batch if row['frame']==100))
    g=a.head.rig['o'].data
    uv=g.uv_layers.new(name='Dust • left cheek')
    for lp in g.loops:
        j=lp.vertex_index
        if j<468:
            x,y=points[j,:2]
            uv.data[lp.index].uv=(x/405,1-y/720)
        else:uv.data[lp.index].uv=(0,0)
    g.uv_layers.active_index=0;g.uv_layers[0].active_render=True
    cheek_layer(g,uv,'skin-9-0100.png',[(161,269,7,7),(169,264,9,6),(177,268,8,7),
               (163,276,8,9),(171,278,8,8)],.725,1.23,.000426)
    for p in g.polygons:
        if p.material_index==1:p.material_index=0
    arr=np.array([v.co[:] for v in g.vertices])
    d=np.linalg.norm(arr[:,None,:]-arr[OVAL][None,:,:],axis=-1).min(axis=1)
    fade=g.attributes.new(name='Jaw • blend',type='FLOAT',domain='POINT')
    weight=np.array([ease(u,.0005,.0141) if j<468 else 0. for j,u in enumerate(d)],dtype='f')
    fade.data.foreach_set('value',weight)
    g.attributes['Portrait falloff'].data.foreach_set('value',np.full(len(d),.931,dtype='f'))
    m=g.materials[0];t=m.node_tree
    p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    v=newnode(t,'ShaderNodeAttribute',(-493,-5539))
    v.attribute_name='Jaw • blend'
    clr=blend(t,color('b58571'),p.inputs['Base Color'].links[0].from_socket,v.outputs['Fac'],(271,-5521))
    t.links.new(clr,p.inputs['Base Color']);t.links.new(clr,p.inputs['Emission Color'])
