"""C19 | The newsroom. The right hand rests on the left, then they lift together."""
from arcade import *
from portrait import UP,DOWN

def lip_shapes(a):
    r=a.head.rig;o=r['o']
    basis=np.asarray([tuple(q.co) for q in o.data.shape_keys.key_blocks[0].data])
    x0,y0,z0=(basis[13]+basis[14])*.5
    inner=UP+DOWN[-2:0:-1]
    jaw=r['jaw']
    pursed=basis.copy()
    raised=basis.copy()
    for i,(x,y,z) in enumerate(basis):
        if y>-.038:continue
        dx=x-x0;dz=z-z0
        region=exp(-(dx/.033)**4-(dz/.021)**2)
        pursed[i,0]-=.367*dx*region
        pursed[i,1]-=.0068*region
        corner=exp(-((abs(dx)-.023)/.014)**2-(dz/.012)**2)
        raised[i,2]+=.00573*corner
        raised[i,0]+=.14*dx*corner
        step=V(jaw.data[i].co)-V(basis[i])
        if dz<-.014:step.z*=.516
        else:step.z*=1.413
        if i in DOWN[1:-1]:step.z-=.00172*exp(-(dx/.017)**2)
        jaw.data[i].co=V(basis[i])+step
    for i,j in enumerate(inner):
        k=-2*len(inner)+i
        jaw.data[k].co=V(jaw.data[j].co)+V(basis[k])-V(basis[j])
    return skey(o,'Pursed lips',pursed),skey(o,'Lip corners',raised)
def forearm(shoulder,wrist,s,S,elevation,lift):
    # The body nods around the fixed hands. Anchor the cuff height, then
    # distribute the few millimetres of necessary give at the clavicle.
    x=(-.551 if s<0 else -.205)+s*.004*lift
    dy=sqrt((.255*S)**2-(wrist.x-x)**2-(wrist.z-elevation)**2)
    elbow=V((x,wrist.y+dy,elevation))
    return elbow,elbow+unit(shoulder-elbow)*(.285*S)
def hands():
    start=[
       ((-.429,-.568,.893),(.985,-.495,.142),(-.065,-.39,.941),(.131,.151,.167,.191,.128)),
       ((-.267,-.546,.884),(-1.,-.394,-.026),(.03,-.173,.98),(.146,.157,.168,.197,.103))]
    result=[[V(p),fingers_along(target,back),bend] for p,target,back,bend in start]
    result[0][1]=Q((18.17,0,0))@result[0][1]
    result[0][0].z-=.000438
    return result
def present(a,cam):
    a.face.scale=(.991,1.016,1.043);a.width=.93
    a.torso.scale=(.983,1.013,1.)
    for s in [-1,1]:
        a.hands[s].root.scale=(.817,.836,.828)
        tween=a.rig.objects['arm',s]
        for v in tween.data.vertices:
            # Ease and gather the jacket over the bent elbow.
            u=atan2(v.co.x,v.co.y);z=v.co.z
            rad=1.+.031*cos(5*u+z*78)+.016*sin(9*u+z*157)
            rad+=.046*exp(-((z-.27)/.058)**2)*sin(189*z+3*u)
            rad*=1.-.157*ease(z,.319,.504)-.104*ease(z,.159,.024)
            v.co.x*=rad;v.co.y*=rad
        cloth=texcloth('Studio • lapel','293760',.611,74)
        pts=[]
        outer=[(.056,-.069,.536,.011),(.054,-.082,.534,.029),(.052,-.116,.513,.037),
               (.054,-.134,.487,.048),(.054,-.151,.465,.059),(.053,-.153,.461,.061),
               (.052,-.157,.455,.042),(.052,-.159,.452,.041),(.052,-.161,.449,.067),
               (.052,-.162,.444,.066),(.051,-.165,.43,.064),(.046,-.174,.382,.062),
               (.033,-.178,.327,.054),(.027,-.174,.302,.046),(.021,-.171,.265,.039),
               (.013,-.158,.226,.027),(.007,-.151,.154,.02)]
        for x,y,z,w in outer:
            for f in np.linspace(0,1,9):
                pts.append((s*(x+f*w),y+.021*f**1.754-.0054*sin(pi*f),z+.013*f))
        flap=mesh('Lapel detail',pts,grid(9,len(outer)),cloth,a.body,smooth=True)
        thick(flap,.0029);subdiv(flap,1)
        line('Edge • raised roll',pts[::9],.00104,cloth,a.body,bz=False)
    script=jget(SOURCE/'bulletin.json')['keys']
    seat=V((-.383,-.033,0))
    axis=Q((0,0,3.02));S=a.scale
    focal=cam.data.lens*20
    pupil=[next(c for c in a.face.children if c.name.startswith('Gaze '+v)) for v in 'RL']
    offset=(pupil[0].location+pupil[1].location)*.5+V((0,-.0177,0))
    offset=V([b*k for b,k in zip(offset,a.face.scale)])
    head_anchor=V((0,-.025,.621))
    purse,smile=lip_shapes(a)
    base=hands()
    for f,(pitch,roll,yaw,u,v,gap,width,corner,blink,lift) in enumerate(script,1):
        t=timeat(f)
        speech=gap/3.36
        nod=ease(f,89,96)*ease(f,114,105)
        weight=ease(f,21,38)*ease(f,68,46)
        body=Q((4.3+1.134*nod+.574*weight,.41*sin(2.61*t)-.13,.354*cos(3.18*t)))
        orientation=Q((-4.141+pitch,.194+roll,3.442+yaw))
        head=(axis@body).inverted()@orientation
        hip=V((0.,.0028,.568+.0023*sin(t*4)))
        init=seat+axis@(hip*S)+axis@body@(head_anchor*S)+orientation@(offset*S)
        q=cam.rotation_quaternion
        depth=-(q.inverted()@(init-cam.location)).z
        target=cam.location+q@V(((u-202.5)*depth/focal,(360.-v)*depth/focal,-depth))
        neck=head_anchor+body.inverted()@axis.inverted()@(target-init)/S
        arms={};a.shoulders={}
        tip=V((-.344,-.57,.853))
        around=Q((-6.93*lift,.348*lift,-.63*lift))
        for j,s in enumerate([-1,1]):
            p,rot,grip=base[j]
            w=tip+around@(p-tip)+V((.0011,.0051,.0318))*lift+V((-.001,-.005,-.019662))
            sh=seat+axis@((hip+body@V((.175*s*a.width,0,.431)))*S)
            elbow,root=forearm(sh,w,s,S,.886+.002*j+.0016*lift,lift)
            a.shoulders[s]=axis.inverted()@(root-seat)/S
            arms[s]=(axis.inverted()@(w-seat)/S,axis.inverted()@around@rot,grip,.039,(s,.03,-1),axis.inverted()@(elbow-seat)/S)
        feet={s:((s*.113,-.351,.0793),(0,0,7*s),(.196*s,-1,.652)) for s in (-1,1)}
        jaw=sat((gap-.267)/4.269)
        closed=sat((.276-gap)/.294)
        a.pose(f,seat,axis,hip=hip,torso=body,neck=neck,head=head,feet=feet,arms=arms,
            blink=sat(.025+.931*blink),jaw=jaw,closed=closed,
            look=(1.343-.72*yaw,.474+.482*pitch-17.52*nod),brow=.141+.106*speech)
        purse.value=sat((12.718-width)/4.311);key(purse,f,'value')
        smile.value=sat(.194*(width-11.715)-.278*(corner+.32));key(smile,f,'value')
    a.report()
    mark('Bulletin',.249);mark('Eyes to script',94/24)
    mark('Look up',109/24);mark('Lift both hands',111/24)
    cam.data.dof.focus_distance=4.694
