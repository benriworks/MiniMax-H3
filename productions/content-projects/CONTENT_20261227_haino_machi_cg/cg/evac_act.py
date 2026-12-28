"""C21. Wardrobe, the pair at the door, the escorts and bags carried by the queue."""
from evac import *
from evac_motion import boarding,Steps,angled

def daypack(a,cloth='343842',size=1.0):
    m=texcloth('Nylon pack '+cloth,cloth,.377,167)
    o=empty('Pack',(0,.196,.246),a.body)
    o.scale=(size,size,size)
    def fold(i,q,p):
        p.x+=.005*cos(q*6-.4*i)
        p.z-=.013*sin(q+.32*i)
        return p
    lathe('Day pack',[(-.209,.083,.044),(-.198,.143,.083),(-.181,.156,.095),(-.074,.171,.118),
          (.045,.159,.101),(.164,.151,.091),(.207,.119,.061),(.222,.086,.037)],m,o,n=21,soft=1,fn=fold)
    box('Pocket',(0,.099,-.068),(.279,.086,.215),m,o,.039)
    line('Loop',[(-.066,.012,.178),(-.046,.02,.249),(.057,.031,.249),(.072,.027,.179)],.011,m,o)
    rim=mat('Zip','54565d',.37,.227)
    for s in (-1,1):
        line('Strap',[(s*.104,.172,.157),(s*.179,.018,.141),(s*.154,-.117,.22),(s*.136,-.122,.443),
          (s*.126,-.046,.49),(s*.118,.014,.511),(s*.114,.198,.381)],.021,m,a.body)
        line('End seam',[(s*.117,.109,-.188),(s*.152,.078,-.046),(s*.149,.052,.063),
             (s*.118,.067,.163),(s*.011,.034,.22)],.0037,rim,o)
        box('Pocket pull',(s*.117,.136,-.011),(.013,.011,.044),rim,o,.004,(7,0,4*s))
    return m
def clothing(a,i):
    shoe,trim={181:('1e1d1d','908980'),42:('ca648e','e8dfdf'),63:('777068','b5b3ae'),220:('352a25','80796d'),248:('212023','64615f')}[i]
    for s in (-1,1):
        root=a.shoes[s].root
        for child in root.children:
            child.material_slots[0].material=texcloth('Shoe '+shoe,shoe,.591,113)
            child.material_slots[1].material=asmat(trim)
        for k in range(4):
            y=-.065-.016*k;z=-.0011-.003*k
            line('Laces',[(-.03,y,z-.004),(0,y-.002,z+.009),(.032,y,z-.004)],.0022,trim,root)
    if i==42:
        daypack(a,'e05d8d',1.132)
        m=texcloth('Wool cap','ddc6be',.61,94)
        ring=texcloth('Ribbed edge','cbbeb2',.743,86)
        o=empty('Knit hat',(0,.022,.027),a.face,rot=(-12,-13,2))
        lathe('Knitted cap',[(.045,.1,.098),(.056,.114,.121),(.088,.107,.124),(.143,.108,.12),(.201,.083,.105),
              (.242,.027,.033),(.247,.01,.018)],m,o,n=48,soft=1)
        lathe('Cuff',[(.044,.116,.12),(.048,.127,.131),(.086,.125,.133),(.103,.122,.131),(.104,.109,.119)],ring,o,n=48,soft=1)
        ball('Pompom',(.022,.036,.255),.053,m,o)
        for u in angles(51):
            line('Rib',[(.126*cos(u),.131*sin(u),.05),(.122*cos(u),.132*sin(u),.1)],.0027,m,o)
        for s in (-1,1):
            for j in range(9):
                h=-.045+j*.016
                line('Dark locks',[(s*.081,h,.067),(s*.087,h,.021),(s*.094,h+.017,-.058),
                         (s*(.095+.014*cos(7*j)),h+.042,-.157-.024*cos(j*3))],.015,'302425',a.face,radii=[.97,1,.71,.12])
        dots=Batch('Pattern',a.body)
        for k in range(10):
            for j in range(16):
                u=pi*(j+.5+.33*(k%2))/16
                x=.191*cos(u);y=-.154*sin(u)+.007;z=-.044+.041*k
                dots.b((x,y-.019,z),(.008,.008,.008),'758397')
        dots.done()
        return
    m=a.torso.material_slots[0].material
    if i in (248,181,63):
        daypack(a,'20252d' if i!=63 else '404151',1.102 if i==248 else 1.023 if i==63 else .981)
        ball('Hood',(0,.084,.419),(.184,.118,.109),m,a.body)
        c=texcloth('Hood lining','b3b4b0' if i!=63 else 'ad9691',.776,41)
        line('Raised collar',[(.137*cos(q),.123*sin(q),.461+.016*sin(q)) for q in angles(36)],.036,c,a.body,loop=True)
        for s in (-1,1):
            line('Cord',[(s*.044,-.132,.492),(s*.048,-.158,.439),(s*.039,-.147,.298)],.004,c,a.body)
        if i==63:
            ball('Tie-back',(.008,.122,-.015),(.057,.05,.05),'261c1c',a.face)
            for k in range(9):
                line('Ponytail',[(.005,.121,.012),(.002,.133,-.043),(.024*cos(k*2),.157,-.084),
                    (.026*cos(k*2),.153,-.119-.018*sin(12*k))],.014,'24191c',a.face,radii=[1,1,.93,.04])
    if i in (181,248):
        # Long knit hem and drawstrings.
        lathe('Pouch and hem',[(-.104,.169,.142),(-.091,.2,.156),(-.056,.198,.157),
                (.017,.207,.163),(.084,.19,.145),(.183,.179,.132)],m,a.body,n=29,soft=1)
        for ob in a.body.children:
            if ob.name.split('.')[0] in ('Lapels','Shirt','Pocket'):
                ob.hide_render=True
        for s in (-1,1):
            line('Pouch piping',[(s*.159,-.105,.078),(s*.124,-.131,.022),(s*.108,-.139,-.036)],.005,'646776',a.body)
    if i==248:
        for obj1 in list(a.body.children):
            if obj1.name.startswith(('Lapels','Shirt','Neck','Pull-tab','Cord','Zip','Pocket','Raised collar')):obj1.hide_render=True
        lathe('Neck band',[(.419,.145,.136),(.475,.106,.113),(.512,.089,.091),(.539,.07,.076)],m,a.body,n=24,soft=1)
        line('Piping',[(0,-.157,-.072),(0,-.166,.014),(0,-.148,.21),(0,-.174,.363),(0,-.111,.488)],.0041,'6e6e71',a.body)
    if i==220:
        daypack(a,'444738',1.218)
        inside=texcloth('Pullover','93928d',.493,157)
        for s in (-1,1):
            for j in range(9):
                z=-.082+j*.0695
                r=1-.118*sin(j*.491)
                ball('Quilting',(s*.124,-.022,z),(.098*r,.139*r,.052),m,a.body,n=17,k=10)
            line('Open front',[(s*.105,-.167,-.114),(s*.084,-.151,.151),(s*.07,-.168,.353),(s*.069,-.123,.481)],.012,m,a.body)
        grid1=[]
        for z,r in [(-.108,.102),(-.043,.113),(.065,.101),(.213,.093),(.34,.081),(.456,.064),(.49,.058)]:
            for u in (-1,-.55,.0,.55,1):grid1.append((u*r,-.193+.026*u*u+.060*ease(z,.35,.49),z))
        panel=mesh('Gray jumper',grid1,grid(5,7),inside,a.body,smooth=True)
        thick(panel,.008);subdiv(panel,1)
        r=random.Random(220)
        for j in range(49):
            x=r.uniform(-.076,.08);z=r.uniform(.077,.112)
            line('Sidelight',[(x,-.062,.114),(x+.012,-.062,.136),(x-.024,-.039,z+.048),(x-.064,.003,z+.047)],
                 r.uniform(.007,.012),r.choice(['181718','2a211e','18181b']),a.face,radii=[.6,1,.51,.073])

def actors(tr):
    escorts();waiting_family();background()
    people={}
    for i,gender,scale,coat in [(181,'m',1.011,'b8b6b5'),(63,'f',1.018,'a18176'),(42,'f',.718,'29354f')]:
        a=Walker(i,gender=gender,coat=texcloth('Coat '+str(i),coat,.631,69),scale=scale)
        a.root.name='Boarding • '+str(i)
        clothing(a,i);people[i]=a
    boarding(people[181],people[63],people[42])


def duffle(a,s,c,large=False):
    b=empty('Bag | '+str(s),parent=a.root)
    m=texcloth('Duffle '+c,c,.562,97)
    k=texcloth('Binding '+c,'303022' if large else '211d20',.764,141)
    z=-.232
    lathe('Bag • fabric',[(-.262,.077,.098),(-.251,.095,.13),(-.228,.116,.136),
         (-.162,.118,.149),(-.073,.11,.135),(.012,.115,.133),(.191,.122,.152),
         (.23,.115,.14),(.258,.086,.126),(.265,.071,.095)],m,b,(0,0,z),n=22,rot=(90,0,0),soft=1,
          fn=lambda i,v,p:(p.x+.0056*sin(v*3.7+i*.391),p.y+.0057*sin(v*8+i*.651),p.z+.005*cos(v*4.7+i*.87)))
    for sign in (-1,1):
        y=sign*.148
        line('Binding',[(.1191*cos(u),y,z+.146*sin(u)) for u in angles(28)],.0113,k,b,bz=False,loop=True)
        line('Handles',[(sign*.094,-.146,z-.026),(sign*.091,-.135,z+.083),(sign*.06,-.126,z+.13),
                (sign*.02,-.057,-.005),(sign*.003,0,0),(sign*.027,.072,-.015),
                (sign*.056,.139,z+.115),(sign*.094,.145,z+.023)],.0121,k,b)
        box('Pocket',(sign*.085,0,z-.005),(.087,.273,.209),m,b,.041)
        line('Zip',[(sign*.127,-.123,z+.06),(sign*.131,0,z+.057),(sign*.127,.125,z+.067)],.0032,k,b)
        box('Buckles',(sign*.117,-.133,z+.07),(.011,.034,.03),'807b72',b,.003)
    line('Spare strap',[(0,-.233,z+.069),(-s*.119,-.169,z-.065),(-s*.113,0,z-.191),
            (-s*.117,.145,z-.088),(0,.233,z+.055)],.0113,k,b)
    b.scale=(1.027,1.043,.952) if large else (.834,.772,.811)
    return b
def waiting_family():
    # Five metres of road, two hand-carried bags of visibly different mass.
    positions={
     220:[(1,-.245,10.298),(17,-.191,10.081),(33,-.156,9.856),(49,-.015,9.636),
          (64,.129,9.372),(82,.343,9.131),(103,.627,8.961),(120,.788,8.847)],
     248:[(1,-.573,11.391),(22,-.528,11.135),(39,-.531,10.826),(57,-.495,10.48),
          (73,-.446,10.159),(90,-.362,9.929),(105,-.227,9.716),(120,-.112,9.518)],
     241:[(1,-.632,12.858),(24,-.62,12.592),(45,-.584,12.16),
          (67,-.539,11.871),(90,-.59,11.358),(120,-.669,10.743)]}
    specs=[(220,'m',1.061,'272530',.831,.41),(248,'m',1.044,'999b9e',.896,.59),(241,'f',1.025,'646875',.935,.071)]
    for i,gender,k,cloth,stride,offset in specs:
        a=Walker(i,gender=gender,scale=k,coat=texcloth('Queue '+str(i),cloth,.637,103))
        a.root.name='Boarding • '+str(i)
        if i!=241:clothing(a,i)
        if i==241:
            for ob in a.body.children:
                if ob.name.startswith('Skirt'):ob.hide_render=True
            for s in (-1,1):a.rig.objects['leg',s].material_slots[0].material=texcloth('Dark denim','252d43',.643,94)
            a.hands={s:Hand(s,a.root,'civilian',False) for s in (-1,1)}
            daypack(a,'644341',.93)
            for h in [o for o in a.root.children if 'Wrist | secondary' in o.name]:
                for v in h.children:v.hide_render=True
        steps=Steps(a,positions[i],stride,offset)
        if i==241:
            bags={1:duffle(a,1,'20242b')}
            sling=empty('Over-shoulder tote',parent=a.body)
            red=texcloth('Maroon','96303e',.498,88)
            box('Gym bag',(-.297,.019,-.146),(.209,.453,.333),red,sling,.071)
            for j in (-1,1):
                line('Handle',[(-.341,j*.139,-.074),(-.306,j*.156,.16),
                          (-.169,j*.093,.432),(-.145,.0,.487)],.026,red,sling)
        else:
            bags={-1:duffle(a,-1,'565433' if i==220 else '151a27',i==220)}
            if i==220:bags[1]=duffle(a,1,'233949')
        for f in Set.frames(1):
            (x,y),ph=steps.sample(f)
            t=timeat(f)
            if i==220:
                yaw=path(f,(1,4),(24,11),(43,26),(68,44),(79,54),(97,67),(110,74),(120,76))
                head=path(f,(1,21),(31,29),(45,11),(64,17),(98,7),(120,-2))
            elif i==248:
                yaw=path(f,(1,-4),(21,-3),(40,6),(62,-3),(76,13),(99,23),(120,34))
                head=path(f,(1,12),(21,9),(49,-12),(68,0),(86,-3),(105,4),(120,15))
            else:yaw=-.54+4.662*sin(2.1*t);head=5.758*sin(1.63*t)
            m=gait(ph,False,stride,.663,lean=3.57+1.81*ease(f,84,120))
            steps.plant(np.array([x,y]),yaw,m['feet'])
            for s,bag in bags.items():
                mass=(i==220 and s==-1)
                v=1 if s==1 else -1
                f1=v*cos(pi2*ph-.437)
                f2=v*sin(pi2*ph-.61)
                rel=V((s*(.312+.012*f2),-.087+.058*f1,.797+.009*f2))
                h=rel+m['hip']-V((0,0,HIP))
                rot=fingers_along((-.152*s,.015,-1),(.98*s,.015,-.12))
                m['arms'][s]=(h,rot,[.822,.77,.737,.825,.657],.036,(s*.331,.676,-.284))
                put(bag,f,h+V((-.038*s,-.034,-.084)),(-3.976*f1-.913*f2,-s*(7+1.893*f1),
                        (5.2*sin(t*3)+4.73*cos(t*3.114))*(.68 if mass else 1)))
            if i==241:
                m['arms'][-1]=((-.21,-.208,1.068),fingers_along((.229,.083,1),(-.68,-.632,.13)),.64,.048,(-.581,.303,-.982))
                put(sling,f,(.003,.017*sin(t*3.66),.004*cos(t*5.414)),(-4*sin(t*2.873),1,1.23*cos(t*3.14)))
            a.pose(f,(x,y,0),(0,0,yaw),head=(-8+3.172*cos(t*2.474)+9.746*ease(f,63,110),2*cos(t*2),head),**m)
        print('WAIT',i,a.maxext,len(a.warnings),flush=True)


def escorts():
    for i,(x,y,yaw,k) in enumerate([(-1.469,7.583,46,1.177),(-1.567,12.205,36,1.073),
            (1.12,11.095,-28,1.085),(-1.123,21.026,38,1.052)]):
        if i in (0,2):
            a=Actor('soldier',fine=False,armed=True)
            a.scale=k;a.root.scale=(k,)*3
        else:
            a=Walker(77+i,'guard','m',camo(),k,uniform=True)
            for side in (-1,1):a.rig.objects['leg',side].material_slots[0].material=camo()
        a.root.name='Escort • '+str(i)
        for s in (-1,1):
            box('Pockets',(s*.092,-.17,.296),(.131,.039,.132),camo(),a.body,.014)
            box('Pouch flap',(s*.097,-.194,.338),(.133,.019,.051),camo(),a.body,.009,(7,0,s*3))
            lathe('Overboot',[(.036,.053,.066),(.077,.057,.073),(.096,.06,.07),(.183,.054,.073)],
                '27291e',a.shoes[s].root,n=18,soft=1)
        for f in Set.frames(2):
            t=timeat(f)
            k=ease(f,31,47)
            walkout=sin(t*2.04+i)
            h=(.011*sin(t*.841+2.86*i),-.012,.862)
            yaw1=yaw
            feet=stance(.158 if i!=2 else .188)
            for s in (-1,1):feet[s]=((.163*s,-.061*s,ANK),(0,0,13*s),(s*.163,-1,0))
            torso=(2.241+.517*walkout,1.214*cos(t*1.54+i),-.56)
            head=(-6+1.54*sin(t*1.39+i),-1.34,8.156*cos(t*1.423+i)+(7.4 if i==0 else -8))
            arms=None
            p=V((-.041,-.252,1.092+.006*walkout))
            q=Q((39.1+1.65*walkout,3,18+3.379*cos(t*1.47)))
            if i in (1,3):
                q=Q((43.514+1.24*walkout,4,-5.948+1.34*cos(t*1.47)))
                p=V((-.052,-.216,1.134+.003*walkout))
            if i==0:
                q=Q((42.1+.81*walkout,5,-2.973+2.157*cos(t*1.086)))
                p=V((-.027,-.232,1.122+.004*walkout))
                feet[1]=((.16,-.114,ANK),(0,0,12),(.13,-1,0))
            if i==2:
                # Gesture up and across the queue. Keep the other hand on the prop.
                yaw1=-29-18*k
                h=(.021*k,.004,.849)
                torso=(3.51,-2.36*k,-4-5*k)
                head=(-2-.407*walkout,-3.68,7.49*sin(t*1.8)+11*k)
                p=V((.07,-.228,1.103-.028*k));q=Q((56,3,23.81+2.14*walkout))
                adj=q@V((.047,-.206,.004))
                shoulder=V(h)+Q(torso)@V((-.191,0,.431))
                p1=V((-.118,-.368,.97)).lerp(shoulder+V((-.312,-.365,.191+.032*cos(t*5.378))),k)
                q1=interp((25,-51,14),fingers_along((-.649,-.711,.297),(-.276,.73,.751)),k)
                arms={-1:(p1,q1,.665-.572*k,.288,(-.612,.081,-1)),
                      1:(p+adj,q@Q((-14,152,-19)),.701,.069,(.578,.64,-1))}
                if f==1:p1.y=-.376
            a.pose(f,(x,y,.001),(0,0,yaw1),hip=h,torso=torso,feet=feet,head=head,weapon=(p,q),arms=arms)
        print('ESCORT',i,a.maxext,flush=True)
    lens=bpy.data.materials['Mask lenses']
    p=next(n for n in lens.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    socket(p,'Emission Color',color('8994a4'));socket(p,'Emission Strength',.114)


def background():
    # Two queues, one crossing to another coach. Preserve the red bag in the
    # middle and the white jacket with the ochre case going in the opposite direction.
    specs=[
      (302,'m',1.067,'4a4033',(-.663,15.34),(-.787,13.294),'strap'),
      (303,'f',1.021,'3b3340',(-.306,16.517),(-.43,14.591),'red'),
      (307,'m',1.046,'cac5bd',(.486,16.093),(1.072,18.452),'ochre'),
      (309,'m',1.019,'45423d',(1.013,15.097),(1.18,16.503),'return'),
      (314,'f',.995,'59585f',(-.167,17.883),(-.592,15.771),'side'),
      (317,'m',1.049,'293545',(-.57,18.657),(-.742,16.717),'carry'),
      (321,'f',1.014,'353339',(.202,19.042),(-.097,16.58),'side'),
      (324,'f',.965,'90867c',(-.311,19.971),(-.199,18.227),'strap'),
      (338,'m',1.053,'4f5363',(.609,20.316),(.241,19.343),'carry'),
      (331,'f',.965,'25212a',(.065,21.42),(-.069,20.24),'strap'),
      (326,'m',1.049,'696460',(.947,21.632),(.777,20.763),'side'),
      (334,'m',1.04,'6a5b5e',(.375,22.667),(.291,21.636),'carry'),
      (345,'m',1.069,'434142',(1.312,22.802),(1.135,21.972),'strap'),
      (349,'f',1.015,'4a4344',(-.464,23.456),(-.412,22.674),'side'),
      (358,'m',1.038,'4e5056',(.593,23.931),(.476,23.194),'carry'),
      (355,'f',1.028,'806965',(1.664,24.217),(1.423,23.51),'side'),
      (363,'m',1.066,'464534',(.128,24.913),(.04,24.013),'carry'),
      (367,'m',1.009,'282732',(1.183,25.339),(1.063,24.606),'strap'),
      (369,'f',.987,'343332',(.871,26.674),(.701,25.724),'carry'),
      (375,'f',1.05,'897d79',(2.314,26.77),(2.138,25.719),'side'),
      (379,'m',1.07,'444138',(1.71,27.649),(1.161,26.697),'side')]
    for j,(idx,gender,k,c,p0,p1,style) in enumerate(specs):
        a=Walker(idx,gender=gender,coat=texcloth('Queue • '+c,c,.67,67),scale=k)
        a.root.name='Line • '+str(idx)
        r=random.Random(idx)
        reverse=style in ('ochre','return')
        p=np.array(p0);q=np.array(p1)
        if style in ('ochre','strap','return','carry'):
            daypack(a,'46483a' if idx==307 else r.choice(['363032','3c3227','272c32']),r.uniform(.886,1.194))
        pc=p*.514+q*.486+[.037*cos(3.1*j),.024]
        if idx==307:pc=np.array([.763,17.041])
        if idx==303:pc=np.array([-.307,15.54])
        stride=r.uniform(.731,.899)
        steps=Steps(a,[(1,*p),(53+j%7,*pc),(120,*q)],stride,(.527*j+.198)%1)
        bag=None;hold=-1 if j%3 else 1
        if style in ('carry','side','ochre'):
            bag=duffle(a,hold,'896835' if style=='ochre' else '574542' if j%2 else '302c2d')
            if style=='ochre':
                hold=-1;bag.scale=(.846,.915,.973)
        if style=='red':
            bag=duffle(a,1,'b72238',True)
            bag.scale=(1.144,1.096,1.118)
        if idx in (303,307):
            for ob in a.body.children:
                if ob.name.startswith('Skirt'):ob.hide_render=True
            for s in (-1,1):a.rig.objects['leg',s].material_slots[0].material=texcloth('Indigo','2d3544',.634,93)
        front=degrees(atan2(q[0]-p[0],p[1]-q[1]))
        for f in Set.frames(1):
            (x,y),ph=steps.sample(f)
            t=timeat(f)
            yaw=front+4.193*sin(1.947*t+j*4)
            if idx==309:yaw=path(f,(1,116),(25,137),(56,178),(120,168))
            if idx==307:yaw=path(f,(1,157),(38,179),(120,151))
            m=gait(ph,False,stride,.637,lean=3.77+.993*cos(j*1.87))
            steps.plant(np.array([x,y]),yaw,m['feet'])
            if style=='strap':
                for s in (-1,1):
                    m['arms'][s]=((.16*s,-.197,1.104+.012*sin(6.1*ph)),fingers_along((-.324*s,.42,.82),(s,-.7,.02)),.61,.246,(s*.417,.486,-.858))
            if bag and style!='red':
                s=hold;hand=V((.312*s,-.081-.057*sin(pi2*ph),.792+.009*cos(6.283*ph)))
                m['arms'][s]=(hand,fingers_along((-.057*s,.045,-1),(s,.018,-.037)),.686,.136,(s*.46,.873,-.168))
                put(bag,f,hand+V((-.026*s,.01,-.078)),(5.166*sin(pi2*ph-.4),-6.14*s,5.17*cos(t+j)))
            if style=='red':
                put(bag,f,V((.055+.016*cos(t*3.377),-.318,1.275+.015*sin(pi2*ph))),(-4.31*sin(t),8.19,87))
                for s in (-1,1):
                    m['arms'][s]=((.121*s,-.294,1.184),fingers_along((-s,.233,.121),(.03,-.6,.7)),.614,.23,(.61*s,.31,-.741))
            a.pose(f,(x,y,.0),(0,0,yaw),head=(-6.318+5.413*sin(j*2.71+1.53*t),3*cos(j+1.617*t),
                   12.327*sin(t*1.611+j*4.53)+8.322*cos(j*1.231)),**m)
