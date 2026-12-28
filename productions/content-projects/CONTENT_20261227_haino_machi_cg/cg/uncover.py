"""C04. The second breath. A continuous swept hood attached at the nape."""
from close_roof import *
from portrait import skey

class Pullback:
    def __init__(self,a):
        self.a=a
        for o in a.hood.root.children:o.hide_render=True
        self.pos=[]
        self.n=84
        self.rings=np.r_[0,.012,.034,np.linspace(.061,.978,24),.998]
        self.handle=-.686
        self.cloth=a.torso.data.materials[0]
        self.rim=texcloth('Washed channel','545252',.79,147)
        self.edge=texcloth('Upper seam','454544',.83,161)
        self.thread=texcloth('Fine double seam','69696a',.57,231)
        self.lining=texcloth('Hood • shadow','202329',.833,178)
        for s in [-1,1]:
            line('Armhole seam',[(.164*s,-.05,.477),(.149*s,-.084,.412),(.14*s,-.101,.331),
                 (.132*s,-.082,.249)],.00137,self.edge,a.body,2,radii=[.071,1.,1.,.063])
        # A bound waist and the slit openings of a stitched front pocket.
        def knit(i,t,p):
            p.x+=.00137*cos(t*53)+.00184*cos(t*8.1+16.117*p.z)
            p.y+=.00136*sin(t*53)+.00212*cos(t*11+21*p.z)
            return p
        lathe('Knit waist',[(-.014,.178,.137),(.002,.191,.145),(.026,.181,.133),(.046,.181,.136),
          (.048,.171,.123),(.057,.171,.126)],self.cloth,a.body,n=175,fn=knit,soft=1)
        pocket=[]
        for z,w,r in [(.036,.114,.146),(.057,.134,.142),(.141,.134,.133),
                      (.178,.106,.128),(.228,.089,.127),(.231,.089,.127)]:
            for u in np.linspace(-1,1,33):
                x=w*u
                pocket.append(V((x,-r*sqrt(1-(x/.176)**2)-.0042*cos(11*u+53*z),z+.0037*cos(6*u+17*z))))
        o=mesh('Pocket facing',pocket,grid(33,6),texcloth('Pocket • charcoal','48494b',.836,99),a.body,smooth=True);thick(o,.0026);subdiv(o,1)
        m=o.data.materials[0]
        no=next(q for q in m.node_tree.nodes if q.type=='TEX_NOISE')
        b=next(q for q in m.node_tree.nodes if q.type=='BUMP')
        socket(no,'Scale',36.5);socket(b,'Distance',.0012)
        for i in (0,32):
            line('Hand pocket • bound edge',pocket[i::33],.0039,self.rim,a.body,2)
        line('Top stitch',pocket[-33:],.0016,self.edge,a.body,1,bz=False)
        def neck_seam(i,t,p):
            p.z-=.053*max(0,-sin(t))**3+.013*max(0,cos(t))+.015*max(0,-sin(t))**4*min(1,i*.31)
            p.z+=.0091*sin(4*t+1.48*i)
            p.y+=.006*cos(4.39*t+2.14*i)-.034*max(0,-sin(t))
            p.x+=.011*max(0,-sin(t))
            return p
        lathe('Collar • facing',[(.512,.096,.058,-.017),(.506,.112,.091,-.028),(.516,.13,.113,-.014),
            (.532,.135,.106,-.016),(.557,.119,.098,-.025),(.571,.111,.092,-.018),
            (.577,.098,.088,-.016),(.55,.073,.074,-.018),(.516,.066,.063,-.019)],
            self.cloth,a.body,n=72,fn=neck_seam,soft=2,caps=False)
    def update(self,f,head,neck):
        # First lift a small crease at the right-hand grip, then let the hood slide over the crown.
        self.f=f;self.head=head;self.neck=neck
        self.pull,self.drop,self.tug=spline(f,[(1,0,0,0),(49,0,0,0),(53,.006,0,.306),
              (60,.132,0,.792),(66,.471,.0,.984),(69,.763,.012,.968),(72,1.072,.043,.914),
              (74,1.372,.079,.873),(77,1.731,.163,.676),(81,2.146,.349,.456),(86,2.321,.676,.216),
              (91,2.432,.897,.101),(98,2.458,1.,0),(120,2.476,1.,0)])
        return self.pt(self.handle,0)
    def pt(self,a,b):
        c=cos(a);s=sin(a);f=self.f
        v=sin(pi*b);g=cos(pi*.5*b)
        top=max(0,c)
        wrinkles=.0031*cos(9*a+14*b)+.0023*sin(5*a-9.62*b)+.00198*sin(a*13+b*2.19)
        span=(.12+.0311*v+.0026*cos(a*6+b*2.561)+wrinkles)
        x=s*span*g**.767
        y=-.138+.303*b+.0143*(1-c)*g+wrinkles+.00396*sin(5*a+7*b)
        z=.024+.071*c*g**.607+.0196*b+wrinkles*.587
        z+=(.121*top**.678+.001*top**17)*v**.884
        z+=.00184*top**22*exp(-((b-.381)/.233)**2)
        z+=.0147*(1.-top**5)*top*ease(b,.397,.02)
        z-=.0078*top*exp(-((b-.02)/.107)**2)
        z+=.00341*cos(a*4-3.713)*v*cos(b*7.476)
        y+=.11*(1-g)*max(0,-c)*g-.022*v*top
        # The lower corners of the opening are anchored at the neck of the sweatshirt.
        grip=exp(-((s+.674)/.284)**2)*top**.362*exp(-(b/.351)**2)
        x-=.0118*self.tug*grip
        y-=.023*self.tug*grip
        z+=.017*self.tug*grip
        u=ease(c,-.979,.446)
        x-=.0078*sin(pi*b)*sin(a)*max(0,c)
        a0=self.pull*(.037+.963*u)*(1-.754*b)
        a0+=.152*grip*self.tug
        rr=y*cos(a0)+(z-.029)*sin(a0)
        tz=.029-y*sin(a0)+(z-.029)*cos(a0)
        # Ease the crown away from the head and gather the surplus cloth at the back.
        y=rr+.0177*sin(a0)*u
        z=tz+.0185*sin(a0)*u*(1.-b)-.052*ease(self.pull,1.131,2.376)*b
        lifted=self.neck+self.head@V((x,y,z))
        anchor=V((s*.122,(-.012-.119*c)*g+.097*b,.485+.014*c+.011*s+.006*sin(a*5+b*7)))
        lifted=anchor.lerp(lifted,.42+.58*smooth((c+.76)/.72))
        low=.5*(1.-c)*.048
        final=hood_point(a,b,2)+V((.0,-.018,.612))
        final.z+=.018+.033*max(0,-s)**3*ease(b,.86,0)+.013*sin(7*a+13*b)*sin(b*pi)
        final.y-=.021*v+.022*max(0,-s)**3
        final.x+=.0042*cos(a*3+b*13)
        drop=min(1,self.drop*(.942+(.128 if s>0 else -.17)*(1.-self.drop))+.059*self.drop*self.drop)
        drop+=(1-drop)*ease(self.f,74,94)*.37*b
        return lifted.lerp(final,drop)
    def record(self,f):
        vs=[self.pt(a,b) for b in self.rings for a in angles(self.n)]
        fs=grid(self.n,len(self.rings),True)
        fs.append(tuple(range(len(vs)-self.n,len(vs))));mi=[0]*len(fs)
        def add_tube(points,w,state,cyclic):
            first=len(vs);N=8;L=len(points);side=None
            for i,p in enumerate(points):
                forward=unit(points[(i+1)%L if cyclic else min(i+1,L-1)]-points[(i-1)%L if cyclic else max(0,i-1)])
                if not i:side=unit(V((0,-1,.02)).cross(forward))
                u=unit(side-forward.dot(side)*forward)
                v=unit(forward.cross(u));side=u
                for th in angles(N):vs.append(p+w*(u*cos(th)+v*sin(th)))
            q=grid(N,L+int(cyclic),True)
            fs.extend([tuple(first+(j%(N*L)) for j in x) for x in q]);mi.extend([state]*len(q))
        add_tube(vs[:self.n],.00475,1,True)
        add_tube([self.pt(a,.083) for a in angles(self.n)],.00049,0,True)
        # Raised centre seam, double topstitch and shadow at the tip.
        for theta,r,material in [(0,.00118,1),(.016,.0007,3),(-.016,.0007,3)]:
            ps=[self.pt(theta,b) for b in np.linspace(.003,.875,41)]
            add_tube(ps,r,material,False)
        self.pos.append((f,vs))
        self.geom=fs,mi
    def bake(self):
        fs,mi=self.geom
        g=mesh('Hood | stitched',self.pos[0][1],fs,[self.cloth,self.rim,self.edge,self.thread,self.lining],self.a.body,smooth=True,mid=mi)
        for i,(f,v) in enumerate(self.pos[1:],1):
            key0=skey(g,'Pull %03d'%f,v)
            for j in range(i-1,min(i+2,len(self.pos))):
                key0.value=float(i==j);key(key0,self.pos[j][0],'value')
        subdiv(g,1);thick(g,.0038)
        g.modifiers[-1].material_offset=4
        self.o=g

def bent(a,s,hip,feet,torso,f):
    stand=ease(f,35,71)
    foot,rot,pole=feet[s]
    start=hip+V((s*.079,0,0));knee=reach(start,foot,pole,.402,.405)[0]
    # Support palm over the front of the knee. Index finger follows the leg.
    shoulder=hip+torso@V((s*.175,0,.431))
    down=knee.lerp(start,.652)+V((s*.013,-.095,.007+.00329*sin(f*.341)))
    slope=(start.y-knee.y)/max(.244,start.z-knee.z)
    q0=fingers_along((s*.317,-slope+.139,-1),(-.039*s,-1,slope-.141))
    if s>0:
        u=ease(f,31,49)*(1-ease(f,50,66))
        down=down+V((-.016*u,-.023*u,-.019*u))
        swing=spline(f,[(1,0,0,0),(41,0,0,0),(51,-.022,-.022,.003),(63,.044,-.061,.014),
                 (72,.033,-.068,.022),(82,.025,-.026,.0),(99,.003,-.029,.0),(120,.021,-.041,.0)])
        arm=shoulder+V((.063,-.034,-.467))+V(swing)
        relax=fingers_along((-.083,-.133,-1),(.926,-.513,.013))
        close=ease(f,44,63)
        wrist=down.lerp(arm,close)
        wrist=shoulder+(wrist-shoulder).normalized()*min(.537,(wrist-shoulder).length)
        return wrist,interp(q0,relax,close),.099+.179*close,.11,(.078,1,-.14)
    return down,q0,.091,.113,(-.051,1,-.127)
def reach_back(h,hip,torso,grip,head,neck,f,bent):
    # The knuckles cross the front edge. Once over the crown, the hand rests behind the ear.
    shoulder=hip+torso@V((-.175,0,.431))
    rise=ease(f,38,52)
    angle,roll,az,soft=spline(f,[(1,-45,-1,0,.082),(43,-43,.0,.0,.163),
                   (48,-59,-12,0,.23),(52,-66,-16,-5,.154),(59,-62,-16,3,.352),
                   (67,-55,-13,14,.441),(74,-34,-4,19,.523),(82,1,6,38,.559),(95,-6,11,47,.549),
                   (103,-11,12,51,.514),(120,-17,6,47,.462)])
    aim=Q((0,0,az))@fingers_along((.714,-.213,-sin(R(angle))),(-.762,-.79,-.09))@ax(1,roll)
    goal=hip+torso@grip
    q=torso@head@ax(0,-degrees(h.pull)*.779)@aim
    wrist=goal-q@V((.009,-.113,-.024))
    u=ease(f,69,79)
    q2=torso@fingers_along((.337,.725,.432),(-.927,-.347,.222))
    after=hip+torso@(neck+V(spline(f,[(1,-.135,.045,.056),(76,-.148,-.003,.058),
                  (80,-.167,-.016,.027),(88,-.176,-.008,-.01),(103,-.188,.01,-.022),(120,-.198,-.012,-.023)])))
    wrist=wrist.lerp(after,u);q=q.slerp(q2,u)
    if f<=38:return bent
    if f<52:
        arc=V((-.104,-.241,.0))*sin(pi*rise)
        wrist=bent[0].lerp(wrist,rise)+arc
        q=interp(bent[1],q,rise)
    p=V(spline(f,[(1,-.062,1.,-.127),(39,-.062,1.,-.127),(44,-.221,.876,-.873),(49,-.372,.768,-1.),(51,-.452,.618,-1.),
       (65,-.453,-.619,-1),(79,-.737,-1.013,-.593),(88,-.671,-.993,-.771),(105,-.817,-1.01,-.683),(120,-.768,-1.011,-.539)]))
    return wrist,q,[.201+soft*.771,.213+soft*.817,.24+soft*.686,.271+soft*.654,.339+.132*rise],.09,p


def uncover():
    roofs(two=False,reverse=True)
    dome('neighbourhood',(.934,-.518,.014),.992)
    sun((.91,.09,.167),'ffd09f',1.496,5.967)
    sun((.385,.79,.534),'becdec',1.59,17.114)
    sun((-.29,-.72,.61),'e0f7ff',.657,24)
    aerial('746c79',9.12,205,.457)
    pos=V((3.102,TRACK,0))
    target=pos+V((-.162,.013,1.232))
    area('Golden edge',pos+V((.737,-.712,1.852)),target,'ffd18f',10.76,.78)
    area('Window return',pos+V((-1.627,-.321,1.944)),target,'ffcca2',7.94,1.647)
    area('Copper rim',pos+V((.413,-1.209,1.663)),target,'ffb675',13.78,.76)
    area('Sky return',pos+V((-.897,1.789,2.661)),target,'90b9ec',21.29,1.879)
    cfg=jget(SOURCE/'acting-4.json')
    tilt=-3.12
    heroRot=Q((0,0,-101.17));camBasis=heroRot@ax(0,tilt)
    distance=3.015
    cp=pos+heroRot@V((0,-distance,1.338))
    c=camera(cp,cp+camBasis@V((0,1,0)),cfg['fov'],fstop=3.092)
    with group('Nagi • catching her breath'):
        a=Actor(hood=False,wind=1.274,mud=False)
        a.hands[1].root.scale=(.928,.936,.983)
        a.hands[-1].root.scale=(.939,.944,.976)
        marks=scars(a)
        eyelids(a)
        wisps(a)
        h=Pullback(a)
        airlocks(a,1.182)
        nape(a)
        # Windward wisps emerge from under the fabric as the edge recedes.
        hair=[o for o in a.face.children if o.name.startswith(('Locks • at','Loose crown curl','Strays at','Hair • lifted','Crown'))]
        mark('Inhale',.43);mark('Right hand rises',1.623);mark('Touch the hem',2.101)
        mark('Slide past the crown',3.003);mark('Eyes open',3.49)
        poses=[]
        for f in Set.frames(1):
            t=timeat(f)
            rx,ry,rz,x,d,height,yaw,pitch,gap,eyeOpen=cfg['keys'][f-1]
            bend,frontal,twist,shift=spline(f,[(1,36.4,0.,1.7,.116),(13,37.1,.89,2.1,.107),
                   (26,36.62,.312,1.11,.087),(34,33.,-1.66,.473,.081),(44,26.61,-4.552,-2.332,.038),
                   (53,18.41,-4.1,-1.614,-.004),(62,12.812,-1.542,-.409,-.036),
                   (70,9.22,-2.711,1.368,-.032),(82,8.346,-2.82,1.423,-.036),
                   (91,6.681,-2.576,1.028,-.027),(109,3.571,.781,.934,-.044),(120,3.162,.829,1.171,-.038)])
            torso=Q((bend,frontal,twist))
            head=torso.inverted()@ax(0,tilt)@Q((rx,ry,rz))
            neck=V((.001,-.041,.608))
            offset=torso@neck
            relative=distance+shift+offset.y
            direct=relative/(cos(R(tilt))-height/d*sin(R(tilt)))
            hip=V((x*direct/d-offset.x,shift,1.338+direct*(sin(R(tilt))+height/d*cos(R(tilt)))-offset.z))
            feet={s:(V((.195*s,.0,ANK)),(0,0,12*s),(s*.138,-1,.037)) for s in (-1,1)}
            hands={s:bent(a,s,hip,feet,torso,f) for s in feet}
            touch=h.update(f,head,neck)
            hands[-1]=reach_back(h,hip,torso,touch,head,neck,f,hands[-1])
            poses.append((f,hip.copy(),torso.copy(),hands,head.copy(),h.pull))
            if f%3==1 or 42<=f<=86 or f==120:h.record(f)
            brow=.293+.127*sin(4.9*t)+.166*ease(f,79,96)
            for part in marks:part.value=brow;key(part,f,'value')
            for o in hair:
                put(o,f,sc=.391+.673*ease(f,66,81))
            shut=1.-ease(eyeOpen,3.031,10.714)
            blink=sat(.037+1.153*shut)
            a.pose(f,pos,heroRot,hip,torso,head,feet,hands,blink=blink,neck=neck,
                 jaw=sat((gap-.76)/9.952),closed=1.-ease(gap,.718,3.021),
                 look=(yaw,pitch),brow=brow)
            shoot(c,f,cp,cp+camBasis@V((0,1,0)),cfg['fov'],a.wp())
        h.bake()
        palms_on_cloth(a,h,poses)
        a.report()
    return Set.scene


def palms_on_cloth(a,h,poses):
    """The actual deformed trouser surface is not a cylinder. Cast a ray through each
    palm and finger sample, then solve again for the elbow with the wrist seated.
    The cuff fit uses a release phase so the fingers peel off ahead of the wrist.
    """
    from cloth_probe import hand_parts,colliders,signed_contact
    from switch_probe import samples
    sc=Set.scene
    hands={s:hand_parts(a.hands[s].root) for s in (-1,1)}
    dg=bpy.context.evaluated_depsgraph_get()
    layers=[]
    shifts=[]
    for f,hip,torso,arms,head,angle in poses:
        if f>101:break
        sc.frame_set(f)
        layer={}
        for s in (-1,1):
            if s>0 and f>60:continue
            if s<0 and f>41 and f<48:continue
            if s<0 and f>101:continue
            hood=s<0 and f>=48
            if hood:
                tangent=torso@head@ax(0,-degrees(min(angle,1.757)*.937))
                arc=tangent@V((.613,.861,-.209)).normalized()
                ray=arc.lerp(torso@V((1,.261,-.134)),ease(f,66,76)).normalized()
                target=h.o
                skin=.00071
            else:
                target=a.rig.objects['leg',s]
                ray=V((0,1,0))
                skin=.0007
            look=a.r@ray
            tree=colliders(target,dg)
            cloud=np.concatenate([samples(o,dg,Matrix.Identity(4)) for objects in hands[s] for o in objects])
            travel=signed_contact(tree,cloud,look)*.001-skin
            distance=travel
            if not hood:
                release=ease(f,37 if s<0 else 40,41 if s<0 else 54)
                travel=min(travel,travel*(1-release))-.002*sin(release*pi)
                travel=min(.054,travel)
            else:
                face=colliders(a.head.rig['o'],dg)
                skin_hit=signed_contact(face,cloud,look)*.001-.011
                stop=min(.0435,travel,skin_hit)
                # Roll the knuckles past the hood and release towards the ear.
                travel=min(stop,stop*ease(f,96,86))*ease(f,47,51)
            layer[s]=(ray,travel,distance)
        layers.append(layer)
    # A conservative envelope smooths the release while preserving minimum clearance.
    for s,lo,hi in [(-1,50,100)]:
        table=[layers[j-1][s][1] for j in range(lo,hi+1)]
        for i,z in enumerate(table):
            ray,u,d=layers[lo+i-1][s]
            env=min(v+.01442*abs(i-k) for k,v in enumerate(table))
            layers[lo+i-1][s]=(ray,min(env,u),d)
    for s in (-1,1):
        a.rig.prev.pop(('arm',s),None)
    a.maxext['arm']=1.
    for f,hip,torso,arms,head,angle in poses:
        for s in (-1,1):
            p,q,curl,spread,pole=arms[s][:5]
            w=hip+torso@V((.153*s,-.012,.45))
            movement=V()
            if f<=len(layers) and s in layers[f-1]:
                ray,u,d=layers[f-1][s]
                movement=ray*u
                shifts.append([f,s,*list(movement*1000),u*1000,d*1000])
            if s<0 and f>=41:
                # Interpolate the little changes of clearance near take-off, contact and release.
                if f in (41,42):movement=layers[39][s][0]*min(0,layers[39][s][1])*(43-f)/3
                if 46<=f<=50:
                    movement=layers[50][s][0]*min(0,layers[50][s][1])*ease(f,45,51)
            wrist=V(p)+movement
            put(a.hands[s].root,f,wrist,q)
            k,ext=a.rig.pose(f,'arm',s,w,wrist,pole)
            a.watch(f,ext,'arm',s)
    print('Palm correction',np.round(np.min(shifts,axis=0),3),np.round(np.max(shifts,axis=0),3),flush=True)
    a.root['Palm corrections mm']=str(np.array(shifts)[:,[0,1,5,6]].round(4).tolist())
    sc.frame_set(1)


def eyelids(a):
    # The eyelid corners pick up colour near the lash in the portrait. Reduce it
    # on the descending lid only. The dark line of the separate lash stays visible.
    from portrait import EYES
    o=a.head.rig['o'];t=o.data.materials[0].node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    attr=o.data.attributes.new(name='Arc of the upper lids',type='FLOAT',domain='POINT')
    vals=np.zeros(len(o.data.vertices),dtype=np.float32)
    for upper,lower in EYES:
        for j,i in enumerate(upper[1:-1]):vals[i]=.544+.455*sin((j+1)*pi/8)
    attr.data.foreach_set('value',vals)
    u=newnode(t,'ShaderNodeAttribute',(-713,-7417));u.attribute_name=attr.name
    wt=newnode(t,'ShaderNodeValue',(-747,-7791))
    for f,row in enumerate(jget(SOURCE/'acting-4.json')['keys'],1):
        z=1.-ease(row[-1],3.761,9.11)
        wt.outputs[0].default_value=z*.871;key(wt.outputs[0],f,'default_value')
    k=mathop(t,'MULTIPLY',u.outputs['Fac'],wt.outputs[0],(-508,-7414))
    rgb=blend(t,bs.inputs['Base Color'].links[0].from_socket,'ac7663',k,(-218,-7357))
    t.links.new(rgb,bs.inputs['Base Color']);t.links.new(rgb,bs.inputs['Emission Color'])

def wisps(a):
    """Flyaways on the side facing the wind after the hood falls away."""
    mats=[mat('Flyaways '+c,c,.411,.113) for c in ('12171b','151721','191a1b')]
    rng=random.Random(48143)
    for k in range(13):
        verts=[];alt=[];fs=[];mi=[]
        sweep=(k<4);on_face=k in (10,11,12)
        theta=rng.uniform(.14,1.495);q0=rng.uniform(0,pi2)
        for j in range(48 if not on_face else 12):
            r=rng.uniform(.682,1.052);ph=rng.uniform(.0,1.188)
            thick0=rng.uniform(.00007,.000224)
            p0=k*.871+rng.uniform(-.008,.008)
            for l in range(24):
                t=l/23;u=t*r
                if on_face:
                    p=V((-.077+.08*(u**1.61),-.044-.086*u+.0213*u*u,.076-.122*u+.033*u*u))
                    p.z+=.008*cos(q0+5.1*u+ph)
                    div=V((.015,.001,.034))
                elif sweep:
                    p=V((-.062+.148*u,.028-.031*u,.119+.089*sin(3.23*u)-.083*u*u))
                    p+=V((.009*cos(p0+4*u),.018*cos(u*4.19+q0),.016*sin(7*u+q0)))*u
                    div=V((.034*cos(q0+5.53*u),-.039,.014*cos(u*3.14+q0)))
                else:
                    p=V((.067+.058*u,.01-.021*t,.112-.145*u))
                    p+=V((.008*cos(5*u+q0),.022*sin(u*5+q0),.018*sin(u*7+q0+ph)))
                    div=V((.0292*sin(u*4.314+q0),-.017,.091+.048*cos(5*u+q0)))
                p+=V((.0021*cos(5*t+ph),.0034*sin(p0),.003*sin(3*t+ph)))
                for s in (-1,1):
                    v=p+V((.691,.23,.767))*s*(1.-t**2)*thick0
                    verts.append(v);alt.append(v+div*(.17+u**1.43))
                if l:
                    n=len(verts);fs.append((n-4,n-3,n-1,n-2));mi.append(j%3)
        o=mesh('Wisps • front' if on_face else 'Wisps • lifted',verts,fs,mats,a.face,smooth=True,mid=mi)
        key0=skey(o,'Gust',alt)
        for f in Set.frames(2):
            t=timeat(f)
            if not on_face:put(o,f,sc=.296+.704*ease(f,72,87))
            key0.value=.556+.272*sin(6.714*t+q0)+.144*cos(12.15*t+.386)
            if on_face:key0.value=.312+.396*ease(f,64,83)+.191*sin(5.83*t+q0)
            key(key0,f,'value')
