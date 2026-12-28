"""Fittings shared between C31 and C32, cast in millimetres around tracked stations."""
from cvplayer import *
from atmos import variation,ramp,blend
from counterlight import principal
from mathutils.bvhtree import BVHTree
from breathing import filters
from brass import keeper

def mould(m,p,marks,wet):
    # Rows describe height, span, front, rear parting plane, depth and centre.
    tx,ty,tz=p[0]
    cx,cy,cz=p[7]
    pattern=np.asarray([
        [cz,3.81,cy-2.57,cy,2.66,cx],[cz+.7,8.27,cy-8.42,cy,6.18,cx],
        [-72.46,14.96,-41.14,-24.,9.3,2.93],[-67.1,23.43,-48.,-16.,13.54,3.32],
        [-59.3,32.65,-53.88,-7.6,14.86,3.97],[-51.2,39.58,-57.16,-5.41,17.8,4.08],
        [-40.51,46.42,-59.78,-2.27,17.8,4.12],[-31.37,49.75,-61.22,-1.48,22.1,4.43],
        [-21.1,52.09,-61.26,-.57,23.4,4.54],[-12.6,53.7,-60.37,-.39,23.7,4.32],
        [-3.53,54.1,-59.04,-.92,23.2,4.46],[4.72,52.67,-56.68,-1.43,20.2,4.21],
        [10.38,49.59,-53.47,-1.87,18.2,4.13],[15.1,46.13,-47.87,-2.97,16.8,4.36],
        [19.8,42.77,-44.23,-4.32,15.,4.37],[24.5,37.34,-42.01,-5.72,13.1,3.93],
        [30.87,29.6,-39.14,-6.41,12.1,3.7],[36.6,22.43,-37.36,-10.7,12.,3.3],
        [40.8,17.57,-34.78,-11.83,12.1,2.53],[44.1,13.61,-30.33,-13.33,12.1,1.91],
        [46.47,10.49,-26.62,-14.4,10.38,1.13],[47.88,7.38,-23.74,-16.88,7.98,.43],
        [tz,2.36,ty-1.97,ty,2.28,tx]
    ])
    H,W=153,164
    z,w,d,mid,depth,h=curve(pattern[None],H)[0].T[:,:,None]
    angle=pi2*np.arange(W)[None]/W
    near=np.maximum(-np.sin(angle),.0)
    x=h+w*np.cos(angle)
    y=mid+(d-mid)*near+depth*np.maximum(np.sin(angle),.0)
    z=np.broadcast_to(z,x.shape).copy()
    front=cyc(near,.071,.709)
    dx=x-(p[6,0]+1.6*np.tanh((1.-z)/24.))
    # Draw the rubber over the ridge and the socket beneath it. The crest has
    # a short flat lip and the shallow pressure relief sits in a dark hollow.
    ridge=np.exp(-np.square(dx/9.27))*cyc(z,-62.,-36.)*cyc(z,48.,36.)
    hollow=np.hypot((x-p[6,0])/7.52,(z-p[6,2])/6.39)
    spot=np.exp(-hollow**2.69)
    y-=front*ridge*4.09
    y+=front*4.13*spot-.283*front*np.exp(-((hollow-.92)/.233)**2)
    y+=1.11*front*np.exp(-((abs(dx)-13.27)/4.61)**2)*cyc(z,-63.,-45.)*cyc(z,41.,32.)
    # Shoulders curve towards the rolled edge behind the upper strap.
    z-=5.71*cyc(x,15.,51.)*cyc(z,39.,15.)*cyc(z,-17.,8.)
    z-=3.48*cyc(-x,14.,37.)*cyc(z,36.,15.)*cyc(z,-15.,9.)
    rings=0.
    for j,factor in [(5,.836),(8,.851)]:
        px,py,pz=p[j]
        q=np.hypot((x-px*.91)/factor,z-pz)
        g=cyc(near,.126,.491)*cyc(z,1.,-9.)
        seat=np.exp(-((q-16.7)/2.477)**2)*g
        # Recess the cast rubber slightly inside each metal bezel.
        y+=g*cyc(q,21.,12.)*6.741-1.23*seat
        rings=rings+seat
    v=np.stack([x,y,z],axis=-1)*.001
    body=mat('The worn seal • nitrile','465862',.47,.171,grain=.134,scale=513,bump=.000057)
    skin=mesh('Mould • twin valves',v.reshape(-1,3),walls(H,W),body,m,smooth=True)
    subdiv(skin,1)
    shade=.458+.187*cyc(z,-39.,17.)+.047*near
    shade+=front*(.094*ridge-.276*spot-.118*rings-.058*np.exp(-((dx+8.97)/4.5)**2))
    shade-=.196*cyc(-z,20.,56.)+.116*cyc(abs(x),42.,55.)
    shade+=.066*cyc(x,0.,15.)*cyc(x,42.,27.)*cyc(z,-33.,-8.)
    a=skin.data.attributes.new('Stamped finish','FLOAT','POINT')
    a.data.foreach_set('value',np.float32(shade.ravel()))
    bs=principal(body);t=bs.id_data
    v1=newnode(t,'ShaderNodeAttribute',(-1211,929));v1.attribute_name='Stamped finish'
    patina=ramp(t,v1.outputs['Fac'],[(.105,'0e1317'),(.226,'172029'),(.371,'29363c'),(.486,'37474d'),
             (.621,'4e6066'),(.748,'5b6f77'),(.876,'7b8b95')],(-965,834))
    tone=blend(t,bs.inputs['Base Color'].links[0].from_socket,patina,.924,(-573,801))
    t.links.new(tone,bs.inputs['Base Color'])
    t.links.new(patina,bs.inputs['Emission Color'])
    socket(bs,'Emission Strength',.043)
    socket(bs,'Specular IOR Level',.264)
    socket(bs,'Coat Weight',.117);socket(bs,'Coat Roughness',.338)
    # The press line is evaluated against the subdivided surface to avoid
    # floating metal and to keep the broken highlight wrapped around the nose.
    bpy.context.view_layer.update()
    data=skin.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    tree=BVHTree.FromPolygons([a.co for a in data.vertices],[a.vertices[:] for a in data.polygons])
    def press(u,h,lip=0.):
        hit=tree.ray_cast((u*.001,-.131,h*.001),(0.,1.,0.),.181)
        if hit[0] is None:raise ValueError((u,h))
        return hit[0]+V((0.,-lip*.001,0.))
    marks[0]=v[-1].mean(0);marks[6]=press(p[6,0],p[6,2]);marks[7]=v[0].mean(0)
    dark=mat('Mould • welt','17232a',.484,.153,glow=.026)
    light=mat('Mould • rubbed','637580',.348,.247,glow=.087)
    for side in (-1,1):
        col=2 if side>0 else W//2-2
        path=v[9:116,col].copy()
        path[:,0]+=.000052*side
        line('Turn at the ear',path,.000496,dark,m,bz=False)
    line('Mould • chin',v[4],.000519,dark,m,bz=False,loop=True)
    # Fine drainage marks and stamped spots on the underside.
    for j in range(6):
        z=-17.4-j*1.53
        xx=4.16+.062*j
        line('Stamped numbers',[press(xx+c,z+q*.44,.123) for c,q in
             [(-1.32,-1.),(-1.14,1.),(-.37,1.),(.28,-.89),(.71,.92),(1.2,.98)]],.000183,light,m,bz=False)
    rng=np.random.default_rng(32611)
    glass=mat('Damp seal • beads','546573',.173,.271,glow=.022)
    socket(principal(glass),'Coat Weight',.728);socket(principal(glass),'Coat Roughness',.08)
    for j in range(66):
        z0,x0=(rng.uniform(-63.,-26.),rng.normal(4.,5.71)) if j>9 else (rng.uniform(9.,15.),rng.uniform(18.,31.))
        rad=rng.uniform(.000052,.000276)
        ball('Damp seal • bead',press(x0,z0), (rad,.618*rad,rad*1.43),glass,m,n=8,k=6)
    return press

def lip(m,p,marks,press,wet):
    steel=mat('Clip • satiny edge','97a8b6',.331,.684,.187,grain=.111,scale=1193,bump=.000042)
    bs=principal(steel)
    socket(bs,'Anisotropic IOR Level',.681);socket(bs,'Coat Weight',.08)
    wall=mat('Clip • seat','1f252b',.493,.211,.029)
    rubbed=mat('Clip • pale edge','afbec1',.318,.539,.297)
    # Its short return at the far end is still visible over the cheek.
    p1,p2,p3=p[1],p[2],p[3]
    rail=np.array([[p3[0],p3[2]],[-18.7,26.7],[-15.2,30.1],[-12.7,32.46],[-8.8,34.6],
           [-4.5,37.08],[-.7,38.83],[p1[0],p1[2]],[7.1,37.61],[13.8,34.1],[19.6,30.44],
           [23.76,27.45],[27.4,24.9],[30.44,22.9],[p2[0],p2[2]]])
    W=141
    guide=curve(rail[None],W)[0]
    dx,dz=unitv(np.gradient(guide,axis=0)).T
    g=[]
    for j,(x,z) in enumerate(guide):
        turn=min(j,W-1-j)
        r=3.033-.544*ease(turn,6,0)-.849*ease(turn,3,0)-.911*ease(turn,1,0)
        for a in (-1.,-.934,-.841,-.592,-.347,.0,.347,.592,.841,.934,1.):
            g.append(press(x-.539*a*r*dz[j],z+a*r*dx[j],.744+.158*(1.-a*a)))
    ob=mesh('Press-formed nose clip',g,grid(11,W),steel,m,smooth=True)
    subdiv(ob,1);thick(ob,.000769);bevel(ob,.000123,2)
    marks[1]=g[(W//2)*11+5];marks[2]=g[-6];marks[3]=g[5]
    for k in [0,10]:
        line('Clip seat • shadow',[q+V((0.,.00024,.00008*(1. if k else -1.))) for q in g[k::11]],.00034,wall,m,bz=False)
    line('Clip • catching the light',g[9::11],.00011,rubbed,m,bz=False)
    for j in (58,61,64,67):
        line('Die marks',[g[j*11+k]+V((0.,-.000109,0.)) for k in (4,5,6)],.000125,wall,m,bz=False)


def straps(m,p,marks,wet):
    black=mat('Binding • volcanic rubber','101821',.738,.107,.039,grain=.231,scale=493,bump=.00044)
    ink=mat('Running through the clasp','2a3a40',.672,.114,.084,grain=.442,scale=1253,bump=.00018)
    thread=mat('Ridge • binding','41535a',.557,.113,.091,grain=.433,scale=1171,bump=.000148)
    metal=mat('Binding • crimping ring','647780',.383,.551,.143)
    for side in (-1,1):
        q=p[4] if side>0 else np.array([-48.67,-19.24,-11.79])
        pt=keeper(m,marks,side,pivot=q*.001,tilt=47.21*side)
        if side==1:marks[4]=q*.001
        for upper in (True,False):
            shape=[(8.1,10.4),(11.2,17.1),(14.8,26.6),(18.9,38.3),(22.6,56.7),(22.3,69.7),
                   (17.1,88.1),(10.3,104.6),(.4,124.3),(-16.,145.3),(-32.,158.3)]
            y=[-12.3,-6.4,.4,7.8,17.34,30.42,47.3,65.,83.41,101.23,126.17]
            if not upper:
                shape=[(6.6,-1.8),(10.9,-3.2),(14.7,-3.84),(18.1,-4.9),(21.5,-6.),(20.21,-8.6),
                       (17.6,-7.3),(16.9,-4.1),(12.9,-3.4),(6.34,-3.14),(-11.61,-2.21)]
                y=[-10.51,-6.47,.25,8.4,17.8,28.62,41.17,53.1,74.21,95.71,113.]
            guide=[pt(-4.18,4.28 if upper else -6.4,.78),pt(-5.17,5.72 if upper else -7.88,1.64),
                   pt(-6.93,7.74 if upper else -7.93,1.81)]
            for (x,z),d in zip(shape,y):
                guide.append(V((side*(55.1+x),d,z+q[2]))*.001)
            guide.append(V((0.,.155,.108 if upper else -.021)))
            N=113
            centre=curve(np.array(guide)[None],N)[0]
            tangent=unitv(np.gradient(centre,axis=0))
            theta=cyc(centre[:,1],.027,.158)*1.55-.574*cyc(centre[:,1],.026,-.024)
            normals=np.stack([side*np.cos(theta),np.sin(theta),np.zeros(N)],1)
            axis=unitv(np.cross(normals,tangent))*side
            outside=unitv(np.cross(tangent,axis))*side
            radius=.00447 if upper else .00495
            def rail(t,d=0.):return centre+axis*(t*radius)+outside*(.00047*(1-t*t)+d)
            W=21
            grid0=np.stack([rail(t,.000063*cos(14*t*pi)) for t in np.linspace(-1.,1.,W)],axis=1)
            band=mesh('Binding • brow' if upper else 'Binding • neck',grid0.reshape(-1,3),grid(W,N),ink,m,smooth=True)
            subdiv(band,1);thick(band,.00124)
            for t in (-.98,.0,.98):
                line('Binding • selvedge',rail(t,.000133),.000198,thread if t else black,m,bz=False)
            shell=Batch('Binding • catch',m)
            for j in (23,25,27):
                w=axis[j]*(radius+.00068)
                a=centre[j]+outside[j]*.00095
                shell.pipe(a+w,a-w,.000533 if j==25 else .000399,metal,9)
            shell.done(smooth=True)

def dress(s,n,wet,cast='b2'):
    fit=DATA/f'casting_{cast}.npz'
    fitdata=np.load(fit)
    i=n-31
    assert str(fitdata['source'][i,0])==sha(DATA/f'rim_{n}_stand9.npz')
    assert str(fitdata['source'][i,1])==sha(DATA/f'rim_take_{n}.npz')
    old=s.objects['Respirator']
    for ob in list(old.children_recursive):
        ob.hide_render=ob.hide_viewport=True
    m=empty('Close-fitting shell',parent=old)
    p=fitdata['marks'];marks=np.zeros((9,3))
    press=mould(m,p,marks,wet)
    lip(m,p,marks,press,wet)
    scratch=np.zeros((12,3))
    filters(s,m,scratch,centres=[p[8],p[5]])
    marks[8],marks[5]=scratch[7],scratch[8]
    straps(m,p,marks,wet)
    for ob in m.children_recursive:ob['Ash grey seal']=True
    for k,(turn,mm) in enumerate(zip(fitdata['rotation'][i],fitdata['translation'][i])):
        put(m,k+1,mm*.001,Matrix(turn).to_quaternion())
    m['Mould landmarks']=marks.ravel().tolist()
    m['Fittings measured in original scene']=sha(fit)
    m['Mould version']=cast
    s.frame_set(1)
    print('Fit',n,cast,'mm',np.round(1000.*marks-p,3),flush=True)
    return m
