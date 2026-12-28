"""C25. The spent canopy trails behind Nagi. The released bag and two risers
separate, rotate and land on it. The folds and lines have the same moving seam.
"""
from harness import *

def bake_shape(o,f,v):
    if not o.data.shape_keys:
        first=o.shape_key_add(name='Unclipped')
        o.data.shape_keys.use_relative=False
        first.interpolation='KEY_LINEAR'
    else:
        k=skey(o,'Release %03d'%f,v)
        k.interpolation='KEY_LINEAR'
    sk=o.data.shape_keys
    sk.eval_time=sk.key_blocks[-1].frame
    key(sk,f,'eval_time')

def curve_mesh(x,rad):
    ux=np.gradient(x,axis=1)
    norm=lambda v:v/(1e-8+np.linalg.norm(v,axis=-1,keepdims=True))
    ux=norm(ux)
    uz=norm(np.cross(ux,[1.,0.,0.]))
    uy=np.cross(uz,ux)
    t=np.arange(6)*2*pi/6.
    return (x[:,:,None,:]+rad*(uy[:,:,None,:]*np.cos(t)[:,None]+uz[:,:,None,:]*np.sin(t)[:,None])).reshape(-1,3)

class Silk:
    def __init__(self):
        # A gathered throat opening into a series of crumpled cells on the grass.
        self.o=None;self.strand=None
        self.nx=109;self.ny=145
        self.indices=[2,13,25,42,74,87,103,107]
        u,v=np.meshgrid(np.linspace(0,1,self.nx),np.linspace(0,1,self.ny))
        def fade(a,b):
            t=np.clip((v-a)/(b-a),0,1)
            return t*t*(3-2*t)
        plus=np.cos;wave=np.sin
        self.u=u;self.v=v
        soft=fade(.002,.237);fan=fade(.092,.602);tail=fade(.235,.463)
        # The pan has enough parallax to see into the peaks and valleys.
        span=.065+.081*soft+.541*fan+.094*wave(13.71*v)*fan
        flute=wave(59.2*u+3.077*v+1.136*plus(v*23.11)+.566*wave(31*u-17*v))
        fine=wave(157*u+.57*wave(v*53+u*27)+.657*plus(v*12.96))
        peak=wave(21.41*u+2.931*wave(9.62*v)+1.13*plus(21.37*v-3.112*u))
        roll=plus(56*v+5.16*plus(11.98*u)+1.29*wave(33.15*u+18.36*v))
        rumple=wave(111*v+.71*wave(u*49)+2.61*plus(39.28*v-14.8*u))
        self.fold=.021*flute+.0106*fine+.0197*peak+.0101*roll+.00571*rumple
        drape=(2*u-1)*span+.0491*soft*plus(32*v-7.5*u)+.014*soft*flute
        self.side=drape
        self.x=.903+.162*fan+.145*wave(v*11.1)*fan+drape
        self.y=.592+1.713*fade(.293,.997)+.142*fan*wave(13.97*u+.218*v)-.226*drape+.075*tail*roll+.02*tail*rumple
        self.z=np.maximum(.019,.113+.037*plus(14.56*v+3.7*u)+.057*peak+.047*flute+.041*roll+.021*rumple+.013*fine)
        self.z=.019+(self.z-.026)*(1-.82*fade(.947,1))*(.251+.749*(1-abs(2*u-1)**6))
        self.fan=fan;self.tail=tail
    def frame(self,f,anchor):
        u,v=self.u,self.v
        # As the pack descends, free length gathers at its throat. Delayed
        # compression travels progressively down the folds to the stationary skirt.
        t=np.clip((f-33.4-v*14)/10.61,0,1)
        fall=t*t*(1.61-.61*t)
        t=np.clip((f-43.88-v*11)/7.1,0,1)
        bounce=np.sin(t*pi)
        r=np.clip(v/.37,0,1)
        swipe=np.clip((f-27.1-v*21)/12,0,1)
        lift=.024*np.sin(swipe*pi)
        knot=np.asarray(anchor)
        gather=fall*np.sin(35.23*v+13*u)
        x=knot[0]+(self.x-knot[0])*r+self.side*(1-r)+.033*lift-.094*r*(1-r)+.022*fall*(1-r)*np.sin(27*v+2*u)
        y=knot[1]+(self.y-knot[1])*r-.227*self.side*(1-r)+self.fold*(1-r)*.83+.031*gather*(1-r)
        z=(1-r)**1.217*(knot[2]+.009)+r*self.z
        z+=r*(1.-r)*(.396*fall+.147*gather+.221*bounce+.17*self.fold)+self.fold*(.7*r+.341*fall)
        z+=lift*(1-r)
        p=np.stack([x,y,np.maximum(.014,z)],axis=-1)
        # Air left in one outer cell creates a low ridge. Other side drops away.
        p[:,:,2]+=.063*np.exp(-((v-.577)/.082)**2-((u-.373)/.236)**2)
        pts=p.reshape(-1,3)
        lines=p[:,self.indices,:].transpose((1,0,2)).copy()
        t=np.arange(len(self.indices))[:,None]
        w=np.exp(-((v[:,self.indices].T-.469)/.138)**2)
        lines[:,:,0]+=.053*w*np.sin(t*4.68+v[:,self.indices].T*12.178)
        lines[:,:,2]+=.0056+.026*w
        lines[:,:,1]-=.005
        vtx=curve_mesh(lines,.0018)
        if self.o is None:
            m=texcloth('Fallen sail • oxide blue','3e4b55',.487,81)
            face=texcloth('Sail • bias','495761',.441,112)
            wall=texcloth('Sail • seams','677377',.376,151)
            hem=texcloth('Sail • binding','26383d',.437,64)
            ids=[3 if i in (0,1,105,106) or j in (1,141,142) else 2 if i%12==0 else int(i//12%3==1)
                for j in range(self.ny-1) for i in range(self.nx-1)]
            self.o=mesh('Deflated canopy',pts,grid(self.nx,self.ny),[m,face,wall,hem],smooth=True,mid=ids)
            subdiv(self.o,1);thick(self.o,.0017)
            fs=[]
            for j in range(len(lines)):
                fs.extend(tuple(i+6*j*self.ny for i in face) for face in walls(self.ny,6))
            self.strand=mesh('Loose suspension lines',vtx,fs,texcloth('Fallen suspension lines','b5b6ae',.538,481),smooth=True)
        bake_shape(self.o,f,pts);bake_shape(self.strand,f,vtx)

def pack_motion(f,hip,q):
    # Height in metres; preserve downward velocity until the fabric cushions it.
    slip=ease(f,23.73,32.88)
    lag=ease(f,25,42.7)
    drift=ease(f,36.7,46.741)
    move=.5*9.81*(max(0.,f-33.214)/24.)**2
    airborne=sat((f-33.214)/10.243)
    bounce=.036*sin(pi*sat((f-43.918)/4.363))+.008*sin(pi*sat((f-48.281)/3.48))
    base=hip+q@V((.018*slip,.234+.056*slip,.245-.054*slip))
    p=base.lerp(V((.822,.571,1.084)),lag)
    p.x-=.038*sin(pi*drift);p.y+=.016*sin(pi*drift)
    p.z=max(.106,p.z-move)+bounce
    b=interp(q,Q((-82.1,-5.44,-2.86)),ease(f,34.05,45.49))
    b=b@Q((-13.22*slip*(1-lag)+4.293*sin(pi*drift),3.811*sin(airborne*pi),6.6*airborne))
    return p,b


class Riser:
    def __init__(self,s):
        self.s=s
        self.top=ring(None,s)
        self.bottom=ring(None,s)
        self.clasp=buckle_part(None,s)
        for fitting in (self.top,self.bottom):
            steel=nylon()[4]
            for j in [-1,1]:
                box('Buckle bar',(0,-.004,.022*j),(.062,.006,.0061),steel,fitting,.002)
            box('Buckle roller',(0,-.006,-.008),(.059,.007,.006),steel,fitting,.002)
        label='L' if s>0 else 'R'
        self.web=Strip('Load bearing pad • '+label,s,13)
        self.belt=Strip('Waistband • '+label,s,6,1)
        self.lap=Strip('Leg tape • '+label,s,9,1)
        self.tag=Strip('Adjustment • '+label,s,5,2)
    def frame(self,f,hip,q,p,b,arm):
        s=self.s
        def T(x,y,z):return hip+q@V((s*x,y,z))
        def B(x,y,z):return p+b@V((s*x,y,z))
        wrist=V(arm[6:9]);elbow=V(arm[3:6]);shoulder=V(arm[:3])
        g=Matrix([arm[9:12],arm[12:15],arm[15:18]])
        grip=wrist+g@V((0,-.071,-.029))
        axis=V((0,0,1));out=q@V((s,0,0));front=q@V((0,-1,0))
        # Loosen at the waist, lift against the shoulders, pull clear at the elbow.
        apart=ease(f,7,15.6)
        pull=ease(f,13,26)
        slide=ease(f,22,30)
        release=ease(f,28,35)
        cast=ease(f,38.155,46.65)
        twist=ease(f,31,44.22)
        low=ease(f,25.3,36)
        push=ease(f,31,36)
        flip=ease(f,24,33)
        hi=B(.112,-.025,.151)
        lo=B(.128,-.038,-.118)
        w=q@V((1,0,0))
        # Load strap. The hand slides up the padding before taking its weight.
        cover=T(.148+.027*slide,.121,.524+.036*slide)
        middle=T(.139+.044*slide,.017,.544+.049*slide)
        lip=T(.123+.082*slide,-.091,.526+.058*slide)
        hook=T(.114+.091*slide,-.148,.463+.047*slide)
        pad=T(.118+.075*pull,-.156-.041*pull,.39+.037*pull)
        curve=T(.122+.068*pull,-.158-.026*pull,.331+.051*pull)
        reach=T(.125+.058*pull,-.129-.042*pull,.231+.089*pull)
        edge=T(.107+.064*apart+.028*pull,-.127-.031*apart+.012*slide,.144+.047*pull)
        latch=T(.174+.046*apart+.067*low,-.093-.031*apart+.072*low,.046-.087*low)
        flank=T(.209+.013*apart+.037*low,.002+.124*low,.021-.093*low)
        back=T(.186,.117+.087*low,.024-.043*low)
        base=[hi,cover,middle,lip,hook,pad,curve,reach,edge,latch,flank,back,lo]
        for j,t0,t1 in [(8,14,18),(7,18,22),(6,22,25),(5,25,28),(4,28,32)]:
            blend=exp(-((f-(t0+t1)/2.)/((t1-t0)*.88))**2)
            tgt=grip+axis*(.063*((t0+t1)/2-f)/(t1-t0))
            base[j]=base[j].lerp(tgt,blend)
        # One path over the deltoid, then around the outer jacket. Contact with
        # the hand lasts three frames longer than the contact with the shoulder.
        palm=grip.lerp(V((.901+s*.246,.516-.085*s,.156)),cast)
        bridge=T(.266,.154,.523).lerp(hi.lerp(palm,.302)+axis*.028,release)
        lift=T(.299,.036,.491).lerp(hi.lerp(palm,.591)+axis*.039,release)
        knot=palm.lerp(lift,.343)
        hang=palm.lerp(lo,.573)+front*.061-axis*(.141+.071*low)
        sweep=[hi,bridge,lift,knot,palm,palm.lerp(hang,.116)+out*.014,palm.lerp(hang,.352)+out*.032,
               palm.lerp(hang,.743)+out*.023,hang,hang.lerp(lo,.38),hang.lerp(lo,.72),
               hang.lerp(lo,.94),lo]
        tail=V((.846,.538,.0))
        def Z(x,y,z):return tail+V((s*x,y-.078*s,z))
        ground=[hi,Z(.16,.294,.218),Z(.224,.238,.243),Z(.271,.156,.201),
                Z(.296,.014,.173),Z(.309,-.066,.121),Z(.297,-.111,.094),
                Z(.277,-.161,.057),Z(.213,-.194,.066),Z(.183,-.226,.096),
                Z(.148,-.197,.165),Z(.128,-.132,.211),lo]
        points=[]
        for j,v in enumerate(base):
            start=[22,26.8,27,26,24.5,27,27,26.5,26,25.4,25.1,26,23][j]
            stop=[33,32.6,32.7,32,29.3,31.4,31.6,31.4,32,32.7,32.6,32.4,34][j]
            stretch=ease(f,start,stop)
            a=v.lerp(sweep[j],stretch)
            if j in (7,8,9,10):
                a+=out*(.059*sin(stretch*pi))
            a=a.lerp(ground[j],ease(f,38.74+.263*cos(j),46.511+.716*sin(j+.33*s)))
            a.z=max(.046,a.z)
            points.append(a)
        side=interp(q,b,twist)
        g0=side@V((1.,.091*s,.016))
        g1=side@V((.814,.19*s,-.164*s))
        g2=side@V((.184,.876*s,.036))
        dirs=[g0]*7+[g1]*2+[g2]*2+[g1,g0]
        self.web.cuffs=[(np.asarray(shoulder),np.asarray(elbow),.109,.103),
                        (np.asarray(elbow),np.asarray(wrist),.103,.081)] if f<=38 else []
        self.web.frame(f,points,dirs,.848)
        # Polished steel hardware and the narrow loose ends.
        rot=interp(q@Q((-19,6*s,16*s)),b@Q((22,76*s,12*s)),ease(f,26,43.36))
        hook=points[4].lerp(points[5],.612*(1-ease(f,20,27)))+rot@V((0,-.013,.002))
        put(self.top,f,hook,rot,.764)
        self.tag.cuffs=self.web.cuffs
        trim=[points[4],hook+rot@V((0,-.015,-.032)),points[5]+rot@V((0,-.013,0)),
              points[5].lerp(points[6],.42)+rot@V((0,-.013,0)),points[6]+rot@V((0,-.016,-.015))]
        self.tag.frame(f,trim,[g0]*5,1.032)
        # Short connecting belt under each hand; socket opens before the hands rise.
        anchor=points[8]
        openclip=ease(f,6,13)
        tape=T(.017+.114*openclip,-.201+.012*openclip,.147+.015*openclip)
        grip_adj=grip+q@V((-.029*s,.0,-.009))
        tape=tape.lerp(grip_adj,ease(f,9,14))
        tape=tape.lerp(anchor-out*.035+front*.038-axis*.117,ease(f,14,20))
        tape=tape.lerp(anchor+out*(.045+.039*sin(f*.621+s))-axis*.149+front*.004,release)
        tape=tape.lerp(Z(.116,-.187,.077),ease(f,37,43))
        tape.z=max(.029,tape.z)
        belt=[anchor,anchor.lerp(tape,.218)+front*.014,anchor.lerp(tape,.512)+front*.022-axis*(.016*apart),
              anchor.lerp(tape,.784)+front*.009,tape.lerp(anchor,.071),tape]
        self.belt.frame(f,belt,[axis.lerp(g0,.846*pull)]*6,.987)
        put(self.clasp,f,tape,interp(q,b,twist)@Q((4-6*pull,s*(8*apart-64*pull),s*11*cast)),1.012)
        # Lower retaining strap and the rectangular tang. The free lower end is
        # pulled around the outside of the thigh; it cannot stretch through a knee.
        hitch=points[9]
        fr=-.146-.031*(s>0)
        lower=[hitch,T(.179,-.123,-.012),T(.152,fr+.008,-.053),T(.086,fr,-.136),
               T(.055,fr+.01,-.144),T(.048,fr+.011,-.126),T(.089,fr-.007,-.084),T(.131,fr-.028,-.026),hitch]
        loose=[hitch,hitch+out*.01-axis*.079,hitch+out*.014-axis*.155,hitch+out*.008-axis*.21,
               hitch-front*.071-axis*.232,hitch-front*.121-axis*.185,hitch-front*.119-axis*.087,
               hitch-front*.079-axis*.026,lo]
        idle=[hitch,Z(.211,-.219,.087),Z(.226,-.227,.065),Z(.275,-.204,.043),Z(.308,-.15,.036),
             Z(.267,-.079,.05),Z(.212,-.063,.095),Z(.165,-.079,.142),lo]
        for i,a in enumerate(lower):
            u=ease(f,24-.144*i,35-.68*abs(i-4))
            shift=.137*sin(pi*u)
            v=a.lerp(loose[i],u)+front*shift
            if i==8:v=hitch.lerp(lo,ease(f,30,37))
            v=v.lerp(idle[i],ease(f,37.64,44.486+.531*cos(i)))
            if s<0 and i in (1,2,3,4,5,6,7):v+=out*(.061*exp(-((f-30.3)/2.4)**2))
            v.z=max(.034,v.z)
            lower[i]=v
        lower[0]=hitch
        self.lap.frame(f,lower,[side@V((1,0,-.553*s))]*9,1.161)
        ringrot=interp(q@Q((-7,s*42,s*29)),b@Q((14,s*68,s*71)),ease(f,15,43))
        put(self.bottom,f,lower[2]+ringrot@V((0,-.011,-.004)),ringrot,.791)

def drop(data):
    for name in ['Hood • pull back','Rolled hood seam']:
        hood=bpy.data.objects[name]
        vs=np.array([v.co[:] for v in hood.data.vertices])
        depth=np.clip((vs[:,1]+.061)/.122,0,1)
        vs[:,0]*=(1.-.327*depth);vs[:,1]*=(1.-.187*depth);vs[:,2]-=.011*depth
        flatten=skey(hood,'Under the pack',vs)
        for f in range(1,42):
            flatten.value=1.-ease(f,26,34)+.057*sin(pi*sat((f-34)/6))
            key(flatten,f,'value')
    pack=bag()
    pack.name='Released container'
    sides=[Riser(s) for s in [-1,1]]
    silk=Silk()
    for f in range(1,55):
        h=data['pose'][f-1]
        hip=V(h[:3]);q=Q(h[4:7])
        p,b=pack_motion(f,hip,q)
        put(pack,f,p,b,(.816,.476,.667))
        for r in sides:r.frame(f,hip,q,p,b,data['glove'+str(r.s)][f-1])
        silk.frame(f,p+b@V((0,.069,.041)))
