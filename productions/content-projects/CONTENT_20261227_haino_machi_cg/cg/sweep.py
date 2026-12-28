"""C23. Nagi tries to lower her profile before the beam reaches the roof."""
from report import street_level,rain_film,tank_cylinder
from streets import *
from transport import *
from footpath import Steps
from fog_material import advection
from launch import spline

def detainees(z,plan):
    for i,data in enumerate(plan['actors']):
        duty=i>=7
        if duty:
            a=Walker(25+i-7,'guard','m',camo(),data['scale'],uniform=True)
            for s in (-1,1):a.rig.objects['leg',s].material_slots[0].material=camo()
        else:
            m=texcloth('Pullover '+str(i),['a57559','abaea6','dfdeda','3b3441','d3ccbb','424953','b0adb0'][i])
            a=Walker(602+i,gender='f' if i in (0,4) else 'm',coat=m,scale=data['scale'])
            if i in (0,2,4):
                for s in (-1,1):
                    for o in a.shoes[s].root.children:
                        o.material_slots[0].material=asmat('dbd9c5')
            a.torso.scale=(1.056,1.086,1.)
            if i in (0,4):
                for s in (-1,1):
                    line('Wet hair',[(s*.052,-.028,.102),(s*.089,-.051,.059),(s*.105,.005,-.002),(s*.076,-.028,-.103)],.028,'282025',a.face,radii=[1,1,.84,.18])
        a.root.name='Detail • '+str(i)
        step=Steps(a,data['marks'],.485+.027*cos(i*4.52),(.24+i*.391)%1)
        for f in Set.frames(1):
            t=timeat(f);w=cos(t*2.53+i*1.498)
            xy,ph=step.sample(f)
            az=[-1,3,10,9,3,2,-5,19,-29,-8,-3][i]+.85*w
            g=gait(ph,stride=.529,energy=.48,lean=5.146 if not duty else 3.413)
            step.plant(xy,az,g['feet'])
            pose=dict(f=f,pos=(*xy,z+.00042),rot=(0,0,az))
            if duty:
                g['arms']=None
                a.pose(**pose,head=(-3,3*w,9*w+[6,-18,17,-16][i-7]),
                    weapon=((-.041,-.346,1.132+.017*w),([37,49,54,41][i-7],-2,[21,7,8,6][i-7])),**g)
            else:
                tuck=i in (1,6)
                head=(-9-6*w if not tuck else 2+3*w,6*cos(2*t+i),12*w)
                for s in (-1,1):
                    if tuck:
                        q=g['hip']+g['torso']@(V((.0,-.019,.621))+Q(head)@V((s*(.096+.004*w),-.097,.098)))
                        g['arms'][s]=(q,fingers_along((-.267*s,.876,.468),(-s,.047,-.125)),
                            .194,.106,(s*.61,-.614,-.53))
                    else:
                        h=1.591+.034*w+s*.021+.071*(i==2 or i==5)+.011*cos(ph*2*pi)
                        g['arms'][s]=((s*(.247+.026*w),-.162-.051*sin(t*2.5+i),h),
                          fingers_along((s*.186,.074,1),(s*.136,1,.03)),.098,.318,(s*.561,.084,-1))
                a.pose(**pose,head=head,**g)
        a.report()


def night_watch():
    plan=jget(SOURCE/'search.json');z=plan['street']
    with group('On the wet roof'):
        wet=masonry('Tarred roof','1f2125',.246,.268,.877,16,.0096)
        kerb=masonry('Flashing','414447',.215,.162,.993,86,.0047)
        rain_film(wet,5.133);rain_film(kerb,18.951)
        box('Roof',(3.685,-2.547,-3.621),(7.79,13.716,7.243),wet)
        box('Kerb',(-.155,-.987,.148),(.158,9.293,.303),kerb,bev=.005)
        box('Cap',(-.159,-.987,.317),(.174,9.293,.041),kerb,bev=.005)
        for i in range(9):
            box('Joint',(1.349,-2.3+.761*i,.0015),(2.634,.006,.0036),'1c2020')
        cis=tank_cylinder((.747,1.014,.134));cis.scale=(.967,.98,.946)
        cyl('Base',(.747,1.014,.062),.418,.129,'373134',bev=.012)
        for ang in angles(8):box('Plinth',(.747+.447*sin(ang),1.014+.447*cos(ang),.086),(.085,.079,.164),'433730',bev=.005)
        for i in range(7):
            box('Kerb joint',(-.159,-2.076+i*.587,.338),(.171,.0024,.0011),'242324')
        tube('Far smokestack',(-.446,14.247,z),(-.446,14.247,.317),.057,'22292d')
        box('Reflector',(-.311,14.429,.036),(.264,.312,.338),'13181d',bev=.032)
        rng=random.Random(5158)
        sheen=masonry('Collected water','282c32',.126,.248,.623,14,.0031)
        b=Batch('Puddles')
        for a in range(8):
            x=rng.uniform(.263,1.287);y=rng.uniform(-1.543,.563);r=rng.uniform(.061,.196)
            v=[(x,y,.0033+1e-5*a)]
            for ang in angles(24):
                radius=r*(1+.23*sin(ang*4+a)+.147*cos(ang*6+a*2.7)+rng.uniform(-.17,.17))
                v.append((max(.077,x+radius*cos(ang)),y+1.054*radius*sin(ang),v[0][2]))
            b.geo(v,[(0,j,1+j%24) for j in range(1,25)],sheen)
        b.done()
        for idx in range(45):
            x=rng.uniform(-.229,-.083);y=rng.uniform(-2.051,1.806)
            ball('Raindrops',(x,y,.337),(.006,.013,.003),sheen,n=9,k=4)
    with group('Looking down'):
        street_level(z);detainees(z,plan)
    with group('Sweep'):
        beam=Beam()
        edge=light('SPOT','Rebound',(-2.296,-.026,1.28),(.413,.182,.311),'fdf5eb',12,.154,16.81)
        area('Crescent moon',(-1.04,2.616,4.274),(.34,.24,.6),'d3dce4',130,2.151)
        area('Reflected light',(1.944,-1.439,2.563),(.542,-.061,.332),'cddae1',95,2.317)
        area('Road bounce',(-7.699,15.017,z+6.143),(-7.255,17.233,z),'dde9e6',573,4.259)
        area('Long reflection',(.434,1.68,3.13),(-.037,-.024,.014),'d3e4f6',104,1.263)
        sky('92a4ab',.361)
    with group('Keep down'):
        a=Actor(wind=.271,hood=True)
        a.torso.scale=(1.096,1.184,1)
        a.hood.root.scale=(1.,.986,.978)
        a.face.scale=(.958,.927,.964)
        for s in (-1,1):
            line('Shoulder • overlock',[(s*.054,.064,.512),(s*.148,.081,.479),(s*.185,.07,.448),(s*.182,.071,.34)],.00272,'36383f',a.body)
        cam=camera((1.274,-4.09,2.796),(.038,0,1.06),30.28,fstop=17.27)
    mark('Flare crosses the lane',1.601);mark('Duck',2.017);mark('Roof lights up',4.219)
    glint=light('SPOT','On the parapet',(-.587,2.461,2.126),(-.151,-.882,.331),'e1f1ff',40,.083,19.881)
    glint2=light('SPOT','Wet coping',(-1.58,2.626,1.92),(-.183,.529,.321),'e5f5ff',40,.089,23.72)
    glint2.data.spot_blend=.594
    glint.data.spot_blend=.718
    road_light=light('SPOT','Reflected in the puddles',(-6.22,20.762,z+4.169),(-4.1,13.,z),'e4f6ff',1400,.096,10.258)
    road_light.data.spot_blend=.838
    knees=jget(SOURCE/'knees.json')
    fpos=V((.594,-.089,.00545));angle=-116.1;look=Q((0,0,angle))
    for f in Set.frames(1):
        t=timeat(f);duck=ease(f,45,71)
        solved=knees[f-1]
        hip=V(solved[:3])
        torso=Q(solved[3:6])
        head=Q((-11.14+9.521*duck,4.254,-4.78+4.971*sin(t*2)))
        cowl_q=Q((-9.4+5.369*duck,0,-4))
        hid=hip+torso@(V((0,-.019,.621))+head@V((.074,-.162,-.052)))
        feet={1:(V(solved[12:15]),(6.3*sin(pi*duck),1.41,-84.379-angle),None,solved[6:9]),
              -1:(V(solved[15:]),(68-4*duck,-1.41,-96.1-angle),None,solved[9:12])}
        arms={1:(V(mix(hid,(.136,-.281,.425),ease(f,45,61))),interp(fingers_along((-.276,.017,1),(.971,-.132,.206)),(116,0,89),duck),
                 .584,.092,(.514,.636,-.36)),
              -1:((-.134,-.421+.129*duck,.563-.167*duck),(63,0,-79),.38,.251,(-.339,.52,-1))}
        for side in (-1,1):
            h=hip+torso@V((side*.175,0,.431));p=V(arms[side][0])
            if (p-h).length>.538:arms[side]=(h+.531*(p-h).normalized(),*arms[side][1:])
        a.pose(f,fpos,look,hip=hip,torso=torso,head=head,arms=arms,feet=feet,hood=0)
        put(a.hood.root,f,rot=cowl_q)
        shoot(cam,f,plan['origin'],plan['target'],plan['fov'][f-1],(.289,1.041,.489))
        sx,sy=plan['shift'][f-1]
        cam.data.shift_x=-sx;cam.data.shift_y=sy
        key(cam.data,f,'shift_x','shift_y')
        x,y,h,width=plan['aim'][f-1];near=ease(f,73,106)
        beam.pose(f,plan['search'],(x,y,h),width,19305-18336*near)
        edge.data.energy=.26+1459*ease(f,111,121);key(edge.data,f,'energy')
        aim(edge,(.323,.311+.307*ease(f,105,119),1.075-.295*ease(f,110,120)));key(edge,f,'rotation_quaternion')
        glint.data.energy=1.+361*ease(f,80,99)*(1-.571*ease(f,111,121));key(glint.data,f,'energy')
        aim(glint,(-.362,1.053-1.826*ease(f,76,116),.323));key(glint,f,'rotation_quaternion')
        glint2.data.energy=1324*ease(f,85,105);key(glint2.data,f,'energy')
        aim(glint2,(-.162,1.321-.972*ease(f,87,119),.307));key(glint2,f,'rotation_quaternion')
        road_light.data.energy=1107*(1-ease(f,25,53));key(road_light.data,f,'energy')
        aim(road_light,(x,y,z+.046));key(road_light,f,'rotation_quaternion')
    a.report()
    Set.scene.cycles.volume_step_rate=1.361
    Set.scene.cycles.volume_max_steps=217
    aerial('909b99',6.76,64.32,.377)
    Set.scene.view_settings.exposure=-.037
