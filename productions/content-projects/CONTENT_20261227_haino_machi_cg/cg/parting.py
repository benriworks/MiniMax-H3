"""The control-room lights reflected in the scientist's raised visor."""
from pumps import *

def set_dressing(r):
    # Keep the bulkhead and map in the same place in the close view.
    b=Batch('Across the switchboard')
    if Set.shot==33:
        # Bolted access covers interrupt the pools of light in the foreground.
        for j in range(4):
            x=-1.912+.689*j
            b.b((x,-1.206,.00021),(.685,.0029,.00075),r.dark)
        b.b((-1.19,-1.967,.00021),(.0023,1.512,.00075),r.dark)
        area('Map reflection on floor',(-1.369,.717,.981),(-1.363,-1.426,.097),'bde9fb',21.376,.197)
        point('Green threshold',(-1.079,1.407,.076),'cadf6d',1.21,.221)
    for i,y in enumerate([-3.153,-.286,1.823]):
        x=-2.284
        b.b((x,y,1.851),(.314,1.699,.042),r.dark)
        b.b((x+.149,y,1.814),(.012,1.694,.051),r.nickel)
        for s in (-1,1):
            b.pipe((x+.01,y+s*.586,1.862),(x+.01,y+s*.586,2.351),.0084,r.nickel)
    r.run(b,(-2.251,-2.391,2.227),(-2.251,4.368,2.227),.162,5,r.paint)
    r.run(b,(-2.181,2.299,2.308),(-2.181,2.299,.089),.092,5,r.paint)
    for z in (.644,1.243,1.563,1.961):r.flange(b,(-2.181,2.299,z),(0,0,-1),.09)
    r.valve(b,(-2.181,2.299,1.249),(1,0,0),.147,.121)
    for y in np.arange(.386,1.278,.156):
        for i in range(5):
            x=-2.144+.049*i
            b.pipe((x,y,.905-.013*i),(x,y,.926-.013*i),.008,r.lamp if i==1 else r.nickel,8)
    b.done()
    if Set.shot==33:
        b=Batch('Bridge')
        catwalk(b,r,-4.16,4.077,-2.449,.671,2.842)
        for z in (2.81,2.947,3.592):
            b.b((-1.777,.021,z),(.022,8.388,.062),r.ring)
        for j in np.arange(-4.1,4.078,.059):b.b((-2.124,j,2.846),(.687,.02,.027),r.nickel)
        b.done()
        b=Batch('Hose fittings')
        for i in range(2):
            line('Coiled hose',[(-.739+.42*cos(a),1.812+.783*sin(a),.042+.037*sin(a*1.5+i)) for a in np.linspace(0,pi*3.77,75)],
                 .0161,r.ring,bz=False)
        b.done()
        area('Hatch illumination',(-1.716,.141,2.194),(-.198,3.16,1.344),'9ec5d9',128.173,1.244)
        area('Reflected map light',(-1.353,1.362,2.137),(-1.833,2.384,1.736),'72b9d1',31.317,.863)
        point('Lid glint',(-.721,1.544,.946),'dae588',5.383,.163)
    area('Meter work light',(-1.291,.351,1.601),(-1.988,1.102,1.384),'8ebace',24.86,.658)
    area('Narrow glints',(-1.488,-1.315,.641),(-1.703,-.064,.453),'b2e5fa',3.32,.287)
    # A pitted cast floor with scattered pools of water.
    m=bpy.data.materials['Oily floor'];t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    p=newnode(t,'ShaderNodeNewGeometry',(-1832,2441)).outputs['Position']
    for i,(frequency,rough,amp,weight) in enumerate([(39.878,.763,.04277,.683),(171.436,.761,.00676,.401)]):
        y=2156-531*i
        grit=variation(t,p,frequency,6.314,rough,(-1421,y),.783)
        tint=ramp(t,grit,[(.268,'0a1015'),(.401,'383833'),(.498,'76746e'),(.537,'524f46'),(.711,'97957f')],(-1068,y))
        hue=blend(t,bs.inputs['Base Color'].links[0].from_socket,tint,weight,(-687,y))
        t.links.new(hue,bs.inputs['Base Color'])
        q=newnode(t,'ShaderNodeBump',(-472,-816-i*247))
        socket(q,'Distance',amp);socket(q,'Strength',.517)
        t.links.new(grit,q.inputs['Height']);t.links.new(bs.inputs['Normal'].links[0].from_socket,q.inputs['Normal'])
        t.links.new(q.outputs[0],bs.inputs['Normal'])
    pool=variation(t,p,5.23,6.521,.715,(-1179,866),.417)
    wet=ramp(t,pool,[(.281,(.214,)*3),(.466,(.427,)*3),(.512,(.132,)*3),(.547,(.239,)*3),(.704,(.274,)*3)],(-794,771))
    t.links.new(wet,bs.inputs['Roughness']);socket(bs,'Specular IOR Level',.327)

def work_lights(a):
    """One fluorescent tube rakes the visor as the head drops and leaves the light."""
    o=a.head.specs
    o.location.y-=.0044;o.location.z+=.0034
    edge=bpy.data.materials['Moulded plastic']
    p=next(q for q in edge.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
    socket(p,'Base Color',color('becfd0'));socket(p,'Metallic',.162);socket(p,'Roughness',.264)
    socket(p,'Emission Color',color('a6bdc3'));socket(p,'Emission Strength',.31)
    glint=mat('Reflected cool white','defff9',.234,.21,glow=2.012,alpha=.814)
    mist=mat('Reflected blur','afdcdb',.249,.069,glow=1.38,alpha=.318)
    p=next(q for q in glint.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
    p1=next(q for q in mist.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
    def spot(x,z):
        return V((x,-.0221+.014*(x/.071)**2+.002*(z/.026)**2,z))
    for k,s in enumerate((-1,1)):
        root=empty('Reflection %d'%k,(0,0,0),o)
        for i in range(4):
            v=[]
            base=.034 if s>0 else -.023
            for j in range(23):
                f=j/22
                x=base+.031*(f-.5)+.00227*i
                z=-.016+.041*f+.0032*cos(6*f+1.375)
                w=.00731 if i==3 else .00231
                for d in [-1,1]:v.append(spot(x+d*w*(.13+.87*sin(pi*f)**.81),z))
            band=mesh('White strip',v,grid(2,23),mist if i==3 else glint,root,smooth=True)
            band.visible_shadow=False
        for f in Set.frames(2):
            T=timeat(f)+(4 if Set.shot==34 else 0)
            put(root,f,(.0061*cos(T*2.31)+.0043*sin(1.34*T),0,.0019*sin(3.58*T)),rot=(0,1.106*sin(1.428*T),0))
    for f in Set.frames(2):
        T=timeat(f)+(4 if Set.shot==34 else 0)
        w=(1-ease(T,7.721,8.366))*(.81+.159*cos(2.83*T)+.133*sin(4.71*T))+.065
        for q,amount in [(p,7.716),(p1,3.971)]:
            v=q.inputs['Emission Strength'];v.default_value=w*amount
            key(v,f,'default_value')
            v=q.inputs['Alpha'];v.default_value=w*(.851 if q==p else .316);key(v,f,'default_value')


def map_contact(a):
    # Keep the loose hair in contact with the smooth cover of the back-lit map.
    plane=box('Behind the map • contact volume',(-3.304,0,1.568),(2.012,5.963,3.284),'050706')
    plane.hide_render=True;plane.display_type='WIRE';plane.hide_select=True
    for name in ['Swept locks','White flyaways','Roots']:
        o=bpy.data.objects[name]
        mod=o.modifiers.new('Rest against the map','SHRINKWRAP')
        mod.target=plane;mod.wrap_method='NEAREST_SURFACEPOINT';mod.wrap_mode='OUTSIDE';mod.offset=.001
    material=bpy.data.materials['Stained lab coat']
    def bunched(i,t,p):
        p.y+=.0064*cos(t*13+i)*sin(pi*i/10)
        p.y-=.101-.018*cos(t*7)
        p.y*=1.0+.044*cos(12*t+4*i)
        p.y+=.112
        return p
    lathe('Folds behind the shoulders',[(.094,.079,.044,.064),(.167,.135,.049,.084),
        (.21,.15,.041,.081),(.257,.149,.036,.093),(.322,.152,.031,.091),
        (.368,.139,.029,.108),(.381,.141,.027,.107),(.412,.134,.029,.109),
        (.446,.141,.024,.094),(.468,.134,.026,.076),(.483,.134,.024,.059)],
        material,a.body,n=72,soft=2,fn=bunched)
    # The coat folds over the seam, following his shoulder as he breathes.
    for s in [-1,1]:
        vs=[]
        for i in range(24):
            theta=-.53+2.897*i/23
            for t0 in np.linspace(0,1,13):
                x=s*(.046+.112*t0)
                y=.086*sin(theta)*(1-.458*t0)-.013
                z=.502-.021*t0+.019*cos(theta)+.007*cos(theta+8*t0)
                vs.append((x,y,z))
        o=mesh('Collar • back of neck',vs,grid(13,24),material,a.body,smooth=True)
        thick(o,.005);subdiv(o,1)
    def back(i,u,p):
        p.z-=.009*cos(5*u+i*.51)+.008*cos(7*u-i*.58)+.018*max(0,-sin(u))
        return p
    lathe('Collar • ecru',[(.441,.116,.093,-.007),(.477,.121,.101,-.006),
        (.492,.121,.102,-.01),(.508,.104,.086,-.005),(.526,.092,.084,-.013),
        (.535,.088,.081,-.021),(.523,.078,.074,-.019)],material,a.body,n=61,soft=2,fn=back)
    # The roll neck overlaps the old seam as the head drops forward.
    m=texcloth('Knit collar • damp','434949',.916,193)
    lathe('Seated collar',[(.442,.103,.106,-.012),(.501,.084,.094,-.021),(.519,.076,.088,-.026),
          (.528,.074,.079,-.03),(.539,.075,.077,-.031),(.55,.069,.073,-.03),
          (.556,.069,.072,-.03),(.562,.061,.063,-.034),(.522,.056,.061,-.034)],m,a.body,n=56,soft=2)


def pursed(a):
    """Japanese u and o narrow the corners while projecting the lips forward."""
    from portrait import UP,DOWN,weights,skey
    head=a.head.rig;o=head['o']
    rest=np.array([v.co[:] for v in o.data.shape_keys.key_blocks[0].data])
    x0,y0,z0=(rest[13]+rest[14])*.5
    v=rest.copy()
    for i,(x,y,z) in enumerate(rest[:468]):
        dx=x-x0;dz=z-z0
        k=weights(dx,0,.031)*weights(dz,0,.014)
        v[i,0]-=dx*.623*k
        v[i,1]-=.0077*k
        v[i,2]+=.0027*k*(1 if dz>0 else -1)*weights(dx,0,.012)
        v[i,2]-=.0021*k*weights(abs(dx),.029,.01)
    rim=UP+DOWN[-2:0:-1]
    for i,j in enumerate(rim):v[-2*len(rim)+i]+=v[j]-rest[j]
    return skey(o,'Rounded vowels',v)

def speech_shape(f,u,rounded):
    # The isolated recordings determine each phrase boundary. Internal vowel times
    # are hand-directed on the 24 fps picture. Values are independent of the amplitude envelope.
    if Set.shot==33:
        m=path(f,(1,0),(64,.0),(67,.16),(70,.83),(73,.79),(75,.344),(79,.723),(81,0),
             (85,0),(87,.54),(89,.776),(92,0))
        w=path(f,(1,1),(19,1),(22,.58),(24,1),(26,.55),(29,1),(33,.81),(36,1),
             (61,1),(65,.83),(67,.63),(70,.74),(74,.42),(76,.69),(78,.85),(80,.09),(82,.887),
             (85,.91),(86,.14),(88,.834),(93,.7))
    else:
        m=path(f,(1,0),(11,0),(14,.871),(16,.719),(18,.918),(20,.568),(24,0),
             (26,.114),(29,.658),(31,.873),(33,.128),(35,.0),(38,.531),(41,.711),(44,.351),
             (46,.041),(50,0),(60,.08),(63,.795),(65,.643),(68,.234),(70,0),(81,0))
        w=path(f,(1,1),(14,.774),(16,.69),(17,.597),(20,.739),(27,.25),(30,.49),(32,.783),(34,.87),
             (36,.763),(38,.391),(41,.69),(43,.644),(45,.947),(47,.713),(61,.741),(63,.593),(66,.731),
             (69,1),(71,.77),(73,1),(75,.741),(76,.946),(81,.244))
    rounded.value=m;key(rounded,f,'value')
    return sat(w*u),m


def straps(a):
    woven=texcloth('Headband • elastic','364349',.79,231)
    seam=texcloth('Headband edging','2b3a45',.69,311)
    h=a.head.mask
    for k in (1,-1):
        vs=[]
        for angle in np.linspace(-2.04,2.04,71):
            sn,cs=sin(angle),cos(angle)
            z=.053+.041*k+.008*cos(angle)+.0041*cos(angle*4)
            for t in (-1,-.81,.0,.81,1):
                vs.append(((.091+.0018*cos(t*4))*sn,.083+(.116+.0021*cos(t*4))*cs,z+.0073*t))
        o=mesh('Back of mask',vs,grid(5,71),woven,h,smooth=True)
        subdiv(o,1);thick(o,.002)
        line('Topstitched strap',vs[::5],.000815,seam,h,bz=False)
        for s in (-1,1):
            line('Band near ear',[(s*.054,-.013,.006),(s*.067,.006,.014),(s*.079,.024,.038+k*.026),
                   (s*.083,.04,.053+.038*k),(s*.089,.057,.054+k*.041)],.0053,woven,h)
    for s in (-1,1):
        for j in range(2):
            box('Slide buckle',(s*.069,.157,.061+.041*(2*j-1)),(.011,.007,.021),seam,h,.002,(0,0,-s*34))
