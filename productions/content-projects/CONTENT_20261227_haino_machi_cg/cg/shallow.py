"""Water over worn concrete. The arcs follow the actual hands, knee and shoes."""
from cvplayer import *
from atmos import variation,ramp,blend
from weight_of_news import channel
from math import ceil
def surface_light(s,n,ob):
    def window(p,target,w,h,energy,tint):
        a=area('Tube in the water',p,target,tint,energy,w)
        a.data.shape='RECTANGLE';a.data.size_y=h
        a.data.diffuse_factor=.021;a.data.volume_factor=.0
        a.visible_camera=False
        c=bpy.data.collections.new('Wet reflections')
        c.objects.link(ob)
        a.light_linking.receiver_collection=c
    if n==31:
        window((.075,2.691,.886),(.388,-.233,.003),.155,1.21,10.43,'c9e9fc')
        window((-1.216,1.921,.623),(-.538,.164,.003),.047,.47,1.724,'6eafc1')
    else:
        window((-.69,1.874,.382),(-.717,.441,.003),.814,.276,4.873,'8cd6f9')
    s.frame_set(1)
def waterline(s,n,beats,wet=0):
    # The reflections come from rays cast in the actual set. Fragments of
    # concrete break through the thin sheet and the crest breaks up the tubes.
    name='Flooded service hall'
    mat0=bpy.data.materials['Oily floor'].copy()
    mat0.name=name
    bs=channel(mat0.name)
    t=bs.id_data
    p=newnode(t,'ShaderNodeNewGeometry',(-2491,6241)).outputs['Position']
    uneven=variation(t,p,26.73,4.274,.667,(-2218,6234),.658)
    drop=variation(t,p,137.,3.42,.626,(-2194,5772),.452)
    warp=variation(t,p,4.731,4.617,.671,(-2221,5343),.842)
    edge=blend(t,warp,uneven,.233,(-1761,5387))
    shade=ramp(t,edge,[(.139,'203535'),(.322,'323632'),(.471,'41423e'),(.555,'2a312b'),(.697,'3e4347'),(.801,'223231')],(-1462,5511))
    lights=blend(t,shade,bs.inputs['Base Color'].links[0].from_socket,.624,(-1136,5267))
    t.links.new(lights,bs.inputs['Base Color'])
    rough=ramp(t,edge,[(.291,(.256,)*3),(.411,(.162,)*3),(.5,(.146,)*3),(.537,(.244,)*3),(.604,(.357,)*3),(.81,(.181,)*3)],(-1462,5991))
    t.links.new(rough,bs.inputs['Roughness'])
    gloss=ramp(t,edge,[(.284,(.41,)*3),(.436,(.746,)*3),(.527,(.736,)*3),(.626,(.274,)*3),(.754,(.293,)*3)],(-1391,6391))
    t.links.new(gloss,bs.inputs['Coat Weight'])
    from weight_of_news import regrade
    k=.327 if n==31 else .173
    regrade(t,bs.inputs['Coat Weight'],(k,k,k),(-694,6814))
    socket(bs,'Coat Roughness',.071 if n==31 else .14)
    socket(bs,'Specular IOR Level',.079 if n==31 else .055)
    socket(bs,'Metallic',.016)
    sample=None
    for j,(tex,amt,strength) in enumerate([(warp,.00361,.371),(uneven,.00372,.834),(drop,.001892,.728)]):
        bp=newnode(t,'ShaderNodeBump',(-1001+j*275,6204-j*182))
        if sample:t.links.new(sample,bp.inputs['Normal'])
        t.links.new(tex,bp.inputs['Height']);socket(bp,'Distance',amt);socket(bp,'Strength',strength)
        sample=bp.outputs[0]
    t.links.new(sample,bs.inputs['Normal']);t.links.new(sample,bs.inputs['Coat Normal'])
    rng=np.random.default_rng(1321)
    h,w=(219,165) if n==31 else (161,107)
    y,x=np.meshgrid(np.linspace(-1.562,2.511,h,dtype='f'),np.linspace(-1.27,1.288,w,dtype='f'),indexing='ij')
    x+=rng.normal(.0,.00165,x.shape);y+=rng.normal(.0,.0021,y.shape)
    def bumps(u,v,a):return np.sin(u*x+a*np.sin(6.3*y+.4))*np.cos(v*y+.71*np.sin(11.*x+.551))
    # Set a naturally irregular margin around the pool.
    crown=.000479 if n==31 else -.00064
    base=crown+.000634*bumps(4.268,4.387,.713)+.00029*bumps(10.343,12.197,.643)+.000159*bumps(24.41,18.64,.731)
    base+=.0000157*rng.standard_normal(y.shape)
    base-=.00267*(cyc(y,-.676,-1.53)+cyc(y,1.973,2.48)+cyc(abs(x),.86,1.267))
    if n==32:
        base+=.001172*cyc(y,.289,1.247)*cyc(x,.317,-.28)
        base+=.000571*bumps(26.13,17.54,1.6)-.000197
    t=np.arange(120,dtype='f')[:,None,None]/24.
    z=np.broadcast_to(base,(120,h,w)).copy()
    for start,cx,cy,k,scale in beats:
        elapsed=t-start
        ids=np.where((elapsed[:,0,0]>=0)&(elapsed[:,0,0]<1.59))[0]
        if not len(ids):continue
        seconds=elapsed[ids]
        dist=np.hypot(x-cx,(y-cy)*1.157)
        phi=np.arctan2(y-cy,x-cx)
        dist*=1.+.033*np.sin(6*phi)+.022*np.cos(9*phi+cx*6.783)
        delta=dist[None]-.543*seconds-.053
        tail=np.exp(-np.square((delta+.046)/(.127+.049*seconds)))
        drop=np.exp(-2.48*seconds)*cyc(seconds,0.,.076)*cyc(seconds,1.54,1.29)
        z[ids]+=scale*(.00241 if wet>=4 else .00371)*tail*drop*(.634*np.cos(97.42*delta+.236)+.462*np.sin(171.743*delta+.143*phi))
    co=np.stack([np.broadcast_to(x,z.shape),np.broadcast_to(y,z.shape),z],-1)
    pool=surface('Ripples in the shallow pool',co,grid(w,h),mat0,None,step=2 if n==31 else 5)
    pool.visible_shadow=False
    surface_light(s,n,pool)
    if wet:
        from amber_pool import reflected
        reflected(s,n,pool,bs,wet)
    return pool

def fast_spray(s,n,beats,wet=0):
    dark=mat('Drops • rim','446167',.114,.567,glow=.31,alpha=.66)
    lite=mat('Drops • reflection','a2ccdf',.083,.353,glow=1.016,alpha=.784)
    pearl=mat('Spray • pinpricks','d0efff',.124,.216,glow=1.288,alpha=.726)
    splash=mat('Broken sheet • body','6d8982',.141,.096,glow=.149,alpha=.316)
    foam=mat('Broken sheet • edge','587579',.171,.221,glow=.378,alpha=.319)
    rng=np.random.default_rng(533119)
    if n!=31:return
    def drops(count,impulse,origin,speed,radius,stretch=1.,gr=9.81):
        # Batch groups of UV ellipsoids to reduce the number of animated objects.
        # Their long axes coincide with their instantaneous velocities.
        t0=float(np.min(impulse));t1=float(np.max(impulse))+.687
        first=max(1,int(t0*24)+1);last=min(120,ceil(t1*24)+1)
        a0=np.linspace(0,2*pi,7,endpoint=False)
        rr=np.linspace(-1.56,1.56,5)
        mesh0=np.array([(cos(q)*cos(a),cos(q)*sin(a),sin(q)) for q in rr for a in a0])
        quads=np.array(grid(7,5,True))
        faces=(quads[None]+np.arange(count)[:,None,None]*len(mesh0)).reshape(-1,4)
        mid=rng.choice([0,1,2],size=count,p=[.568,.382,.05])
        verts=[]
        for f in range(first,last+1):
            t=(f-1)/24.-impulse
            c=origin+speed*t[:,None]
            c[:,2]-=.5*gr*t*t
            v=speed.copy();v[:,2]-=gr*t
            z=unitv(v);x=unitv(np.cross(z,[1.,0.,0.]));y=np.cross(z,x)
            a=radius*cyc(c[:,2],0.,.006)*cyc(t,-.001,.011)
            c[a<.00001,2]=-.237
            dim=np.stack([x,y,z*stretch*(1.41+.924*norm(v)[:,None])],1)
            verts.append(c[:,None]+(mesh0@dim)*a[:,None,None])
        obs=mesh('Spray • ballistic',verts[0].reshape(-1,3),faces,[dark,lite,pearl],None,smooth=True,
                 mid=np.repeat(mid,len(quads)))
        obs.visible_shadow=False
        obs.shape_key_add(name='Drop origins')
        for j,row in enumerate(verts[1:],1):
            keyframe=obs.shape_key_add(name='Arc %03d'%(first+j),from_mix=False)
            keyframe.data.foreach_set('co',np.asarray(row,dtype='f').ravel())
            for u in [j-1,j,j+1]:
                keyframe.value=float(u==j);key(keyframe,first+u,'value')
        from response import timing
        timing(obs,first,last)
    for ob in s.objects:
        if ob.name=='Ripple' or ob.name.startswith('Ripple.'):ob.hide_render=True
    for i,(start,x,y,phase,k) in enumerate(beats):
        n0=round((461 if wet>=4 else 357 if wet else 214)*k)
        phi=phase+rng.uniform(-2.,2.,n0)+rng.normal(0,.321,n0)
        off=np.stack([np.cos(phi),np.sin(phi),np.zeros(n0)],-1)
        origin=np.array([x,y,.0065])+off*rng.uniform(.031,.104,(n0,1))
        u=off*rng.uniform(.283,1.316,(n0,1))*k**.471
        u[:,1]-=.169;u[:,2]=rng.uniform(.31,1.874,n0)*k**.774
        if wet:
            # A narrow wake breaks into larger beads and fine, short-lived mist.
            u[:,2]*=.739
            u[:,:2]*=.874
            if wet>=3 and 1.591<start<2.414:
                u[:,2]*=1.342
                u[:,:2]*=1.243
            radius=rng.uniform(.000211,.001292,n0)
            radius[rng.uniform(0.,1.,n0)<.11]*=1.437
            if wet>=4:
                radius*=.837
                if 1.61<start<2.44:
                    u[:,1]-=.137
                    u[:,0]+=.163
            drops(n0,rng.uniform(start-.036,start+.114,n0),origin,u,radius,1.19 if wet>=4 else 1.23)
        else:drops(n0,rng.uniform(start-.045,start+.092,n0),origin,u,rng.uniform(.00033,.00186,n0))
        # A thin curved sheet rises from under the tread before it breaks up.
        if k<.63:continue
        cuts=np.linspace(phase-2.471,phase+2.471,284 if wet>=4 else 172)
        fac=.162+.347*np.sin(8.*cuts+.62)+.264*np.cos(7.*cuts+.267*i)+.417*np.cos(17*cuts)+rng.random(len(cuts))*.257
        amp=np.clip(.413+fac*.577,.023,1.151)*np.cos(np.linspace(-1.563,1.563,len(cuts)))**.657
        rng2=np.random.default_rng(52+i)
        roll=rng2.normal(0.,.0053,len(cuts));ripple=np.linspace(0.,1.,6)[:,None]
        radius=.046*k**.312+.0087*np.cos(7*cuts)+roll
        frames=[]
        for f in range(120):
            dt=f/24.-start
            s1=dt*(1.-np.exp(-min(21.,max(.0,dt*31.))))
            shape=np.clip(1.572*s1-4.905*s1*s1,0.,1.)
            r=radius+max(.0,min(.336,dt))*(.344+.431*ripple+.077*np.sin(6.*cuts+2.34))
            z=amp*ripple*shape*k**.56*(.655 if wet else .543)-.002
            if wet>=3 and 1.64<start<2.29:
                delta=np.clip(dt,0.,.339)
                z+=ripple*amp*shape*(.017 if wet>=4 else .389)
                r+=delta*(.493+.191*np.sin(cuts*7.731))
            if wet>=4:
                r+=.021*ripple*np.sin(23*cuts+phase+dt*7.9)
                z+=ripple*.0073*np.sin(cuts*24.+2.34+dt*6.57)*cyc(shape,.021,.112)
                z*=.817+.157*np.sin(37*cuts+phase)+.156*np.cos(65*cuts-.756)
            co=np.stack([x+r*np.cos(cuts),y+r*np.sin(cuts),z],-1)
            frames.append(co)
        ids=np.zeros((5,len(cuts)-1),'i');ids[4,:]=1
        item=surface('Breaking wake',np.stack(frames),grid(len(cuts),6),[splash,foam],None,mid=ids.ravel())
        item.visible_shadow=False
        from response import timing
        timing(item,max(1,1+round(start*24)),min(120,1+ceil((start+.336)*24)))
    # A few drops cling to the moving end after it has left the pool.
    obj=s.objects['Opening']
    source=[]
    for f in range(1,121):
        s.frame_set(f);source.append(np.array(obj.matrix_world.translation))
    x=np.array(source)
    speed=np.gradient(x,axis=0)*24.
    count=514 if wet else 372
    depart=np.int32(rng.uniform(50.,73.,count) if wet else rng.uniform(51.,84.,count))
    dt=depart/24.+rng.uniform(.0,1./24.,count)
    origin=x[depart]+rng.normal(0.,.00374,(count,3))
    vel=speed[depart]*rng.uniform(.16,.661,(count,1))+rng.normal(0.,.071,(count,3))
    if wet:
        vel=.726*vel+.274*speed[depart]
        drops(count,dt,origin,vel,rng.uniform(.000327,.001326,count),1.063)
    else:drops(count,dt,origin,vel,rng.uniform(.000487,.001741,count),.893)
    s.frame_set(1)

def after_rain(s,n,wet=0):
    beats=[(-.142,.382,-.484,-1.17,1.292),(.018,.238,-.618,-1.382,1.193),(.268,.355,-.673,-1.141,.84),
        (.519,.178,-.578,-2.712,.66),(1.186,.303,-.521,.213,.612),(1.69,-.196,-.357,-1.834,.718),
        (1.902,-.253,-.358,-2.171,.564),(2.267,-.121,-.677,-1.311,.329),
        (3.32,.191,-.505,-1.283,1.061),(3.459,.184,-.538,-1.176,.641)] if n==31 else [(-.284,.194,-.578,-1.14,.25)]
    if wet and n==31:
        # Ground contacts sampled from the articulated rig in the service hall.
        beats=[(-.161,.294,-.453,-1.23,1.139),(-.034,.327,-.498,-1.446,1.188),
         (.254,.29,-.469,-1.64,.831),(.516,.251,-.476,-2.346,.744),
         (.955,.461,-.405,-.83,.542),(1.253,.372,-.346,.447,.451),
         (1.631,-.302,-.352,-1.212,.996),(1.81,-.369,-.314,-1.126,.959),
         (1.975,-.271,-.354,-1.672,.814),(2.129,.127,-.877,-1.699,.411),
         (3.182,.234,-.448,-1.315,.946),(3.326,.211,-.472,-1.691,.572)]
    if n==31 and wet>=3:
        # The knee pushes a curtain in front of the shin as she slides
        # to a stop. Lateral waves travel in the opposite direction.
        beats.extend([(1.739,-.334,-.388,-.819,1.151),(1.912,-.371,-.404,-.944,1.12),
                      (2.057,-.277,-.414,-.911,1.213),(2.174,-.326,-.368,-.71,.924),
                      (2.263,-.251,-.449,-.914,.842),(2.348,-.189,-.471,-.25,.642)])
    pool=waterline(s,n,beats,wet)
    fast_spray(s,n,beats,wet)
    if pool.hide_render or not pool.visible_camera:raise RuntimeError(pool.name+' is hidden')
    s['Shallow water']=int(wet)
