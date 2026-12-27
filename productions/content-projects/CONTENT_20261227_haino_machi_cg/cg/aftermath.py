"""The last six shots. The penultimate beat follows the scientist's final words."""
from response import *
from gate import exit_gate
from parting import set_dressing,work_lights,map_contact,pursed,speech_shape,straps

def aftermath(n):
    if n==31:on_floor()
    elif n==32:shock()
    elif n==33:farewell(False)
    elif n==34:farewell(True)
    elif n==35:memory()
    elif n==36:exit_gate()


def farewell(close=False):
    with group('Water treatment plant'):
        r=Piping();sky('364d5a',.159)
        gallery(r,late=True)
        clutter(r,late=True)
        set_dressing(r)
        area('From above the panel',(-1.714,.682,1.994),(-1.994,-.291,.533),'b6e2f2',23.891,.901)
        area('Cool side',(-1.229,-1.67,1.327),(-2.161,-.12,.65),'96b6ca',14.617,.87)
        area('Edge',(-2.164,-.811,1.147),(-1.871,-.011,.752),'bcf6bd',4.72,.524)
        area('Catchlight',(-1.364,-.946,.95),(-2.051,-.127,.787),'f3e4c3',2.52,.217)
        if not close:
            area('Rim on Nagi',(-1.448,-.926,1.61),(-1.963,-1.822,1.03),'79b5cd',26.357,.431)
            area('Nagi shoulder',(-.917,-2.711,1.48),(-1.955,-1.961,.684),'7ca6b5',9.724,.681)
            area('Distant chamber',(-.551,.043,1.724),(-.496,4.213,2.013),'73abbd',148,.791)
            area('Near shoulder',(-1.351,-1.624,1.597),(-1.859,-1.918,.722),'a8d7e6',21.28,.526)
            point('Between canisters',(-.632,.392,.55),'cce568',10.684,.269)
        aerial('54747e',3.143,11.471,.527)
    with group('The scientist • last words'):
        a=Actor('doctor',wind=.093)
        dermis(a)
        smile=villain_smile(a);smile.slider_min=-1
        rounded=pursed(a)
        cuffs=latex_cuffs(a)
        hanging_coat(a,.096,front=.037)
        work_lights(a);map_contact(a)
        seat=jget(SRC/'droop.json')
        position=(-2.001,-.027,0)
        feet={-1:((-.189,-.789,.07457),(-77.885,-12.51,-16.34),(-.171,.043,1)),
              1:((.321,-.718,.071),(-81.35,5.4,20.49),(.326,-.019,1))}
        if not close:
            with group('Nagi • listens with the barrel lowered'):
                b=Actor(mask=True,wind=.19)
                b.face.scale=(1.049,1.021,1.038)
                b.head.mask.location.z-=.0039
                straps(b)
                hood_laces(b,-21)
                prop=rifle(b.root)
        cam=camera((-.563,-2.441,1.011),(-1.958,-.126,.392),26.16,fstop=6.1 if close else 4.794)
        for f in Set.frames(1):
            t=timeat(f);T=t+4 if close else t
            u=syllable(Set.shot,f)
            speak,pout=speech_shape(f,u,rounded)
            stop=ease(T,7.546,8.164);drop=ease(T,7.798,8.699)
            alive=1-drop
            breath=(.5+.5*sin(3.46*T))*alive
            hip=(.0,.0,.1052)
            torso=(-19.46+.64*breath-.55*stop,-.73+1.193*breath-4.146*drop,1.136-2.257*drop+.314*u)
            nod=path(T,(0,3.466),(.694,1.483),(1.896,-1.334),(3.23,3.273),(3.913,2.354),
             (5.31,1.241),(6.077,-2.614),(6.884,-2.143),(7.763,-5.136),(8.644,39.164),(8.841,36.316),(9,36.841))
            turn=path(T,(0,-26),(1.369,-23.22),(2.861,-25.781),(4,-22.934),
                      (5.143,-23.71),(7.654,-24.911),(8.791,-9.768))
            head=(nod+1.03*u+1.017*breath,-7.716+1.821*breath-6.576*drop,turn-.968*breath-13.214*alive-5.162*drop)
            eyes=max(blinkat(T,.877,2.45,4.73,6.247),.08*breath+.201*ease(T,3.94,5.437),ease(T,7.21,7.783))
            arms={-1:((-.271,-.127,.04462),fingers_along((.271,-1,-.152),(-.086,-.119,1)),.074,-.011,(-.542,.218,-.318)),
                  1:(V(seat[:3])*.001,seat[3:6],seat[6:11],seat[11],(.517,.285,-.762))}
            a.pose(f,position,(0,0,78.73),hip=hip,torso=torso,head=head,arms=arms,feet=feet,
                    neck=(0,-.082-.019*drop,.628+.006*drop),blink=eyes,jaw=.941*speak+.008*stop,closed=sat(.993-1.191*speak+.031*drop),
                    look=(-5.723+1.352*sin(T*2.523),1.121+.99*breath-4.687*stop),brow=.297-.242*stop)
            set_cuffs(a,cuffs,f)
            smile.value=(-.603+.324*ease(T,.728,1.418)+.09*sin(3.218*T)+.518*ease(T,4.071,6.737)+.15*stop)*alive-.231*drop-.47*pout
            key(smile,f,'value')
            if close:
                cp=V((-.112,-2.556,1.449))+sway(t,.052)
                tar=V((-1.952,.017,.495))
                shoot(cam,f,cp,tar,25.095,a.wp(),.371)
            else:
                kneel_listen(b,f,t,prop)
                cp=V((-1.234,-3.124,.866))+sway(t,.056)
                tar=V((-1.975,-.155,.692))
                shoot(cam,f,cp,tar,67.7,a.wp(),-.216)
        a.report()
        if not close:b.report()
        mark('Voice',.298 if close else .198)
        if close:mark('Eyelids',3.479);mark('Head falls',4.176)
        else:mark('She leans in',1.243)
    Set.scene.view_settings.exposure=-1.398

def kneel_listen(b,f,t,prop):
    w=ease(t,.357,1.873)-.148*ease(t,2.713,3.64)
    h=V((-.01,.087-.032*w,.455+.013*w+.004*sin(t*3.13)))
    torso=Q((21.286+3.319*w-.811*cos(3.14*t),-.713,7.946+4.061*w))
    p=V((-.056,-.154-.031*w,.533-.021*w))
    q=prop_rot(67.311-1.552*w,-3.781,9.34+.322*w)
    p.z=prop_floor(q)+.003
    put(prop,f,p,q)
    feet={-1:((-.066,.293,.104),(18,121,182),(-.3,-1,-.314),(-.219,-.163,.064)),
          1:((.156,-.248,.082),(0,0,13),(.317,-1,.15),(.213,-.302,.437))}
    b.pose(f,(-1.954,-1.917,0),(0,0,142.38),hip=h,torso=torso,feet=feet,
          arms=on_prop(p,q),head=(-1.816-4.116*w+1.634*sin(2.87*t),3.218,-18.184+2*w),
          look=(3.71,-.37),blink=blinkat(t,2.776),brow=.634)


def backdrop(r):
    sky('5d8b94',.108)
    switch_bank(r,(.071,.976,.0),yaw=0,count=3,desk=False)
    b=Batch('Meter bank')
    b.b((.186,2.187,1.62),(5.779,.287,3.68),r.wall)
    b.pipe((.981,1.152,0),(.981,1.152,2.886),.451,r.ring,48)
    r.flange(b,(.981,1.152,1.678),(0,0,1),.451)
    b.pipe((.617,.763,.317),(.617,.763,2.585),.032,r.paint,32)
    m=mat('Chemical glimmer','d3db65',.301,.038,glow=1.241,grain=1.881,scale=9.143,bump=.0016)
    b.pipe((.623,.721,.467),(.623,.721,1.681),.131,m,64)
    for z in (.648,.693,1.662,1.697):
        b.pipe((.623,.721,z-.016),(.623,.721,z+.016),.145,r.dark,48)
    for j in range(7):
        b.pipe((.636,.784,1.541-j*.071),(.648,.718,1.537-j*.071),.006,r.nickel,8)
    for z in (1.204,1.387,1.556):
        b.pipe((.139,.715,z),(.139,.691,z),.013,r.lamp,16)
    b.done()
    area('Behind Nagi',(-.063,.119,1.813),(.279,1.076,1.354),'59a9d6',8.951,.596)
    area('Cloudy window',(-.314,-.418,1.902),(0,-.102,1.539),'aac1c9',2.085,.453)
    area('Tube',(.374,-.355,1.721),(.0,-.128,1.457),'afcbd3',2.211,.349)
    area('Green bounce',(.057,-.402,1.256),(0,-.117,1.514),'cbe176',.199,.243)
    area('Eyes',(-.141,-.682,1.523),(.017,-.141,1.551),'dddca2',.416,.157)
    area('Rim',(.295,.155,1.689),(.001,-.096,1.445),'75c0cb',3.813,.122)
    area('Above',(.021,-.081,2.04),(.022,-.091,1.567),'93cbe2',2.127,.442)

def memory():
    from mobile import Mobile,grief
    with group('Switch room'):
        backdrop(Piping())
    with group('Nagi • closes her eyes'):
        a=Actor(mask=True,wind=.144)
        a.face.scale=(1.121,1.115,1.084)
        a.head.mask.location.z-=.0043
        a.head.mask.location.y-=.0027
        from skirmish import sleeve_seams
        area('Hood side',(-.497,-.304,1.313),(-.108,-.094,1.23),'a1c4de',3.47,.513)
        for side in (-1,1):a.hands[side].root.scale=(.925,.918,.946)
        area('From the gallery',(-.025,-.579,1.112),(.031,-.127,1.187),'a8cfde',1.011,.431)
        area('Weak green wall reflection',(-.391,-.671,1.609),(.037,-.114,1.496),'99c993',.816,.377)
        phone=Mobile(a,lit=False)
        dermis(a);sleeve_seams(a);detail=eye_details(a)
        from echo import gathered,clipped,brow_mark,tears,skin,brow_lashes
        from anatomy import turnover_state
        cuffs=gathered(a);clipped(a);detail+=brow_mark(a);brow_lashes(a)
        k=grief(a)
        tears(a)
        cam=camera((-.714,-1.612,1.541),(.0,-.094,1.442),16.83,fstop=10.72)
        for f in Set.frames(1):
            t=timeat(f)
            hold=path(t,(0,.27),(.701,.603),(1.421,1),(2.211,.416),(3.371,.16),(5,.33))
            upright=ease(t,1.614,3.255)
            q=spin(t,(0,(18.672,10.642,2.914)),(.887,(18.314,9.289,3.129)),
                  (1.517,(17.114,11.464,5.813)),(1.932,(20.653,-4.93,11.752)),
                  (2.33,(22.154,-22.829,7.847)),(2.631,(16.07,-48.166,5.116)),(2.873,(9.776,-65.68,2.331)),
                  (3.212,(4.876,-59.346,-8.515)),(4.173,(15.311,-28.298,-13.364)))
            p=V(path(t,(0,(-.006,-.397,1.312)),(1.341,(-.008,-.397,1.308)),
                 (1.89,(-.008,-.382,1.3)),(2.32,(-.035,-.349,1.293)),
                 (2.634,(-.069,-.321,1.28)),(2.863,(-.082,-.308,1.27)),(3.149,(-.037,-.277,1.249)),
                 (3.414,(-.012,-.268,1.173)),
                 (3.941,(-.037,-.223,.876)),(4.349,(-.054,-.216,.857))))
            p+=V((.001*hold*cos(24*t),.0018*sin(4.017*t),.002*sin(2.917*t)+.00043*hold*sin(33.124*t)))
            phone.pose(f,p,q,.008)
            arms={}
            for s in (-1,1):
                row=turnover_state(s,f)
                grip=Quaternion(row[3:7]).normalized()
                if grip.w<0:grip.negate()
                palm=V(row[:3]);palm.y+=.000143*ease(t,2.447,2.747) if s<0 else 0
                hand=(p+q@palm,q@grip,row[7:11]+[.55],row[11],(s*.792,.036,-.949))
                if s>0:
                    r=ease(t,3.116,3.846)
                    target=(V((.208+.037*r,-.272+.197*r,.971-.173*r)),Q((79,-8,69)),
                                [.246,.291,.313,.357,.331],.183,(.727,.154,-.851))
                    hand=blend_limb(hand,target,r)
                    away=.049*ease(t,3.076,3.38)*(1-ease(t,3.383,3.846))
                    hand=(V(hand[0])+q@V((0,0,-away)),*hand[1:])
                arms[s]=hand
            shiver=sin(2.913*t+.476)+.153*hold*cos(12.416*t)
            blink=path(t,(0,.289),(.613,.269),(.872,.316),(1.025,.991),
                       (1.208,1),(1.744,1),(1.891,.782),(2.164,.123),(2.847,.084),(3.283,.079),(4.997,.088))
            pitch=path(t,(0,8.239),(.886,8.946),(1.361,8.584),(1.837,7.117),
                      (2.394,2.136),(3.071,-1.246),(3.891,-1.617),(5,-1.139))
            focus=path(t,(0,-12.47),(.819,-14.331),(1.334,-11.12),(1.814,-8.1),
                      (2.136,-2.131),(2.64,-.279),(3.4,.727),(5,.611))
            frown=.417+.184*hold+.257*upright
            k.value=.373*hold*(1-.539*upright);key(k,f,'value')
            for part in detail:part.value=frown;key(part,f,'value')
            a.pose(f,hip=(.00281*cos(1.189*t),0,.866+.0027*shiver),arms=arms,
                    torso=(4.116-2.674*upright+.341*shiver,1.212-.776*upright,-3.884+.659*sin(t*1.724)),
                    head=(pitch+.423*shiver,-1.216-.611*sin(2.31*t),4.239+5.393*upright),
                    neck=(.0,-.038,.608+.00147*hold+.003*upright),
                    blink=blink,brow=frown,closed=.99,look=(-5.165+8.731*upright+.656*cos(t*2.11),focus))
            for s,cuff in cuffs.items():
                wrist,grip=arms[s][:2]
                direction=unit(wrist-a.elbows[s])
                q0=Q(grip)
                normal=q0@V((0,-1,0))
                spin0=normal.rotation_difference(direction)@q0
                put(cuff,f,wrist-direction*.00062,spin0,sc=(1.007,1.22,1.018))
            w=ease(t,-.218,5.112)
            pos=V(mix((-.674,-1.61,1.521),(-.541,-1.444,1.541),w))+sway(t,.027)
            tar=(-.005-.0102*upright+.0017*sin(1.971*t),-.129+.026*upright,1.429+.0181*w+.0004*upright)
            shoot(cam,f,pos,tar,17.314-.928*w,a.wp((-.012,-.087,.043)),-.123)
        a.report()
        skin(a)
    mark('Eyes closed',1.023);mark('Looks up',2.012);mark('Phone turns',2.641);mark('Steady',3.67)
    Set.scene.view_settings.exposure=-.776
