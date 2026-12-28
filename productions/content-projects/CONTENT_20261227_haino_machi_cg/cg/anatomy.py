"""Joint-space animation, custom garments and articulated hand controls.
All coordinates measured in metres, +X anatomical left, -Y forward, +Z up.
Hand origin is the wrist, fingers along -Y, palm down at identity.
"""
from stage import *

def Q(angles=(0,0,0)):
    if isinstance(angles,Quaternion):return angles.copy()
    return Euler(deg(angles),'XYZ').to_quaternion()
def ax(i,d):
    return Quaternion(((1,0,0),(0,1,0),(0,0,1))[i],R(d))
def interp(a,b,f):return Q(a).slerp(Q(b),sat(f))
def spin(t,*points):
    if t<=points[0][0]:return Q(points[0][1])
    for (t0,p),(t1,q) in zip(points,points[1:]):
        if t<=t1:return interp(p,q,ease(t,t0,t1))
    return Q(points[-1][1])
def reach(p,q,h,l1,l2):
    """Two-link IK with an explicit bend pole. Holds contact and reports over-extension."""
    p=V(p);q=V(q)
    d=q-p;L=max(.0001,d.length)
    d.normalize()
    n=V(h)-d*d.dot(V(h))
    if n.length<.001:n=d.orthogonal()
    n.normalize()
    scale=max(1,L/(l1+l2)*1.0004)
    x=(L*L+(l1*l1-l2*l2)*scale**2)*.5/L
    y=sqrt(max(0,(l1*scale)**2-x*x))
    return p+d*x+n*y,scale
def fingers_along(forward,back):
    y=unit(-V(forward));x=unit(y.cross(V(back)));z=x.cross(y)
    return Matrix((x,y,z)).transposed().to_quaternion()
def relaxed(s):return (85,-5*s,s*76)
def shoe_raised(amount):return (.177*sin(R(amount))+.079*(cos(R(amount))-1)) if amount>0 else -.065*sin(R(amount))
def texcloth(label,c,grain=.41,scale=98):
    m=mat(label,c,.80,grain=.72*grain,scale=scale*1.9,bump=.00052,luster=.074)
    t=m.node_tree
    for u in t.nodes:
        if u.type=='TEX_COORD':
            for tex in t.nodes:
                if tex.type=='TEX_NOISE':t.links.new(u.outputs['Generated'],tex.inputs[0])
    return m

@lru_cache(None)
def turnover_keys():
    return jget(SRC/'turnover.json')
def turnover_state(s,f):
    return turnover_keys()[str(min(73,max(43,f or 43)))][int(s>0)]

@lru_cache(None)
def clasp_keys():
    return jget(Path(__file__).with_name('clasp.json'))
def clasp_state(s,f):
    table=clasp_keys()
    return table[str(99 if f<=100 else min(f,117))][int(s>0)]

@lru_cache(None)
def prop_hands():
    return jget(SRC/'prop_fit.json')

def prop_hand(s,t):
    table=prop_hands()
    if s>0:
        h=table['support'].copy()
        u=ease(t,2.62,2.381)
        h[0]+=u*11.;h[2]-=u*84.
        for j in range(6,18):h[j]*=1-u*.747
        return h
    h=list(path(t,(.084,table['reach']),(.734,table['turn']),(1.476,table['firm'])))
    u=ease(t,.084,.734)
    w=sin(u*pi)**.821*(1-u)
    h[0]-=28.46*w;h[1]+=17.773*w
    return h

class Hand:
    def __init__(self,s,parent,style='mitt',fine=True):
        self.s=s
        self.root=o=empty(('L' if s>0 else 'R')+' • wrist',(0,0,0),parent)
        self.style=style
        glove=style in ('mitt','soldier','doctor')
        bare=style=='mitt' or not glove or (Set.shot==26 and style=='soldier')
        m=mat('Protective latex','17242c',.30,grain=.15,scale=188) if style=='doctor' else texcloth('Worn glove','11131b')
        if Set.shot in (2,3):m=texcloth('Jersey glove','090911',.84,68)
        if style=='soldier':m=texcloth('Tactical glove','1c221f' if Set.shot==26 else '292d25')
        skinm=mat('Hands','896856' if Set.shot==18 else 'd3a48b',.64,grain=.10,scale=220)
        if Set.shot==26:skinm=mat('Hands • olive shadow','896454',.694,grain=.274,scale=109)
        if Set.shot in (2,3):
            skinm=mat('Hands • last light','eab69b',.639,grain=.182,scale=141,bump=.00022)
        if Set.shot in (22,24):
            skinm=mat('Skin • knuckles','c19b83',.486,grain=.164,scale=219,bump=.00019)
        if style.startswith('sick'):skinm=mat('Cold hands','495555',.786)
        nail=mat('Nail beds','b48673' if Set.shot==22 else 'c79080',.53)
        if not glove:m=skinm
        seam=texcloth('Hand seams','282b33')
        # The palm is sculpted in cross section from the cuff to the finger roots.
        if Set.shot in (2,3,4,7,9,13,16,22,24,25,26,31,32,35) or (style=='doctor' and Set.shot>=27):
            def dorsal(i,a,v):
                if v.y>0:
                    u=ease(v.z,-.011,.074)
                    for k in range(4):
                        dx=v.x-s*(k*.0193-.029)*(.463+.534*u)
                        v.y+=.00615*exp(-(dx/.0072)**2-((v.z-.076)/.011)**2)
                        v.y+=.00253*exp(-(dx/.0037)**2-((v.z-.052)/.029)**2)
                if style=='doctor':
                    v.x*=1.047
                    v.y*=1.2
                    v.y+=.0027*exp(-((v.z-.076)/.019)**2)
                return v
            lathe('Palm',[(-.026,.027,.025),(0,.030,.022),(.017,.032,.019),(.031,.035,.018),(.045,.040,.017),
                (.056,.042,.016),(.068,.042,.014),(.075,.041,.0137),(.081,.0405,.0125),
                (.086,.038,.011),(.092,.031,.006),(.095,.025,.002)],m,o,n=64,rot=(90,0,0),soft=2,fn=dorsal)
        else:
            lathe('Palm',[(-.026,.027,.025),(0,.030,.022),(.017,.032,.019),(.039,.041,.018),
                   (.070,.043,.015),(.086,.040,.013),(.092,.032,.008),(.097,.025,.003)],m,o,rot=(90,0,0),soft=1)
        ball('Thenar',(-s*.023,-.036,-.004),(.016,.028,.015),m,o,(7,3,20*s))
        if glove:
            lathe('Glove • elastic',[(-.021,.033,.029),(-.017,.034,.030),(.008,.032,.026),(.012,.031,.024)],m,o,rot=(90,0,0),soft=1)
            line('Glove • hem',[(.034*sin(a),-.005,.026*cos(a)) for a in angles(28)],.0011,seam,o,bz=False,loop=True)
            for j in [-1,1]:
                line('Stitch',[(j*.018,-.009,.017),(j*.022,-.04,.016),(j*.024,-.072,.012)],.00073,seam,o)
            if style=='doctor' and Set.shot>=27:
                lathe('Rubber fold',[(-.021,.032,.03),(-.011,.036,.03),(.002,.034,.028),(.008,.032,.027),(.017,.034,.025),(.02,.035,.024)],m,o,n=36,rot=(90,0,0),soft=2)
            if style=='soldier':
                box('Shell',(0,-.056,.015),(.061,.039,.011),m,o,.005)
                if Set.shot==26:
                    pad=mat('Knuckle guard','1d2020',.352,.139,grain=.471,scale=183,bump=.00028)
                    for k in range(4):
                        x=(k-1.5)*.0186
                        box('Rubber guard',(x,-.067,.019),(.0162,.029,.012),pad,o,.0053,(12,0,0))
                        for t in (0,1):
                            line('Raised detail',[(x+u,-.074+.005*t,.0246) for u in (-.006,0,.006)],.00067,pad,o)
                    box('Tape',(0,-.019,.02),(.057,.029,.008),pad,o,.0038,(6,0,0))
                    box('Emboss',(0,-.017,.0246),(.032,.019,.001),m,o,.00029)
        self.fingers=[]
        for j,(x,y,length,width) in enumerate([(-.029,.078,.075,.010),(-.009,.081,.083,.010),(.011,.079,.078,.0095),(.0295,.073,.063,.0086),(-.03,.028,.078,.0114)]):
            thumb=j==4
            base=(s*x,-y,-.005 if thumb else .001)
            chain=[];par=o
            for i,r in enumerate(((.39,.32,.29) if thumb else (.465,.286,.249))):
                phal=empty(('Thumb' if thumb else ['Index','Middle','Ring','Little'][j])+' • '+str(i+1),base,par)
                w=width*(1-i*.078);l=length*r
                if style=='doctor' and Set.shot>=27 and not (j==0 and i==2):w*=1.161 if i==0 else 1.108
                mm=m if i==0 or not bare else skinm
                rings=[(-w*.78,.42*w),(-w*.37,.88*w),(0,w),(l*.18,w),(l*.76,w*.87),(l*.92,w*.92),
                       (l+.33*w,.85*w),(l+.61*w,.58*w),(l+.76*w,.15*w)]
                lathe('Digit',rings,mm,phal,n=12,rot=(90,0,0),soft=1 if fine else 0)
                if i==0 and (style=='mitt' or (Set.shot==26 and style=='soldier')):
                    cyl('Cut edge',(0,-l+.004,0),w*1.035,.004,seam,phal,16,(90,0,0),.0005)
                if Set.shot in (4,7,9,11) and style=='mitt' and i==1 and Set.shot!=7:
                    border=.0134 if thumb else .0088
                    lathe('Half glove • finger binding',[(-.011,w*.989),(-.006,w*1.061),(.003,w*1.022),(border,w*.986),
                        (border+.002,w*.921),(border+.0021,w*.866)],m,phal,n=24,rot=(90,0,0),soft=1,caps=False)
                    cyl('Bound edge',(0,-border,0),w*1.005,.0021,seam,phal,16,(90,0,0),.000327)
                if Set.shot in (2,3) and thumb and i==1:
                    lathe('Thumb • mitt',[(-.004,.0106),(.0,.0112),(.008,.0109),(.011,.0107),(.012,.0099)],m,phal,n=24,rot=(90,0,0),soft=1)
                    cyl('Cut edge',(0,-.0116,0),.0111,.00183,seam,phal,24,(90,0,0),.00033)
                if Set.shot in (31,32,33) and self.style=='mitt' and s>0 and thumb and i==1:
                    lathe('Thumb • gauntlet',[(-.007,.0103),(.0,.0117),(.015,.0116),(.019,.0125),(.02,.0112)],m,phal,n=24,rot=(90,0,0),soft=2)
                    cyl('Cut edge',(0,-.018,0),.01232,.00221,seam,phal,24,(90,0,0),.00035)
                if Set.shot in (22,35) and i==1:
                    # Three shallow transverse folds over the middle joint. Local to its bone.
                    for row in (-1,0,1):
                        v=[]
                        for u in np.linspace(-.67,.67,10):
                            v.append((u*w,-.00217-row*.00173+.0009*cos(u*5),.965*w*sqrt(1-u*u)))
                        fold=mat('Knuckle crease','806056',.67,alpha=.31)
                        o1=line('Flexion fold',v,.000281 if row==0 else .000184,fold,phal,bz=False)
                        o1.visible_shadow=False
                if i==2 and bare and fine:
                    ball('Nail',(0,-l*.77,w*.824),(.0055,.0075,.00119),nail,phal,rot=(4,0,0),n=14,k=8)
                chain.append(phal);par=phal;base=(0,-l,0)
            self.fingers.append(chain)
        self.current=None
    def flex(self,f,curl=.3,spread=.22,pointing=False,pressure=0):
        s=self.s
        for i,chain in enumerate(self.fingers):
            k=curl if isinstance(curl,(float,int,np.floating)) else curl[i]
            a=sat(k)*(.83+.046*i)
            if i==0 and pointing:a=.04
            for j,o in enumerate(chain):
                if i==4:
                    rs=[(15+35*k,26*s*k,-s*(33+26*spread-22*k)),(17*k,17*s*k,23*s*k),(42*k,0,23*s*k)][j]
                    if Set.shot in (2,3):
                        rs=[(13+20*k,11*s*k,-s*(25+11*spread-10*k)),(17*k+8,15*s*k,11*s*k),(18*k+9,0,18*s*k)][j]
                    if Set.shot==16 and s==1:
                        rs=mix([(52,7,-104),(17,20,8),(29,0,25)][j],rs,ease(f or 1,85.1,90.))
                    if Set.shot==4 and self.style=='mitt':
                        u=ease(f or 1,45,54) if s<0 else ease(f or 1,46,62)
                        v=ease(f or 1,72,84) if s<0 else u
                        rs=[(11+14*u+4*v,5*s+12*s*v,-s*(18-9*u-14*v)),(11+19*v,8*s,12*s+13*s*v),(20+24*v,0,16*s+3*s*v)][j]
                    if Set.shot==25 and self.style=='mitt':
                        t=f or 1
                        hold=ease(t,54 if s>0 else 59,60 if s>0 else 65)*(1-ease(t,95 if s>0 else 73,99 if s>0 else 78))
                        press=ease(t,60 if s>0 else 64,63 if s>0 else 67)*(1-ease(t,91 if s>0 else 70,92.3 if s>0 else 73))
                        rs=mix(rs,[(87.4-7.48*press,0,s),(-13-3*press,2*s,8*s),(-5-39*press,3*s,9*s)][j],hold)
                    if Set.shot==26 and self.style=='soldier':
                        rs=[(3.4+12*k,11*s*k,-s*(26+19*spread-9*k)),(5*k,5*s*k,16*s*k),(11*k,0,9*s*k)][j]
                    if Set.shot==26 and self.style=='mitt':
                        rs=[(15+9*k,17*s*k,-s*14),(13*k,11*s*k,18*s*k),(23*k,0,19*s*k)][j]
                    if Set.shot==35:
                        rs=[turnover_state(s,f)[12:15],(21.1,-2.07*s,3.15*s),(7,-.25*s,3.87*s)][j]
                    if Set.shot==22:
                        rs=[clasp_state(s,f or 1)[12:15],*(([(44.21,15.52,-10.2),(16.21,1.12,-10.12)]) if s<0 else
                             ([(21.11,-17.78,8.171),(9.674,-1.04,12.47)]))][j]
                else:
                    dx=[-1,0,1,2][i]
                    rs=[(74*a-7*pressure,0,s*dx*(3+14*spread)*(1-a*.81)),
                        (100*a+9*pressure,0,0),(62*a-4*pressure,0,0)][j]
                if f and Set.shot==22 and s<0 and i==4 and j==0:
                    rs=(rs[0]+.073*exp(-((f-102.77)/1.43)**2),rs[1],rs[2])
                if f and Set.shot==35 and s<0 and j==0:
                    # The thumb pad on the rounded corner and the ring finger lifting
                    # over the camera island need a fraction of a degree more room.
                    offset=(.043*exp(-((f-65)/1.172)**2)+.127*exp(-((f-57)/1.151)**2) if i==4 else
                            -.176*exp(-((f-67)/.836)**2) if i==2 else 0)
                    rs=(rs[0]+offset,*rs[1:])
                if f and ((Set.shot in (31,32,33) and self.style=='mitt') or (Set.shot in (5,6,8) and self.style=='soldier')):
                    t=timeat(f) if Set.shot==31 else 5.
                    h=prop_hand(s,t)
                    angle=(max(0,h[6+3*i+j]),0,h[18+i] if j==0 else 0) if i<4 else h[22+3*j:25+3*j]
                    rs=mix(rs,angle,1 if s<0 else ease(t,1.947,2.35))
                if f is None:o.rotation_euler=deg(rs)
                else:put(o,f,rot=rs)
    def pose(self,f,pos,rot=None,curl=.26,spread=.22,pointing=False,pressure=0):
        put(self.root,f,pos,rot if rot is not None else relaxed(self.s))
        self.flex(f,curl,spread,pointing,pressure)
        self.current=V(pos)
        return self.root

class Shoe:
    def __init__(self,s,parent,style='sneaker',fine=True):
        self.s=s
        self.root=o=empty(('L' if s>0 else 'R')+' • instep',(0,0,0),parent)
        sole=mat('Rubber • scuffed '+str(s) if Set.shot==23 else 'Rubber • scuffed','5d6364' if Set.shot==23 and s<0 else '212327' if Set.shot in (8,22,31,32,33,34,36) else '878487' if Set.shot in (11,13,16) else 'abb5c5' if Set.shot in (9,10,12) else 'ced0c7',.7,grain=.27,scale=115,bump=.00047) if style=='sneaker' else asmat('222126')
        if Set.shot==16:sole=mat('Canvas shoe tread','c8ccc4',.701,grain=.22,scale=107,bump=.00067,glow=.124)
        if Set.shot in (1,2,3) and style=='sneaker':
            sole=mat('Ivory running tread','edf0ec',.68,grain=.26,scale=124,bump=.00053,glow=.293 if Set.shot!=1 else .137)
        foot=texcloth('Sneaker upper','15171d') if style=='sneaker' else mat('Boot leather','242024',.46,grain=.39,scale=85,bump=.00056)
        side=asmat('29292d')
        band=asmat('393841')
        if style=='soldier':
            lathe('Boot ankle',[(-.035,.05,.067),(.044,.056,.062),(.099,.049,.052),(.106,.054,.056),(.124,.054,.054)],foot,o,soft=1)
        elif Set.shot in (2,3,8,9,10,11,12,13,16,22,23,24,25,26,31,32,36):
            foot=mat('Sneaker • water-resistant','11151a',.58,.052,grain=.576,scale=168,bump=.00178)
            band=texcloth('Laces • woven','242326',.82,274)
            side=texcloth('Quarter • stitched','202128',.72,197)
            lathe('Rolled collar',[(.026,.042,.047),(.049,.044,.052),(.055,.043,.053),(.06,.041,.054),
                (.064,.035,.044),(.06,.032,.036),(.03,.031,.034)],side,o,soft=2,n=28)
            box('Pull loop',(0,.053,.054),(.018,.009,.058),side,o,.003,rot=(-9,0,0))
            box('Tongue',(0,-.047,.038),(.058,.021,.083),foot,o,.006,rot=(-29,0,0))
            for x in [-1,1]:
                line('Heel edging',[(x*.025,.047,.049),(x*.042,.012,.026),(x*.041,-.043,.039),(x*.029,-.069,.038),
                     (x*.036,-.117,.006),(x*.038,-.143,-.01),(x*.033,-.17,-.039)],.00266,side,o)
                for j in range(6):
                    y=-.041-.015*j
                    z=.057-.0088*j
                    hoop('Eyelet',(x*.026,y,z),.0034,.00097,side,o,rot=(29,14*x,0),n=10)
                    line('Flat lace',[(x*.026,y,z),(.0,y-.0034,z+.007),(-x*.026,y-.015,z-.0088)],.00216,band,o)
            if Set.shot==22:
                lathe('Ankle',[(-.031,.037),(.009,.031),(.041,.032),(.089,.031),(.153,.036)],'af907c',o,soft=1)
        else:
            lathe('Socket',[(-.031,.041),(.009,.032),(.072,.032),(.101,.038)],'694e46' if Set.shot==23 else '1c1b23',o,soft=1)
        # Independent left and right lasted toes, a flat support plane and a rolled front sole.
        outline=[(.061,.016,.027),(.048,.038,.054),(.01,.045,.063),(-.04,.042,.053),
                 (-.092,.046,.023),(-.129,.051,.007),(-.165,.046,-.006),(-.188,.031,-.016),(-.194,.009,-.025)]
        def form(upper):
            vv=[];n=20
            for i,(y,w,z) in enumerate(outline):
                for a in angles(n):
                    x=cos(a)*w*(.96 if upper else 1)+s*.004*sin(i/7*pi)
                    if Set.shot in (2,3) and not upper:x*=1.115
                    low=-.057 if upper else -.079+.009*max(0,(i-5)/3)**2
                    high=z if upper else -.052+.005*max(0,(i-5)/3)**2
                    b=sin(a)
                    g=(.5+.5*copysign(abs(b)**.55,b)) if upper else smooth(.5+b*3)
                    vv.append((x,y,low+(high-low)*g))
            return subdiv(mesh('Toe box' if upper else 'White midsole',vv,walls(len(outline),n),foot if upper else sole,o,smooth=True),1)
        form(False);form(True)
        if not fine:return
        if Set.shot in (2,3,8,9,10,11,12,13,16,22,25,26,31,32,36):
            for x in [-1,1]:
                line('Lace end',[(x*.014,-.054,.057),(x*.041,-.039,.039),(x*.046,-.063,.013),(x*.041,-.085,.022),(x*.017,-.068,.041)],.0018,band,o)
                for h in range(9):
                    y=.016-h*.02
                    w=.038+.006*exp(-((y+.123)/.033)**2)
                    box('Lugs',(w*x,y,-.077+max(0,h-6)*.0021),(.013,.012,.009),asmat('76746f') if Set.shot==11 else side,o,.0018,(0,0,x*(10 if h%2 else -10)))
        for d in [-1,1]:
            line('Quarter seam',[(d*.035,.045,.015),(d*.041,-.015,.006),(d*.040,-.068,-.010),(d*.046,-.125,-.020),(d*.042,-.155,-.037)],.00175,side,o)
            line('Sole piping',[(d*w,y,-.055+.006*max(0,(i-5)/3)**2) for i,(y,w,z) in enumerate(outline)],.0014,band,o)
            line('Heel overlay',[(d*.020,.052,.027),(d*.039,.025,.016),(d*.041,.02,-.039)],.004,side,o)
        for j in range(0 if Set.shot in (8,9,10,11,12,22,25,26,31,32,36) else 5):
            y=-.042-j*.017;z=.047-j*.008
            for d in [-1,1]:
                line('Lace',[(d*.022,y,z),(0,y-.007,z+.006),(-d*.022,y-.015,z-.006)],.0019,band,o)
        for i in range(8):
            y=.038-i*.027
            box('Tread',(0,y,-.078),(.062,.014,.004),asmat('777571') if Set.shot==11 else asmat('353336') if Set.shot==12 else side,o,.001,(0,0,(-1)**i*11))
        if Set.shot==12:
            dark=mat('Inset traction','1d2027',.751,grain=.52,scale=85,bump=.00081)
            for i,(x,y,w,h) in enumerate([(0,.014,.041,.049),(.004*s,-.126,.042,.054),(-.003*s,-.166,.03,.024)]):
                ball('Traction inset',(x,y,-.079 if i<2 else -.076),(w,h,.0019),dark,o,n=27,k=6)
            box('Inside line',(-.021*s,-.062,-.0798),(.029,.101,.0022),dark,o,.00084)
        line('Heel tab',[(-.009,.048,.025),(0,.064,.052),(.009,.048,.025)],.004,side,o)


class Skeleton:
    """Eight independent skin controls in a single Blender armature.
    The two-control chains are evaluated once, then baked for an editable scene.
    """
    def __init__(self,parent,coat,jeans,heavy=False,fine=True):
        self.heavy=heavy
        self.fine=fine
        self.dims={'arm':(.285,.255),'leg':(.402,.405)}
        self.objects={}
        self.q={}
        self.prev={}
        data=bpy.data.armatures.new('Limb rig')
        self.rig=o=obj('Rig • articulated cloth',data,parent=parent)
        bpy.context.view_layer.objects.active=o
        o.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        for limb in self.dims:
            for side in [-1,1]:
                for j,L in enumerate(self.dims[limb]):
                    b=data.edit_bones.new(self.name(limb,side,j))
                    b.head=(0,0,0);b.tail=(0,0,L)
        bpy.ops.object.mode_set(mode='OBJECT')
        o.select_set(False)
        o.show_in_front=True
        data.display_type='STICK'
        for b in o.pose.bones:
            b.rotation_mode='QUATERNION'
            self.q[b.name]=b.bone.matrix_local.to_quaternion()
        for s in [-1,1]:
            self.limb('arm',s,coat,parent)
            self.limb('leg',s,jeans,parent)
    def name(self,limb,s,i):
        return ({'arm':['Upper arm','Forearm'],'leg':['Thigh','Shin']}[limb][i])+('.L' if s>0 else '.R')
    def bind(self,o,limb,s):
        l1,l2=self.dims[limb]
        radius=.074 if limb=='arm' else .087
        gs=[o.vertex_groups.new(name=self.name(limb,s,i)) for i in (0,1)]
        for vertex in o.data.vertices:
            w=ease(vertex.co.z,l1-radius,l1+radius)
            for g,r in zip(gs,(1-w,w)):
                if r>.00001:g.add([vertex.index],r,'REPLACE')
        mod=o.modifiers.new('Skin','ARMATURE');mod.object=self.rig;mod.use_deform_preserve_volume=True
    def limb(self,limb,s,m,parent):
        arm=limb=='arm'
        if arm:
            rings=[(-.055,.015),(-.050,.037),(-.031,.059),(-.012,.068),(.024,.074),(.081,.072),
                (.11,.065),(.133,.060),(.146,.064),(.164,.058),(.219,.054),(.242,.060),(.255,.054),(.262,.054),
                (.273,.061),(.288,.059),(.306,.051),(.319,.059),(.339,.056),(.357,.053),(.417,.049),(.432,.053),
                (.451,.049),(.465,.052),(.482,.045),(.492,.039),(.496,.035),(.531,.033),(.537,.032),(.538,.029)]
        else:
            rings=[(-.056,.022),(-.042,.077),(.0,.088),(.048,.090),(.085,.087),(.128,.083),(.201,.072),(.224,.071),
                (.24,.068),(.25,.069),(.288,.062),(.314,.060),(.345,.058),(.359,.061),(.376,.056),(.39,.060),(.406,.057),
                (.417,.054),(.433,.057),(.446,.053),(.465,.054),(.514,.055),(.556,.056),(.61,.049),(.662,.044),
                (.692,.044),(.716,.041),(.723,.045),(.739,.043),(.751,.046),(.772,.040),(.776,.036),(.792,.035)]
        amount=(1.14 if self.heavy else 1)
        if not self.heavy and Set.shot in (9,10,11,12):amount=1.036 if arm else 1.178
        if not self.heavy and Set.shot==8:amount=1.061 if arm else 1.184
        if Set.shot in (13,16) and self.fine:amount=1.031 if arm else 1.109
        if Set.shot in (13,14) and not self.fine:amount=1.106 if arm else 1.261
        if Set.shot==19 and arm:amount=.838
        if Set.shot in (2,3):amount=.976 if arm else .805
        if Set.shot==23 and self.fine:amount=1.068 if arm else 1.173
        if Set.shot==24:amount=.994 if arm else 1.141
        if Set.shot==25:amount=1.11 if arm else 1.127
        if Set.shot==26 and self.heavy and arm:amount=1.067
        if Set.shot==26 and not self.heavy:amount=.943 if arm else 1.093
        if not self.heavy and Set.shot in (31,32):amount=1.028 if arm else 1.066
        if Set.shot==22:amount=.969 if arm else 1.064
        if self.heavy and Set.shot in (27,28,30,33,34):amount=.926 if arm else 1.019
        n=24 if self.fine else 12
        if (Set.shot in (13,16) or (Set.shot==26 and not self.heavy)) and self.fine and not arm:
            n=36
            base=np.array(rings)
            levels=sorted(set(base[:,0].tolist()+np.linspace(.026,.733,61).tolist()))
            rings=[(h,np.interp(h,base[:,0],base[:,1])) for h in levels]
        if Set.shot in (2,3,4,5,6,7,8,9,22) and arm or ((Set.shot in (13,16) or (Set.shot==26 and not self.heavy)) and self.fine and arm):
            n=48
            base=np.array(rings)
            levels=sorted(set(base[:,0].tolist()+np.linspace(-.012,.487,58).tolist()))
            rings=[(h,np.interp(h,base[:,0],base[:,1])) for h in levels]
        def ripple(i,a,p):
            x,y,z=p;fold=sin(6*a+z*11+s*.6)*.034+.022*sin(10*a-z*26+s*3)+.018*cos(3*a+z*56)
            w=1 if i<len(rings)-5 else .2
            if Set.shot in (2,3):
                if arm:
                    fold+=.107*cos(z*104+2*a)*exp(-((z-.37)/.117)**2)+.074*cos(z*87-1.6*sin(3*a+z*45))
                    fold-=.147*exp(-((sin(z*61+sin(3*a))-.23)/.317)**2)
                    fold+=.054*sin(4*a+z*78)*sin(z*14.4)
                    fold+=.136*exp(-((z-.421)/.037)**2)
                    fold*=1.-.998*ease(z,.453,.497)
                    fold-=.104*ease(z,.447,.487)+.141*ease(z,.475,.526)
                else:
                    fold+=.037*sin(z*96+3*a)+.043*cos(z*117+2*a)-.074*sin(z*29+a)
                    fold+=.104*ease(z,.577,.773)
                    z-=.067*ease(z,.68,.792)
            if Set.shot==22:
                fold+=.037*sin(z*99-5*a)+.051*cos(z*82+a*4)
                if arm:
                    g=ease(z,.112,.252)*(1-ease(z,.399,.471))
                    fold=.42*fold+.076*cos(z*118+2*a)*g+.052*cos(z*78-1.76*sin(3*a+z*41)+s)
                    fold-=.119*exp(-((sin(z*68+sin(3*a))-.22)/.263)**2)*g
                    fold+=.032*cos(5*a+z*113)+.027*cos(6*a-z*72)+.046*ease(z,.012,.122)
                    fold*=1.-.973*ease(z,.443,.492)
                else:
                    fold+=.069*sin(3*a-z*114)+.073*sin(a*6+z*101)
                    fold+=.118*ease(z,.348,.485)
                    z-=.036*ease(z,.628,.794)
                if not arm and i>=len(rings)-7:
                    z-=.031*ease(i,len(rings)-7,len(rings)-1)
                if arm and i>=len(rings)-7:
                    fold+=.13
            if Set.shot in (23,24) and self.fine:
                if not arm:
                    z-=(.074 if Set.shot==23 else .044)*ease(z,.642,.794)
                    fold+=.036*cos(z*53+a*3)+.051*sin(z*89-4*a)
                    x*=1.+.144*ease(z,.421,.704);y*=1.+.142*ease(z,.451,.694)
                    if Set.shot==24:
                        x*=.801+.199*ease(z,.035,.147);y*=.871+.129*ease(z,.033,.151)
                else:
                    fold+=.061*sin(z*98-a*3)+.066*sin(z*72+3*a)
                    if Set.shot==24:
                        fold*=.73
                        fold+=.10*cos(5*a-z*98)*exp(-((z-.461)/.076)**2)+.054*sin(9*a-2.52*z)*ease(z,.376,.436)
                        z+=.061*ease(z,.409,.539)
                        x*=.904+.16*ease(z,.17,.44)
                        y*=.916+.191*ease(z,.17,.42)
            if Set.shot==24 and arm:
                fold-=.073*exp(-((z-.094)/.005)**2)
            if Set.shot==15:
                fold+=.101*sin(z*76+4*a)+.082*sin(z*52-2*a)+.075*cos(103*z+1.783*sin(a*3+z*26))
                if arm:
                    fold+=.117*exp(-((z-.414)/.12)**2)
                    fold*=1.-.766*ease(z,.457,.498)
                else:
                    fold*=.477
                    if z>.55:z-=.014*ease(z,.551,.728)
            if Set.shot in (13,16):
                if arm:
                    g=1.-ease(z,.446,.484)
                    fold+=.082*cos(z*89+2.6*a)*g+.071*cos(z*82-1.56*sin(3*a+z*36)+s)*g+.073*sin(91*z+3*a)*exp(-((z-.435)/.127)**2)
                    fold-=.094*exp(-((sin(z*62+sin(3*a))-.42)/.31)**2)*g
                    fold+=.117*exp(-((z-.462)/.027)**2)+.168*ease(z,.47,.526)
                    z+=.014*ease(z,.451,.526)
                else:
                    fold+=.064*sin(4*a+z*68)-.061*cos(3*a-z*96)
                    fold+=.149*sin(102*z+2.9*a)*exp(-((z-.46)/.139)**2)+.104*cos(117*z+2.681*sin(a+14*z))*exp(-((z-.376)/.146)**2)
                    fold+=.082*sin(z*87-3*a)+.17*ease(z,.353,.53)-.115*ease(z,.636,.724)
                    if self.fine:z-=(.093 if Set.shot==16 else .048)*ease(z,.609 if Set.shot==16 else .623,.78)
                bell=exp(-((z-(.452 if arm else .406))/.131)**2)
                fold*=.232+.187*bell
                if arm:fold+=.127*ease(z,.415,.471)
                else:fold+=.081*ease(z,.314,.415)-.056*ease(z,.551,.684)
            if self.heavy and Set.shot>=27 and arm:
                fold+=.057*sin(4*a+z*65)+.048*cos(a+z*97)
                if i>19:fold-=.076
            if self.heavy and Set.shot in (30,33,34) and not arm:
                fold+=.041*sin(a*5+z*73)*sin(z*12)+.043*cos(6*a+z*113)+.037*cos(2*a-z*141)
            if self.heavy and Set.shot in (33,34):
                if arm:fold+=.079*sin(z*123+2*a)+.063*sin(6*a+43*z)*sin(14*z)
                else:
                    fold+=.061*sin(7*a+z*46)+.059*sin(3*a+z*123)+.119*cos(2*a-z*98)*exp(-((z-.392)/.083)**2)
                    fold+=.126*ease(z,.23,.374)
            if self.heavy and Set.shot==27 and not arm:
                fold+=.044*sin(z*84+3*a)+.063*sin(4*a-z*69)
                x*=1-.355*ease(z,.387,.541);y*=1-.337*ease(z,.387,.541)
            if self.heavy and Set.shot==26 and arm:
                fold+=.073*sin(4*a+z*76)+.046*sin(2*a+z*33)
            if self.heavy and Set.shot==26 and arm:
                fold+=.073*sin(63*z+3*a)+.072*sin(114*z+4*a)*ease(z,.141,.344)
                x*=1-.103*ease(z,.346,.462);y*=1-.092*ease(z,.345,.447)
            if not self.heavy and Set.shot==26 and arm:
                w*=.862
                x*=1-.11*ease(z,.416,.502)
                y*=1-.079*ease(z,.359,.483)
                fold+=.117*sin(z*182+sin(4*a+z*34))*ease(z,.176,.299)
                fold+=.079*cos(z*78+3*a)+.071*sin(z*103-2*a)+.052*cos(7*a+z*39)
                fold-=.119*exp(-((cos(236*z+2.175*sin(2*a+13*z))-.11)/.343)**2)*ease(z,.081,.219)
                fold*=.305+.637*ease(z,.117,.246)
                x*=1-.078*(1-ease(z,.012,.127))
                y*=1-.064*(1-ease(z,.012,.127))
            if not self.heavy and Set.shot==26 and not arm:
                fold+=.043*cos(a*5-53*z)+.041*sin(63*z+2*a)+.041*sin(z*126+sin(4*a+23*z))*ease(z,.194,.321)
                fold+=.166*ease(z,.468,.598)-.203*ease(z,.648,.776)
                fold+=.067*exp(-((z-.407)/.071)**2)*sin(173*z+2*a)
                w*=.771
                z-=.038*ease(z,.67,.797)
            if not self.heavy and Set.shot in (31,32):
                fold+=.094*sin(5*a+z*89)*sin(pi*sat(z/.573))+.113*sin(3*a+z*107)*sin(pi*sat(z/.47))
                if not arm:
                    z-=.056*ease(z,.63,.79) if Set.shot==31 else .042*ease(z,.63,.79)
                    fold+=.071*sin(a*3+z*132)+.073*cos(7*a-z*61)
                    if i>=len(rings)-5:fold+=.14
            if not self.heavy and Set.shot in (4,5,7,8,9,10,11,12,22,23,24,25,26,32,35):
                fold+=((.042 if arm else .056)*sin(5*a+z*62)*sin(z*12)+.054*cos(a*3+z*124+s))*(.47 if Set.shot==22 else 1.)
            if arm and self.heavy and Set.shot in (5,6,8):
                fold+=.066*sin(z*101+sin(3*a+3.1*z))+.049*sin(5*a-z*69)+.031*cos(6*a-z*92)
                fold+=.076*sin(4*a-143*z)*exp(-((z-.26)/.104)**2)
                fold+=.107*exp(-((z-.396)/.063)**2)-.093*ease(z,.408,.496)
                fold-=.117*exp(-((cos(z*64+cos(4*a))-.23)/.299)**2)
                x*=.914;y*=.921
            if arm and Set.shot==5 and not self.heavy:x*=.939;y*=.981;w*=.478
            if Set.shot in (9,10,11,12) and not self.heavy and not arm:
                fold+=.049*sin(5*a+z*107)*ease(z,.131,.35)+.047*sin(6*a-z*93)*ease(z,.269,.536)
                fold+=.139*ease(z,.332,.568)-.206*ease(z,.673,.749)
                z-=.042*ease(z,.643,.801)
            if Set.shot==8 and not self.heavy and not arm:
                fold+=.041*sin(6*a+z*112)+.056*sin(a*3+87*z)
                fold+=.164*ease(z,.426,.731)
                z-=.045*ease(z,.677,.797)
            if arm and Set.shot==4:
                fold=fold*.552+.017*sin(6*a+49*z)+.031*sin(55*z+3*a)
                w=.77*w
                x*=.798;y*=.788
            if arm and Set.shot in (5,7,8,9,10,11,12) and not self.heavy:
                fold+=.054*sin(a*3+z*88.61)+.046*cos(a*4.5-z*121.74)
                swell=1.+.126*exp(-((z-.177)/.15)**2)
                if Set.shot in (9,10,11,12):
                    swell*=.886;w*=.68
                if Set.shot==7 and s<0:swell*=.573+.427*ease(z,.125,.189)
                x*=swell;y*=swell
            wrinkle=(.006*sin(3*a+z*20)+.006*cos(2*a-z*31+s)) if i>3 else .0
            return (x*(1+fold*w)*amount,y*(1+fold*w)*amount*(1.17 if not arm and i<=9 else 1.04),z+wrinkle*w)
        o=lathe(('Sleeve' if arm else 'Cargo trousers')+(' • L' if s>0 else ' • R'),
                rings,m,parent,n=n,fn=ripple)
        if arm:
            cuff=texcloth('Hoodie cuff','222531',.37,248) if not self.heavy and Set.shot!=19 else m
            if Set.shot in (2,3):cuff=texcloth('Heather cuff','383944',.83,99)
            if Set.shot==24:cuff=texcloth('Knitted cuff','393c3d',.612,179)
            o.data.materials.append(cuff)
            for p in o.data.polygons:
                if p.index>=(len(rings)-5)*n:p.material_index=1
        self.bind(o,limb,s);subdiv(o,1)
        if self.fine and (Set.shot in (13,16,23,24,25) or (Set.shot==26 and not self.heavy)) and not arm:
            skin=mat('Ankles','946c53',.723,grain=.47,scale=169)
            ankle=lathe('Ankle',[(.696,.028,.029),(.731,.032,.028),(.762,.03,.034),(.789,.03,.028),(.821,.025,.021)],skin,parent,n=26)
            self.bind(ankle,limb,s);subdiv(ankle,1)
            t=texcloth('Ribbed hem','11141a',.65,73)
            cuff=lathe('Turned-up hem',[(.684,.036),(.693,.048),(.701,.049),(.709,.043),(.717,.047),(.728,.042),(.745,.041),(.750,.037),(.751,.029)],t,parent,n=31,soft=1)
            self.bind(cuff,limb,s)
        if not self.heavy and Set.shot in (31,32):
            if not arm:
                mat0=mat('Ankle • skin','be9680' if Set.shot==31 else '423733',.66,grain=.371,scale=165,bump=.000118)
                ankle=lathe('Ankle',[ (.685,.029,.03),(.714,.032,.032),(.751,.029,.031),(.772,.027,.029),
                    (.787,.029,.031),(.806,.031,.029),(.82,.027,.021),(.834,.018,.015)],mat0,parent,n=32)
                self.bind(ankle,limb,s);subdiv(ankle,2)
                hems=texcloth('Turned hems','16191a',.73,149)
                h=.74 if Set.shot==31 else .752
                leg_hem=lathe('Stretch hem',[(h-.045,.041),(h-.031,.043),(h-.022,.046),(h-.014,.04),(h-.008,.04),
                    (h-.007,.039),(h-.002,.041),(h,.041),(h+.002,.034),(h+.002,.033)],hems,parent,n=36)
                self.bind(leg_hem,limb,s);subdiv(leg_hem,1)
            else:
                band=lathe('Elastic • sleeve',[(.468,.044),(.478,.044),(.486,.042),(.492,.036),
                    (.498,.038),(.528,.034),(.533,.0365),(.539,.035),(.541,.032)],cuff,parent,n=32)
                self.bind(band,limb,s);subdiv(band,1)
        if Set.shot in (2,3):
            if not arm:
                a=mat('Leg • exposed above the tongue','cda78e',.692,grain=.126,scale=176,bump=.000154)
                skin=lathe('Ankle',[(.707,.021),(.734,.025),(.757,.0261),(.783,.0278),(.804,.025),(.818,.02)],a,parent,n=28)
                self.bind(skin,limb,s);subdiv(skin,2)
                sock=lathe('Seam • gaiter',[(.681,.0348),(.691,.0354),(.695,.0365),(.712,.034),(.718,.0333),(.721,.0314),(.724,.0327)],texcloth('Seam • cotton','18171b',.831,144),parent,n=28)
                self.bind(sock,limb,s);subdiv(sock,1)
            else:
                def stitch(i,a,v):
                    u=.00083*cos(a*33)+.000236*sin(a*32)+.00011*sin(9*a+i*.38)
                    u-=.0018*ease(i,8,12)
                    v.x+=u*cos(a)
                    v.y+=u*sin(a)
                    return v
                rib=lathe('Elastic • sleeve',[(.467,.042),(.474,.042),(.482,.041),(.486,.039),(.489,.0395),
                   (.493,.039),(.498,.038),(.506,.036),(.517,.033),(.526,.03),(.531,.029),(.533,.027),(.534,.026)],
                   texcloth('Elastic • knit','3e3f45',.67,141),parent,n=104,fn=stitch)
                self.bind(rib,limb,s);subdiv(rib,1)
        self.objects[limb,s]=o
        if not self.fine:return
        if Set.shot==26 and not self.heavy:return
        # Topstitching follows the same weights as the cloth, on the outside of each leg.
        for phi in ([.0,pi] if arm else [0,pi]):
            vs=[];fs=[]
            for i,(h,r) in enumerate(rings):
                for a in (phi-.018,phi+.018):
                    vs.append(ripple(i,a,V(((r+.00025)*cos(a),(r+.00025)*sin(a),h))))
            o=mesh('Stitch • '+limb,vs,grid(2,len(rings)),m,parent,smooth=True)
            self.bind(o,limb,s);subdiv(o,1);thick(o,.00078)
    def pose(self,f,limb,s,p,q,pole,pin=None):
        p=V(p);q=V(q)
        dims=self.dims[limb]
        k,extension=reach(p,q,pole,*dims)
        if pin is not None:k=V(pin)
        d1=unit(k-p);d2=unit(q-k)
        kname=(limb,s)
        if kname in self.prev:
            old=self.prev[kname]
            qa=(old@V((0,0,1))).rotation_difference(d1)@old
        else:qa=(d1.to_track_quat('Z','Y'))
        self.prev[kname]=qa
        qb=d1.rotation_difference(d2)@qa
        for j,(a,b,rot) in enumerate([(p,k,qa),(k,q,qb)]):
            name=self.name(limb,s,j)
            bone=self.rig.pose.bones[name]
            rest=self.q[name]
            r=rest.inverted()@rot@rest
            scale=(b-a).length/dims[j]
            origin=a-(unit(b-a)*dims[0]*scale if j else V((0,0,0)))
            put(bone,f,rest.inverted()@origin,r,(1,scale,1))
        return k,extension
