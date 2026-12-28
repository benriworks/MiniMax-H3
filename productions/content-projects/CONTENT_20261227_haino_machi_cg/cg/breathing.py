"""C35. Sculpted rubber seal, retained filter cartridges and a formed nose bridge.

Coordinates in the design tables are in millimetres in the respirator frame.
The local x axis runs from the nearer cheek to the far one. The station points
are taken from the actual fittings and checked again after saving the scene.
"""
from cvplayer import *
from counterlight import principal
from mathutils.bvhtree import BVHTree
from atmos import ramp,blend,variation

def casing(m,points):
    # z, half width, crown depth, roll, shift, rear wall, fwd eccentricity
    dimensions=np.array([
        [-74.3,6.8,-26.1,-20.16,.7,10.,-1.1],[-73.1,13.2,-34.1,-13.4,-.6,17.,-2.2],
        [-69.1,21.,-40.1,-1.,-2.1,16.3,-5.7],[-62.7,29.3,-48.1,5.,-2.4,12.8,-7.4],
        [-54.2,38.2,-55.6,6.,-2.9,17.1,-8.],[-46.,44.6,-58.3,5.3,-3.8,23.,-8.4],
        [-34.,48.8,-59.6,3.7,-4.6,27.6,-7.7],[-21.,52.9,-60.1,2.1,-5.6,28.1,-5.6],
        [-9.,54.8,-60.7,2.1,-5.5,22.8,-4.1],[2.1,54.2,-59.4,1.8,-5.1,18.7,-2.1],
        [9.4,51.8,-56.6,1.9,-5.1,14.1,-2.3],[16.4,44.7,-50.9,.99,-5.6,12.8,-2.1],
        [24.6,37.6,-44.3,.36,-5.,10.4,-2.6],[31.1,28.4,-41.8,-3.4,-5.1,10.8,-2.3],
        [37.,20.1,-39.2,-7.4,-4.6,12.6,-2.7],[41.,15.1,-35.8,-10.,-3.9,12.7,-2.8],
        [44.4,11.2,-30.2,-12.,-3.4,12.5,-2.4],[46.,8.1,-24.1,-13.9,-2.4,12.4,-1.1],
        [47.0,5.6,-19.7,-14.,-2.1,9.6,-.7],[47.3,2.2,-16.,-13.9,-.26,6.2,-.1],
    ])
    H,W=186,192
    z,w,d,offset,cx,inside,lean=curve(dimensions[None],H)[0].T[:,:,None]
    t=pi2*np.arange(W)[None]/W
    down=-np.sin(t)
    front=np.clip(down,.0,1.)
    x=cx+w*np.cos(t)+lean*front**1.46
    y=offset+(d-offset)*front+inside*np.maximum(0.,-down)
    z=np.broadcast_to(z,x.shape).copy()
    g=cyc(front,.361,.852)
    mid=-7.1+2.71*np.tanh((z-1.3)*.057)
    r=x-mid
    # The housing narrows behind the far cartridge. Its rim projects past
    # the return towards the back strap and stays clear of the grille.
    zone=cyc(z,42.,14.)*cyc(z,-74.,-50.)
    x-=.269*np.maximum(x+1.8,0.)*zone
    y+=5.3*cyc(x,-6.,14.)*cyc(z,14.,-4.)*cyc(z,-50.,-32.)*g
    y+=2.1*cyc(-x,22.,47.)*cyc(z,21.,-5.)*cyc(z,-54.,-23.)*g
    z-=3.92*cyc(-x,19.,41.)*cyc(z,31.,12.)*cyc(z,-2.,7.)
    # Rounded ridge down the centre of the shell and an inset oval directly
    # above the mould mark. Fine relief is distributed over the actual surface.
    y-=2.19*np.exp(-np.square(r/9.91))*cyc(z,-66.,-43.)*cyc(z,28.,9.)*g
    y+=1.07*np.exp(-np.square((abs(r)-12.2)/4.83))*cyc(z,-59.,-41.)*cyc(z,29.,7.)*g
    slot=np.hypot((x+6.18)/7.3,(z-.11)/7.2)
    hollow=np.exp(-slot**2.65)
    y+=5.87*hollow*g
    y-=.392*np.exp(-((slot-1.15)/.351)**2)*g
    z+=.462*np.exp(-np.square((z+54.1)/9.73))*np.cos(2*t+.413)
    # Press the base of the cups into the shell. The radius of the real
    # mounting lip runs outside the circular front face.
    seat=0.
    for side,px in [(-1,-38.96),(1,15.71)]:
        rad=np.hypot((x-px)/(.83 if side<0 else .87),z+21.3)
        ring=np.exp(-((rad-17.53)/2.32)**2)*cyc(front,.14,.66)
        y-=1.014*ring
        y+=.611*cyc(rad,18.,13.)*cyc(front,.314,.681)
        seat=seat+ring
    body=mat('EPDM • close relief','536872',.422,.168,grain=.091,scale=597,bump=.000046)
    pts=np.stack([x,y,z],axis=-1)*.001
    ob=mesh('Breath • formed half mask',pts.reshape(-1,3),walls(H,W),body,m,smooth=True)
    subdiv(ob,1)
    # Keep the underside charcoal. A broad, cool reflection runs over the
    # bridge and stops just below the inlet as the handset drops.
    wash=.436+.208*cyc(z,-43.,18.)+.058*front
    wash-=.211*cyc(-z,16.,59.)+.234*hollow*g+.071*seat
    wash+=g*(.101*np.exp(-np.square((r-1.9)/6.7))-.119*np.exp(-np.square((r+11.)/4.7)))
    wash+=.064*np.exp(-np.square((z+2.1)/7.1))*front
    wash-=.106*cyc(x,-43.,-67.)+.143*cyc(-z,19.,46.)*cyc(-x,19.,44.)
    weight=ob.data.attributes.new(name='Rough cast',type='FLOAT',domain='POINT')
    weight.data.foreach_set('value',np.float32(wash.ravel()))
    bs=principal(body);nt=bs.id_data
    socket(bs,'Specular IOR Level',.296);socket(bs,'Coat Weight',.186);socket(bs,'Coat Roughness',.339)
    mix=newnode(nt,'ShaderNodeAttribute',(-1432,932));mix.attribute_name='Rough cast'
    k=ramp(nt,mix.outputs['Fac'],[(.106,'10171c'),(.22,'172a30'),(.49,'32444f'),(.677,'51646e'),(.87,'687a83'),(1.,'8b9499')],(-1012,851))
    b=blend(nt,bs.inputs['Base Color'].links[0].from_socket,k,.863,(-459,771))
    nt.links.new(b,bs.inputs['Base Color'])
    u=blend(nt,k,(.061,.53,.384,1.),.771,(-384,1034),'MULTIPLY')
    nt.links.new(u,bs.inputs['Emission Color'])
    gain=bs.inputs['Emission Strength']
    for i in (1,38,50,56,60,68,76,88,120):
        gain.default_value=.038+.328*(1.-ease(i,42,75))
        gain.keyframe_insert('default_value',frame=i)
    tex=newnode(nt,'ShaderNodeTexCoord',(-1365,1503))
    haze=variation(nt,tex.outputs['Object'],113.7,2.28,.543,(-995,1517))
    patina=ramp(nt,haze,[(.287,(.283,)*3),(.438,(.383,)*3),(.519,(.413,)*3),(.714,(.313,)*3)],(-657,1397))
    nt.links.new(patina,bs.inputs['Roughness'])
    bpy.context.view_layer.update()
    geo=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    tree=BVHTree.FromPolygons([p.co for p in geo.vertices],[p.vertices[:] for p in geo.polygons])
    def face(x,z,depth=0.):
        hit=tree.ray_cast((x*.001,-.14,z*.001),(0.,1.,0.),.25)
        if hit[0] is None:raise ValueError((x,z))
        return hit[0]+V((0,-depth*.001,0))
    points[0]=np.mean(pts[-1],0)
    points[9]=face(-6.18,.11)
    points[10]=face(-10.21,-20.)
    points[11]=np.mean(pts[0],0)
    # The lower rim turns into the shadow of the chin.
    edge=mat('Skirt • dark turn','1d2e36',.534,.241,.044)
    v=pts[2].copy()
    line('Skirt • first bead',v,.00039,edge,m,bz=False,loop=True)
    for side in (-1,1):
        j=(W//2+3) if side<0 else W-3
        path=pts[17:166,j].copy()
        path[:,0]+=.00006*side
        line('Sealing land',path,.00037,edge,m,bz=False)
        for off in [0.,.61]:
            arc=[face(-10.14+side*(12.2-.43*h)+off, -48.4-1.217*h,.122) for h in range(10)]
            line('Finger ridge',arc,.000118,edge,m,bz=False)
    # Six raised ticks model the marks of the mould without a logo.
    badge=mat('Raised type • rubber','5c7179',.396,.174,.106)
    for i in range(7):
        z=-15.-i*1.57;x=-10.3+(z+21.)*.033
        for k in (-1,1):
            p=[face(x+q,z-1.37-.46*((q+1.4)*.311 if k==1 and i%3==0 else k),.17) for q in np.linspace(-1.16,1.16,8)]
            line('Mould • stroke',p,.00021,badge,m,bz=False)
        pos=.88 if i%2 else -.86
        line('Mould • serif',[face(x+pos,z+h,.17) for h in (-.46,.453)],.000225,badge,m,bz=False)
    small=mat('Pinpoint','22373f',.291,.21)
    p=face(-6.28,.24,.05)
    ball('Pressure release',p,(.000479,.000373,.00044),small,m,n=14,k=10)
    # Condensation along the bottom lip and the seam at the cheek.
    glass=mat('Water • mist','324551',.114,.131)
    socket(principal(glass),'Coat Weight',.78)
    socket(principal(glass),'Coat Roughness',.073)
    rng=np.random.default_rng(3634)
    for i in range(125):
        z0=rng.uniform(-63.,-35.) if i>28 else rng.uniform(4.2,22.4)
        x0=rng.normal(-10.,9.6) if i>28 else -33.4+.037*z0
        try:p=face(x0,z0)
        except ValueError:continue
        r0=rng.uniform(.000071,.000282)
        if i in (4,9,21,56,112):r0*=2.65
        ball('Spray at the seal',p,(r0,r0*.553,r0*rng.uniform(1.,2.1)),glass,m,n=9,k=6)
    return face

def bridge(m,points,face):
    # The metal is pressed to the mould and rounded over at both ends.
    steel=mat('Clip • steel strip','889da2',.341,.617,.234,grain=.139,scale=838,bump=.000051)
    socket(principal(steel),'Anisotropic IOR Level',.547)
    dark=mat('Clip • seat','182d35',.463,.423,.097)
    rivet=mat('Domed head','c5d3db',.28,.44,.477)
    guide=np.array([[-35.88,24.14],[-34.2,24.78],[-30.8,26.3],[-24.3,30.04],
        [-16.1,34.63],[-9.67,37.73],[-5.43,38.16],[-1.7,37.04],
        [2.61,34.70],[8.7,30.09],[12.07,26.51],[13.14,25.04],[13.71,24.37]])
    W=115
    rail=curve(guide[None],W)[0]
    dx,dz=unitv(np.gradient(rail,axis=0)).T
    section=[]
    for j,(x,z) in enumerate(rail):
        d=min(j,W-1-j)
        r=3.08-.763*ease(d,7,0)-.517*ease(d,4,0)-.723*ease(d,1,0)
        for h in (-1,-.929,-.837,-.61,-.31,.0,.31,.61,.837,.929,1):
            p=face(x-.368*h*r*dz[j],z+h*r*dx[j],.841+.193*(1-h*h))
            section.append(p)
    ob=mesh('Pressed strip',section,grid(11,W),steel,m,smooth=True)
    subdiv(ob,1);thick(ob,.000872);bevel(ob,.000148,2)
    line('Strip • shadow',[p+V((0,.000274,-.00014)) for p in section[0::11]],.00037,dark,m,bz=False)
    for i,j in enumerate((15,98)):
        p=section[j*11+5]
        v=V((-.15 if not i else .362,-.933,.431)).normalized()
        ball('Bridge • seat',p+.00039*v,(.00171,.00144,.00159),dark,m,n=24,k=14)
        q=p+.00102*v
        ball('Bridge • button',q,(.00136,.00123,.00139),rivet,m,n=24,k=14)
        points[1+i]=q
    points[3]=section[55*11+5]
    alloy=mat('Fine stamping','455863',.362,.417,.164)
    for j in (51,54,57,60):
        line('Stamp • strike',[section[j*11+i]+V((0,-.000122,0)) for i in (4,5,6)],.000169,alloy,m,bz=False)

def filters(s,m,points,centres=None):
    bezel=mat('Cartridge • blue steel','566670',.337,.342,.129,grain=.158,scale=1132,bump=.000046)
    lining=mat('Cartridge • dark bead','0d232b',.657,.14,.013)
    body=mat('Cartridge • bevel','5b717b',.348,.314,.097,grain=.146,scale=876,bump=.000027)
    face=mat('Cartridge • graphite','3b5057',.441,.399,.098,grain=.168,scale=611,bump=.000063)
    rim=mat('Cartridge • catchlight','819396',.338,.457,.143,grain=.128,scale=897,bump=.000031)
    gauze=mat('Filter • black gauze','213737',.692,.146,.243,grain=.572,scale=1589,bump=.00044)
    for i,(side,yaw,tip,xyz) in enumerate([(-1,-35.2,8.,(-45.72,-52.1,-21.78)),
                                          (1,37.35,7.81,(17.97,-52.43,-21.95))]):
        if centres is not None:
            xyz=centres[i]
        frame=empty('Filter • removable cup',np.array(xyz)*.001,m,rot=(tip,0,yaw))
        points[7+i]=np.asarray(frame.location)
        profile=[(-24.,13.4),(-22.,15.3),(-19.,16.1),(-15.,16.3),(-12.1,16.77),
            (-10.4,17.18),(-9.7,17.41),(-8.9,17.61),(-8.24,17.54),(-7.94,17.19),
            (-7.91,16.84),(-7.79,16.72),(-7.44,16.67),(-7.34,16.37),
            (-7.12,16.19),(-6.56,16.17),(-6.48,16.52),(-6.31,16.59),(-6.11,16.57),
            (-5.88,16.25),(-5.73,16.1),(-5.41,16.12),(-4.63,16.08),(-1.27,15.84),
            (-.79,15.64),(-.39,15.43),(-.11,15.22),(.03,14.91),(.17,14.5),(.21,13.94),
            (.178,13.37),(-.027,13.09),(-.148,12.92),(-.244,12.76),(-.34,12.64),
            (-1.08,12.43),(-1.24,12.28),(-1.78,12.26),(-2.13,12.335)]
        W=106
        b=lathe('Machined filter rim',np.array(profile)*.001,bezel,frame,n=W,rot=(90,0,0),soft=1,caps=False)
        for ma in (lining,body,face,rim):b.data.materials.append(ma)
        for p in b.data.polygons:
            j=p.index//W
            p.material_index=(2 if j<9 else 1 if j<15 else 4 if j<18 else 1 if j<20 else 2 if j<27 else
                              0 if j<29 else 3 if j<33 else 1)
        cyl('Pleated gauze',(0,.0026,0),.01336,.00119,gauze,frame,n=84,rot=(90,0,0),bev=.00027)
        # Hexagonal stock is pressed through a tapered die. A full set of wall
        # loops around every opening makes the far grille readable edge on.
        pitch=2.45
        k=np.arange(24)
        edge=np.array([[sin(j*pi/3.),cos(j*pi/3.)] for j in range(6)])
        q=np.stack([edge,edge*.75+np.roll(edge,-1,axis=0)*.25,
                    edge*.5+np.roll(edge,-1,axis=0)*.5,
                    edge*.25+np.roll(edge,-1,axis=0)*.75],axis=1).reshape(-1,2)
        block=[]
        for j in range(-4,5):
            for h in range(-4,5):
                x=pitch*sqrt(3.)*(h+.5*(j%2));z=pitch*1.5*j
                if x*x+z*z>13.1**2:continue
                block.append([x,z])
        p=np.array(block)[:,None,:]
        face0=p+q*pitch
        rim0=p+q*(pitch-.221)
        seat0=p+q*1.08+unitv(q)*.633
        last=p+q*.913+unitv(q)*.683
        layers=[]
        for path0,a in [(face0,.274),(rim0,.148),(seat0,.162),(last,.348),(last,.84),(seat0,1.77)]:
            g=path0*np.minimum(1.,12.87/(norm(path0)[...,None]+1e-8))
            layers.append(np.stack([g[:,:,0],np.full_like(g[:,:,0],a),g[:,:,1]],axis=-1))
        verts=.001*np.stack(layers,axis=1)
        ids=np.arange(verts.size//3).reshape(verts.shape[:-1])
        index=np.stack([ids[:,:-1],ids[:,1:],np.roll(ids[:,1:],-1,axis=-1),np.roll(ids[:,:-1],-1,axis=-1)],axis=-1)
        fs=index.reshape(-1,4)
        v=verts.reshape(-1,3)
        sel=norm(np.cross(v[fs[:,2]]-v[fs[:,0]],v[fs[:,3]]-v[fs[:,1]]))>1e-9
        ink=np.tile(np.repeat([0,0,1,0,2],len(k)),len(p))
        mesh('Breathing screen',v,fs[sel].tolist(),[face,bezel,lining],frame,smooth=True,mid=ink[sel])
        hoop('Beaded edge',(0,.000251,0),.01273,.000291,face,frame,(90,0,0),76)
        # A drop of condensate forms at the bottom of the near filter.
        if side<0 and centres is None:
            glass=mat('Water • on metal','667477',.17,.216,.141)
            bs=principal(glass)
            socket(bs,'Transmission Weight',.811);socket(bs,'IOR',1.334)
            socket(bs,'Coat Weight',.473);socket(bs,'Coat Roughness',.087)
            o=lathe('Condensation • suspended',np.array([(-5.81,.39),(-5.61,.997),(-5.28,1.463),
                (-4.79,1.706),(-4.11,1.85),(-3.36,1.706),(-2.67,1.317),
                (-1.6,1.08),(-.672,1.159),(.156,1.326),(.82,1.46)])*.001,glass,frame,
                loc=(.00179,.00316,-.0161),n=24,soft=2)
            for f in range(1,121):
                wet=.013+.98*ease(f,51,103)
                put(o,f,rot=(4.7-8.36*ease(f,18,64),-16.1+2.43*sin(f*.189),0),
                    sc=(wet**.61,wet**.631,wet))
