"""C02 and 03. Forced perspective rooftop, in-camera fall and palm contacts."""
from roof import *
from movement import *
from launch import spline
from impact import Support

def street(position=(3.016,.0,2.46),pitch=22.15,factor=1.45):
    # The source changes point of view without changing the alignment of the houses.
    # Map the whole C01 street from its original camera basis into the new one.
    # All surfaces stay 3D and exhibit parallax as the lens dives.
    p1=V((8.735,-6.94,5.893))
    q1=(V((5.37,0,.319))-p1).to_track_quat('-Z','Y')
    q2=V((-cos(R(pitch)),0,-sin(R(pitch)))).to_track_quat('-Z','Y')
    origin=empty('Town • new optical axis',position)
    origin.rotation_mode='QUATERNION';origin.rotation_quaternion=q2
    ratio=tan(R(32.4))/tan(R(49.05))
    gate=empty('Field of view • compensation',(0,0,0),origin)
    gate.scale=(ratio*factor,ratio*factor,factor)
    child=empty('From the first rooftop',q1.inverted()@(-p1),gate)
    child.rotation_mode='QUATERNION';child.rotation_quaternion=q1.inverted()
    old=set(bpy.data.objects)
    with group('Beyond • matching condensers'):
        facade(0,0,9.2,8.4,0)
        roofing(0,0,9.2,8.4,0)
        for s in (-1,1):parapet((XEND,s*4.106),(EDGE,s*4.106),0,.221)
        parapet((EDGE-.083,-4.2),(EDGE-.083,4.2),0,.166)
        for x in [-1.236,-.019,1.204]:ac((x,3.68,0))
        facade(FAR+4.63,0,9.26,8.4,START,True)
        roofing(FAR+4.63,0,9.26,8.4,START,True)
        parapet((FAR,4.119),(FAR+9.26,4.119),START,.22)
        parapet((FAR+.074,-4.2),(FAR+.074,4.2),START,.164)
    town()
    for obj0 in set(bpy.data.objects)-old:
        if not obj0.parent:obj0.parent=child

def felt():
    m=masonry('Black EPDM • landing','343841',.81,grain=.854,scale=54,bump=.00321)
    t=m.node_tree
    bs=next(a for a in t.nodes if a.type=='BSDF_PRINCIPLED')
    tc=next(a for a in t.nodes if a.type=='TEX_COORD')
    tc=tc.outputs['Object']
    s=vectorop(t,'MULTIPLY',tc,(.667,2.78,1.0),(-1010,-511))
    grain=variation(t,s,2.176,6.83,.674,(-783,-594),.167)
    stains=ramp(t,grain,[(.245,'373b42'),(.48,'7d8791'),(.644,'988c76'),(.796,'797676')],(-528,-538))
    col=blend(t,bs.inputs['Base Color'].links[0].from_socket,stains,.351,(-297,514),'MULTIPLY')
    broad=variation(t,s,1.613,4.93,.662,(-768,-881),.288)
    scuffs=ramp(t,broad,[(.282,'14191d'),(.397,'526063'),(.511,'949e9e'),(.614,'8e8d82'),(.679,'433a2c')],(-495,-933))
    dust=variation(t,tc,61.632,4,.83,(-724,812),.346)
    dotted=ramp(t,dust,[(.368,'0b161d'),(.583,'435051'),(.682,'777566'),(.696,'fff4d6')],(-478,722))
    dirty=blend(t,col,scuffs,.793,(-154,-944),'MULTIPLY')
    cold=blend(t,dirty,dotted,.229,(-152,829),'ADD')
    t.links.new(cold,bs.inputs['Base Color'])
    socket(bs,'Specular IOR Level',.171)
    box('Felt • continuous deck',(.15,.31,-.071),(9.742,3.963,.142),m,bev=.005)
    b=Batch('Membrane • bonded seams')
    s=masonry('Felt seam','171819',.835,grain=.166,scale=86,bump=.0011)
    for x in (-3.814,-1.392,.954,3.322):
        for i in range(5):
            b.b((x-.27*(i%2),-1.32+i*.748,.00021),(.009,.756,.00083),s)
    for y in (-1.619,-.87,-.105,.678,1.45,2.197):
        b.b((.164,y,.00039),(9.55,.013,.00121),s)
        b.b((.164,y+.009,.00045),(9.55,.003,.00136),'232728')
    for y in (-1.669,2.281):
        b.b((.16,y,.046),(9.603,.082,.095),s)
        b.b((.16,y,.092),(9.622,.094,.017),'373942')
    b.b((-4.602,.297,.036),(.079,4.046,.094),s)
    b.b((-4.602,.297,.082),(.084,4.065,.016),'353744')
    b.done(.0031)
    tank=cistern((-4.087,1.303,0))
    tank.scale=(.428,.429,.474)
    tank.rotation_euler.z=R(101.736)
    for x in [-3.562,-2.979,-2.389]:
        o=ac((x,1.874,0),-3.61);o.scale=(.533,.836,.523)
    b=Batch('Patch repairs • asphalt')
    rng=random.Random(1982)
    for i in range(594):
        a=rng.uniform(-4.56,3.29);y=rng.uniform(-1.62,1.986)
        w=rng.uniform(.0074,.079)
        b.b((a,y,.000287),(.197*w,w*.613,.000341),rng.choice(['21242a','262a2d','292c33','303130']),(0,0,rng.randrange(-7,8)))
    b.done()
    # A very low angle room light catches the rims of the enamel covers.
    area('Condensers • reflected sky',(-2.11,1.036,1.867),(-3.104,1.884,.31),'faf5e8',22,.762)

def pov():
    n=Set.shot
    if n==2:
        Set.scene.render.use_motion_blur=True
        Set.scene.render.motion_blur_shutter=.347
    rows=jget(SOURCE/'pov.json')
    street()
    with group('Across • black membrane'):felt()
    evening()
    with group('Subjective • hands, shoes, edge'):
        base=empty('POV rig')
        coat,lining,jeans=fabric('nagi')
        rig=Skeleton(base,coat,jeans,False,True)
        hands={s:Hand(s,base,'mitt') for s in (-1,1)}
        feet={s:Shoe(s,base) for s in (-1,1)}
        c=camera((4,0,2),(0,0,0),64)
        if n==2:
            lip=empty('White ledge glides under frame')
            box('Concrete • launch',(0,0,-.092),(.786,3.566,.184),'bdc6d3',lip,bev=.009)
            for v in [-.615,-.572]:
                box('Flashing • join',(0,v,.001),(.786,.008,.0037),'393f48',lip)
        c.data.clip_start=.051
        if n==2:
            mark('Brace',1.78);mark('Hands take weight',2.14)
        else:
            mark('Curl fingers',1.11);mark('One knee',2.67);mark('Tall',4.73)
        zrot=Q((0,0,-90))
        dg=bpy.context.evaluated_depsgraph_get()
        dg.update()
        sole={s:Support(hands[s],feet[s],dg) for s in (-1,1)}
        step=4.041
        contact={s:V((.441,-s*.623,.032*step+.002)) for s in (-1,1)}
        for f in Set.frames(1):
            j=f-1+120*(n-2);t=j/24
            x,y,z,pit,yaw,fl,roll=rows[j]
            p=V((x,y,z))
            ang,a=R(pit),R(yaw)
            fwd=V((-cos(ang)*cos(a),cos(ang)*sin(a),-sin(ang)))
            shoot(c,f,p,p+fwd*6.2,degrees(2*atan(360/fl)),roll=roll)
            if n==2:
                # Visible bottom of the starting ledge as the foot leaves.
                seam=spline(t,[(0,657),(.613,675),(.867,720),(1.28,945),(1.93,2000)])[0]
                dist=(z-1.08)/tan(ang+atan((seam-360)/fl))
                put(lip,f,(x-dist+.393,0,1.08))
            lens=spline(t,[(0,1.782),(1.073,1.912),(1.727,2.029),(2.063,step),(10,step)])[0]
            put(base,f,p,zrot,lens)
            def view(u,d,h):return ax(0,pit)@V((u,-d,h))
            for s in (-1,1):
                shoulder=view(.238*s,-.081,-.327)
                # Visible wrists follow the screen-space wind-up until the palms take weight.
                u,d,h=spline(t,[(0,.166,.802,-.108),(.616,.167,.799,-.121),
                    (1.076,.196,.779,-.119),(1.389,.214,.689,-.064-.012*s),
                    (1.619,.239,.591,.006-.021*s),(1.772,.211,.637,.059+.006*s),
                    (1.942,.152,.732,-.097-.012*s),(2.134,.14,.761,-.185)])
                air=view(u*s,d,h)
                grip=spline(t,[(0,.357),(.88,.368),(1.345,.429),(1.739,.332),(2.051,.021),(5.61,.015),(6.48,.241),(7.27,.172),(7.83,.024),(10,.052)])[0]
                q=spin(t,(0,(-3,16*s,-6*s)),(1.06,(-5,17*s,-3*s)),(1.488,(-19,17*s,-3*s)),(1.79,(-23,14*s,-8*s)),
                       (2.072,(8.762,0,3*s)),(5.768,(8.762,0,3*s)),(6.608,(6.826,0,3*s)),(7.136,(6.936,0,3*s)),
                       (7.779,(8.909,0,3*s)),(8.953,(11.271,6*s,3*s)),(9.998,(17.5,12*s,1*s)))
                airtime=ease(t,1.9,2.065)*(1-ease(t,8.08,8.587))
                curl=ease(t,5.746,6.484)*(1-ease(t,7.414,7.796))
                hands[s].flex(f,grip,.315 if t<2 else .487)
                height=sole[s].fingers(f,q,airtime,curl)
                planted=zrot.inverted()@(contact[s]-p)/lens
                planted.z=-p.z/lens+height+.000389
                target=V(mix(air,planted,ease(t,1.902,2.062)))
                if t>7.905:
                    u,d,h=spline(t,[(7.905,.159,.701,-.328),(8.298,.141,.646,-.342),
                        (8.957,.137,.607,-.367),(9.443,.128,.614,-.435),(10,.13,.595,-.457)])
                    target=V(mix(planted,view(u*s,d,h),ease(t,7.905,8.618)))
                target.z=max(target.z,planted.z)
                mid=V(mix(shoulder,target,.44))+V((.031*s,.018,-.009))
                rig.pose(f,'arm',s,shoulder,target,(s,1,-1),pin=mid)
                put(hands[s].root,f,target,q)
                root=view(.079*s,-.071,-.457)
                u,d,h=spline(t,[(0,.046,1.036,-.314-.034*s),(.719,.046,1.017,-.313-.032*s),
                    (1.126,.057,.943,-.351-.016*s),(1.489,.063,.861,-.36),(1.739,.078,.781,-.34),
                    (1.915,.104,.673,-.314),(2.108,.14,.456,-.398),(2.37,.133,.13,-.529),
                    (6.976,.121,-.06,-.71),(10,.155,-.117,-.632)])
                foot=view(u*s,d,h)
                angles2=(path(t,(0,-42),(.76,-42),(1.394,-31),(1.94,-39),(2.493,0)),0,3*s)
                sc=.873
                ground=-z/lens+sc*sole[s].foot_elevation(angles2)+.000625
                foot.z=max(foot.z,ground)
                if t>2.06:
                    v=zrot.inverted()@(V((3.944,-.35*s,0))-p)/lens
                    foot=foot.lerp(V((v.x,v.y,ground)),ease(t,2.06,2.818))
                u,d,h=spline(t,[(0,.082,.469,-.291),(.728,.082,.466,-.266),
                    (1.34,.085,.431,-.189),(1.713,.109,.412,-.182),(1.912,.119,.261,-.226),
                    (2.106,.133,.163,-.471),(6.937,.129,.172,-.479),
                    (7.689,.027,.358,-.249+.036*s),(8.25,.032,.369,-.249+.032*s),
                    (9.161,.112,.108,-.41),(10,.11,.011,-.512)])
                knee=view(u*s if t<7 or s<0 else u*s-.019*ease(t,7,7.62),d,h)
                knee.z=max(knee.z,-z/lens+.085)
                rig.pose(f,'leg',s,root,foot,(0,-1,0),pin=knee)
                put(feet[s].root,f,foot,angles2,sc)
    return Set.scene
