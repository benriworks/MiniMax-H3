"""Groom the short cut against the measured hairline. Tapered hair ribbons
emerge from an ellipsoid. Only the free length moves with each tuft's inertia.
"""
from cvplayer import *

def flight(a):
    path=DATA/f'hair_{a.n:02d}.npz'
    if not path.is_file():return
    d=np.load(path);theta=d['rad'];cut=d['cut'];motion=d['motion']
    central=np.abs(theta)<.686
    # Keep the brow visible where the darkness of the scar was mistaken for hair.
    cut=np.maximum(np.interp(abs(theta),[0,.56,.774,.922],[.077,.074,.068,.058]),cut)
    if a.n==22:
        cut=np.maximum(cut,.0813-.016*cyc(abs(theta),.62,.94))
    if a.n==35:cut+=.00265*cyc(abs(theta),.741,.06)
    for obj in a.skull.children_recursive:
        if obj.name.startswith('Fine temples'):hide(obj)
        if a.n in (31,32) and obj.name.startswith(('Hair • lifted','Flagged lock')):hide(obj)
        if not obj.name.startswith(('Layered taper','Wind strands')):continue
        fine=obj.name.startswith('Wind')
        n=len(obj.data.vertices)
        v=np.empty(n*3,np.float32)
        obj.data.vertices.foreach_get('co',v)
        v=v.reshape(-1,14,2,3)
        tip=v[:,-1].mean(1)
        angle=np.arctan2(tip[:,0]/.09,(.005-tip[:,1])/.114)
        z=tip[:,2]+(.11 if fine else 0.)
        influence=cyc(abs(angle),1.122,.721)
        ztarget=np.interp(angle,theta,cut)+(.0087 if fine else .0143)
        v[:,:,:,2]+=(np.maximum(0.,ztarget-z)*influence)[:,None,None]*np.linspace(0,1,14)[None,:,None]**3
        p=v.mean(axis=2,keepdims=True)
        scale=(.781 if fine else .713) if a.n==22 else (.922 if fine else .872)
        if a.n==22:
            tc=np.linspace(0.,1.,14)[None,:]
            gap=.54+.37*np.sin(angle*29.17)+.09*np.cos(angle*17.)
            ripple=np.sin(angle[:,None]*14.21+1.93*tc)
            plus=np.zeros((len(v),14,3))
            plus[:,:,2]=influence[:,None]*tc**3*(.006+.0091*gap[:,None])
            plus[:,:,2]+=.0037*ripple*np.sin(tc*pi)+.0032*np.cos(3.91*tc+angle[:,None]*29.19)
            plus[:,:,0]=.0041*ripple*np.sin(pi*tc)+.0021*tc**3*np.sin(angle[:,None]*27.7)
            v+=plus[:,:,None]
            p+=plus[:,:,None]
        if a.n==4:
            t0=np.linspace(0.,1.,14)[None,:]
            tip_wave=np.sin(angle*21.7)+.42*np.cos(angle*33.1+.426)
            fac=influence[:,None]*t0**3.1
            style=np.zeros((len(v),14,3))
            style[:,:,0]=fac*(.00731*np.sin(angle[:,None]*16.+1.31*t0))
            style[:,:,2]=fac*(.0113+.0062*tip_wave[:,None])
            style[:,:,2]+=.00382*np.cos(t0*8.31+14.1*angle[:,None])*np.sin(pi*t0)
            style[:,:,1]=.00567*np.cos(angle[:,None]*16.261+t0*6.97)*np.sin(pi*t0)
            v+=style[:,:,None]
            p+=style[:,:,None]
            scale*=.898
        if a.n==7:
            t0=np.linspace(0.,1.,14)[None,:]
            shade=cyc(abs(angle),.796,1.39)[:,None]
            nape=cyc(abs(angle),1.15,2.01)[:,None]*t0**1.914
            phase=angle[:,None]*13.77
            lift=cyc(v[:,:,0,2]+(.11 if fine else 0.),.064,-.046)
            d0=np.sin(14.3*angle)+.411*np.sin(26.7*angle+1.553)
            offsets=np.zeros((len(v),14,3))
            offsets[:,:,0]=nape*(.0103*np.sin(phase+6.27*t0)+.00471*np.cos(2*phase-11.1*t0))
            offsets[:,:,1]=.0106*shade*np.sin(pi*t0)+lift*(.0261*shade+.0143*nape*np.sin(phase+t0))
            offsets[:,:,2]=lift*shade*(.0061*np.sin(phase+11.13*t0)+.0062*d0[:,None])
            offsets[:,:,2]+=cyc(abs(angle),1.13,.85)[:,None]*t0**3*(.00123-.0054*d0[:,None])
            v+=offsets[:,:,None]
            p+=offsets[:,:,None]
        v=p+(v-p)*scale
        obj.data.vertices.foreach_set('co',np.float32(v.ravel()))
        obj.data.update()
    cap=next((o for o in a.skull.children_recursive if o.name.startswith('Groom foundation')),None)
    if cap:
        cap.scale=(.989,.977,.988)
        cap.location.z+=.00238
    elif a.n!=8:raise KeyError('Groom foundation missing')
    for m in bpy.data.materials:
        if not m.name.startswith('Groom '):continue
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        for k,val in [('Roughness',.432 if a.n in (22,7) else .391),('Specular IOR Level',.114 if a.n==7 else .167),
                       ('Sheen Weight',.012),('Metallic',.019),('Anisotropic IOR Level',.376)]:
            socket(bs,k,val)
    rng=np.random.default_rng(61221)
    dark=['07080b','080e12','0d1116','111720','1c222a','232c35','202630']
    palette=[mat('Keratin • '+c,c,.416-.013*i,.046,grain=.113,scale=1283,luster=.012) for i,c in enumerate(dark)]
    for i,m in enumerate(palette):
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        socket(bs,'Anisotropic IOR Level',.67)
        if a.n==35:
            socket(bs,'Roughness',.34-.0117*i)
            socket(bs,'Coat Weight',.261)
            socket(bs,'Coat Roughness',.298)
        socket(bs,'Specular IOR Level',.127+.015*i if a.n==7 else .197+.021*i)
    # Find local minima of the measured height before seeding smaller groups
    # within each lock. Sparse tips make a broken, not a hard geometric edge.
    locks=np.linspace(-.952,.952,42)
    root=empty('Fitted hairline',parent=a.skull)
    root['cut in mm']=np.round(cut*1000,3).tolist()
    root['profile source']=sha(path)
    for idx,base in enumerate(locks):
        k=np.argmin(abs(theta-base))
        i0=max(k-2,0);i1=min(k+3,len(theta))
        hi=i0+np.argmin(cut[i0:i1])
        angle=.56*base+.44*theta[hi]+rng.normal(0,.01)
        lower=cut[hi]-.00271-.00261*sin(7*base+.3)-.0049*cos(27*base+.71)
        if a.n in (22,35):lower-=.00171*cyc(abs(base),.951,.66)
        if a.n==7:lower-=.00283*cyc(abs(base),.913,.51)
        if a.n==13:lower-=.00691*cyc(abs(base),.856,.321)
        volume=rng.uniform(.00146,.00661)
        cnt=128 if a.n in (7,22,35,29) else 111 if a.n in (31,32) else 67
        if a.n==13:cnt=124
        if a.n==4:cnt=133
        count=21
        t=np.linspace(0.,1.,count)[None,:]
        def roll(sh=1.):return rng.normal(0,sh,(cnt,1))
        fly=rng.random((cnt,1))<.106
        width=rng.uniform(.000052,.000169,(cnt,1))*(np.where(fly,.668,1.))
        width[:5]*=1.53
        if a.n==22:width*=.90+.135*np.sin(base*18.31)
        if a.n==13:width*=1.296
        if a.n==4:width*=1.44
        if a.n==7:width*=1.34
        if a.n in (31,32):width*=1.366
        end=lower+roll(.00317)+rng.uniform(.0,.0073,(cnt,1))-np.where(fly,rng.random((cnt,1))*.00687,0.)
        end=np.clip(end,.056,.111)
        h0=.0412
        beta=np.arccos(np.clip((end-h0)/.1215,-1.,1.))
        bend=.035*sin(6*base)+.071*cos(14*base-.911)
        u=angle+.048*cos(17.7*angle+.66)+roll(.0155)+fly*roll(.0269)
        if a.n==22:
            # Locks separated by the dark negative spaces measured across
            # the middle of the brow. Pull the fine hairs into the centre
            # of each damp lock, leaving a few flyaways over the forehead.
            arc=np.array([-.939,-.871,-.765,-.682,-.612,-.528,-.459,-.344,
                          -.246,-.182,-.045,.017,.131,.177,.297,.438,.503,.619,.744,.837,.94])
            at=arc[np.argmin(abs(arc-base))]
            taper=cyc(abs(base),.917,.512)
            u+=.026*np.sin(30*base-1.27)+.056*sin(19*base-.82)
            u=taper*(.121*u+.879*at+.0118*np.sin(7.11*angle)+roll(.0093))+(.0+1.-taper)*u
            u+=.0147*np.cos(25.3*base)+.023*sin(26.41*at)
            lower=np.clip(np.interp(at,theta,cut),.072,.096)
            aligned=lower-.0076+.0031*cos(13*at+1.73)+.0062*abs(roll(.707))
            end=(1.-taper)*end+taper*aligned
            bend+=.049*np.cos(15.79*at+1.02)
            volume+=.0027+.0022*sin(19.*at)
        if a.n==4:
            # Soft, split tips falling forward when the hood opens.
            u+=.075*np.cos(22.14*base+1.133)-.037*np.sin(11.8*base)+.026
            end+=.00532*np.sin(17*base+.882)+.0043*np.cos(27.61*base-1.15)-.0058*cyc(abs(base),.841,.287)
            bend+=.043*np.sin(11.117*angle+.663)
            volume+=.00183*np.cos(14.67*angle)+.003
        if a.n==7:
            u+=.054*cos(27.3*angle+1.853)+.033*cos(18.8*angle)
            end+=.0029+.0049*sin(23*base)+.00279*cos(38*base)
            u+=.0371*np.cos(21.84*base-.981)+.0238*np.sin(31.*base)
        beta=np.arccos(np.clip((end-h0)/.1215,-1.,1.))
        start=.811*angle+roll(.097)+.136*cos(3*angle-1.846)
        h=.032+roll(.026)
        phase=rng.random((cnt,1))*pi2
        # The direction first sweeps over the scalp, then falls under gravity.
        az=start+(u-start)*(1.-(1.-t)**1.6)+bend*np.sin(pi*t)+.016*np.sin(2*pi*t+phase)+(.014+fly*.053)*np.sin(6.*t+phase)*t
        travel=t**.921
        ang=beta*(.106+.894*travel)
        delta=roll(.00166)
        r=volume+delta+.0091*np.sin(pi*travel)+.0021*np.sin(pi*t*2.39+phase)
        r+=.00273*travel
        r+=np.where(fly,.0041*(1-np.cos(4.31*t)),0)
        cr=np.sin(ang)
        s=np.sin(az);c=np.cos(az)
        x=(.0928+r)*cr*s-.007*(1.-travel)**2
        y=.004-(.1142+r)*cr*c+.013*(1.-travel)**2
        z=h0+(.1215+r)*np.cos(ang)+.0037*np.sin(6.3*t+phase)*travel
        y+=.0139*cyc(np.abs(s),.476,.976)*travel
        z+=.00141*np.sin(7.61*t+phase)*(.6+t)
        if a.n==22:
            x+=.00325*np.cos(17.6*base+4.88*t)*np.sin(pi*t)
            y-=.00371*np.sin(pi*t)*np.sin(15.41*base+5.06*t)
            z+=.0038*np.cos(18.*base+2.71*t)+.004739*np.sin(16.21*base+8.1*t)*np.sin(pi*t)
            z-=.0088*t**3*cyc(abs(base),.96,.66)*(1.-.721*fly)
        if a.n==4:
            z-=.0054*t**3*cyc(abs(base),.901,.627)
            z+=.0027*np.sin(17.*base+4.4*t)*np.sin(t*pi)
            y-=.0034*np.sin(5.87*t+22.3*base)*np.sin(pi*t)
            x-=.00188*np.cos(13.1*base+3.6*t)
        if a.n==35:
            y-=.00383*t**2
            z+=(.00416*np.sin(22.*base+1.021)+.00224*cos(19.18*base))*t**3
            x+=.0015*np.cos(13.7*base+7.3*t)
            y-=.0032*np.cos(27.*base-1.13*t)*np.sin(np.pi*t)
            z+=.00247*np.cos(18.*base-6.27*t)*np.sin(np.pi*t)
        if a.n in (31,32):
            z-=(.0069+.0029*cos(27*base))*t**3
            z+=.0031*np.sin(4.*t+phase)*np.sin(t*pi)
            y-=.0074*t**1.6
            x+=.00371*np.sin(5*t+phase)*t
        p=np.stack([x,y,z],2)
        origin=V((.041*sin(angle),-.051*cos(angle),.134))
        offset=np.stack([c,s*.967,.132*np.sin(7.*travel+phase)],2)
        r=width*(.013+.989*np.maximum(0.,1.-travel**2.22)**.931)*(.513+.488*cyc(t,0,.451))
        off=r[:,:,None]*offset
        v=np.stack([p-off,p+off],2).reshape(-1,3)-np.array(origin)
        vs=np.arange(v.shape[0]).reshape(cnt,count,2)
        fs=np.stack([vs[:,:-1,0],vs[:,:-1,1],vs[:,1:,1],vs[:,1:,0]],2).reshape(-1,4)
        shade=rng.choice(np.arange(7),cnt,p=[.15,.24,.201,.21,.103,.066,.03])
        obj=mesh(f'Fringe • {idx+1:02d}',v,fs,palette,root,loc=origin,mid=np.repeat(shade,count-1),smooth=True)
        if idx%3:obj.visible_shadow=False
        rate=1.113+rng.random()*1.716
        for f in Set.frames(3):
            t0=timeat(f)
            pulse=.217 if a.n==22 else .517 if a.n==35 else 1.
            drift=np.clip(motion[f-1,k],-.003,.003)
            put(obj,f,rot=(pulse*1.437*sin(rate*t0+idx)-288*drift,
                 pulse*(1.17*sin(4.163*t0-base*2)+.691*sin(rate*t0+.811*idx)),pulse*.671*sin(4.6*t0+idx)))
    if a.n==4:
        # The lining temporarily presses her hair to the brow. Release the
        # profile gradually as the rim moves from the crown to the nape.
        profile=[(1,.836,.839),(44,.832,.833),(55,.827,.834),(62,.819,.846),
                 (66,.85,.867),(69,.916,.882),(72,.933,.891),(75,.973,.921),
                 (78,.989,.957),(81,1.024,1.012),(84,.994,1.016),(90,1.,1.)]
        for f,axial,high in profile:
            root.scale=(.98+.02*axial,axial,high)
            key(root,f,'scale')
        for obj in list(a.skull.children_recursive):
            if not obj.name.startswith(('Layered taper','Groom foundation','Wind strands')):continue
            initial=np.asarray(obj.scale[:])
            for f,axial,high in profile:
                t=cyc(f,64.,85.)
                y=.787+.213*t
                sx=.834+.166*t
                height=high
                if obj.name.startswith('Wind strands'):
                    unfold=cyc(f,73.,83.)
                    y=.644+.356*unfold
                    sx=.699+.301*unfold
                    height=.588+.412*unfold
                obj.scale=initial*np.array([sx,y,height])
                key(obj,f,'scale')
    if a.n==35:temples(a,palette)
    if a.n==7:gust(a,palette)
    if a.n in (4,7):
        from windstrands import loose
        loose(a,palette)
    print('MEASURED FRINGE',len(locks)*cnt,'strands',len(locks),'locks',flush=True)

def temples(a,palette):
    # Break the old cone of thick locks into damp groups caught under the
    # elastic. Each free tip has a different endpoint near the ear lobe.
    for o in list(a.skull.children):
        if o.name.startswith('Temple locks'):hide(o)
    rng=np.random.default_rng(7442)
    for sign in [-1,1]:
        cnt=297
        u=np.linspace(0.,1.,19)[None,:]
        def rnd(scale):return rng.normal(0.,scale,(cnt,1))
        group=np.repeat(np.arange(11),27)[:,None]
        ratio=group*.1+rnd(.055)
        fly=(rng.uniform(0,1,(cnt,1))<.132)
        phase=group*1.69+rnd(.296)
        slope=np.sin(phase)*.0059+rnd(.0014)
        low=.0092-.0167*ratio+slope+rnd(.0045)+fly*rnd(.0081)
        fall=u*(1.-low/.078)
        z=.084-.078*fall+.00174*np.sin(phase+3.37*u)
        x=.069+.0059*ratio+.00291*np.sin(u*3.37+ratio)+.00244*u
        x+=.00119*np.cos(phase-2.68*u)+rnd(.0012)+.00083*np.sin(phase+4.92*u)
        y=-.0415+.0148*ratio-.0072*np.sin(u*3.27)+.0175*fall**2
        y+=.00548*np.sin(phase+3.52*u)*u**2+rnd(.000859)
        y+=u**2*(rnd(.00273)+.00151*np.cos(4.*phase)+rnd(.0073)*fly)
        # No broad pointed terminal. Both the grouping and the light break
        # apart below the compressed segment under the near strap.
        x+=.00342*cyc(z,.044,.017)*cyc(y,-.027,-.014)
        x-=.00157*cyc(z,.014,.0)
        wisp=cyc(z,.042,.003)
        x+=.0023*wisp+.00176*fly*wisp
        y+=.0028*wisp*np.sin(phase+2.7*u)+.00478*rnd(1.)*wisp
        z-=.00564*wisp*fly+.00297*wisp*rnd(1.)
        width=(.000155+rng.uniform(.0,.000146,(cnt,1)))*(.032+.97*(1.-u**1.95)**.899)
        width*=np.where(fly,.557,1.)
        p=np.stack([x*sign,y,z],axis=2)
        side=unitv(np.stack([.339*np.sin(phase+5.83*u),np.ones_like(z),.23*np.cos(phase+7.*u)],2))
        v=np.stack([p-width[:,:,None]*side,p+width[:,:,None]*side],axis=2).reshape(-1,3)
        ids=np.arange(len(v)).reshape(cnt,u.size,2)
        fs=np.stack([ids[:,:-1,0],ids[:,:-1,1],ids[:,1:,1],ids[:,1:,0]],2).reshape(-1,4)
        shades=rng.choice(6,cnt,p=[.24,.27,.187,.181,.084,.038])
        mesh('Damp temples • wisps',v,fs,palette,a.skull,smooth=True,mid=np.repeat(shades,u.size-1))

def gust(a,palette):
    # On the rooftop the gust catches a handful of crown hairs over the part.
    # Separate the lifted roots from the fine arcs that carry across the fringe.
    rng=np.random.default_rng(327455)
    count=37
    t=np.linspace(0,1,count)[None,None,:]
    u=np.linspace(0,1,count)[None,:]
    guides=[
       [[-24,8,157],[-20,1,168],[-25,-2,178],[-24,-8,186],[-11,-19,189],
        [6,-32,186],[19,-42,178],[31,-55,165],[40,-65,143],[51,-69,113]],
       [[-31,19,142],[-26,12,162],[-21,5,174],[-24,0,179],[-15,-8,185],
        [-1,-11,189],[21,-19,185],[42,-25,171],[67,-38,142],[76,-33,119]],
       [[-27,31,134],[-25,24,148],[-19,10,169],[-13,-2,183],[-6,-20,186],
        [11,-35,182],[36,-41,176],[49,-46,157],[58,-57,140],[62,-58,122]],
       [[31,-22,152],[37,-31,162],[31,-33,173],[18,-34,184],[-4,-23,186],
        [-28,-14,181],[-42,-4,172],[-56,23,149],[-71,31,113],[-83,36,76]]]
    for j,g in enumerate(guides):
        cnt=[22,9,6,5][j]
        base=curve(np.asarray(g,float)[None]*.001,count)
        phase=rng.uniform(-pi,pi,(cnt,1))
        fuzz=rng.uniform(0,1,(cnt,1))**2.64
        wander=.000565+.00577*fuzz
        shape=base+rng.normal(0,[.0025,.00311,.00119],(cnt,1,3))
        if j==0:
            shape[:,:,2]+=.00411*np.sin(pi*u)
        elif j==1:shape[:,:,0]-=.012*np.sin(pi*u)
        shape+=wander[:,:,None]*np.stack([np.sin(9.163*u+phase),np.sin(13.1*u+phase),np.cos(8.31*u+phase)],2)
        shape[:,:,2]+=np.sin(pi*u)*fuzz*rng.normal(0,.00683,(cnt,1))
        v=a.age[:,None,None]*.041667
        lift=np.sin(v*(3.13+j*.66)+u*3.03+phase*.387+j)*.00276
        swing=np.cos(v*(4.321-.317*j)+u*4.71+phase*.613-j*1.39)*.00317
        flow=np.sin(v*2.163+j+.64*phase)*np.cos(6*u+v*1.61)*.0029
        p=shape[None]+np.stack([swing,flow,lift],3)*cyc(t,.0,.39)[:,:,:,None]
        axis=unitv(np.gradient(p,axis=2))
        across=unitv(np.cross(axis,[.63,.764,.174]))
        side=unitv(np.cross(axis,across))
        wide=rng.uniform(.000047,.000141,(1,cnt,1))*(1.-u**2.14)*(.82-.523*fuzz)
        off=wide[:,:,:,None,None]*np.stack([across,side,-across,-side],3)
        verts=p[:,:,:,None]+off
        fs=np.concatenate([np.array(grid(4,count,True))+i*4*count for i in range(cnt)])
        shade=rng.choice([0,1,2,3,4],cnt,p=[.341,.296,.185,.114,.064])
        obj=surface('Crown • loop %02d'%(j+1),verts,fs,palette,a.skull,mid=np.repeat(shade,(count-1)*4),step=5)
        obj.visible_shadow=False
