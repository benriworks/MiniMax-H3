"""Lap and sternum share one animated panel on each side of the lab coat."""
from cotton_light import *
from neckline import readco,writeco

def lap_panels(s,ref,phase):
    root=s.objects['Motion • doctor'];body=s.objects['Chest • pitch, roll, twist']
    for o in list(body.children):
        if o.name.startswith(('Bakelite button','Button','Eyelet','Front edge','Front stitch','Stitched edges')):
            hide(o)
    thread=mat('Hemp • buttonhole','645845',.819,grain=.266,scale=155.)
    core=mat('Buttons • worn horn','898267',.526,.231,grain=.225,scale=73.,bump=.000054)
    edge=mat('Buttons • lip','bfb399',.569,.203,grain=.301,scale=46.,bump=.000101)
    for i,suffix in enumerate(['','.001']):
        panel=s.objects['Coat • forepart'+suffix]
        hide(panel)
        for name in ('Hem over thighs','Slit over thigh'):
            hide(s.objects[name+suffix])
        # Keep the sleeve and pocket registrations, carry the two lappets
        # over the legs. All layers use the same body-to-chair transforms.
        front=ref['panels'][i].reshape(66,26,3)
        seat=ref['hem'][i].reshape(17,21,3)
        b=ref['frames'][:,5]
        world=np.einsum('fij,hwj->fhwi',b[:,:3,:3],front)+b[:,None,None,:3,3]
        u=np.linspace(0.,1.,26)
        h=curve(seat,26)
        k=np.arange(17)[:,None]
        if i==0:
            h[:,:,0]+=(.0826-.031*cyc(k,9.,15.))*cyc(u,.94,.032)
            h[:,:,1]-=.034*cyc(u,.9,.0)
            h[:,:,2]+=(.0549+.034*cyc(k,8.,15.))*cyc(u,.91,.041)
            h[:,:,2]+=cyc(k,6.,15.)*(.008+.0129*np.sin(11.2*u+3.12))
        else:
            h[:,:,0]-=.023*cyc(u,.993,.181)*cyc(k,4.,8.)+.0094*cyc(u,.57,.992)
            h[:,:,1]+=.019*cyc(k,10.,16.)
            h[:,:,2]+=.0093*cyc(u,.802,.173)*cyc(k,4.,8.)
            h[:,:,2]-=.019*cyc(k,12.,16.)*cyc(u,.774,.144)
        if phase>=6:
            # The coat is worn open. The near tail turns over the side of
            # the right leg, while the other one hangs over the kneecap.
            w=cyc(k,8.,16.)
            if i==0:
                x=-.092-.126*cyc(k,8.,15.)
                y=-.263-.086*cyc(k,8.,16.)
                z=.611-.144*w**1.624
                h[:,:,0]=x-(.146-.101*w)*np.sin(1.61*u)-.012*w*np.sin(3.23*u)
                h[:,:,1]=y+u**1.9*(.077-.038*w)
                h[:,:,2]=z+.018*np.sin(5.31*u+1.26*w)-(.155-.039*w)*u**3
                h[:,:,2]+=.023*np.cos(2.681*u-1.24)*cyc(k,14.,10.)
            else:
                # Panel width decreases at the knee and under the free
                # wrist. The weight of the vent pulls its leading edge down.
                w2=cyc(k,10.,16.)
                x=.0032+.137*w2**1.31
                h[:,:,0]=x+(.226-.093*w2)*u+.0114*np.sin(3.17*u+2.921*w2)
                h[:,:,1]=-.269-.229*(k-8.)/8.+.027*u**1.257
                h[:,:,2]=.615-.141*w2**2.921+.038*np.sin(3.283*u-.512)
                h[:,:,2]+=cyc(k,10.,15.)*(.041*u-.00651)*np.cos(4.15*u+2.57)
                h[:,:,2]-=.077*cyc(u,.538,1.)*(1.-.61*w)
                h[:,:,2]+=.013*np.sin(17.9*u+14.81*w)*cyc(u,.77,.351)
        if phase>=7:
            if i==0:
                v=cyc(k,8.,16.)
                h[:,:,0]+=(.0173+.0336*v)*cyc(u,.99,.261)
                h[:,:,1]+=(.0317+.0171*v)*cyc(u,1.,.333)
                h[:,:,2]-=.0193+.0116*v*cyc(u,.841,.142)
                h[:,:,0]+=.0093*np.sin(10.*u+3.17*v)
            else:
                v=cyc(k,11.,16.)
                # The lower edge is cut on a slight bias, so the inner
                # corner curls back, leaving the knee of the slacks visible.
                h[:,:,2]+=(.453+.054*u+.014*np.cos(5.*u)-h[:,:,2])*.84*v
                h[:,:,1]+=.0173*v
                h[:,:,0]-=.0132*v+.0019
        # Turn the side seam slightly under. Wrinkles follow the axis of
        # each thigh and do not slide as the torso twists.
        bottom=curve(h.swapaxes(0,1)[:,8:],22).swapaxes(0,1)
        j=np.linspace(0,1,22)[:,None]
        fold=cyc(j,.0,.38)
        bottom[:,:,2]+=fold*(.00373*np.cos(21.*u-6.3*j)+.0034*np.sin(17.2*u+10.17*j+1.54*np.sin(11.56*u)))
        bottom[:,:,0]+=(1 if i else -1)*fold*(.0059*np.sin(6.31*j+6.2*u)+.0038*np.cos(17.*j-11.*u))
        # Below the lowest button there is excess fabric. The lower end
        # is pinned to the knee, while the upper end follows the chest.
        start=24 if phase>=6 else 23
        count=21
        upper=world[:,start:]
        stop=np.broadcast_to(bottom[:1],(120,1,26,3))
        t=np.linspace(.0,1.,count+2)[None,1:-1,None,None]
        h0=upper[:,:1]
        d1=(stop-h0)*[.287,.228,.731]+[0.,-.016,-.044]
        d2=(stop-h0)*[.62,1.04,.31]+[0.,-.038,-.024]
        x=t*t
        flank=h0+(3*x-2*x*t)*(stop-h0)+t*(1-t)**2*d1-x*(1-t)*d2
        v=t[0,...,0]
        dart=np.sin(7.63*v-8.17*u+.619*np.sin(u*24.2)+i*2.716)
        pleat=.00593*dart+.00464*np.cos(15.46*v+9.21*u+2.184*np.sin(6.914*u+v*1.341))
        amp=cyc(v,.0,.215)*cyc(v,1.,.749)
        flank[:,:,:,1]+=amp*(pleat-.016*cyc(u,.769,.161))
        flank[:,:,:,2]+=amp*(.608*pleat+.00441*np.sin(13.732*u+13.*v)+.00946*cyc(u,.801,.011))
        flank[:,:,:,0]+=amp*cyc(u,.591,.029)*(-.0172 if i==0 else .0121)
        if phase>=6:
            # Bias the lower half of the placket away from the moving
            # waistband, and follow the outside of the slacks.
            flank[:,:,:,1]-=(.0164+.0127*i)*cyc(u,.875,.071)*amp
            if i==0:
                flank[:,:,:,0]-=amp*.0149*cyc(u,.93,.013)
            else:
                flank[:,:,:,0]+=amp*.0113*cyc(u,.948,.031)
        if phase>=7:
            if i==0:
                flank[:,:,:,0]+=amp*.0173*cyc(u,.892,.032)
                flank[:,:,:,1]+=.0239*amp*cyc(u,.874,.231)
                flank[:,:,:,2]-=.0131*amp*cyc(u,.77,.261)
            else:
                flank[:,:,:,1]+=.012*amp*cyc(u,.821,.217)
        co=np.concatenate([np.broadcast_to(bottom[::-1],(120,len(bottom),26,3)),flank[:,::-1],upper],axis=1)
        steps=len(bottom)+count
        for _ in range(4):
            sub=co[:,steps-3:steps+3]
            sub[:]=sub*.51+.245*(co[:,steps-4:steps+2]+co[:,steps-2:steps+4])
        if phase>=7:
            # Relax the hard horizontal ridge where both folds meet.
            for _ in range(8):
                group=co[:,13:37]
                group[:]=.524*group+.238*(co[:,12:36]+co[:,14:38])
            v=np.arange(co.shape[1])[:,None]
            z=cyc(v,18.,34.)*cyc(v,57.,45.)*cyc(u,.734,.217)
            co[:,:,:,1]-=z*(.013+.0068*np.sin(12.921*u+v*.312))
            v=np.arange(co.shape[1])[:,None]
            co[:,:,:,2]+=.00984*cyc(v,19.,6.)*cyc(u,.913,.712)*np.cos(5.*u+v*.041)
        if phase>=8:
            # Keep the bottom edge in front of the actual bent knee.
            if i==1:
                v=np.arange(co.shape[1])[:,None]
                co[:,:,:,1]-=.0497*cyc(v,18.,.0)*cyc(u,.999,.376)
                co[:,:,:,2]+=.0097*np.cos(6.912*u+v*.216)*cyc(v,19.,1.)
            else:
                co[:,:,:,2]+=.0123*cyc(np.arange(co.shape[1])[:,None],18.,4.)
            from coat_contact import stand_off
            stand_off(s,i,co,phase)
        main=surface('Coat • moving skirt',co,grid(26,co.shape[1]),panel.active_material,root,level=1,step=3)
        thick(main,.00268)
        # Keep colour attributes on the moving mesh. Extension values turn
        # gradually towards the less exposed bottom edge of the garment.
        r=np.linspace(-1.,1.,len(bottom)+count)[:,None]
        for attr in ('Water stain • pocket','Mottling and wear','Rust and grit'):
            a=panel.data.attributes.get(attr)
            if not a or a.domain!='POINT':continue
            chan='color' if a.data_type=='FLOAT_COLOR' else 'value'
            width=4 if chan=='color' else 1
            data=np.empty((66*26,width),'f')
            a.data.foreach_get(chan,data.ravel())
            prev=data.reshape(66,26,width)
            below=np.stack([prev[round(x)] for x in np.linspace(.0,start-1,steps)])
            v0=cyc(r,1.,-.116)[:,:,None]
            if width==4:
                shade=(.437+.154*cyc(r,-1.,.73)+.093*np.cos(17.*u+2.16*r)+.043*np.cos(27.16*r+13.17*u))
                shade*=(1.507 if i else 1.114) if phase>=6 else (.924 if i else .674)
                below[:,:,:3]=(1.-v0)*below[:,:,:3]+v0*shade[:,:,None]*[1.131,.977,.826]
                below[:,:,3]=1.
            else:
                below=(1.-v0)*below+v0*(.443+.195*np.sin(8.69*u+3.14*r))[:,:,None]
            item=main.data.attributes.new(attr,a.data_type,domain='POINT')
            item.data.foreach_set(chan,np.float32(np.concatenate([below,prev[start:]])).ravel())
            print(main.name,attr,round(float(below.mean()),3),flush=True)
        m=panel.active_material.copy();m.name='Tucked hem • piping'
        bs=channel(m.name)
        set_value(bs,'Base Color',color('827f67' if i else '736f58'))
        trace('Front edge • vent',co[:,:,0],.00212,m,root)
        trace('Front stitch • vent',co[:,:,2]+[0.,-.00177,.00157],.00056,thread,root)
        trace('Front edge • bottom',co[:,0],.00192,m,root)
        if i:continue
        # Seat each button using a moving tangent frame. Align the holes
        # consistently with the placket, even as the knee comes forward.
        for row in (32,44,55,65):
            a=unitv(co[:,row,5]-co[:,row,2])
            y=unitv(co[:,row+1,3]-co[:,row-1,3])
            z=unitv(np.cross(y,a))
            z*=np.sign(-z[:,1:2])
            m=np.tile(np.eye(4),(len(co),1,1))
            m[:,:3,0]=np.cross(y,z);m[:,:3,1]=y;m[:,:3,2]=z
            m[:,:3,3]=co[:,row,3]+.0034*z
            hook=empty('Coat button anchor',parent=root);keypose(hook,m)
            cyl('Yellowed horn • button',(0,0,0),.00952,.00311,core,hook,n=26,bev=.00093)
            hoop('Yellowed horn • welt',(0,0,.0018),.00834,.00137,edge,hook,n=30)
            for v0 in (-.00184,.00184):
                for a0 in (-.00194,.00194):
                    cyl('Buttonhole',(v0,a0,.00187),.00112,.00032,'2e2821',hook,n=12)
                line('Mended threads',[(v0,-.00189,.00209),(v0,.00016,.00292),(v0,.00189,.00209)],.00049,thread,hook)


def resting_arm(s,ref,phase):
    # Relax the free forearm. The attached wrist pitches from the elbow.
    # Bias the thumb away from the edge of the coat as it drops.
    sleeve=s.objects['Cotton • bent sleeve L']
    wrist=s.objects['L • wrist'];rubber=s.objects['Rubber gauntlet.001']
    old=ref['frames'][:,4];target=old.copy()
    palm=ref['frames'][:,3].copy()
    h=cyc(np.arange(120),0.,59.)*cyc(np.arange(120),112.,68.)
    for j,m in enumerate(old):
        change=np.array([.047,-.0184,-.047])+.013*h[j]*np.array([.49,-.46,-1.])
        if phase>=6:change+=np.array([-.0164,.0161,.0062])
        # Keep the original elbow, allowing only a small stretch of the cuff.
        axis=V(m[:3,2])*.252
        goal=axis-V(change)
        rot=axis.rotation_difference(goal).to_matrix()
        target[j,:3,3]+=change
        target[j,:3,:3]=np.asarray(rot)@m[:3,:3]
        target[j,:3,2]*=np.clip(goal.length/axis.length,.94,1.159)
        palm[j,:3,3]+=change
    delta=target@np.linalg.inv(old)
    for j,key0 in enumerate(sleeve.data.shape_keys.key_blocks):
        f=0 if j==0 else int(key0.name[-3:])-1
        a=readco(key0.data);m=delta[f]
        d=a@m[:3,:3].T+m[:3,3]-a
        v=np.arange(len(a))//48
        b0=cyc(v,11.,103.)
        c=a+d*cyc(v,43.,107.)[:,None]+b0[:,None]*[.00481,.0,-.0062]
        writeco(key0.data,c)
        if j==0:writeco(sleeve.data.vertices,c)
    sleeve.data.update()
    if phase>=8:
        from coat_contact import roll_cuff
        roll_cuff(s,sleeve,target)
    keypose(rubber,target)
    keypose(wrist,palm)
    s.frame_set(1)
    if phase>=7:
        # A tapered forearm with folds at the sleeve end. Preserve the
        # original opening where the two parts of the glove overlap.
        def trim(co):
            x,y,z=co.T
            a=np.arctan2(x,y)
            slide=cyc(z,.131,.189)
            df=.037*np.sin(z*149.+.724*np.cos(a*2.15+.896)+a*1.464)
            df+=.0317*np.cos(97.*z+2.1*a+1.2)
            f=1.+(.145*cyc(z,.072,.021)-.075*cyc(z,.061,.145)+df)*cyc(z,.211,.172)*cyc(z,-.018,.014)
            f*=1.-.042*slide
            x*=f;y*=f
            return co
        for k in ('Rubber gauntlet','Rubber gauntlet.001'):
            ob=s.objects[k]
            shape(ob,trim)
            if phase>=8:
                def widen(p):
                    p[:,:2]*=1.+.051*cyc(p[:,2:3],.124,.185)
                    return p
                shape(ob,widen)

def work_light(s,obs,phase):
    # Reduce the repeating high-contrast islands of procedural grime
    # underneath the image-guided wear field.
    for m in list(bpy.data.materials):
        if not (m.name.startswith('Weave •') or m.name=='Stained lab coat'):continue
        b=channel(m.name)
        tree=b.id_data
        if 'Color Ramp.001' not in tree.nodes:continue
        r=tree.nodes['Color Ramp.001'].color_ramp
        for x in r.elements:
            v=np.asarray(x.color[:3])
            x.color=(*(.583*v+.417*np.sqrt(np.maximum(.23,v))),1.)
        collar='Lapel' in m.name or 'collar' in m.name or 'Notched' in m.name
        sleeve='sleeve' in m.name
        if not sleeve:
            for node in tree.nodes:
                if node.type=='MIX_RGB' and node.blend_type=='MULTIPLY' and node.name=='Mix (Legacy).001':
                    p=node.inputs[0]
                    if p.is_linked:tree.links.new(blend(tree,p.links[0].from_socket,(.16,)*3,.41,(-859,-1231)),p)
        if not collar:
            regrade(tree,b.inputs['Base Color'],(.783,.774,.709) if sleeve else (.791,.765,.683),(-788,3231))
    for q,g in [('Raised wool loop',.434),('Charcoal roll neck',.538),('Rolled wool • green grey',.638),
                ('Vertical rib • yarn',.559),('Knitted waistband',.542)]:
        if q in bpy.data.materials:adjust(q,(.949*g,1.021*g,1.033*g),.887,.164,sheen=.068)
    adjust('Slacks • silt',(1.366,1.489,1.428),.857,.228,sheen=.066)
    adjust('Protective latex',(.863,.846,.878),.378,.251,sheen=.021,coat=.142)
    dim(s,[('Window reflected on the gloves',.652),('Wool and cotton under the light',.418),
           ('Controls reflected on the left',.513),('Window falling across the fingertips',.758)])
    if phase>=6:
        dim(s,[('Window reflected on the gloves',.529),('Window falling across the fingertips',.633)])
        adjust('Protective latex',(.718,.701,.789),spec=.169,sheen=.029,coat=.083)
        adjust('Switch • anodised end',(.678,.697,.739),spec=.141)
        adjust('Reflector • switch',(.979,.976,.948),rough=.397,spec=.317,glow=.087)
        a=s.objects['Hand • black latex R']
        bounce(s,'Arm light on curled fingertips',(-1.235,-3.611,1.243),(-.91,-3.104,.841),
               'c5dde9',2.018,.366,[a],.972,.711)
        adjust('Age • neck',(.82,.751,.821),rough=.732,spec=.171)
        s.camera.data.dof.aperture_fstop=5.48
        for key in ('Wool front','Stockinette'):
            o=s.objects[key]
            def knit(p):
                x,y,z=p.T
                v=cyc(z,.347,.273)*cyc(z,.104,.175)*cyc(abs(x),.102,.053)
                y-=v*(.0061+.0033*np.cos(z*89.+8.17*x)+.0063*np.sin(z*65.+13.*x))
                return p
            shape(o,knit)
    if phase>=7:
        slab=s.objects['Metal panel']
        steel=material(slab)
        adjust(steel.name,(.721,.788,.823),.389,.244,coat=.086)
        adjust('Protective latex',(.717,.831,.793),.441,.181,sheen=.027,coat=.069)
        dim(s,[('Cool strip',.819),('Back light',.758),('Arm light on curled fingertips',1.34)])
        adjust('Slacks • silt',(1.114,1.065,.98),.821,.214,sheen=.043)
        bounce(s,'Fill over the steel worktop',(-1.024,-3.462,1.28),(-.87,-2.911,.83),'d6e3e8',
               2.208,.258,[s.objects['Hand • black latex R'],s.objects['Rubber gauntlet']],.663,.647)
    bounce(s,'Light on the underside of the arm',(-.174,-3.45,.615),(-.366,-2.98,.557),'a8c6dc',1.778,.319,
           [s.objects['Hand • black latex L']],.817,.714)

def adjust_workroom(s,obs,phase):
    ref=np.load(CACHE/'cast'/'controller_chemE.npz')
    lap_panels(s,ref,phase)
    resting_arm(s,ref,phase)
    work_light(s,obs,phase)
    s.frame_set(1)
