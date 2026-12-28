"""C10. Refit the silhouette at the last stride, from the loaded performance.

Keep the feet, wrist motion and facial performance. Re-dress the flying hair and
exposed ankles. Shape keys on each set of locks respond to the two measured
gusts, including the free tips. The city is a set of real, moving viewpoints.
"""
import sys,math,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from reel import SOURCE_SHA
from neckline import readco,writeco
from counterlight import principal
from atmos import blend

def alter(mesh0,fn):
    if mesh0.shape_keys:
        basis=None
        for key0 in mesh0.shape_keys.key_blocks:
            v=fn(readco(key0.data))
            if basis is None:basis=v.copy()
            writeco(key0.data,v)
        writeco(mesh0.vertices,basis)
    else:writeco(mesh0.vertices,fn(readco(mesh0.vertices)))
    mesh0.update()

def motion(name,ob,coords,rate):
    k=ob.shape_key_add(name=name,from_mix=False)
    k.slider_min=-1.75;k.slider_max=1.75
    writeco(k.data,coords)
    for f,u in enumerate(rate,1):
        k.value=float(u)
        key(k,f,'value')

def comb(s,root,controls):
    # The ear becomes exposed in profile as the bob lifts behind it.
    top,low=controls['wind'].T
    breeze=s.objects['Breeze.001']
    pilot=s.objects['Slipstream.001']
    for o in root.children_recursive:
        if o.hide_render:continue
        if o.name.startswith(('Crown lock','Wind tips')):continue
        if o.type!='MESH' or not o.name.startswith(('Wind strands','Locks • at the nape',
             'Strays at the nape','Hair • lifted by the wind','Breeze • loose fibres','Swept hair')):continue
        # Define the rest shape in skull space for all three wind rigs.
        loc=np.array(o.location,dtype=float)
        if o.parent==breeze:loc+=np.array(breeze.location)
        elif o.parent==pilot:loc+=np.array(pilot.location)
        back=o.name.startswith(('Swept hair','Breeze • loose fibres'))
        def brush(v):
            x,y,z=(v+loc).T
            rear=cyc(y,.041,.134)
            temple=cyc(-x,.031,.078)*cyc(y,-.076,.012)*cyc(z,.133,.07)
            mass=cyc(y,-.083,-.003)*cyc(z,.092,-.043)
            v[:,2]+=(.068*mass+.016*temple)*cyc(y,.241,.137)
            v[:,1]+=.009*temple+.014*mass
            v[:,1]-=(.043 if not back else .049)*rear*cyc(z,.008,.084)
            v[:,1]-=.028*cyc(y,.046,.117)*cyc(z,.139,.046)
            v[:,1]-=.017*cyc(-y,.042,.114)*cyc(z,.047,.087)
            return v
        alter(o.data,brush)
    for f in range(1,121):
        t=(f-1)/24.
        a,b=top[f-1],low[f-1]
        # Empty transforms retain the authored skin and head motion.
        put(pilot,f,rot=(7.+9.*a,3.3*sin(7.8*t),3.7*cos(8.67*t)),sc=(.94,.3+.52*b,.38+.4*a))
    # Keep fine temple strands away from the cheek.
    for child in root.children_recursive:
        if child.name.startswith(('Temple locks','Lock crossing the cheek')):
            hide(child)

def gust(s,root,controls):
    # The shape of a bundle at rest, under full pressure and after the
    # acceleration pulse. Tip velocity lags the main motion by about one frame.
    winds=controls['bend'];clock=np.arange(120)/24.
    mats=[mat('Wind • '+str(i),c,.484,.017,luster=.043) for i,c in
        enumerate(['0d1016','131b23','11171e','090e16','232833','1e2831'])]
    rng=np.random.default_rng(7247)
    for tier,count,width in [(0,47,.00315),(1,109,.001214),(2,177,.00054),(3,94,.0024)]:
        front=tier==3
        rows=24;around=5
        t=np.linspace(0,1,rows)[None,:,None]
        def g(v):return rng.normal(0,v,(count,1))
        def uni(a,b):return rng.uniform(a,b,(count,1))
        a=np.linspace(-1,1,count)[:,None]+g(.042)
        phase=uni(0.,6.28)
        k=t[:,:,0]
        taper=k**1.34
        core=np.cos(a*pi*.5)
        if front:
            # The visible fringe bends out over the forehead, then turns in.
            x=.067*a+.006*np.sin(k*4.+phase*.2)*k+g(.0017)
            y=-.046-.079*np.sin(k*1.826)+.034*a*a+.005*k*k+g(.00324)
            z=.123-.023*a*a+.019*np.sin(k*3.7)-.042*k*k+.013*np.sin(a*1.7)*k+g(.004)
            z+=.0038*np.sin(phase+k*7.3)*k
            y-=.003*np.cos(phase+7.29*k)*k
            d=.0043*k*k*np.sin(k*5.5+phase)
            surge=np.stack([d,-.003*taper+.0*x,.006*taper+d*.74],-1)
            shake=np.stack([.21*d,.08*d,.71*d],-1)
        else:
            group=np.round(8.*a)/8.
            level=.48+.45*np.sin(6.8*group+.47)
            x=.062*a+.016*np.sin(2.41*k+phase*.26)*k+.0043*np.cos(k*7.61+phase)+g(.0023)
            y=.032+.052*k+.002*np.sin(phase+3.146*k)+g(.0041)*k
            z=.105+.015*core+.01*np.sin(group*6.65+k*4.11)-(.14-.056*level)*k**1.53+g(.0068)*k
            z+=.0076*np.sin(k*7.72+group*9.182)*k
            length=.116+.021*np.sin(group*8.562)+g(.0138)
            rise=.069+.061*level+.016*np.cos(13.716*group)+g(.009)
            # The upper rim catches air first. Vary lift along groups of
            # adjacent roots so there is a readable silhouette in profile.
            peak=np.maximum(.0,np.cos(15.9*group+.62))**3
            row_group=np.sin(group*16.6+1.87)
            lift=np.cos(a*15.1+1.33)
            rise+=.017*peak+.015*row_group+.017*lift-.023
            length+=.009*peak-.006*row_group+.004*lift
            # Long wisps separate above and below the denser locks.
            rise+=np.where(a>0.,.014,.0)
            if tier==2:rise+=.036*np.sin(a*28.1+2.79)
            lift_arc=np.sin(k*pi)**2
            surge_z=.012*lift_arc*np.sin(a*7.3)-.006*lift_arc
            rise+=.009*np.sin(12.338*group+.09)
            surge=np.stack([.0051*np.sin(k*4.43+phase)*taper,length*taper,rise*taper+surge_z],-1)
            wobble=k*k*np.cos(k*7.202+phase*.117+group*8.156)
            shake=np.stack([.0047*wobble,.0082*wobble,.0121*wobble],-1)
        p=np.stack([x,y,z],-1)
        theta=2.*pi*np.arange(around)/around
        size=width*(1.+g(.129))*(1.-k**(1.676 if front else 1.316))**.69+.000048
        def strands(tr):
            w=unitv(np.gradient(tr,axis=1))
            u=unitv(np.cross(w,np.array([.729,.218,-.09])))
            v=np.cross(w,u)
            tube=u[:,:,None]*np.cos(theta)[None,None,:,None]+.58*v[:,:,None]*np.sin(theta)[None,None,:,None]
            return (tr[:,:,None,:]+tube*size[:,:,None,None]).reshape(-1,3)
        strips=np.array(grid(around,rows,True))
        faces=(strips[None]+np.arange(count)[:,None,None]*(around*rows)).reshape(-1,4)
        ids=np.repeat(rng.choice(len(mats),count,p=[.27,.14,.27,.219,.065,.036]),len(strips))
        ob=mesh('Fringe • wind' if front else 'Gust • '+str(tier),strands(p),faces,mats,root,smooth=True,mid=ids)
        ob.shape_key_add(name='Rest')
        w=winds[:,0]*(.636+tier*.065)+winds[:,1]*(.364-tier*.065)
        if tier==2:w=1.012*w
        fl=(.491*np.sin(clock*13.442+tier*1.76)+.457*np.cos(clock*9.763+tier*1.35))*(.48+.58*w)
        motion('Pressure',ob,strands(p+surge),w)
        motion('Rebound',ob,strands(p+shake),fl)


def ankles(s):
    from stage import lathe
    # Bind to exactly the same shins as the original skinned trousers. The
    # feet retain the integrated roll and all 120 original contact points.
    sk=s.objects['Rig • articulated cloth']
    tone=mat('Ankles • backlit','d3aa93',.686,.006,grain=.273,scale=170,bump=.000147)
    sock=mat('Half sock • rim','ddd5cd',.874,grain=.391,scale=423,bump=.000126)
    for j,name in enumerate('RL'):
        pants=s.objects['Cargo trousers • '+name]
        edge=s.objects['Stitch • leg'+('.001' if j else '')]
        def leg(x):
            z=x[:,2].copy()
            k=cyc(z,.559,.749)
            x[:,:2]*=(1.-.082*k[:,None])
            x[:,2]-=.039*k
            return x
        for q in (pants,edge):alter(q.data,leg)
        def shin(o):
            vg=o.vertex_groups.new(name='Shin.'+name)
            vg.add(list(range(len(o.data.vertices))),1.,'REPLACE')
            mod=o.modifiers.new('Follow lower leg','ARMATURE')
            mod.object=sk
            mod.use_deform_preserve_volume=True
            subdiv(o,2)
        side=2*j-1
        def form(row,a,v):
            v.x+=side*.0046*math.exp(-((v.z-.776)/.014)**2)*(.5+.5*cos(a+.319*side))
            return v
        shin(lathe('Achilles • '+name,[(.658,.029,.032),(.702,.033,.037),(.734,.032,.036),
            (.747,.031,.034),(.762,.029,.034),(.777,.028,.033),(.793,.032,.033),
            (.811,.031,.029),(.823,.026,.022),(.834,.013,.014)],
            tone,pants.parent,n=32,fn=form))
        shin(lathe('Shoe liner • '+name,[(.772,.028,.031),(.774,.031,.035),(.776,.032,.036),
            (.779,.031,.036),(.78,.031,.035),(.782,.032,.036),(.792,.033,.035),(.809,.031,.029)],
            sock,pants.parent,n=32,fn=form))

def vista(s):
    # At the original focal length, the far fine lines need the defocus
    # measured behind the runner. The focal distance follows her eye.
    s.camera.data.dof.aperture_fstop=1.183
    s.camera.data.dof.aperture_blades=9
    rng=np.random.default_rng(3914)
    seq=bpy.data.collections['Past the gutter • tiled roofs']
    mats=[mat('Fired tile • '+q,q,.548,.092,grain=.46,scale=48,bump=.0013)
        for q in ['64504b','686369','575860','414453','31404e','453841','4e5663','514a44']]
    plaster=[mat('Lime wash • '+q,q,.78,grain=.39,scale=6)
        for q in ['c2b1a0','d2c6b8','968d87','c2c3bf','969da4','aea09c']]
    lamps=[mat('At dusk • '+q,q,.44,glow=.759) for q in ['ffda9d','f7e1af','fff7ed','f5cb80']]
    for o in seq.objects:
        if o.name.startswith(('Power line','Crossarm','Distribution pole','Aerial and wire')):hide(o)
        if o.name.startswith('Evening apartments'):
            o.scale.x*=.741
            o.location.z-=rng.uniform(.05,1.866)
        if not o.name.startswith('Machiya'):continue
        roof=rng.choice(len(mats))
        paint=rng.choice(len(plaster))
        for k,m in enumerate(o.data.materials):
            if m.name.startswith('Tile '):o.data.materials[k]=mats[roof]
            if m.name.startswith('Stucco '):o.data.materials[k]=plaster[paint]
            if m.name.startswith('Dusk pane') and rng.random()<.06:
                o.data.materials[k]=lamps[rng.choice(len(lamps))]
        h=o.location.y
        if abs(h-11.65)<.1 and abs(o.location.x+.871)<.1:
            hide(o)
            continue
        u=rng.uniform(.51,.814)
        o.scale.x*=u;o.scale.y*=u
        # Pull apart the silhouettes that merged in the earlier take.
        o.location.z-=rng.uniform(.288,1.553) if h>25. else rng.uniform(.284,.963)
    from town import house,hiproof
    # A nearer ridge and a few glazed eaves, separated by narrow lanes.
    rng=random.Random(5234)
    for j,(x,y,z,w,theta,sz) in enumerate([
       (-3.58,9.62,-.983,.413,-36,2.75),(-.931,12.87,.335,.498,5.,3.08),
       (2.631,11.31,-.487,.392,-39.,2.485),(4.85,8.35,-.912,.402,63.,2.997),
       (3.11,16.75,-.051,.623,51,4.732),(-6.9,16.247,.41,.51,39.,3.82),
       (-3.891,19.055,.675,.411,-18.4,3.16),(.83,22.09,.38,.461,17.,4.24)]):
        o=house(rng.randint(1,18),rng,False,.087)
        if j==1:
            hide(o)
            g=Batch('Ridge and flashing')
            r=mats[-2]
            hiproof(g,5.4,6.233,5.118,.441,r,'a7a098',True,True)
            g.b((0,0,2.692),(6.233,5.118,5.398),plaster[0])
            o=g.done()
        hi=np.percentile(readco(o.data.vertices)[:,2],98.819)
        o.location=(x,y,z-5.52)
        o.scale=(w,w,5.52/hi)
        o.rotation_euler.z=R(theta)
    # Opaque painted walls rather than another wash of evening blue.
    for m in bpy.data.materials:
        if not m.get('haze') or not m.node_tree:continue
        for k in m.node_tree.nodes:
            if k.type=='EMISSION':
                k.inputs[0].default_value=color('b4a9ad')
            if k.type=='MAP_RANGE' and abs(k.inputs[1].default_value-13.)<.01:
                k.inputs[1].default_value=24.7
                k.inputs[4].default_value=.329
    # The late sun picks out a few rows of windows against the cool roofs.
    b=Batch('Kitchen lights')
    for j in range(35):
        x,y,z=rng.uniform(-21,13),rng.uniform(39,58),rng.uniform(-1.817,1.076)
        width=rng.uniform(1.86,3.89)
        b.b((x,y,z-3.678),(width,2.33,7.356),rng.choice(plaster))
        b.b((x,y,z+.039),(width+.08,2.44,.082),rng.choice(mats))
        b.b((x+.634,y,z+.163),(.41,.528,.382),rng.choice(plaster))
        for k in range(3):
            for i in range(3):
                light=(rng.choice(lamps) if rng.random()<.076 else rng.choice(mats))
                b.b((x+(i-1)*width*.309,y-1.187,z-k*1.55-.715),(.574,.06,.751),light)
    b.done()
    for k in range(4):
        for j in range(12):
            x,y=j*(2.581+.266*k)-17.61-rng.random()*.71,26.4+4.683*k
            z=rng.uniform(.59,1.525)-.775*(k==0)
            o=house(rng.randint(1,18),rng,False,.127)
            h=np.percentile(readco(o.data.vertices)[:,2],99.12)
            o.location=(x,y,z-2.1)
            u=rng.uniform(.235,.323)
            o.scale=(u,u,2.1/h)
            o.rotation_euler.z=R(rng.choice([-34,-12,21,50,81])+rng.gauss(0.,8.66))
            for p,m in enumerate(o.data.materials):
                if m.name.startswith('Tile '):o.data.materials[p]=rng.choice(mats)
                if m.name.startswith('Stucco '):o.data.materials[p]=rng.choice(plaster)
    # Small aerials, overhanging awnings and narrow streets break up the
    # mass of the residential block immediately behind the parapet.
    for j,(x,y,z) in enumerate([(-9.56,21.4,.41),(-6.46,19.57,.817),(-2.82,21.,1.137),
        (-4.873,23.75,.639),(1.17,18.9,.927),(3.556,21.,.91),(4.67,24.8,.25)]):
        b=Batch('Walkup • windows')
        x0,y0=x,y
        x,y=0.,0.
        z-=[.42,.73,1.23,.24,.78,.52,.12][j]
        q=rng.choice(plaster)
        w=1.47+.391*rng.random()
        b.b((x,y,z-2.283),(w,2.19,4.566),q)
        b.b((x,y,z+.017),(w+.11,2.32,.049),rng.choice(mats))
        b.b((x-.313,y,z+.136),(.32,.39,.308),rng.choice(plaster))
        for floor in range(3):
            h=z-.464-.927*floor
            for col in range(4):
                t=x+(.21*w)*(col-1.5)
                pane=rng.choice(lamps if rng.random()<.086 else mats)
                b.b((t,y-1.118,h),(.206,.068,.366),pane)
            b.b((x,y-1.25,h-.252),(w+.04,.35,.058),rng.choice(mats))
            b.b((x,y-1.386,h-.174),(w+.039,.05,.096),q)
            b.b((x,y-1.415,h-.049),(w+.024,.036,.024),rng.choice(mats))
        edge=x-.47*w
        b.b((edge,y-1.131,z-1.768),(.052,.05,3.44),rng.choice(mats))
        o=b.done()
        o.location=(x0,y0,0.)
        o.rotation_euler.z=R([-28,-37,27,42,-32,44,-39][j])
    # Varied heights along the horizon and mature trees beyond the houses.
    b=Batch('Chestnuts • distant gardens')
    leaves=[mat('Rustling leaves '+c,c,.79,glow=.24,grain=.74,scale=17)
            for c in ['484439','202e32','30363b','303c3f','4c5147','282c2e']]
    for x,y,z,a in [(-14.51,36.47,1.12,.526),(-3.4,41.9,1.21,.77),
                (2.773,37.,.799,.516),(6.62,31.,.491,.721),(-23.1,50.6,2.47,1.566)]:
        b.b((x,y,z-1.),(.112,.112,2.07),mats[0])
        for i in range(215):
            th=rng.uniform(0,2*pi)
            phi=rng.uniform(-1.19,1.57)
            u=rng.uniform(.248,.571)*a
            pt=np.array((x,y,z-.391*a))+np.array([1.42*cos(th)*cos(phi),sin(th)*cos(phi),.884*sin(phi)])*a*(1. if i<149 else rng.uniform(.03,.824))
            offs=np.array(((.033,.18,.873),(.428,.824,.13),(.769,-.444,.147),
                (-.832,-.653,.033),(-.54,.718,.142),(-.071,.032,-.634)))
            b.geo(offs*u+pt,[(0,2,1),(0,1,4),(0,4,3),(0,3,2),(5,1,2),(5,2,3),(5,3,4),(5,4,1)],rng.choice(leaves))
    for j,(x,y,z,h) in enumerate([(-5.839,17.81,.84,3.),(-1.548,22.12,.65,3.6),(3.242,23.62,1.465,3.58)]):
        b.b((x,y,z-h/2),(.047,.046,h),mats[1])
        for k in range(2):
            b.b((x+.04,y,z-.187*k-.136),(.387,.034,.04),mats[2])
    b.done()
    # Return blue skylight into the shadowed rows, independently of
    # the face and the light from the falling sparks.
    for m in bpy.data.materials:
        if not m.name.startswith(('Tile ','Lime wash','Fired tile','Stucco ','Dusk pane','C • ')):continue
        if m.node_tree is None:continue
        bs=next((q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None)
        if not bs or bs.inputs['Emission Strength'].is_linked or bs.inputs['Emission Strength'].default_value>.01:continue
        socket(bs,'Emission Color',color('abb4c3'))
        socket(bs,'Emission Strength',.042 if not m.name.startswith('Dusk') else .029)
    t=bpy.data.materials['Dermis • nagi'].node_tree
    bs=principal(bpy.data.materials['Dermis • nagi'])
    pin=bs.inputs['Emission Color']
    x=blend(t,pin.links[0].from_socket,'c9aaa3',.054,(-76,935))
    t.links.new(x,pin)
    socket(bs,'Emission Strength',.832)
    from evening_glow import twilight
    twilight(s,10,'glow2')
    fill=area('Apricot sky',(2.746,-1.113,2.58),(-.85,.0,.976),'ffe1c7',54.25,3.537)
    fill.visible_glossy=False
    area('Water tower • bounce',(-3.04,1.53,3.715),(-.831,.0,1.054),'e9f2ff',39.49,3.496)
    for name,q,k in [('Worn zinc','bebbb4',.261),('Pullover • diagonal knit','625755',.156),
                   ('Wet roofing • slate','39393b',.19),('Indigo charcoal • trousers','24232b',.179)]:
        m=bpy.data.materials[name]
        bs=principal(m);t=m.node_tree
        pin=bs.inputs['Base Color']
        if pin.is_linked:
            x=blend(t,pin.links[0].from_socket,q,k,(-61,1283))
            t.links.new(x,pin)
    s.objects['Sun.001'].data.color=color('d1e3fe')[:3]

def oppose(d,j,amount):
    """Oppose the thumb around the curled index without stretching a bone."""
    from mathutils import Vector,Quaternion,Matrix
    sign=1-2*j
    aims=[(.39*sign,-.541,-.749),(.247*sign,-.574,-.781),(-.557*sign,-.338,-.76)]
    I=Quaternion()
    for i,weight in enumerate(amount):
        if weight<=0:continue
        old=I.copy()
        for k,t in enumerate(aims):
            part=d['bones'][i,j,4,k,:3,:3]
            local=Matrix(part.tolist()).to_quaternion()
            A=old@local
            direction=A@Vector((0.,-1.,0.))
            adjust=direction.rotation_difference(Vector(t).normalized())
            rot=I.slerp(adjust,float(weight))@A
            part[:]=(old.inverted()@rot).to_matrix()
            old=rot

def grip(s):
    from road import curve_little
    from rim_contact import flex
    from dexterity import sculpt
    from mathutils import Euler
    d=dict(np.load(DATA/'cloth_10_r52e.npz'))
    assert d['sha']==sha(BUILD/'r52e'/'10.blend')
    curve_little(d,9)
    f=np.arange(1,121)
    for j,side in enumerate('RL'):
        o=s.objects['Glove and fingertip • '+side]
        # Flex the proximal joints during the approach. The release of the
        # fingers follows the second step as both arms come up for the dive.
        effort=cyc(f,112.,97.)*(.428+.031*np.sin(f*.109))
        flex(d,j,[[33,8,18],[33,8,17],[29,6,15],[31,11,20],[21,16,8]],effort)
        oppose(d,j,cyc(f,111.,97.))
        v,fs,mid,tags=sculpt(10,2*j-1,d['bones'][:,j],True)
        assert v.shape==(120,len(o.data.vertices),3)
        if j==0:
            reach=cyc(f,42.,68.)*cyc(f,98.,83.)
            load=cyc(f,12.,34.)*cyc(f,67.,42.)
            yaw=-10.*reach+20.*load
            roll=13.7*cyc(f,41.,62.)*cyc(f,103.,91.)-3.*load
        else:
            yaw=-27.*cyc(f,77.,46.)
            roll=-19.*cyc(f,46.,11.)
        # Spread the wrist bend from under the glove to the metacarpals.
        keys=o.data.shape_keys.key_blocks
        for i,p in enumerate(v):
            r=np.asarray(Euler((R(4.),R(roll[i]),R(yaw[i]))).to_matrix())
            pivot=np.array([0.,-.005,.0])
            weight=cyc(-p[:,1],-.024,.058)[:,None]
            q=p+weight*((p-pivot)@(r.T-np.eye(3)))
            writeco(keys[i].data,q)
            if i==0:writeco(o.data.vertices,q)
        o.data.update()
    # A shallower case with the shoulder end still attached.
    o=s.objects['Pack • canopy']
    o.scale=(.981,.812,.886)
    o.location.y-=.016
    o.location.z-=.013
    for ob in o.children:
        if ob.name.startswith('Pull / red webbing'):
            ob.data.materials[0]=mat('Pull tab • oxide','512b28',.674)
    s.frame_set(1)

def neck(s,controls):
    chest=s.objects['Chest • pitch, roll, twist']
    def collar(v):
        x,y,z=v.T
        up=cyc(y,-.081,.094)
        sleeve=cyc(np.abs(x),.069,.118)
        v[:,0]*=1.+.095*up
        v[:,1]+=.047*up+.008*sleeve
        v[:,2]+=.032*up-.005*sleeve
        return v
    for ob in chest.children:
        if ob.hide_render or not ob.name.startswith(('Hood • shoulder load','Knit • facing','Worn edge')):continue
        if ob.type=='MESH':alter(ob.data,collar)
        if ob.type=='CURVE':
            for sp in ob.data.splines:
                for pt in sp.points:
                    pt.co=(*collar(np.array([pt.co[:3]]))[0],pt.co[3])
    # The belt tails hang down at contact and lift independently.
    for j in (0,1):
        ob=s.objects['Tail of belt • '+str(j)]
        def drape(v):
            w=np.repeat(np.linspace(0.,1.,53),2)
            v[:,2]-=(.117+.037*j)*(w**1.39)
            v[:,1]-=.027*w
            return v
        alter(ob.data,drape)
        a=readco(ob.data.vertices)
        w=np.repeat(np.linspace(0.,1.,53),2)
        a[:,2]+=(.157-.035*j)*w*w
        b=controls['bend'][:,j]
        speed=cyc(np.arange(120),34.,85.)
        motion('Rolling gust',ob,a,speed*(.44+.56*b))
    # The upper bridge of the harness, curved over the shoulder padding.
    # The lower section remains free to swing with the case.
    link=s.objects['Parachute • harness']
    mat0=bpy.data.materials['Padded load straps']
    lathe('Bridge • upper yoke',[(.36,.097,.043),(.389,.127,.052),
        (.42,.136,.067),(.455,.126,.069),(.483,.113,.065),(.496,.097,.054),
        (.502,.078,.037),(.506,.053,.027)],mat0,link,loc=(0.,.134,0.),n=36,soft=2)
    s.objects['Lumbar pads'].scale.z*=1.116
    m=principal(bpy.data.materials['Clasp • gunmetal'])
    pin=m.inputs['Base Color']
    if not pin.is_linked:pin.default_value=color('8d999d')
    socket(m,'Emission Strength',.068)
    # The nails are just visible under the split fingertip gloves.
    for name in ('Temperature • fingertips','Nail • pearl','Edge of the nail','Joint creases'):
        m=bpy.data.materials[name]
        t=m.node_tree;bs=principal(m)
        pin=bs.inputs['Base Color']
        if pin.is_linked:
            out=blend(t,pin.links[0].from_socket,'58362d',.61,(-164,964))
            t.links.new(out,pin)
        else:pin.default_value=color('945548')
        socket(bs,'Emission Strength',.026)

def build(tag):
    src=BUILD/'view5'/'10.blend'
    data=np.load(DATA/'runner-wind.npz')
    assert data['scene']==sha(src) and data['source']==SOURCE_SHA
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    Set.N=120;Set.shot=10;Set.group=s.collection;s.frame_set(1)
    with group('C10 • wind over the rooftops'):
        root=s.objects['Continuity • from 11']
        comb(s,root,data)
        gust(s,root,data)
        ankles(s)
        grip(s)
        neck(s,data)
        vista(s)
    s.frame_set(1)
    s['version']=tag;s['provenance']=sha(src)
    s['motion reference']=sha(DATA/'runner-wind.npz')
    configure(s,1080,49,'cpu')
    save(s,BUILD/tag/'10.blend')
if __name__=='__main__':
    tag=sys.argv[-1]
    assert tag.isalnum()
    build(tag)
