"""Cervical surface and external ears. Coordinates local to the articulated rig."""
from cvplayer import *

def neck(a):
    old=next((x for x in a.head.parent.children if x.name.startswith('Neck')),None)
    if not old or a.n not in (7,22,35,4,9,13,24,25,26):return
    # A shaped surface links the shoulder insert to the centre below the skull.
    # The sternomastoids shift under the skin when she turns into profile.
    parent=a.head.parent
    head=a.head
    pose=np.zeros((a.N,4,4))
    for i in range(a.N):
        a.s.frame_set(i+1)
        pose[i]=np.asarray(head.matrix_basis)@a.data['trans'][i]
    a.s.frame_set(1)
    z0=np.median(pose[:,2,3])
    r,count=(98,55) if a.n==35 else (64,31)
    t=np.linspace(0,1,count)[None,:,None]
    phase=np.arange(r)[None,None,:]*2*pi/r
    z=.441+(.623-.441)*t
    top=pose[:,:3,3][:,None,None,:].copy()
    forward=pose[:,:3,1]
    twist=np.arctan2(-forward[:,0],forward[:,1])
    tau=phase+twist[:,None,None]*(cyc(t,.172,.959)-.488)
    g=np.cos(tau);s=np.sin(tau)
    collar=-.032 if a.n==22 else -.025 if a.n==35 else -.019
    centre=cyc(t,.115,.979)
    X=(top[:,:,:,0]-.002)*centre
    Y=collar*(1-centre)+(top[:,:,:,1]+.009)*centre
    Z=.418+(top[:,:,:,2]+.018-.418)*t
    # Separate tissue profile between the throat and the back of the neck.
    low=cyc(t,.617,.047)
    w=.0453+.0261*low+.006*cyc(t,.75,1.)
    if a.n==22:w+=.00762*cyc(t,.341,.676)
    if a.n==7:w-=.00296
    if a.n in (24,25,26):w+=.00291*cyc(t,.796,.412)
    depth=.0498+.0207*low
    if a.n in (24,25,26):
        depth+=.0032*cyc(t,.443,.79)
        w+=.00119*cyc(t,.538,.713)
    if a.n==35:
        w+=.0117*cyc(t,.657,.173)
        depth+=.0172*cyc(t,.691,.17)
        X+=.0106*cyc(t,.642,.187)
        Y-=.0184*cyc(t,.63,.18)
    tendon=np.abs(s)-(.244+.598*cyc(t,.109,.83))
    d=.00618*np.exp(-(tendon/.16)**2)*cyc(g,.084,.618)*np.sin(t*pi)
    ridge=(.0061*np.exp(-((t-.57)/.128)**2)-.0022*np.exp(-((t-.343)/.079)**2))*np.exp(-(s/.284)**2)
    fold=.00078*np.cos(49*t+3.971*s)*np.sin(pi*t)*np.maximum(0.,g)
    if a.n==35:
        d+=.00647*np.exp(-((np.abs(s)-.456-.397*cyc(t,.35,.72))/.162)**2)*cyc(g,.04,.43)*cyc(t,.72,.517)
        ridge+=.00273*np.exp(-np.square((t-.396)/.073)-np.square(s/.57))
        fold+=.00194*np.cos(64.*t+3.88*s)*cyc(t,.652,.376)*cyc(g,.043,.557)
        # The nearer tendon is in tension as the chin comes up. The small
        # hollows on either side of it slip into the under-mask shadow.
        line0=np.abs(s)-(.238+.591*cyc(t,.392,.764))
        tissue=cyc(g,.126,.511)*cyc(t,.413,.52)*cyc(t,.747,.635)
        d+=tissue*(.00348*np.exp(-(line0/.176)**2)-.00357*np.exp(-((line0+.189)/.109)**2))
        ridge-=.0023*np.exp(-((t-.494)/.028)**2-(s/.571)**2)
    bulge=d+ridge+fold
    x=X+(w+bulge)*s
    y=Y-(depth+bulge)*g+.00612*cyc(t,.63,.866)
    if a.n==35:
        # Under the bound collar the skin tapers into the shirt. Lift the
        # forward neckline only until the junction clears the front yoke.
        groove=cyc(Z,.518,.464)
        x=X+(x-X)*(1.-.294*groove)
        y=Y+(y-Y)*(1.-.345*groove)+.02771*groove
        y=np.maximum(y,-.115+.0514*groove)
        y+=.0121*cyc(Z,.519,.49)*cyc(g,.18,.651)
        # Compression behind the far fold while she is looking down. The
        # sternomastoid must finish inside the cloth below the notch.
        brace=cyc(x,-.007,.025)*cyc(g,.09,.421)*cyc(Z,.556,.504)
        press=1.-cyc(a.age[:,None,None],24.,57.)
        y+=.0278*brace*press
        x-=.00791*brace*press
        band=cyc(Z,.477,.527)*cyc(Z,.604,.568)
        y+=.00821*cyc(g,.31,.891)*band
        x-=.0045*band*cyc(g,.52,-.341)*cyc(s,.047,.648)
    z=Z-.0072*g*np.sin(t*pi)-.0122*np.cos(2*tau)*cyc(t,.312,.0)
    v=np.stack([x,y,z],axis=3)
    if a.n in (9,25):
        # The head rotates into profile and tips about the hyoid. Keep the
        # top rings of the neck just inside the jaw on the far side.
        local=transform(np.linalg.inv(pose),v.reshape(a.N,-1,3))
        lx,ly,lz=local.transpose(2,0,1)
        radius=np.hypot(lx,ly-.004)
        edge=.0534 if a.n==9 else .0601
        if a.n==9:
            zone=cyc(lz,-.109,-.069)*cyc(ly,.009,-.017)
        else:
            zone=cyc(lz,-.105,-.064)*cyc(ly,-.016,-.045)
        amt=.00271*np.logaddexp(0.,(radius-edge)/.00271)
        factor=1.-zone*amt/np.maximum(1e-5,radius)
        local[:,:,0]*=factor
        local[:,:,1]=.004+(ly-.004)*factor
        v=transform(pose,local).reshape(v.shape)
    skin=mat('Throat • skin',('8d786b' if a.n==24 else '84695d') if a.n in (24,25,26) else '957565' if a.n not in (22,35) else '998576' if a.n==22 else '997763',.643,grain=.218,scale=239,bump=.000181)
    t1=skin.node_tree;bs=next(h for h in t1.nodes if h.type=='BSDF_PRINCIPLED')
    socket(bs,'Specular IOR Level',.172)
    oldrgb=bs.inputs['Base Color'].links[0].from_socket
    attr=newnode(t1,'ShaderNodeAttribute',(-771,689));attr.attribute_name='Blood supply'
    mx=newnode(t1,'ShaderNodeMixRGB',(-392,620));mx.blend_type='MULTIPLY'
    mx.inputs[0].default_value=1.
    t1.links.new(oldrgb,mx.inputs[1]);t1.links.new(attr.outputs['Fac'],mx.inputs[2])
    t1.links.new(mx.outputs[0],bs.inputs['Base Color'])
    o=surface('Mastoid and throat',v,grid(r,count,True),skin,parent,level=1,step=2)
    value=o.data.attributes.new(name='Blood supply',type='FLOAT',domain='POINT')
    factors=(.917-.638*cyc(t,.432,.782)+.088*np.cos(5*phase)+.091*cyc(t,.23,.1))*(1.+.081*np.sin(t*37+phase))
    if a.n==35:
        factors=.887-.483*cyc(t,.465,.72)+.061*np.cos(6*phase)+.087*np.cos(t*37+phase)
        front=cyc(np.cos(phase),.338,.739)
        muscle=np.abs(np.sin(phase))-(.217+.618*cyc(t,.172,.664))
        factors+=.293*np.exp(-np.square(muscle/.144))*front
        factors-=.221*np.exp(-np.square((muscle-.17)/.091))*front
        factors-=.196*np.exp(-np.square((t-.404+.034*np.cos(phase))/.029))*front
        factors+=.319*np.exp(-np.square((muscle+.171)/.112))*front*cyc(t,.298,.421)
        factors-=.119*front*cyc(t,.597,.45)
        factors+=.18*np.cos(t*69.+.9*np.cos(phase*6.23))*front*cyc(t,.292,.431)*cyc(t,.691,.566)
        # Attribute attenuation is expressed on the actual skin, not fixed
        # to the camera. It rolls with the head above the notch.
        transverse=np.sin(phase)
        band=np.abs(transverse)-(.218+.603*cyc(t,.39,.738))
        view=cyc(np.cos(phase),.063,.397)*cyc(t,.392,.49)*cyc(t,.743,.631)
        light=.608*np.exp(-np.square((band-.036)/.113))-.689*np.exp(-np.square((band+.163)/.112))
        light+=.326*np.exp(-np.square(transverse/.158))-.218*np.exp(-np.square((band-.227)/.141))
        light-=.223*np.exp(-np.square((t-.484-.022*np.cos(phase*4.17))/.019))
        light+=.221*np.exp(-np.square((t-.504-.022*np.cos(phase*4.17))/.021))
        factors=.503*factors+.429+.664*light*view
        factors*=.807-.439*cyc(t,.583,.735)
        factors*=.858+.139*cyc(np.cos(phase),.136,.561)
        factors=np.clip(factors,.078,1.496)
        # A dim, localized green bounce from the handset disappears as it
        # drops. The skin relief remains lit by the set after the handoff.
        fac=newnode(t1,'ShaderNodeMixRGB',(-188,867));fac.blend_type='MULTIPLY'
        fac.inputs[0].default_value=1.;fac.inputs[2].default_value=color('527e74')
        t1.links.new(mx.outputs[0],fac.inputs[1]);t1.links.new(fac.outputs[0],bs.inputs['Emission Color'])
        for k in (1,27,45,51,57,65,72,87,120):
            power=(.064+.641*(1.-ease(k,43,71)))*a.gain
            item=bs.inputs['Emission Strength'];item.default_value=power;item.keyframe_insert('default_value',frame=k)

        socket(bs,'Specular IOR Level',.253)
        socket(bs,'Subsurface Weight',.091)
        socket(bs,'Subsurface Scale',.00231)
    if a.n in (24,25,26):
        factors=.821-.268*cyc(t,.586,.845)+.044*np.cos(4*phase)+.073*cyc(t,.694,.378)
        socket(bs,'Emission Color',color('544447' if a.n==24 else '443d3c'))
        socket(bs,'Emission Strength',.15*a.gain)
    value.data.foreach_set('value',np.float32(factors.ravel()))
    hide(old)
    # A phone should brighten the forward slope of the neck, dropping out as it lowers.
    if a.n==22:
        lamp=area('Phone • indirect spill',(0,-.261,.402),(0,-.043,.524),'bcd7ff',.148,.139,parent=parent)
        lamp.visible_glossy=False
        for f in range(1,a.N+1):
            lamp.data.energy=.272*(1-ease(f,97,107))+.008;key(lamp.data,f,'energy')
def pinna(a,material_name='Pinna • skin'):
    if a.n not in (7,22,35,26,25,32,31,4,13,9,24,18,19,30,34,28,33):return
    for child in a.skull.children:
        if child.name.startswith(('Ear ridge','Ear • ','Behind the tragus','Concha','Helix','Antihelix','Pinna','Auricle')):
            hide(child)
    # Sculpt both conchae as a continuous polar surface with a rolled helix.
    # Distance from the acoustic meatus measures the relief of the antihelix.
    epidermis=mat(material_name,'93695a' if a.n==35 else '885649' if not a.doctor else '726149' if a.n==28 else '6f604d' if a.n==30 else '58634d',.618,grain=.283,scale=441,bump=.000172)
    nt=epidermis.node_tree;bs=next(h for h in nt.nodes if h.type=='BSDF_PRINCIPLED')
    old=bs.inputs['Base Color'].links[0].from_socket
    vtx=newnode(nt,'ShaderNodeAttribute',(-623,781));vtx.attribute_name='Concha falloff'
    g=newnode(nt,'ShaderNodeMixRGB',(-217,658));g.blend_type='MULTIPLY'
    g.inputs[0].default_value=1.
    nt.links.new(old,g.inputs[1]);nt.links.new(vtx.outputs['Fac'],g.inputs[2]);nt.links.new(g.outputs[0],bs.inputs['Base Color'])
    socket(bs,'Specular IOR Level',.149)
    for side in [-1,1]:
        u,steps=(96,54) if a.n==35 else (68,31)
        pts=[];shadow=[]
        for radius in np.linspace(.001,1.,steps):
            for angle in angles(u):
                p=sin(angle)*radius
                q=cos(angle)*radius
                # q points up, p goes to the back, all radii in millimetres.
                y=17.8*p*(.901+.139*q)+5.*q+.826*sin(angle*3.)*radius
                z=30.55*q+2.16*p*radius+.46*cos(angle*6)*radius**3
                r=radius
                arch=exp(-((r-.875)/.133)**2)
                helix=exp(-((r-.577)/.12)**2)
                concha=exp(-((p+.141)/.369)**2-((q+.111)/.362)**2)
                tragus=exp(-((p+.518)/.156)**2-((q+.21)/.198)**2)
                return_arm=exp(-((q-.231-.516*p)/.095)**2-((p-.115)/.361)**2)
                notch=exp(-((p+.139)/.213)**2-((q+.458)/.101)**2)
                lobe=exp(-((q+.761)/.294)**2)
                depth=6.1+4.82*arch+2.53*helix+4.31*tragus-3.26*concha+2.48*return_arm-2.59*notch+1.73*lobe
                depth-=ease(r,.918,1.)*7.41
                depth+=4.962*p+1.163*q
                x=(.067 if not a.doctor else .0653)+depth*.001
                if a.n==35:
                    x+=.0021+.00564*(p+.285)+.00134*arch-.00362*concha+.00189*helix
                    x+=.00215*return_arm+.00239*tragus-.00192*notch
                    y+=2.98*ease(-p,.36,.918)
                    z*=.918
                    y-=3.13
                    z+=1.87
                    y*=1.098
                    # Rolled external helix, superior crus and cymba conchae.
                    # A soft margin and separated lobule follow the reference.
                    scapha=exp(-((r-.737)/.088)**2)
                    crus=exp(-((p-.327-.398*q)/.122)**2-((q-.356)/.294)**2)
                    cymba=exp(-((p+.121)/.396)**2-((q-.313)/.179)**2)
                    bowl=exp(-((p+.05)/.423)**2-((q+.094)/.314)**2)
                    x+=.0027*crus-.0029*scapha-.00263*cymba+.00177*arch+.00101*helix
                    y+=1.112*scapha+2.16*ease(-q,.073,.912)*ease(p,-.113,.497)
                    z-=1.76*ease(-p,.714,.142)*ease(q,.291,.876)
                    z+=.81*arch-.93*scapha
                    x+=.001289*ease(q,.236,.868)
                    y-=1.26*ease(p,.416,.927)
                    z*=.935
                if a.n in (24,25,26):
                    x+=.00318*ease(p,.021,.722)+.00173
                    y-=3.51
                    if a.n==24:
                        x+=.0031
                        y+=7.38
                        z+=3.49
                if a.n==18:
                    x+=.00291+.00469*(p+.4)
                    y-=4.139
                    z-=2.67
                if a.n==22:
                    x-=.00326+.00357*ease(-q,.38,.936)
                    z+=3.11*((1.-q)*.5)**2
                    y+=2.64
                pts.append((x*side,y*.001-.0032,z*.001+.0195))
                shadow.append((.571 if a.n==22 else .763 if a.n==35 else .887)*(.573+.263*arch+.14*helix-.428*concha+.078*lobe+.082*return_arm-.16*notch))
                if a.n==35:
                    bright=.199+.396*arch+.412*helix+.091*return_arm+.278*crus
                    dark=.139*scapha+.258*cymba+.308*bowl+.107*notch
                    shadow[-1]=min(1.19,max(.038,(bright-dark+.112*tragus)*(.691+.257*lobe+.28*ease(q,-.592,.391))))
        for t in range(1,4):
            for x,y,z in pts[(steps-1)*u:steps*u]:
                pts.append((x-side*.00211*t,(y+.0032)*(1.-.329*t)-.0032,(z-.0195)*(1.-.329*t)+.0195))
                shadow.append(.351)
        fs=grid(u,steps+3,True)
        if side<0:fs=[face[::-1] for face in fs]
        obj=mesh('Pinna • modelled '+('R' if side<0 else 'L'),pts,fs,epidermis,a.skull,smooth=True)
        k=obj.data.attributes.new(name='Concha falloff',type='FLOAT',domain='POINT')
        k.data.foreach_set('value',np.float32(shadow))
        subdiv(obj,1)
