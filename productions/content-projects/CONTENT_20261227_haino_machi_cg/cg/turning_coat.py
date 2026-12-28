"""Rooftop reverse angle. A dropped shoulder, twin needle seam and a loose hood."""
from cvplayer import *

def facing(body,m,welt,thread):
    # Rails, from the back through the near shoulder into the throat:
    # top of the folded edge, its piping, tucked cloth at the seam to the yoke.
    # Coordinates in the chest rig, millimetres.
    rail=np.array([
        [[0,188,466],[0,200,467],[0,190,377]],
        [[-53,179,469],[-65,202,479],[-69,177,388]],
        [[-88,157,494],[-105,179,505],[-113,157,403]],
        [[-93,137,511],[-102,142,516],[-144,134,412]],
        [[-79,112,526],[-96,119,535],[-172,106,434]],
        [[-77,82,531],[-96,87,544],[-187,78,478]],
        [[-83,59,543],[-102,61,558],[-183,54,507]],
        [[-84,31,546],[-105,32,561],[-164,27,523]],
        [[-84,4,546],[-102,3,557],[-150,4,525]],
        [[-78,-28,536],[-96,-31,544],[-139,-25,516]],
        [[-59,-53,510],[-71,-58,521],[-111,-54,495]],
        [[-32,-70,490],[-51,-79,492],[-68,-87,466]],
        [[0,-76,475],[0,-89,480],[0,-98,454]]],float)*.001
    nx,ny=195,79
    rail[:,:,2]-=.024*cyc(np.arange(len(rail),dtype=float)[:,None],6.1,.741)
    rail[:,:,2]-=.0136*cyc(np.arange(len(rail),dtype=float)[:,None],6.57,10.57)
    rail[7:10,2,2]+=[.004,.003,.001]
    rail[8:12,:2,1]+=.0083
    rail[10:,2,1]+=.0096
    # Roll around the base of the throat and into the channel for the cord.
    rail[9:,0:2,2]+=np.array([.003,.019,.025,.027])[:,None]
    rail[9:,2,2]+=np.array([.004,.024,.025,.016])
    rail[8:12,2,0]-=np.array([.001,.014,.016,.011])
    rail[9:12,1,0]-=np.array([.006,.018,.012])
    rail[9:,2,1]-=np.array([.004,.006,.005,.008])
    rail[8:,1:,0]+=.0091*cyc(np.arange(5.)[:,None],.3,2.3)*cyc(np.arange(5.)[:,None],4.,3.1)
    rail[8:,1:,1]+=.0087*cyc(np.arange(5.)[:,None],.25,2.55)
    rail[9:12,2,2]+=[.004,.001,.0035]
    rail[7:11,1,2]-=[.007,.006,.004,.002]
    # Turn the hood back over itself to reveal the base of the jaw.
    rail[6:12,:,2]+=np.array([-.0013,-.0014,.0026,.0034,.0046,.0021])[:,None]
    rail[7:12,:,1]+=np.array([.0031,.0021,.0017,-.0001,-.0012])[:,None]
    rail[8:11,2,2]-=[.0029,.0051,.0063]
    grid0=curve(rail.transpose(1,0,2),nx)
    s=np.linspace(0.,1.,nx)[:,None]
    t=np.linspace(0.,1.,ny)[None,:]
    liner=mat('Lining • slate','141b25',.943,grain=.644,scale=537,bump=.000521,luster=.009)
    # A short turned-down lining closes the notch where the back meets the hood.
    throat=lathe('Cowl • turned lining',[(.472,.085,.085,.007),(.481,.091,.092,.017),
            (.501,.089,.093,.024),(.519,.082,.087,.026),(.528,.075,.084,.022),
            (.536,.068,.077,.019),(.535,.065,.075,.019),(.53,.06,.067,.016),(.498,.057,.062,.009)],
            m,body,n=90,soft=1,caps=False,
            fn=lambda i,x,p:V((p.x,p.y,p.z-.059*max(0.,-sin(x))**1.5+.002*cos(8.43*x+i*.234))))
    for sign in [-1.,1.]:
        inner,path,join=grid0
        down=unitv(join-path)
        axis=unitv(np.gradient(path,axis=0))
        normal=unitv(np.cross(axis,down))
        normal[normal[:,0]>0]*=-1
        # Blend the normal around the tucked edge to control the fall at the front.
        wing=cyc(s[:,0],.598,.911)
        normal=unitv(normal*(1.-wing[:,None])+wing[:,None]*np.array([-.867,-.303,.434]))
        # The pipe is turned over the crown of the hood; the outer fabric
        # hangs slack at the back, with a second tucked channel next to it.
        drop=cyc(s,.611,.201)
        height=.0034*np.sin(27*s+3.11*t)+.00163*np.cos(16.7*s-6.134*t)
        pull=.0091*np.sin(7.53*t+3.71*s)*np.sin(pi*t)**.776
        fold=(.018*np.cos(12.816*t+4*s-.358*np.cos(21*s))-.0084*np.sin(5.391*t+11.07*s))*drop
        fold+=-.0023*np.exp(-np.square((t-.287-.062*np.sin(8*s))/.051))
        fold+=.0038*np.exp(-np.square((t-.197-.047*np.sin(8*s))/.114))
        gather=.0137*np.exp(-np.square((t-.814-.011*np.cos(11*s))/.125))
        gather-=.0037*np.exp(-np.square((t-.489-.053*np.cos(16*s))/.061))
        v=path[:,None,:]+(join-path)[:,None,:]*t[:,:,None]
        drape=(.0081+height+.47*pull+fold+gather)*cyc(t,.0,.114)*cyc(t,1.,.902)
        drape+=.00283*np.sin(8*s+4.3*t)*np.sin(pi*t)
        ridge=cyc(s,.217,.503)*cyc(s,1.,.867)*np.sin(pi*t)
        drape+=.0021*np.cos(22.41*s-14.1*t+np.sin(16.1*s))*ridge
        drape+=.00187*np.sin(42.9*s+11.13*t+2.1*np.sin(7.61*s))*ridge
        drape*=1.-.447*cyc(s,.692,.912)
        v+=normal[:,None,:]*drape[:,:,None]
        v[:,:,0]-=.00766*np.sin(pi*t)**.867*cyc(s,.572,.822)
        v[:,:,1]-=.0047*np.sin(pi*t)**.811*cyc(s,.637,.893)
        v[:,:,0]-=.00622*np.sin(pi*t)**.61*cyc(s,.133,.45)*cyc(s,.951,.749)
        v[:,:,1]+=(.023*np.sin(11.437*t-.881)+.0051*np.cos(26*t+7.4*s))*drop*np.sin(pi*t)
        v[:,:,2]+=np.sin(pi*t)*(-.017*drop+.0027*np.sin(6*s+14.18*t))
        v[:,:,2]+=.0041*np.sin(2.1*pi*t+11.09*s)*np.sin(pi*s)
        v[:,:,2]-=.00481*np.exp(-((s-.462)/.127)**2)*np.sin(pi*t)*np.sin(6.73*t+2.41*s)
        v[:,:,2]+=.006*np.exp(-np.square((s-.678)/.19))*cyc(t,.88,.462)
        # Across the near shoulder give the two layers of the hood a real
        # rolled profile. Interrupted waves keep the knitted hem supple.
        sag=cyc(s,.487,.736)*cyc(s,1.,.884)
        v[:,:,0]-=.00941*sag*np.sin(pi*t)
        v[:,:,2]-=.0123*sag*cyc(t,.051,.933)
        v[:,:,2]+=.00191*np.cos(48.7*s-6.4*t)*sag
        v[:,:,1]-=.00437*sag*np.sin(pi*t)
        v[:,:,2]+=.0021*np.cos(73.*s-4.71*t)*sag*np.sin(pi*t)**2
        if sign>0:
            v[:,:,2]+=-.01746*np.sin(pi*s)
            v[:,:,0]*=-1.
            v[:,:,1]*=1.-.053*np.sin(pi*s)
        for _ in range(5):
            v[1:-1]=.25*(v[:-2]+v[2:])+.5*v[1:-1]
        p=v.transpose(1,0,2)
        # A turned facing and rounded seam allowance, with a thin shadow line.
        outer=p[0];end=p[-1]
        hem=end*.6+p[-3]*.4+np.array([sign*.00071,0,-.002])
        skin=inner.copy();skin[:,0]*=-sign
        if sign>0:skin[:,2]-=.019*np.sin(pi*s[:,0])
        back=skin.copy()
        back[:,0]*=.78
        back[:,2]=.431+.017*np.sin(s[:,0]*pi)
        back[:,1]=np.clip(back[:,1]*.611,-.058,.104)
        arc=curve(np.stack([back,skin-(skin-outer)*.146,skin*.61+outer*.39,outer],axis=1),19).transpose(1,0,2)
        whole=np.concatenate([arc[:-1],p,hem[None],(end*.914+.086*back)[None],(end*.728+.272*back)[None],back[None]],axis=0)
        faces=grid(nx,len(whole))
        if sign<0:faces=[tuple(reversed(q)) for q in faces]
        ink=np.zeros(len(faces),int)
        ink[:(nx-1)*12]=1
        ob=mesh('Hood • folded double layer',whole.reshape(-1,3),faces,[m,liner],body,mid=ink,smooth=True)
        subdiv(ob,1)
        line('Fleece • rolled edge',outer,.00422,m,body,bz=False,roundness=2)
        for j in [9,12]:
            pp=p[j]+np.array([sign*.00054,0,.00022])
            line('Raised side of channel',pp,.000558,welt if j==9 else thread,body,bz=False,roundness=2)
        for j in [46,50]:
            strand=p[j,121:168,:].copy()
            strand[:,0]+=.00033*sign
            line('Blind stitch',strand,.000297,thread,body,bz=False)
    # The cord appears again under the fold, passes by the shoulder and falls.
    cord=mat('Draw cord • slate','202a33',.783,grain=.561,scale=707,bump=.000317)
    for side in (-1,1):
        ctr=[(side*.065,-.012,.498),(side*.078,-.027,.506),(side*.102,-.046,.502),
             (side*.11,-.065,.488),(side*.113,-.081,.463),(side*.114,-.087,.433),
             (side*.115,-.104,.391),(side*.119,-.114,.344),(side*.123,-.121,.301),(side*.128,-.129,.274)]
        line('Braided cord',ctr,.0041,cord,body,roundness=3)
        for j in (-1,1):
            line('Braided cord • edge',[(x+j*.00386,y,z) for x,y,z in ctr],.000391,thread,body)


def yoke(a,d,body,m,welt,thread):
    # The shoulder and the loose cloth across the scapula share vertices.
    # The inside pleat gathers into the armpit and then opens under the sleeve.
    # First XY columns: back, side panel, tuck, shoulder, outer seam and chest.
    def row(z,*line0):
        return [(p[0],p[1],z+(p[2] if len(p)>2 else 0)) for p in line0]
    control=np.asarray([
        row(527,(0,98),(-39,96),(-72,83),(-87,67),(-113,46),(-123,33),(-121,17),(-112,-1),(-98,-18),(-76,-37),(-38,-58),(0,-67)),
        row(515,(0,104),(-50,99),(-95,90),(-135,77),(-157,56),(-166,37),(-164,16),(-145,-13),(-122,-34),(-93,-54),(-39,-72),(0,-75)),
        row(494,(0,119),(-64,114),(-111,97),(-151,83),(-174,60),(-187,36),(-193,3),(-184,-25),(-157,-49),(-105,-74),(-58,-89),(0,-90)),
        row(469,(0,126),(-77,121),(-123,104),(-147,79),(-174,59),(-202,31),(-215,-6),(-209,-43),(-183,-69),(-123,-86),(-66,-98),(0,-102)),
        row(442,(0,133),(-74,124),(-129,106),(-158,76),(-184,62),(-218,37),(-236,-18),(-224,-56),(-195,-79),(-141,-95),(-76,-105),(0,-110)),
        row(414,(0,133),(-72,124),(-135,107),(-149,77),(-172,62),(-224,37),(-247,-25),(-231,-74),(-188,-96),(-147,-94),(-68,-117),(0,-117)),
        row(383,(0,132),(-73,118),(-137,103),(-148,72),(-167,53),(-229,37),(-259,-34),(-242,-88),(-188,-102),(-139,-96),(-68,-123),(0,-128)),
        row(354,(0,132),(-82,121),(-139,94),(-149,65),(-169,36),(-237,28),(-264,-44),(-243,-98),(-191,-111),(-129,-97),(-73,-127),(0,-137)),
        row(324,(0,132),(-74,119),(-139,89),(-156,51),(-175,21),(-239,23),(-272,-56),(-247,-103),(-197,-116),(-132,-103),(-69,-128),(0,-136)),
        row(289,(0,131),(-78,119),(-141,86),(-16.2e1,45),(-173,1),(-234,15),(-275,-61),(-246,-104),(-193,-118),(-123,-111),(-71,-118),(0,-132)),
        row(244,(0,133),(-82,118),(-146,83),(-155,39),(-168,-23),(-238,4),(-268,-68),(-237,-112),(-188,-122),(-129,-109),(-72,-118),(0,-133)),
        row(198,(0,138),(-75,114),(-125,67),(-141,28),(-15.8e1,-37),(-224,-13),(-242,-71),(-224,-112),(-181,-127),(-125,-101),(-69,-121),(0,-125)),
        row(154,(0,137),(-72,117),(-122,81),(-146,21),(-156,-19),(-208,-26),(-218,-67),(-197,-101),(-164,-109),(-127,-102),(-68,-109),(0,-118)),
    ],float)*.001
    W,L=177,157
    cols=curve(control,W)
    p=curve(cols.transpose(1,0,2),L).transpose(1,0,2)
    # Weft stretched along the spine. Alternating wrinkles curve over the seam.
    u=np.linspace(0,11,W)[None,:]
    z=p[:,:,2].copy()
    for _ in range(12):
        p[:,1:-1]=.25*(p[:,:-2]+p[:,2:])+.5*p[:,1:-1]
        p[1:-1]=.25*(p[:-2]+p[2:])+.5*p[1:-1]
    p[:,:,2]=z-.0247*cyc(u,6.3,9.418)*cyc(z,.414,.532)
    front=cyc(u,6.03,7.42)*cyc(u,10.828,9.186)
    p[:,:,1]+=(.00317+.00834*cyc(z,.45,.351))*front
    p[:,:,0]+=.01236*cyc(z,.466,.417)*cyc(u,5.339,7.3)*cyc(u,9.244,8.115)
    p[:,:,1]-=.0022*cyc(u,6.816,8.871)*cyc(z,.425,.508)*cyc(u,10.9,9.7)
    p[:,:,0]+=.0064*cyc(z,.449,.314)*cyc(u,5.96,7.28)*cyc(u,9.103,8.325)
    s=cyc(u,.07,2.05)*cyc(u,10.96,9.31)
    p[:,:,1]+=(.0111+.0044*cyc(z,.446,.506))*cyc(z,.371,.456)*cyc(u,6.22,7.94)
    p[:,:,1]+=.0086*cyc(z,.382,.453)*cyc(u,5.96,6.975)*cyc(u,8.7,7.49)
    over=cyc(u,2.72,4.57)*cyc(u,9.917,8.11)
    below=cyc(z,.447,.319)
    cross=.44-.084*cyc(u,6.341,3.711)-.026*cyc(u,6.03,8.361)+.0012*np.sin(2.582*u)
    fold=z-cross
    dart=5.317+.846*cyc(z,.527,.446)+.061*np.sin(49*z+.6)
    rel=u-dart
    upper=cyc(fold,-.013,.013)
    active=cyc(z,.536,.466)
    amount=.0027*np.sin(3.41*u-6.67*z)+.00187*np.cos(7.22*u+19.13*z)
    amount+=.0037*np.cos(31*z+1.97*u)*cyc(z,.529,.494)
    amount+=.00203*np.sin(67.*z+4.29*u)*over
    amount+=over*below*(.00479*np.sin(7.08*u-16.57*z)+.0031*np.cos(86*z+2*u))
    amount+=.00156*np.cos(11.217*u+.411*np.sin(19.*u)-13.47*z)
    amount+=.00233*np.cos(13*u-101*z)*np.exp(-((z-.286)/.054)**2)*over
    amount*=.795-.37*cyc(u,4.873,7.112)
    amount+=.00371*np.sin(11.317*u+19.76*z+.49*np.sin(81.4*z))*over*cyc(u,5.9,6.7)*upper
    amount+=.0023*np.cos(4.711*u+24.*z+1.518)*cyc(u,5.7,7.39)*upper
    amount+=.00469*np.sin(3.132*u+11.73*z+1.434)*cyc(u,2.857,4.614)*cyc(u,6.73,5.18)*below
    amount+=.00127*np.cos(7.5*u-23*z+np.cos(46*z+.93*u))*upper*over
    amount-=.00145*np.exp(-np.square((rel+.03)/.084))*upper
    amount-=.00217*np.exp(-np.square((fold+.001)/.0031))*over
    amount+=.00323*np.exp(-np.square((fold-.014)/.013))*over
    amount+=.00176*np.cos(188*z+2.47*u)*np.exp(-((fold+.023)/.027)**2)*over
    amount+=.00771*np.sin(u*4.69+z*17.)*np.exp(-((u-2.75)/1.714)**2)*below
    # Spread a sharp crease over the shoulder. There is a slight flat
    # where the padded fabric meets the top of the sleeve.
    shoulder=cyc(z,.318,.403)*cyc(z,.533,.508)*cyc(u,3.78,5.67)*cyc(u,9.211,7.12)
    for _ in range(22):
        p[:,1:-1,:2]+=.239*shoulder[:,1:-1,None]*(p[:,2:,:2]+p[:,:-2,:2]-2.*p[:,1:-1,:2])
    p[:,:,0]+=.0102*shoulder
    p[:,:,1]-=.0086*shoulder*cyc(u,5.43,6.99)*cyc(z,.372,.447)
    p[:,:,0]-=.0089*shoulder*cyc(u,6.626,7.289)
    amount*=1.-.499*shoulder
    normal=-unitv(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
    p+=normal*(amount*s*active)[:,:,None]
    # A restrained displacement follows the shifting arm as the lens approaches.
    g=np.linalg.inv(d['body'])[:,None]@d['now']
    drift=g[:,0,:3,3]-g[0,0,:3,3]
    move=(cyc(z,.461,.19)*over*.147)[:,:,None]*drift[:,None,None,:]
    var=np.sin(a.age*.058-.773)[:,None,None]*np.cos(8.19*u-48.61*z)*active*over
    coords=p[None]+move+.0014*var[:,:,:,None]*normal[None]
    fs=[tuple(reversed(f)) for f in grid(W,L)]
    shell=surface('Sweatshirt • turn',coords,fs,m,body,level=0,step=6)
    # The torso extends around the far arm on the side turned away from camera.
    backside=p[:,::-1].copy()
    backside[:,:,0]*=-(1.-.251*cyc(-p[:,::-1,0],.123,.231))
    outside=mesh('Far shoulder • indigo',backside.reshape(-1,3),fs,m,body,smooth=True)
    def join(t,line,column,ink,radius,name):
        i=np.clip(np.floor(t).astype(int),0,L-2)
        j=np.clip(np.floor(line).astype(int),0,W-2)
        a0=(t-i)[None,:,None];b0=(line-j)[None,:,None]
        a0=np.clip(a0,0.,1.);b0=np.clip(b0,0.,1.)
        def point(q):
            return ((1.-a0)*((1.-b0)*q[:,i,j]+b0*q[:,i,j+1])
                     +a0*((1.-b0)*q[:,i+1,j]+b0*q[:,i+1,j+1]))
        path=point(coords)+point(normal[None])*column
        trace(name,path,radius,ink,body,k=6)
    height=p[:,0,2]
    cross0=np.broadcast_to(cross,(L,W))[0]
    dart0=dart[:,0]
    y=np.interp(cross0,height[::-1],np.arange(L)[::-1])
    x=np.interp(dart0,np.linspace(0.,11,W),np.arange(W))
    upper_limit=np.interp(.44,height[::-1],np.arange(L)[::-1])
    ys=np.arange(0,round(upper_limit)+1)
    xs=np.arange(61,155)
    for dz,dy,ink,wide in [(0.,0.,welt,.000881),(-.647,-.771,thread,.000398),(.771,.758,thread,.000417)]:
        join(ys,x[ys]+dz,.000139,ink,wide,'Turn • raised cover stitch')
        join(y[xs]+dy,xs,.000227,ink,wide,'Turn • dropped sleeve')
    return shell


def knit(a,body,m,welt,thread):
    band=mat('Rib cuff • navy','282e36',.878,.0,.009*a.gain,grain=.691,scale=853,bump=.000381,luster=.093)
    for cuff in list(body.parent.children):
        if not cuff.name.startswith('Cuff follows forearm'):continue
        for q in list(cuff.children):hide(q)
        rings=[(-.078,.036,.037),(-.069,.041,.042),(-.062,.043,.043),(-.057,.043,.041),
              (-.055,.045,.043),(-.053,.045,.043),(-.052,.042,.041),(-.05,.043,.04),
              (-.047,.043,.04),(-.041,.043,.039),(-.027,.041,.038),(-.016,.039,.037),
              (-.006,.038,.036),(.001,.037,.035),(.005,.037,.035),(.008,.038,.035),
              (.009,.037,.034),(.01,.034,.031),(.008,.03,.027)]
        def rib(i,t,p):
            bump=.000846*cos(78*t+.046*i)*ease(i,5,8)*(1.-ease(i,14,18))
            bump+=.000542*cos(5*t+.117*i)+.000423*sin(3*t-.416*i)
            return p+V((cos(t)*bump,sin(t)*bump,.00141*sin(4*t+.41)+.00116*cos(3*t-i*.211)))
        lathe('Cuff • tubular rib',rings,band,cuff,n=468,rot=(90,0,0),soft=1,fn=rib,caps=False)
        for k in [4,6,15]:
            z,w,h=rings[k]
            marks=[rib(k,t,V((cos(t)*(w+.000167),sin(t)*(h+.000167),z))) for t in angles(126)]
            ob=line('Cover • cuff',marks,.00051 if k==6 else .000802,thread if k==6 else welt,cuff,loop=True,bz=False)
            ob.rotation_euler=deg((90,0,0))


def sew(a,body,d,mats):
    m,welt,thread=mats
    for o in list(body.children):
        if o.name.startswith(('Sweater • yoke','Sweatshirt','Sleeve • joined','Lockstitch','Drawstring channel','Dropped hood','Cowl • facing')):
            hide(o)
    for side in 'RL':
        near=side=='R'
        ob=a.s.objects['Sleeve • '+side]
        for point in ob.data.vertices:
            x,y,z=point.co
            phi=atan2(y,x)
            taper=(.593 if near else .716)+(.411 if near else .301)*ease(z,.243,.361)
            taper+=.059*sin(133*z+2.32*sin(2*phi))*ease(z,.382,.451)*ease(z,.523,.487)
            taper*=1.-.201*ease(z,.462,.503)
            point.co.x*=taper;point.co.y*=taper
        ob.data.materials[0]=m
    for trim in list(body.parent.children_recursive):
        if trim.name.startswith(('Velcro strip','Stud')):hide(trim)
    knit(a,body,m,welt,thread)
    facing(body,m,welt,thread)
    yoke(a,d,body,m,welt,thread)
    # Indirect light bounced by sunlit masonry below her shoulder.
    q=body.matrix_world
    area('Light off the parapet',q@V((-.275,-.684,.478)),q@V((-.14,-.03,.452)),'ffd5ac',1.73*a.gain,.505)
    if 'Wind light' in a.s.objects:a.s.objects['Wind light'].data.energy*=.846
    edge(a,q,m,welt,thread)
    a.s.frame_set(1)

def edge(a,q,m,welt,thread):
    # A streak of warm light from the horizon grazes the damp cotton. Limit
    # this bounce to the fleece so it does not wash out her profile or eyes.
    reflectors=bpy.data.collections.new('Dusk • textile receivers')
    for obj in list(a.s.objects):
        if obj.hide_render or obj.type not in {'MESH','CURVE'}:continue
        if not any(mat in (m,welt,thread) for mat in obj.data.materials):continue
        reflectors.objects.link(obj)
    rim=area('Skyline • reflected sunset',q@V((-.303,-.447,.672)),q@V((-.167,-.038,.411)),'ffc3a8',3.91*a.gain,.317)
    rim.light_linking.receiver_collection=reflectors
    edge=area('Skyline • reflected blue',q@V((-.288,.489,.786)),q@V((-.161,.043,.481)),'87c9fc',.673*a.gain,.529)
    edge.light_linking.receiver_collection=reflectors
    hair=bpy.data.collections.new('Dusk • hair sheen')
    for obj in list(a.s.objects):
        if obj.hide_render or obj.type not in {'MESH','CURVE'}:continue
        if obj.name.startswith(('Short cut','Layered taper','Fringe •','Free hair','Crown • loop','Wind strands',
                                'Hair • lifted','Flagged lock','Temple locks','Lock crossing')):
            hair.objects.link(obj)
    gleam=area('Wind • silver edge',q@V((-.529,.465,1.176)),q@V((-.013,.048,.683)),'89b8fc',11.7*a.gain,.583)
    gleam.light_linking.receiver_collection=hair
    warm=area('Wind • evening rim',q@V((.139,-.383,.993)),q@V((-.051,-.011,.679)),'ffd6c1',3.42*a.gain,.351)
    warm.light_linking.receiver_collection=hair
    print('Raking light',len(reflectors.objects),len(hair.objects),'receivers',flush=True)
