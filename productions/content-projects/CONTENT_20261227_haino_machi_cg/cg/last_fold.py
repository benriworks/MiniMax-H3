"""The final eye-line. A low rolled hood and graduated hairline for C35."""
from cvplayer import *
from counterlight import principal
from neckline import readco,writeco
from atmos import blend,variation,ramp

def collar(s):
    prior=s.objects['Worn hood • folded yoke']
    body=prior.parent
    cloth,inside=prior.data.materials
    welt=s.objects['Turned facing • thread'].active_material
    thread=s.objects['Turned facing • thread.001'].active_material
    for ob in [prior,*[o for o in body.children if o.name.startswith('Turned facing • thread')]]:
        hide(ob)
    film=np.load(DATA/'cloth_35_r42i.npz')
    scene=np.load(DATA/'station35_griefL.npz')
    target=np.load(DATA/'wardrobe_35.npz')['measured'][:,0]*(1080./405.)
    vp=scene['camera']@np.linalg.inv(scene['pose']@scene['mount'])@film['body']
    # Absorb the displacement measured at the V in the front panel, dying to
    # zero at the shoulder seams. Only x and z are solved in each view.
    def pixel(q):
        a=vp[:,:,:3]@np.array(q)[:,None]*.001+vp[:,:,3:]
        return a[:,:2,0]/a[:,2:3,0]
    notch=np.array([-13.,-129.,510.])
    base=pixel(notch)
    X=pixel(notch+[1,0,0])-base
    Z=pixel(notch+[0,0,1])-base
    u=np.stack([X,Z],2)
    delta=np.linalg.solve(u,(target-base)[:,:,None])[:,:,0]
    dt=np.arange(1,121)
    blur=np.exp(-.5*np.square((dt[:,None]-dt)/2.031))
    delta=(blur@delta)/blur.sum(1,keepdims=True)
    delta=np.clip(delta,[-24,-21],[31,16])
    # Continuous right-to-left cut. The top row lies on the inside roll,
    # the turned edge is taken from a second rail closer to the camera.
    path=np.array([
        [0,103,539],[-44,98,541],[-82,86,543],[-109,55,548],[-131,17,557],
        [-133,-18,565],[-114,-60,561],[-85,-96,550],[-56,-114,534],
        [-35,-125,521],[-22,-128,514.2],notch,
        [-5,-127,512],[11,-121,515.3],[30,-109,522.1],[48,-95,529.4],
        [65,-75,534.2],[79,-52,540.2],[88,-24,544.4],[88,10,543.3],[78,46,540.1],
        [60,76,537.2],[29,97,539.3],[0,103,539]
    ])
    # Lateral and vertical amount of fabric carried by each station.
    facing=np.array([
        [18,52],[19,58],[27,61],[26,68],[25,69],[23,68],[22.5,65],[19,59],[15,44],
        [10,28],[7,17],[5.5,11],[6,14],[8,18],[11,26],[13,38],
        [14,46],[16,52],[17,61],[18,62],[19,59],[21,58],[19,53],[18,52]
    ])
    W,H=277,59
    u=np.linspace(-11,12,W)[None]
    v=np.linspace(0,1,H)[:,None]
    a=np.abs(u)
    near=cyc(u,-.09,-1.3)
    far=cyc(u,.11,1.42)
    x,y,z=curve(path[None],W)[0].T[:,None,:]
    r,h=curve(facing[None],W)[0].T[:,None,:]
    # Vary the width and radius of the rolls on the grain. The fold has a
    # recessed seam, a soft lit face and a narrow, shadowed return under it.
    cross=np.array([[-1.38,.78],[-1.17,.57],[-.96,.36],[-.68,.193],[-.46,.098],
                    [-.27,.042],[-.08,.006],[.043,.009],[.181,.037],[.295,.106],
                    [.371,.168],[.401,.225],[.388,.267],[.359,.29],[.402,.309],
                    [.506,.325],[.58,.398],[.664,.462],[.71,.544],
                    [.752,.593],[.783,.626],[.778,.692],[.707,.746],[.586,.773],
                    [.417,.778],[.32,.796],[.277,.822],[.323,.843],[.41,.869],
                    [.456,.91],[.386,.963],[.247,.994],[.117,1.01],
                    [-.19,1.09],[-.513,1.28],[-.892,1.423],[-1.375,1.54]])
    out,low=curve(cross[None],H)[0].T[:,:,None]
    side=cyc(a,1.2,5.01)
    side*=cyc(a,11.7,9.11)
    ux=np.interp(u,[-11,-9,-7,-5.2,-2.,0.,2.,4.,6.,7.,9.,12.],
                   [0.,-.643,-.992,-.798,-.409,0.,.257,.522,.94,.995,.733,0.])
    uy=np.interp(u,[-11,-9,-7,-5.2,-2.,0.,2.,4.,6.,7.,9.,12.],
                   [1.,.817,-.037,-.683,-.904,-1.,-.973,-.872,-.445,-.127,.675,1.])
    dd=r*out
    dd+=side*cyc(v,.04,.41)*cyc(v,.961,.697)*(3.16*np.cos(u*1.36+v*5.37)+1.26*np.sin(3.43*u-6.36*v))
    dd+=1.41*np.exp(-np.square((u+.167-1.1*v)/.53))*cyc(v,.215,.731)
    dd+=cyc(a,.076,1.611)*cyc(a,5.4,2.9)*1.98*np.sin(2.17*u+12.17*v)
    zz=z-h*low*(1.-.149*near*cyc(v,.267,.671))
    zz+=cyc(a,6.18,8.77)*(31.79+2.3*np.sin(4.61*u))*cyc(v,.657,.178)
    zz-=cyc(a,5.8,2.3)*cyc(a,.06,.67)*cyc(v,.09,.513)*7.61
    zz+=.411*np.sin(4.11*u+3.5*v)+.38*np.sin(7.13*u+4.24*v)
    zz+=side*cyc(v,.262,.591)*(2.96*np.cos(1.481*u+3.689*v)+1.24*np.sin(4.117*u+3.*v))
    zz+=1.87*cyc(v,.239,.559)*np.sin(2.51*u+4.73*v)*cyc(a,4.,2.14)
    xx=x+ux*dd
    yy=y+uy*dd
    # The return crosses under the front at the base of the V and tucks
    # into the rib cage. Neither of the two visible pleats ends in space.
    front=cyc(a,5.9,2.1)
    dip=cyc(v,.236,.792)
    xx+=cyc(u,3.6,5.17)*cyc(u,8.42,6.35)*.897*(6.87+7.14*dip)
    xx+=front*(3.3*dip-1.73*np.cos(8.72*v))
    yy-=front*dip*4.31
    yy+=cyc(a,5.02,1.04)*cyc(v,.622,.924)*8.47
    zz+=4.66*cyc(a,4.1,.2)*cyc(v,.552,.877)
    zz-=4.2*cyc(a,.788,.0)*cyc(v,.071,.292)
    zz-=3.71*cyc(a,3.71,1.31)*cyc(a,.07,1.06)*cyc(v,.13,.771)
    zz+=2.7*cyc(a,1.28,.0)*cyc(v,.587,.771)
    yy+=front*cyc(v,.82,1.)*28.2
    yy+=6.03*cyc(a,2.11,.47)*cyc(v,.563,1.)
    yy+=.747*cyc(a,.88,.0)*cyc(v,.279,.542)
    yy+=front*2.54*np.exp(-np.square((u-.526-.14*v)/.198))*cyc(v,.31,.687)
    zz-=front*cyc(v,.871,1.)*23.1
    zz-=cyc(a,.89,.1)*cyc(v,.31,.633)*1.94
    zz-=cyc(a,3.64,5.9)*cyc(a,9.2,6.8)*cyc(v,.31,.633)*6.11
    # A slightly thicker lining around the nape blocks light through the
    # shoulder opening without filling the pocket of air behind the jaw.
    yy-=cyc(a,7.8,10.1)*cyc(v,.47,.0)*33.2
    zz-=cyc(a,6.98,9.6)*cyc(v,.36,.0)*47.1
    position=np.stack([xx,yy,zz],axis=2)
    c=np.broadcast_to(position,(120,H,W,3)).copy()
    f=dt[:,None,None]
    coverage=cyc(a,6.3,.234)
    c[:,:,:,0]+=delta[:,None,None,0]*coverage
    c[:,:,:,2]+=delta[:,None,None,1]*coverage
    left=near*cyc(a,8.97,6.48)
    right=far*cyc(a,9.932,7.11)
    lift=cyc(f,19.,65.)
    drop=cyc(f,76.,120.)
    c[:,:,:,2]+=left*(3.1*lift+6.71*drop)*cyc(a,2.91,5.43)
    c[:,:,:,2]+=right*(2.1*lift+9.7*drop)*cyc(a,2.66,5.21)
    c[:,:,:,0]+=right*(2.1*lift+4.8*drop)*cyc(a,2.33,4.67)
    c[:,:,:,1]-=2.979*left*cyc(f,39.,57.)*cyc(f,78.,59.)*cyc(v,.14,.63)
    c[:,:,:,2]-=5.64*right*cyc(a,5.17,2.03)*cyc(f,53,13)
    # The underside of the innermost rim closes inside the blouse.
    c*=.001
    fs=grid(W,H)
    lining=mat('Inward fleece','121922',.879,grain=.361,scale=788,bump=.000317)
    ob=surface('Worn hood • folded yoke.35',c,fs,[cloth,lining],body,level=1,
               step=5,mid=np.repeat([1 if j<7 else 0 for j in range(H-1)],W-1))
    thick(ob,.001438)
    for j,ink,h0,r0 in [(13,welt,.51,.461),(17,thread,.24,.228),(19,thread,.27,.219),(38,welt,.47,.44)]:
        base=c[:,j]
        n=unitv(np.cross(np.gradient(base,axis=1),c[:,j-1]-c[:,j+1]))
        trace('Purl • double row',base+n*.001*h0,r0*.001,ink,body,k=5)
    print('V correction',delta[[0,52,119]].round(3),flush=True)
    return ob

def texture(s):
    # Pull back the rim of the ear at the tragus. The adherent lobule rests
    # under the webbing and the triangular fossa keeps its dark concavity.
    obj=s.objects['Pinna • modelled R']
    pin=readco(obj.data.vertices).reshape(57,96,3)
    x,y,z=pin.transpose(2,0,1)
    low=cyc(z,.032,.0)
    root=cyc(x,-.052,-.066)
    x+=root*(-.00033+.00697*low+.00161*cyc(z,.032,.048))
    y-=root*(.00428*low+.00112*cyc(z,.035,.046))
    z-=.01038*root
    z-=.0026*cyc(x,-.079,-.09)
    for _ in range(3):
        pin[1:-2]+=.191*(pin[2:-1]+pin[:-3]-2.*pin[1:-2])
        pin+=.214*(np.roll(pin,-1,axis=1)+np.roll(pin,1,axis=1)-2.*pin)
    writeco(obj.data.vertices,pin.reshape(-1,3))
    obj.data.update()
    bs=principal(obj.active_material)
    socket(bs,'Roughness',.748)
    socket(bs,'Subsurface Weight',.123)
    socket(bs,'Subsurface Scale',.0018)
    socket(bs,'Specular IOR Level',.143)
    t=bs.id_data
    pigment=blend(t,bs.inputs['Base Color'].links[0].from_socket,(.731,.891,.738),.686,(-427,790),'MULTIPLY')
    t.links.new(pigment,bs.inputs['Base Color'])
    # Limit the change to the fibre width. All brow action and pupil paths
    # remain those of the take that was fitted to the eyelids.
    for obj in s.objects:
        if not obj.name.startswith(('Supercilium •','Eyelashes •','Tear rim lashes •')):continue
        gain=.578 if obj.name.startswith('Supercilium') else .733
        for ob in [obj.data.vertices]+[q.data for q in obj.data.shape_keys.key_blocks]:
            v=readco(ob).reshape(-1,2,3)
            u=v.mean(1,keepdims=True)
            v=u+gain*(v-u)
            writeco(ob,v.reshape(-1,3))
        obj.data.update()
    for side in 'RL':
        bs=principal(bpy.data.materials['Iris • '+side])
        socket(bs,'Emission Strength',bs.inputs['Emission Strength'].default_value*1.168)
        socket(bs,'Roughness',.251)
        socket(bs,'Specular IOR Level',.084)
    throat=s.objects['Mastoid and throat']
    a=throat.data.attributes['Blood supply']
    r=np.zeros(len(a.data),dtype=np.float32)
    a.data.foreach_get('value',r)
    a.data.foreach_set('value',np.float32(.819*r+.083))
    bs=principal(throat.active_material)
    socket(bs,'Specular IOR Level',.166)
    socket(bs,'Roughness',.731)
    t=bs.id_data
    glow=bs.inputs['Emission Color'].links[0].from_node
    glow.inputs[2].default_value=color('558472')
    for j in (1,27,45,51,57,65,72,87,120):
        q=bs.inputs['Emission Strength']
        q.default_value=.076+1.881*(1.-ease(j,35,76))
        q.keyframe_insert('default_value',frame=j)
    # Thin out the hair light on the temple and keep a glancing reflection
    # on the metal insert visible in the far cup.
    for material in bpy.data.materials:
        if material.name.startswith(('Keratin •','Groom ')):
            bs=principal(material)
            socket(bs,'Roughness',.368)
            socket(bs,'Specular IOR Level',.113)
            socket(bs,'Coat Weight',.126)
    soft=area('Glancing strip • mask',(0.187,-.187,.028),(.026,-.042,-.019),
           'e0ebe5',.683,.178,parent=s.objects['Respirator'])
    soft.data.shape='RECTANGLE'
    soft.data.size_y=.291
    parts=bpy.data.collections.new('C35 • upper chamber')
    for ob in s.objects['Respirator'].children_recursive:
        if ob.hide_render or ob.type not in ('MESH','CURVE'):continue
        if ob.name.startswith(('Breath •','Machined','Breathing screen','Bridge •','Pressed strip','Slotted clasp',
                               'Buckle socket','High edge','Nickel','Beaded edge','Latch •','Condensation • suspended','Pleated gauze')):
            parts.objects.link(ob)
    soft.light_linking.receiver_collection=parts

def wisps(s):
    # Damp locks fan out below the elastic and touch the ear at their roots.
    # Each bundle is swept as a set of fine tapered ribbons in skull space.
    root=s.objects['Reconstructed skull • OpenCV']
    palette=[bpy.data.materials['Keratin • '+tone] for tone in
         ['07080b','080e12','0d1116','111720','1c222a','232c35','202630']]
    rng=np.random.default_rng(341696)
    paths=[
        (146, [[-71,-19,88],[-81,-24,69],[-85,-23,51],[-85,-22,29],[-86,-18,14],[-87,-12,5]]),
        (151, [[-74,-8,89],[-82,-17,66],[-86,-17,49],[-88,-18,27],[-85,-15,12],[-81,-13,-4]]),
        (105, [[-67,-25,82],[-76,-32,67],[-81,-34,46],[-81,-31,25],[-85,-22,7],[-81,-17,-9]]),
        (112, [[-74,-21,88],[-81,-20,65],[-82,-21,42],[-84,-19,23],[-83,-12,9],[-78,-13,-7]]),
        (113, [[-73,-28,83],[-75,-31,61],[-76,-30,41],[-77,-28,16],[-77,-24,1],[-74,-19,-13]]),
        (77, [[-69,-31,85],[-75,-37,64],[-78,-36,41],[-78,-34,18],[-74,-25,1],[-71,-21,-21]]),
        (221, [[-61,25,68],[-71,28,46],[-72,28,23],[-75,23,-2],[-70,25,-26],[-61,30,-48]]),
        (142, [[-51,33,68],[-64,29,34],[-73,21,7],[-70,13,-9],[-67,15,-37],[-61,19,-53]]),
        (132, [[-65,9,78],[-68,12,52],[-70,13,17],[-71,9,-12],[-67,6,-29],[-59,2,-51]]),
        (198, [[-52,28,79],[-68,35,52],[-70,29,24],[-72,17,-2],[-68,23,-31],[-59,29,-52]])]
    N=26
    t=np.linspace(0.,1.,N)[None,:,None]
    for j,(n,knots) in enumerate(paths):
        if j in (0,1,2,3,4):n=round(n*.579)
        p=curve(np.asarray(knots)[None]*.001,N)
        if j<6:
            p[:,:,0]+=.0019*cyc(p[:,:,2],.061,.023)
            p[:,:,1]-=.00441*cyc(p[:,:,2],.063,.027)
        if j>=6:
            p[:,:,0]+=.00231
            p[:,:,1]+=.00429
            p[:,:,2]+=.00817
        per=lambda gain:rng.normal(0.,gain,(n,1,3))
        lock=np.repeat(per(.00321)[:(n+8)//9],9,axis=0)[:n]
        heel=per([.00178,.002676,.0031])
        tip=per([.00339,.0042,.00673])
        if j>=6:tip*=np.array([1.53,1.83,1.13])
        points=p+heel*(1.-t)+tip*t**1.871+lock*np.sin(.519+t*3.131)
        points+=.000917*np.sin(t*6.51+per(2.43))
        tilt=rng.uniform(-2.,2.1,(n,1,1))+1.267*t
        unit=np.concatenate([np.cos(tilt),np.sin(tilt),np.zeros_like(tilt)],axis=2)
        w=rng.uniform(.000091,.000191,(n,1,1))*(.033+1.-t**2.14)
        w*=1.109 if j>=6 else .873
        w[::14]*=1.87
        mesh0=np.stack([points-w*unit,points+w*unit],2).reshape(-1,3)
        ix=np.arange(len(mesh0)).reshape(n,N,2)
        rings=np.stack([ix[:,:-1,0],ix[:,:-1,1],ix[:,1:,1],ix[:,1:,0]],2).reshape(-1,4)
        c=rng.choice(7,n,p=[.281,.276,.185,.127,.074,.04,.017])
        obj=mesh('Graduated lock • temple',mesh0,rings,palette,root,smooth=True,mid=np.repeat(c,N-1))
        obj.visible_shadow=False

def collarbone(s):
    # Roll the crew-neck under the crossed seam, leaving the skin visible
    # down to the measured V even when the head is fully lifted.
    ob=s.objects['Fleece • gathered chest']
    for block in [ob.data.vertices]+[k.data for k in ob.data.shape_keys.key_blocks]:
        v=readco(block)
        x,y,z=v.T
        t=cyc(y,-.006,-.059)*cyc(z,.452,.517)*cyc(abs(x),.077,.031)
        z-=.0353*t
        y+=.00519*t
        writeco(block,v)
    ob.data.update()
    neck=s.objects['Mastoid and throat']
    for block in [neck.data.vertices]+[k.data for k in neck.data.shape_keys.key_blocks]:
        v=readco(block)
        x,y,z=v.T
        f=cyc(z,.459,.529)*cyc(z,.599,.563)
        x-=.00679*cyc(-x,.019,.047)*f
        y-=.00619*cyc(-y,.012,.052)*f+.00771*cyc(z,.478,.496)*cyc(z,.536,.51)*cyc(-y,.039,.074)+.0113*cyc(-y,.037,.079)*cyc(z,.452,.486)*cyc(z,.531,.493)
        writeco(block,v)
    neck.data.update()
    # Closely spaced darker fibres break up the broad reflection from the set.
    cloth=ob.active_material
    bs=principal(cloth)
    t=bs.id_data
    coord=newnode(t,'ShaderNodeTexCoord',(-1721,2381)).outputs['Object']
    slub=variation(t,coord,673.,2.361,.569,(-1326,2363),.371)
    grey=ramp(t,slub,[(.319,'373441'),(.411,'78747b'),(.471,'969696'),
                          (.53,'b6b6ba'),(.631,'e4dee0'),(.749,'ffffff')],(-917,2325))
    wool=blend(t,bs.inputs['Base Color'].links[0].from_socket,grey,.341,(-394,2341),'MULTIPLY')
    t.links.new(wool,bs.inputs['Base Color'])
    socket(bs,'Specular IOR Level',.122)
    socket(bs,'Sheen Weight',.0344)
    socket(bs,'Roughness',.881)
    for n in t.nodes:
        if n.type=='BUMP':socket(n,'Strength',.261)
    # Dim the cool rim on the near sleeve. Restore the green from the phone
    # only while its display is facing the base of the jaw.
    band=principal(bpy.data.materials['Rib cuff • navy'])
    socket(band,'Roughness',.941)
    socket(band,'Specular IOR Level',.135)
    socket(band,'Sheen Weight',.013)
    for ob in s.objects:
        if ob.name.startswith('Cuff • tubular rib'):
            p=readco(ob.data.vertices).reshape(19,468,3)
            x,y,z=p.transpose(2,0,1)
            theta=2.*pi*np.arange(468)[None]/468.
            rows=np.arange(19)[:,None]
            rib=.000485*np.cos(78.*theta+.046*rows)*cyc(rows,5.,8.)*cyc(rows,18.,14.)
            x-=np.cos(theta)*rib;y-=np.sin(theta)*rib
            writeco(ob.data.vertices,p.reshape(-1,3));ob.data.update()
    for name,ratio in [('Hood side',.839),('Painted wall • cool spill',.786),
                       ('From the gallery',.793),('Gallery • hair light',.691)]:
        s.objects[name].data.energy*=ratio
    # The silhouettes of the levers have to leave the character's face clear.
    s.objects['Switchboard'].location.x-=.061
    cabinet=s.objects['Breakers, ammeters and levers']
    co=readco(cabinet.data.vertices)
    x,y,z=co.T
    toggle=(z>1.33)&(z<1.47)&(y<-.249)&(x>.316)
    y[toggle]=-.249+(y[toggle]+.249)*.134
    writeco(cabinet.data.vertices,co)
    cabinet.data.update()
    ob=s.objects['Meter bank']
    a=readco(ob.data.vertices)
    x,y,z=a.T
    lamp=(abs(x-.139)<.018)&(abs(y-.703)<.023)
    x[lamp]-=.046
    writeco(ob.data.vertices,a)
    ob.data.update()
    s.camera.data.dof.aperture_fstop=8.87

def fleece_finish(s):
    # A compression fold leads down from the nearer shoulder into the inside
    # of the lifted arm. Carry two smaller pleats alongside the first one.
    blouse=s.objects['Fleece • gathered chest']
    for b in [blouse.data.vertices]+[k.data for k in blouse.data.shape_keys.key_blocks]:
        p=readco(b)
        x,y,z=p.T
        h=cyc(z,.492,.451)*cyc(z,.246,.407)*cyc(y,-.028,-.086)
        track=x+.117+.523*(z-.419)-.00318*np.sin(29.71*z+21.81*x)
        dart=.0122*np.exp(-np.square((track+.009)/.0081))
        dart-=.0116*np.exp(-np.square((track-.005)/.011))
        dart+=.00917*np.exp(-np.square((track-.022)/.00821))
        dart-=.0034*np.exp(-np.square((track-.029)/.0091))
        dart+=.00411*np.exp(-np.square((track-.047)/.0191))
        y+=h*dart
        writeco(b,p)
    blouse.data.update()
    s0=s.objects['Worn hood • folded yoke.35']
    cloth=blouse.active_material
    face=cloth.copy()
    face.name='Facing • pressed jersey'
    s0.data.materials[0]=face
    bs=principal(face)
    t=bs.id_data
    old=bs.inputs['Base Color'].links[0].from_socket
    coords=readco(s0.data.vertices)
    # The crown of the far fold is in the light pool by the tank while
    # the near shoulder blocks much of the window in the opening frames.
    x,y,z=coords.T
    facew=cyc(x,-.042,.066)*cyc(y,.079,-.012)
    attr=s0.data.attributes.new(name='Fold • window',type='FLOAT',domain='POINT')
    attr.data.foreach_set('value',np.float32(facew))
    fac=newnode(t,'ShaderNodeAttribute',(-1912,2976));fac.attribute_name='Fold • window'
    v=fac.outputs['Fac']
    tone=ramp(t,v,[(0.,(.581,.604,.603)),(.581,(.79,.78,.73)),(1.,(1.19,1.17,1.18))],(-1441,2881))
    pigment=blend(t,old,tone,1.,(-323,2711),'MULTIPLY')
    t.links.new(pigment,bs.inputs['Base Color'])
    shade=blend(t,pigment,old,v,(-213,2842))
    t.links.new(shade,bs.inputs['Emission Color'])
    socket(bs,'Emission Strength',.068)
    # Bring some of the distant blue-grey wall onto the main fabric.
    bs=principal(cloth);t=bs.id_data
    xy=bs.inputs['Base Color'].links[0].from_socket
    light=blend(t,xy,(.331,.663,.81),.607,(-354,3036),'MULTIPLY')
    t.links.new(light,bs.inputs['Emission Color'])
    socket(bs,'Emission Strength',.186)
    collection=bpy.data.collections.new('C35 • facing in the window')
    collection.objects.link(s0)
    collection.objects.link(blouse)
    lamp=area('Light from the reservoir',(.349,-.173,.536),(.069,-.049,.517),'d3dbe5',1.973,.241,parent=s0.parent)
    lamp.data.shape='RECTANGLE'
    lamp.data.size_y=.47
    lamp.light_linking.receiver_collection=collection
    lamp.visible_glossy=False
    # Cool light streaming through the gallery hits only the crown.
    collection=bpy.data.collections.new('C35 • damp hair in the spill')
    rig=s.objects['Reconstructed skull • OpenCV']
    for ob in rig.children_recursive:
        if ob.hide_render or ob.type not in ('CURVE','MESH'):continue
        if ob.name.startswith(('Fringe','Layered','Crown','Groom','Wisps','Loose locks','Overhead','Slipstream')):
            collection.objects.link(ob)
    if len(collection.objects):
        lamp=area('Skim across the damp fringe',(-.104,-.127,.331),(0.,-.031,.115),
                   '91d6d7',1.579,.21,parent=rig)
        lamp.light_linking.receiver_collection=collection
        lamp.data.shape='RECTANGLE';lamp.data.size_y=.118
    # Only the turnover of the palm carries the reflected green of the screen.
    for ma in bpy.data.materials:
        if ma.name.startswith('Temperature • finger'):
            bs=principal(ma)
            t=bs.id_data
            link=bs.inputs['Base Color']
            src=link.links[0].from_socket if link.links else tuple(link.default_value)
            new=blend(t,src,(.631,.731,.549),.89,(-239,980),'MULTIPLY')
            t.links.new(new,link)
    s.objects['Hood side'].data.energy*=1.19
    print('Hair spill',len(collection.objects),'objects',flush=True)
