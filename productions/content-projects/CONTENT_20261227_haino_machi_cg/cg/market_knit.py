"""Fit the arcade sweater and tote against the swinging left wrist and the loaded shoulder."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *

def wrist_roll():
    # Axial rotation of the wrist. Keep the thumb web and the indigo
    # handle together by moving through the centre of her grip.
    v=np.load(DATA/'carry_13_a7.npz')
    rig=np.load(DATA/'swing_13_bag9.npz')['rig']
    old=np.linalg.inv(rig)@v['hand']
    new=old.copy()
    f=np.arange(1,121)
    reach=1.-cyc(f,38.,57.)*cyc(f,93.,76.)
    axis=np.array([0.,-.072,-.0256])
    for i,r in enumerate(reach):
        h=old[i,:3,:3]
        m=np.asarray(Quaternion((1.,0.,0.),R(55.*r)).to_matrix())
        a=np.asarray(Quaternion((0.,1.,0.),R(-28.*r)).to_matrix())
        sweep=np.asarray(Quaternion((0.,0.,1.),R(42.*(1.-r))).to_matrix())
        new[i,:3,:3]=sweep@a@h@m
        new[i,:3,3]+=(h-new[i,:3,:3])@axis
    # The grip slips towards the nape at the height of the lift and
    # leads the strap. The sleeve and the handle share this translation.
    pull=cyc(f,43.,61.)*cyc(f,91.,76.)
    new[:,:3,3]+=pull[:,None]*[.0437,.0565,-.0097]
    return old,new,rig

def drape(pos,darts,stem,loads):
    rise=cyc(np.arange(1,len(pos)+1),38.,58.)*cyc(np.arange(1,len(pos)+1),95.,79.)
    x,y,z=pos.transpose(2,0,1)
    lifted=cyc(-x,.055,.212)*cyc(z,.263,.454)
    z+=lifted*(.024*rise[:,None]-.006)
    # Add tension folds under the right strap and at the hem.
    phase=9.*np.sin(1.72+rise[:,None])-.95*np.cos(18.*z)
    h=.0052*np.sin(77.*z-37.2*x+.892*phase)
    h+=.0027*np.sin(93.*z+31.*x+2.7*np.sin(11*x+phase))
    h-=.0047*np.exp(-((z+.346*x-.02*rise[:,None]-.109)/.012)**2)
    y+=h*cyc(-y,.048,.111)*cyc(z,.203,.011)*cyc(z,-.066,-.021)*cyc(abs(x),.194,.122)*cyc(abs(x),.041,.119)
    x+=.0138*cyc(-x,.105,.189)*cyc(z,.102,.033)*cyc(z,-.085,-.029)*cyc(y,-.095,.021)
    y+=cyc(-y,.076,.13)*cyc(z,.325,.218)*cyc(z,.161,.211)*.0036
    # Ease the close-up pattern down across the upright chest. Allow
    # diagonal tension lines but avoid a sharp band across the ribcage.
    lateral=cyc(-y,.062,.125)*cyc(z,.199,.294)*cyc(z,.49,.384)*cyc(abs(x),.146,.109)
    line=-.126-.00346*np.sin(x*114.-z*17.8-.842*np.cos(z*49.))
    line+=.00413*np.sin(.958*phase+23.*x+52.*z)*cyc(z,.445,.251)
    y+=.89*lateral*(line-y)
    y+=cyc(-y,.061,.104)*cyc(abs(x),.157,.041)*cyc(z,.487,.381)*cyc(z,.228,.311)*.0049*np.sin(98.*x-14.01*z+2.14*np.cos(z*37.48))
    front=cyc(-y,.064,.128)*cyc(z,.191,.279)*cyc(z,.477,.372)*cyc(abs(x),.189,.143)
    y+=front*.494*(-.128-y+.00525*np.sin(x*63.+11.5*z+1.53*np.sin(z*23.7)))
    # Keep depth at the side of the shoulder. The original loose cut
    # bridges the break between the deltoid and the bound sleeve seam.
    x+=np.sign(x)*.0061*cyc(abs(x),.051,.119)*cyc(abs(x),.189,.142)*cyc(z,.209,.318)*cyc(z,.448,.387)
    for j,s in enumerate((-1,1)):
        belt=darts[j]
        arm=pos[:,belt]
        center=arm.mean(2,keepdims=True)
        u=np.linspace(0,1,len(belt))[None,:,None,None]
        fore=cyc(u,.28,.61)*cyc(u,.941,.783)
        weight=.035*cyc(u,.041,.327)+.046*fore
        if s==1:
            # Blend towards a rest radius through the loaded elbow.
            d=np.load(DATA/'swing_13_m1.npz')['shift']
            r=arm-center
            sp0=center[:,28]
            sp1=.52*center[:,65]+.48*center[:,93]+[.019,-.029,-.016]
            sp2=.42*center[:,129]+.58*center[:,155]+d[:,None,:]*.398+[.014,-.038,-.022]
            sp3=center[:,-1]+d[:,None,:]
            # Align the lower sleeve closely with the axis of the arm.
            # Smooth the guides at the elbow under the load of the fabric.
            q=np.clip((u-.14)/.86,.0,1.)
            pos0=center+d[:,None,None,:]*cyc(u,.094,.981)
            cubic=(1.-q)**3*sp0[:,None]+3.*(1.-q)**2*q*sp1[:,None]+3.*q*q*(1.-q)*sp2[:,None]+q**3*sp3[:,None]
            center=pos0+(cubic-pos0)*cyc(u,.137,.266)*cyc(u,1.,.864)*.92
            t=np.arange(len(belt))[None,:,None]
            ext=np.interp(t,[0.,19.,33.,65.,84.,113.,147.,177.,181.,187.,199.,202.],
                              [.067,.067,.062,.057,.054,.052,.051,.05,.051,.042,.036,.032])
            # Rotate sections smoothly between the elbow and the wrist.
            # Excessive twist on the inside of the elbow produces a pinch.
            for _ in range(4):
                r[:,22:-1]=.24*r[:,21:-2]+.52*r[:,22:-1]+.24*r[:,23:]
            avg=np.mean(norm(r),axis=2,keepdims=True)
            target=np.maximum(.012,ext+(norm(r)-avg)*.408)
            bias=cyc(t,21.,39.)
            r*=(1.+bias*(target/np.maximum(norm(r),.0001)-1.))[...,None]
            angle=np.arange(48)*pi2/48.
            wave=np.sin(angle*2.+np.cos(t*.071))+1.11*np.cos(angle*3.+.17)
            folds=t+2.45*wave+3.32*np.sin(angle*2.+t*.039)+1.87*np.sin(t*.141)
            extra=.0391*np.sin(.497*folds)+.031*np.sin(.66*folds+angle)
            extra+=.032*np.cos(.767*folds+1.77)
            r*=1.+(extra*cyc(t,21.,103.)*cyc(t,188.,167.)*(.51+.468*cyc(t,93.,172.)))[...,None]
            for _ in range(8):
                center[:,1:-1]=.25*center[:,:-2]+.5*center[:,1:-1]+.25*center[:,2:]
            # The elbow can bend only in the pull direction. The ulna
            # forms a straight line under the fleece from elbow to hem.
            elbow=center[:,79:80].copy()
            elbow[...,0]=.2245+.27*(elbow[...,0]-.2245)
            elbow[...,1]=np.minimum(elbow[...,1]-.026,-.0521)
            h=np.clip((u-79./202.)/(123./202.),-.38,1.)
            v=elbow+h*(sp3[:,None]-elbow)
            v[...,1]-=.032*cyc(h[...,0],-.172,.522)*cyc(h[...,0],.969,.613)
            m=cyc(u,.168,.382)
            center+=m*(v-center)
            arm=center+r
            # Release the cuff at the wrist and feed fabric forward at
            # the waist. Hip clearance is imposed on the inside surface.
            ax,ay,az=arm.transpose(3,0,1,2)
            rr=np.hypot(ax,ay*1.173)
            ring=np.interp(az,[-.14,-.093,-.052,-.026,.051,.129,.216,.266,.318],
                [.178,.214,.217,.22,.217,.193,.184,.173,.151])
            diff=ring-rr
            k=.5*(diff+np.hypot(diff,.0046))*cyc(u[...,0],.053,.181)*cyc(az,-.157,-.084)
            envelope=k.max(2,keepdims=True)
            for _ in range(12):
                envelope[:,1:-1]=np.maximum(envelope[:,1:-1],.5*envelope[:,:-2]+.5*envelope[:,2:])
            k+=.076*(envelope-k)*cyc(u[...,0],.083,.264)*cyc(u[...,0],.91,.731)
            ax+=k*ax/np.maximum(.04,rr)
            ay+=k*ay/np.maximum(.04,rr)
            for _ in range(6):
                arm[:,28:-2]=.22*arm[:,27:-3]+.56*arm[:,28:-2]+.22*arm[:,29:-1]
        else:
            old,new,rig=wrist_roll()
            lift=new[:,:3,3]-old[:,:3,3]
            # A longer, less padded line on the inner forearm.
            arm+=(center-arm)*(weight+.114*cyc(u,.313,.517)*cyc(u,.938,.741))
            # Smooth the terraces in the old sleeve without sacrificing
            # the angle and volume of the bent elbow. Release more cloth
            # on its inner bend than on the outside of the forearm.
            offset=arm-center
            r=norm(offset)
            target=np.interp(u[...,0],[0.,.155,.244,.368,.417,.508,.762,.879,.941,1.],
                    [.072,.067,.0575,.0568,.0556,.0512,.0487,.0459,.042,.0318])
            a=np.arange(48)*pi2/48.
            tau=u[...,0]
            phase=98.*tau+2.03*np.sin(1.8*a-.38+11.7*tau)+.88*np.sin(3.*a-5.69*tau)
            slant=.0027*np.sin(phase)+.0014*np.cos(1.653*phase+1.372*a)
            slant+=.00231*np.sin(30.*tau+2.0*a)+.00257*np.cos(35.*tau-.718+4.0*a)
            alpha=cyc(tau,.138,.297)*cyc(tau,.932,.813)
            r0=r+alpha*(.726*(target-r)+slant*(.929-.205*cyc(tau,.29,.48)))
            line=center.copy()
            for _ in range(12):
                line[:,1:-1]=.229*line[:,:-2]+.542*line[:,1:-1]+.229*line[:,2:]
            arm=center+(line-center)*alpha[...,None]+offset*(r0/np.maximum(.0001,r))[...,None]
            arm+=lift[:,None,None,:]*cyc(u,.456,.969)
            # Let the crook hang away from the shoulder.
            arm[...,2]-=.013*cyc(tau,.204,.383)*cyc(tau,.888,.691)
            arm[...,0]-=.009*cyc(tau,.17,.397)*cyc(tau,.912,.46)
            arm[...,0]+=.0171*cyc(u[...,0],.158,.422)*cyc(u[...,0],.797,.47)
            arm[...,2]+=.0121*cyc(u[...,0],.152,.427)*cyc(u[...,0],.714,.47)
        u0=u[...,0]
        cx0,cy0,cz0=arm.transpose(3,0,1,2)
        fy=cyc(-cy0,-.033,.046)*cyc(u0,.018,.102)*cyc(u0,.278,.174)
        cy0-=.0096*fy+.0024*fy*np.sin(u0*77.+5.46*cx0)
        pos[:,belt]=arm

def shoulder_strap(s,yoke):
    """Let the unrestrained portion of the strap settle onto the raised shoulder."""
    ob=s.objects['Cross-body • indigo strap']
    hood=s.objects['Crossed hood • fleece']
    def read(key):
        v=np.empty(len(key.data)*3,np.float32)
        key.data.foreach_get('co',v)
        return v.reshape(-1,3)
    cover=np.array([read(b) for b in hood.data.shape_keys.key_blocks])
    keys=ob.data.shape_keys.key_blocks
    co=np.array([read(b) for b in keys]).reshape(120,-1,14,3)
    f=np.arange(1,121)
    carry=cyc(f,44.,58.)*cyc(f,90.,78.)
    reach=1.-carry
    line=np.arange(co.shape[1])
    idx=np.arange(17,38)
    weight=cyc(idx,17.,23.)*cyc(idx,37.,31.)
    base=co[:,idx].copy()
    # Construct the top surface of the sleeve and cowl in 2 mm columns.
    def q(v):
        i=np.round((v[...,:2]+np.array([.292,.276]))*500.).astype(int)
        return np.clip(i[...,0],0,158),np.clip(i[...,1],0,271)
    slack=[]
    for j,fp in enumerate(f):
        z=np.zeros((159,272),'f')
        p=np.vstack([yoke[j],cover[min(15,j//8)]])
        p=p[(p[:,0]<-.05)&(p[:,0]>-.287)&(np.abs(p[:,1])<.231)]
        np.maximum.at(z,q(p),p[:,2])
        m=np.pad(z,4)
        high=np.maximum.reduce([m[t:t+159,u:u+272] for t in range(9) for u in range(9)])
        lim=base[j,...,2]-high[q(base[j])]
        slack.append(lim)
    slack=np.asarray(slack)
    lower=np.minimum(np.maximum(slack-.0051,0.),.063)
    amount=np.zeros_like(lower)
    cap=lower*weight[None,:,None]*reach[:,None,None]
    for _ in range(20):
        amt=np.roll(amount,1,2)+np.roll(amount,-1,2)
        side=np.roll(amount,1,1)+np.roll(amount,-1,1)
        temp=np.pad(amount,((1,1),(0,0),(0,0)),mode='edge')
        amount=np.minimum(cap,.0016+.186*amt+.195*side+.119*(temp[2:]+temp[:-2]))
    base[...,2]-=amount
    # Relax the edges between the loaded and suspended sections.
    co[:,idx]=base
    for _ in range(7):
        co[:,17:39]=co[:,17:39]*.4+(co[:,16:38]+co[:,18:40])*.3
    old,new,rig=wrist_roll()
    def tr(T,p):
        return transform(T,p.reshape(120,-1,3)).reshape(p.shape)
    moved=tr(new@np.linalg.inv(old),co)
    co+=(moved-co)*cyc(abs(line-57.),31.,12.)[None,:,None,None]
    keypose(s.objects['Glove and fingertip • R'].parent,rig@new)
    # Tip the long dimension of the soft bag towards her shoulder.
    # Keep the anchors coincident with the two moving steel loops.
    bag=s.objects['Navy bag | swing']
    assert bag.parent==ob.parent
    before=np.load(DATA/'carry_13_a7.npz')['bag']
    after=before.copy()
    from mathutils import Euler
    for f,t0 in enumerate(before):
        n=t0[:3,:3]
        scale=norm(n.T)
        axis=n/scale
        rz=np.array(Euler((R(15.0),R(6.),R(-15.1))).to_matrix())
        ry=np.array(Euler((R(5.1),0.,0.)).to_matrix())
        after[f,:3,:3]=rz@axis@ry*(scale*[1.006,1.247,.977])
        after[f,:3,3]+=np.array([-.0158,.067,-.0214])
    keypose(bag,after)
    from soft_canvas import satchel
    satchel(bag)
    for material in ob.data.materials:
        bs=next(v for v in material.node_tree.nodes if v.type=='BSDF_PRINCIPLED')
        socket(bs,'Specular IOR Level',.149)
    moved=tr(after@np.linalg.inv(before),co)
    w=cyc(np.abs(line-57.),36.,50.)
    co+=(moved-co)*w[None,:,None,None]
    shift=.0236*np.exp(-((line-96.)/4.82)**2)
    co[:,:,:,0]+=shift[None,:,None]*cyc(np.arange(len(co)),48.,34.)[:,None,None]
    # Clear the right forearm on entry while the strap is still
    # close to the front of the shoulder, before it goes slack.
    f=np.arange(1,len(co)+1)
    relief=cyc(f,21.,33.)*cyc(f,46.,38.)
    band=.0174*np.exp(-((line-83.8)/5.37)**2)
    co+=band[None,:,None,None]*relief[:,None,None,None]*np.array([.912,.057,-.313])
    # Guide the loop away from the sleeve as it is pulled down again.
    band=.00713*np.exp(-((line-85.)/5.31)**2)
    fall=cyc(f,73.,79.)*cyc(f,91.,84.)
    co+=band[None,:,None,None]*fall[:,None,None,None]*np.array([.856,-.39,-.375])
    for b,row in zip(keys,co):
        b.data.foreach_set('co',np.float32(row.ravel()))
    ob.data.update()
    print('Strap drape mm',np.round(1000*amount.max((1,2))[::10],2),flush=True)

def cord(actor,body):
    # The thin black line in the flashback drops from behind her hair,
    # across the neck opening and down past the front pocket. Animate a
    # single flexible lead with less movement at the shoulder than the hip.
    s=actor.s
    obj=s.objects['Pinna • modelled L']
    pin=obj.data.vertices[0].co+V((.01137,-.0017,-.0025))
    rubber=mat('Earpiece • soft shell','141b20',.628,.042,grain=.241,scale=393,bump=.00013)
    ball('Earpiece',pin-V((.0034,.0,-.0015)),(.0069,.0058,.0075),rubber,obj,n=26,k=19)
    axis=[]
    for f in range(1,121):
        s.frame_set(f)
        axis.append(body.matrix_world.inverted()@obj.matrix_world@pin)
    p=np.array(axis)
    phase=np.arange(120)*2.*pi/27.917
    turn=cyc(np.arange(120),21,47)*cyc(np.arange(120),104,73)
    x=.0059*np.sin(phase-1.17)-.0048*np.sin(phase*1.899+.353)
    y=.0028*np.cos(phase+.182)
    k=np.clip(p[:,0],.065,.088)
    def xyz(a,b,c):
        return np.column_stack(np.broadcast_arrays(a,b,c,x)[:3])
    knots=np.stack([p,
        xyz(k+.009,p[:,1]-.016,p[:,2]-.029),
        xyz(k+.011+.0079*turn,-.075+.027*turn,p[:,2]-.075),
        xyz(.076-.003*turn,-.113,.548),
        xyz(.054-.009*turn,-.157,.509),
        xyz(.042-.017*turn,-.173,.468),
        xyz(.026-.009*turn,-.175,.418),
        xyz(.013-.008*turn+.27*x,-.171+y,.352),
        xyz(.006+x*.331,-.166+y,.307),
        xyz(-.005+x*.46,-.16,.254),
        xyz(-.017+x*.48,-.161,.22),
        xyz(-.024+x*.77,-.163,.173),
        xyz(-.031+x,-.168,.132),
        xyz(-.047+.78*x,-.172,.071),
        xyz(-.063+.66*x,-.184,.023),
        xyz(-.068+.68*x,-.192,-.036),
        xyz(-.081+x*.36,-.177,-.07),
        xyz(-.096+x*.17,-.141,-.099),
        xyz(-.103,-.081,-.139)],1)
    path=curve(knots,142)
    m=mat('Cord • graphite','101420',.77,.016,grain=.367,scale=491,bump=.00023)
    trace('Personal cable',path,.00158,m,body,k=7)
    detail=mat('Cord • inline joint','22242c',.471,.173,grain=.269,scale=547,bump=.000149)
    sleeve=path[:,60:65]
    trace('In-line relief',sleeve,np.array([.0017,.0027,.0029,.0027,.0018])[None],detail,body,k=8)

def finish(tag):
    from types import SimpleNamespace
    from raglan import jumper
    n=13;src=BUILD/'bag9'/'13.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False,load_ui=False)
    s=bpy.context.scene;o=s.objects
    s.frame_set(1)
    Set.group=s.collection;Set.shot=n;Set.N=120;Set.scene=s
    body=o['Sweatshirt'].parent
    actor=SimpleNamespace(n=n,s=s,N=120,edition=tag)
    with group('Character • arcade wardrobe'):
        shirt=jumper(actor,body)
        shoulder_strap(s,actor.yoke)
        hood=o['Crossed hood • fleece']
        for part in [hood]+[q for q in body.children if q.name.startswith('Hood • rib')]:
            part.scale.z=.77
            part.location.z+=.107
        from windstrands import loose
        actor.age=np.arange(1,121)
        actor.skull=o['Reconstructed skull • OpenCV']
        palette=[bpy.data.materials['Keratin • '+c] for c in ['07080b','080e12','0d1116','111720','1c222a','232c35','202630']]
        loose(actor,palette)
        cord(actor,body)
    record=np.load(DATA/'swing_13_m1.npz')
    free=o['Glove and fingertip • L'].parent
    keypose(free,record['rig']@record['pose'])
    s.frame_set(1)
    # Bounce from the tiled walkway helps keep the two dark sleeves
    # separate from the torso as pedestrians pass behind the actor.
    bounce=area('Shop window • oblique fill',(-1.442,-1.518,1.815),(.0,.0,1.151),'fae6da',9.48,1.758,parent=body.parent)
    bounce2=area('Shop window • pale return',(1.388,-.124,1.484),(.0,.0,1.238),'e9f1ff',3.734,1.754,parent=body.parent)
    s['version']=tag
    s['costume_base_sha']=sha(src)
    configure(s,1080,48,'cpu')
    save(s,BUILD/tag/'13.blend')

if __name__=='__main__':finish(sys.argv[-1])
