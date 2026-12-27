"""C28 | From the graphic caught by the shield to the key under the operator's fingertip."""
from pumps import *

def tailored(a):
    # Main character remains the same model across all four close-ups.
    # This shot looks across the panel and into the palm of the nearer hand.
    a.head.specs.scale=(.98,1.,1.127)
    hair=a.head.hair.parent
    hair.scale=(.948,.937,.972)
    hair.location.z=.001
    a.hands[-1].root.scale=(1.143,)*3
    throat=next(z for z in a.body.children if z.name.startswith('Respirator • lanyard'))
    throat.scale=(.958,1.,.983)
    for side in [-1,1]:
        arm=a.rig.objects['arm',side]
        for v in arm.data.vertices:
            x,y,z=v.co
            u=atan2(x,y)
            ridges=.038*cos(7*u+46.27*z)+.018*sin(8*u-89*z)
            ridges+=.182*sin(177*z+1.9*sin(2*u)+.516*cos(3*u))*exp(-((z-.263)/.104)**2)
            ridges+=.092*sin(136*z-1.76*sin(3*u)+2.58*cos(4*u))*exp(-((z-.148)/.16)**2)
            k=1.+ridges*ease(z,.013,.094)*ease(z,.416,.355)-.085*ease(z,.219,.03)
            v.co.x*=k;v.co.y*=k
    glove=bpy.data.materials['Protective latex']
    bs=next(j for j in glove.node_tree.nodes if j.type=='BSDF_PRINCIPLED')
    socket(bs,'Roughness',.277);socket(bs,'Coat Weight',.169)
    socket(bs,'Specular IOR Level',.141);socket(bs,'Coat Roughness',.27)
    socket(bs,'Base Color',color('03080b'))
    return throat

def glints(o,data):
    # A reflection is clipped by the curved lens. At the steepest angle only
    # the top edge of the illuminated chart remains in the field of view.
    screen=bpy.data.objects['Reflected control panel']
    inner=screen.children[0]
    glow=bpy.data.materials['Yellow reflection']
    lamp=next(n for n in glow.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    neon=bpy.data.materials['Map reflection']
    map_glint=next(n for n in neon.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    # A narrow lamp track and the glass bevel are projected onto the rounded lens.
    # The image drifts independently of the eyes as he leans into the light.
    t=glow.node_tree
    tc=newnode(t,'ShaderNodeTexCoord',(-810,439))
    axis=newnode(t,'ShaderNodeVectorMath',(-610,442));axis.operation='DOT_PRODUCT'
    axis.inputs[1].default_value=(8.92,0.,1.77)
    t.links.new(tc.outputs['Object'],axis.inputs[0])
    uv=newnode(t,'ShaderNodeMath',(-414,391));uv.operation='ADD'
    uv.inputs[1].default_value=.491
    t.links.new(axis.outputs[1],uv.inputs[0])
    strip=newnode(t,'ShaderNodeValToRGB',(-252,444));c=strip.color_ramp
    for j,(stop,shade) in enumerate([(.0,'6c7642'),(.178,'dae18b'),(.52,'fafc91'),(.624,'fbffc2'),
                 (.641,'ffffff'),(.657,'dfe481'),(.691,'b0c56e'),(.696,'ffffff'),(.712,'e8f49d'),
                 (.721,'ffffff'),(.725,'bacd79'),(.797,'e6ffab'),(1.,'637042')]):
        p=c.elements[j] if j<2 else c.elements.new(stop);p.position=stop;p.color=color(shade)
    t.links.new(uv.outputs[0],strip.inputs[0]);t.links.new(strip.outputs[0],lamp.inputs['Emission Color'])
    t.links.new(strip.outputs[0],lamp.inputs['Base Color'])
    screen.location=(0,0,0)
    def reflect(section,xmid,width):
        pts=[]
        for j in range(8):
            for k in range(53):
                u=2*k/52.-1.
                x=xmid+u*width
                upper=.0191+.00048*cos(133*x)-.0017*u-.0019*abs(u)**6
                lower=max(upper-section+.0016*(u**6)+.0014*sin(68*x+.22)+.0009*u+.0147*max(-u,0.)**3,
                              -.0213+.0152*exp(-(x/.01236)**2)+.0036*(x/.059)**4)
                z=upper+(lower-upper)*(j/7)
                y=-.0256+.014*(x/.071)**2+.002*(z/.026)**2
                pts.append((x,y,z))
        return pts
    for f,row in enumerate(data['measurements'],1):
        q=data['keys'][f-1]
        age=timeat(f)
        flash=ease(f,37,46)*ease(f,118,111)
        lean=ease(f,51,72)*ease(f,102,94)
        band=ease(f,36,44)*ease(f,119,111)
        mask=band*ease(row[9],355,1127)
        height=sat((row[9]-381)/2854)
        # The map is easiest to read before the first dip and after the last.
        put(o,f,(-.0021*cos(age*1.637),-.0238,-.0034*mask+.001*cos(age*2.417)),rot=(0,-2.861*lean,0))
        socket(map_glint,'Alpha',.65-.553*mask)
        key(map_glint.inputs['Alpha'],f,'default_value')
        socket(map_glint,'Emission Strength',3.091-1.61*mask)
        key(map_glint.inputs['Emission Strength'],f,'default_value')
        offset=.0023*cos(2.3*age)+.0083*lean
        uv.inputs[1].default_value=.432+.047*sin(2.417*age)+.034*lean;key(uv.inputs[1],f,'default_value')
        # The clipped lower edge follows the bridge of the nose.
        points=reflect(.0075+.024*height,offset,.0467-.0121*lean)
        k=skey(inner,'Display %03d'%f,points)
        for where,v in ((f-1,0.),(f,1.),(f+1,0.)):
            k.value=v;key(k,where,'value')
        socket(lamp,'Alpha',mask*(.428+.192*height))
        key(lamp.inputs['Alpha'],f,'default_value')
        socket(lamp,'Emission Strength',mask*(1.734+1.79*height))
        key(lamp.inputs['Emission Strength'],f,'default_value')

def pose(a,cuffs,cam,cap,patient,refl,smile,origin):
    data=jget(SOURCE/'switch.json')
    a.face.scale=data['mag']
    tailored(a)
    glints(refl,data)
    from opera_glove import Rubber
    gauntlet=Rubber(a,cuffs)
    bounce=point('Back-glow on finger pads',origin+V((.003,-.556,1.07))*a.scale,'efffa5',.7,.031)
    finger=[
        (1,(-75,687)),(45,(-76,689)),(54,(-61,665)),(57,(-29,647)),
        (60,(22,624)),(64,(113,615)),(68,(187,626)),(72,(225,655)),(77,(244,681)),
        (81,(249,694)),(83,(249,712)),(85,(249,719)),(97,(249,724)),
        (99,(238,710)),(102,(216,669)),(104,(201,648)),(109,(164,646)),
        (113,(148,646)),(120,(138,647))]
    for f in range(1,121):
        t=timeat(f)
        m=data['keys'][f-1];cx,cy,cz,pitch,lens=data['camera'][f-1]
        hip=V(m[:3]);torso=Q(m[3:6]);head=torso.inverted()@Q(m[6:9])
        bow=ease(f,34,55)*ease(f,120,96)
        reach_phase=ease(f,50,78)*ease(f,125,103)
        press=ease(f,83,87)*ease(f,98,94)
        put(cap,f,(.061,-.042,.018-.008*press))
        def at(y,u,v):
            b=(360.-v)/lens
            dep=(y-cy)/(cos(pitch)+b*sin(pitch))
            return V((cx+(u-202.5)*dep/lens,y,cz+dep*(b*cos(pitch)-sin(pitch))))
        k=1.143
        p=V(path(f,(1,(-.28,-.337,1.154)),(54,(-.287,-.328,1.163)),
            (63,(-.203,-.429,1.163)),(77,(-.052,-.469,1.16)),(86,(-.057,-.459,1.137)),
            (94,(-.057,-.459,1.137)),(103,(-.067,-.468,1.172)),(120,(-.149,-.445,1.176))))
        rot=spin(f,(1,(19,3,-17)),(50,(19,-3,-17)),(54,(22,-5,-13)),(66,(9,-6,28)),(76,(15.44,5.71,34.2)),
                 (83,(25.6,9.72,33.4)),(97,(25.6,9.72,33.4)),(105,(18,1,29)),(120,(19,-2,32)))
        index=path(f,(1,.28),(54,.493),(68,.306),(79,.187),(96,.189),(102,.241),(116,.301))
        bend=index*.83
        v=V((.029,-.078,.001));q=Q()
        for i,rho in enumerate((.465,.286,.249)):
            q=q@Q(([74,100,62][i]*bend,0,(3+14*.073)*(1-bend*.81) if i==0 else 0))
            v+=q@V((0,-.075*rho,0))
        delta=rot@(v*k)
        centre=V((.061,-.571,1.051+.0065*k+.001036-.008*press))
        u,w=path(f,*finger)
        tip=at(p.y+delta.y,u,w-6.63)
        tip.z=max(1.068,tip.z)
        p=V(mix(tip,centre,ease(f,82,84)*ease(f,101,97)))-delta
        p.z+=.012*ease(f,96.6,98.79)*ease(f,102.41,99.4)
        ext=ease(f,52,71)*(1-.536*ease(f,106,120))
        arms={-1:(p,rot,[index,.819,.836,.848,.653],.073,(-.886,-.14,-1.447+.912*ext)),
              1:(at(-.313,468+2*reach_phase,544),Q((13,-3,3)),.604,.181,(.862,-.372,-1.082))}
        # Guide both elbows around the deck before fitting the shoulder joint
        # into the jacket. The visible sleeve shortens as the cloth folds.
        a.shoulders={}
        for side in [-1,1]:
            target=arms[side]
            pole=target[4]
            steer=hip+torso@V((side*.161,.061 if side<0 else .041,.454))
            elbow=reach(steer,target[0],pole,.263,.232)[0]
            # There is more of the sleeve in frame during the reach. The lower
            # edge of his forearm rolls over the edge of the deck.
            target_elbow=at(-.156,12.7+5.32*ext if side==-1 else 396.,553.+22.36*ext)
            elbow=elbow.lerp(target_elbow,(.932-.266*ext if side==-1 else .957))
            shoulder=hip+torso@V((side*.161,.013,.445))
            a.shoulders[side]=shoulder
            arms[side]=(*target,elbow)
        a.pose(f,origin,hip=hip,torso=torso,head=head,neck=m[9:12],arms=arms,blink=max(blinkat(t,1.984,3.951),.826*bow),
               jaw=.075+.03*sin(2*t)-.041*bow,look=(1.148-3.84*reach_phase,-1.634-16.4*bow),brow=.233+.174*bow,closed=.107+.124*bow)
        set_cuffs(a,cuffs,f)
        gauntlet.bake(f)
        smile.value=.739+.101*cos(t*1.223+.635)-.082*bow;key(smile,f,'value')
        bounce.data.energy=.017+.649*reach_phase;key(bounce.data,f,'energy')
        patient.data.energy=.727+1.32*press;key(patient.data,f,'energy')
        pos=origin+V((cx,cy,cz))*a.scale
        shoot(cam,f,pos,pos+V((0,cos(pitch),-sin(pitch))),degrees(2*atan(360/lens)),a.wp())
    mark('Looks down',1.43);mark('Panel reflection',1.875)
    mark('Index enters',2.34);mark('Contact',83/24);mark('Release',97/24);mark('Looks up',4.649)
