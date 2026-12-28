"""Geometric grey hair for the chemist. Swept crest, parting, temple curls,
fine loose hairs and a few long strands drifting out of the tangle.
The outer envelope comes from the tracked arc in cv_chemist.
"""
from cvplayer import *
def brush(a):
    for o in list(a.skull.children):
        if o.name.startswith(('Swept white hair','Temples • under hair')):hide(o)
    cloud=empty('Salt & silver • fine groom',parent=a.skull)
    rgb=['292523','3a3833','474945','5d6159','676f69','79827c','8e9692','9aa5a1','b3bcb7','ccd5d0','dfe5e0','f4f8f3']
    light=[.017,.025,.033,.052,.07,.095,.115,.122,.152,.183,.214,.248]
    layers=[]
    for j,c in enumerate(rgb):
        bias=1.29 if a.n in (33,34) else .826 if a.n==28 else .991
        m=mat('Filament + '+c,c,.511 if j<7 else .432,.078,glow=light[j]*bias*a.gain,luster=.054)
        bs=next(b for b in m.node_tree.nodes if b.type=='BSDF_PRINCIPLED')
        socket(bs,'Specular IOR Level',.259)
        layers.append(m)
    def scalp(theta,t):
        # The frontal parting starts well behind the top of the eye shield.
        sn=np.sin(theta);cs=np.cos(theta)
        hairline=.017+.023*cs+.061*cyc(cs,.21,.996)
        hairline+=.0034*np.sin(11*theta-.712)+.00246*np.sin(7*theta)
        hairline+=.00429*cyc(-cs,.08,.704)
        arc=np.arccos(np.clip((hairline-.039)/.12,-.995,.992))*(1.-t)
        r=np.sin(arc)
        x=.0785*sn*r-.0067*t*t
        y=.0048-.102*cs*r+.005*t*t
        z=.039+.114*np.cos(arc)-.0029*t
        if a.n in (28,30):
            z+=.0016*cyc(cs,.34,.92)*cyc(t,.45,.05)
            y+=.0034*cyc(cs,.34,.92)*cyc(t,.38,.06)
        return np.stack([x,y,z],axis=-1)
    nz,na=24,96
    q,t=np.meshgrid(np.arange(na)*pi2/na,np.linspace(.062,.999,nz))
    crown=scalp(q,t).reshape(-1,3)
    crown[:,1]+=.0031; crown[:,2]-=.0025
    if a.n in (28,30):
        # Keep the base of the part inside the crown at grazing angles.
        crown[:,2]+=.0187*cyc(-crown[:,1],.021,.072)*cyc(crown[:,2],.142,.081)
        crown[:,1]+=.0056*cyc(-crown[:,1],.043,.077)
    moss=mesh('Underpaint • greying roots',crown,grid(na,nz,True),layers[2],cloud,smooth=True)
    if a.n in (28,30):
        moss.data.materials[0]=layers[1]
        moss.location.y=.002
        moss.location.z=.0035
    subdiv(moss,1)
    def conform(obj):
        if a.n in (33,34):
            pad=next(o for o in a.s.objects if o.name.startswith('Behind the map'))
            mod=obj.modifiers.new('Rest against the map','SHRINKWRAP')
            mod.target=pad;mod.wrap_method='NEAREST_SURFACEPOINT';mod.wrap_mode='OUTSIDE';mod.offset=.00126
    conform(moss)
    # Guide family and fine ribbons. The same seed between shots preserves the parting.
    rng=np.random.default_rng(71481)
    marks=a.silver['theta'];outline=a.silver['contour']
    left,middle,right=(np.median(outline[lo:hi]) for lo,hi in [(13,38),(51,86),(102,126)])
    depth_push=.92 if a.n==28 else 1.
    swell=np.clip(np.array([left,middle,right]),.854,1.122)
    print('Contour radii',np.round(swell,3),flush=True)
    def fibers(kind,nlocks,n,strand_len,seed):
        rng=np.random.default_rng(seed)
        def gauss(scale):return rng.normal(0.,scale,(nlocks,1))
        def ran(lo,hi):return rng.uniform(lo,hi,(nlocks,1))
        no=nlocks*n
        u=np.linspace(0.,1.,strand_len)[None,:]
        def scatter(q,w):
            return np.repeat(q,n,axis=0)+rng.normal(0.,w,(no,1))
        if kind=='brush':
            az=ran(-1.51,1.51)
            lift=ran(.047,.441)
            sign=np.where(az>-.38,.989,-.868)
            ang=scatter(az,.027)
            t0=scatter(lift,.029)
            height=ran(.023,.038)*(.963-.278*abs(az))
            fly=rng.uniform(0.,1.,(no,1))<.056
            delta=scatter(az*.035+gauss(.012)+.0064+sign*ran(.003,.017),.00284)
            root=scalp(ang,t0)
            tip=scalp(ang+scatter(.496*sign,.121),scatter(ran(.591,.968),.039))
            tip[:,:,0]+=delta
            tip[:,:,1]+=scatter(ran(.031,.057),.0034)
            tip[:,:,2]+=scatter(gauss(.013)-abs(az)*.024,.0031)
            mid=(root+tip)*.5
            # A lifted wave that first rises, then curls towards the temples.
            mid[:,:,0]+=delta*.171-.0098*np.sin(ang*2.267)+.00528
            mid[:,:,1]-=scatter(ran(.0114,.0437),.0031)
            mid[:,:,2]+=scatter(height,.00311)+.00711+.0176*fly
            pin=.0036
        elif kind=='crest':
            az=ran(-1.308,1.144)
            ang=scatter(az,.044)
            sign=1.
            fly=rng.uniform(0.,1.,(no,1))<.141
            t0=scatter(ran(.062,.313),.041)
            root=scalp(ang,t0)
            tip=scalp(ang+scatter(ran(.087,.767),.073),scatter(ran(.64,.92),.065))
            tip[:,:,0]+=scatter(ran(.004,.049)+az*.026,.0051)
            tip[:,:,1]+=scatter(ran(.015,.041),.0046)
            tip[:,:,2]+=scatter(ran(-.006,.005),.0021)
            mid=(root+tip)*.5
            mid[:,:,0]+=scatter(gauss(.0095)-.0173+az*.0173,.0049)
            mid[:,:,1]-=scatter(ran(.0176,.0386),.00311)
            mid[:,:,2]+=scatter(ran(.013,.0333),.0037)+fly*.0166
            pin=.00277
        elif kind=='side':
            sign=rng.choice([-1.,1.],size=(nlocks,1))
            az=sign*ran(.809,2.989)
            ang=scatter(az,.024)
            t0=scatter(ran(.483,.953),.028)
            fly=rng.uniform(0.,1.,(no,1))<.071
            root=scalp(ang,t0)
            tip=scalp(ang+scatter(.136*sign,.048),scatter(ran(-.064,.025),.043))
            tip[:,:,0]+=scatter(sign*ran(.004,.027),.0041)
            tip[:,:,1]+=scatter(ran(-.004,.024),.0029)
            tip[:,:,2]+=scatter(ran(.003,.028),.0051)+.0265*cyc(-np.cos(ang),.847,-.083)
            mid=scalp(ang,.511*t0)
            mid[:,:,0]+=scatter(sign*ran(.0061,.019),.0023)+fly*scatter(sign*.0111,.002)
            mid[:,:,1]+=scatter(gauss(.0094),.00183)
            mid[:,:,2]+=scatter(gauss(.0051),.00241)
            pin=.00221
        elif kind=='hairline':
            az=ran(-1.294,1.294)
            ang=scatter(az,.0174)
            t0=scatter(ran(-.064,.112),.0122)
            sign=np.where(az>-.187,1.,-1.)
            fly=rng.uniform(0.,1.,(no,1))<.094
            root=scalp(ang,t0)
            tip=scalp(ang+scatter(.437*sign+gauss(.22),.039),scatter(ran(.274,.759),.041))
            tip[:,:,0]+=scatter(gauss(.0087),.0037)
            tip[:,:,1]-=scatter(ran(.004,.019),.0036)
            mid=(tip+root)*.5
            mid[:,:,0]+=scatter(.0056*sign+gauss(.0058),.0018)
            mid[:,:,1]-=scatter(ran(.011,.028),.0022)+fly*.0092
            mid[:,:,2]+=scatter(ran(.002,.019),.0025)+fly*.0039
            pin=.00221
        else:
            az=ran(-1.681,1.681)
            ang=scatter(az,.022)
            sign=np.where(az>-.13,1.,-1.)
            t0=scatter(ran(.144,.392),.026)
            root=scalp(ang,t0)
            tip=root.copy()
            fly=rng.uniform(0.,1.,(no,1))<.162
            tip[:,:,0]+=scatter(gauss(.0162),.0033)
            tip[:,:,1]-=scatter(ran(.0141,.0366),.00516)
            tip[:,:,2]-=scatter(ran(.017,.0424),.0044)
            mid=(tip+root)*.5
            mid[:,:,0]+=scatter(gauss(.009),.0028)
            mid[:,:,1]-=scatter(ran(.0097,.023),.0057)
            mid[:,:,2]+=scatter(ran(.008,.028),.0043)+fly*.00716
            pin=.0017
        # Interpolate the measured envelope on each side of the head. Pull
        # the farthest guide ends in, but leave the fine flyaways free.
        f=u[:,:,None]
        P=root*(1.-f)+tip*f+np.sin(pi*f)*(mid-(tip+root)*.5)
        ph=scatter(ran(0.,pi2),.471)
        twist=scatter(ran(5.9,11.87),.719)
        k=(pin+fly*.00224)*np.sin(.652*pi*u)**.937
        if a.n in (28,30):k*=.866
        P[:,:,0]+=k*(np.sin(twist*u+ph)+.348*np.cos(24*u+.816*ph))
        P[:,:,1]+=k*(np.cos(twist*u+.743*ph)+.684*np.sin(18*u-.607*ph))
        P[:,:,2]+=k*(np.cos(1.247*twist*u+ph)+.487*np.sin(17*u+1.107*ph))
        side=P[:,:,0]
        ratio=np.interp(np.arctan2(side,P[:,:,2]-.044),marks,outline)
        sidebias=np.where(side<0.,swell[0],swell[2])
        P[:,:,0]*=1.-(.243*(1.-ratio)+.281*(1.-sidebias))*cyc(abs(side),.052,.098)
        P[:,:,2]+=.03631*(swell[1]-1.)*cyc(P[:,:,2],.108,.184)
        P[:,:,0]-=np.sign(side)*np.maximum(0.,abs(side)-.1067)*(.672-.222*fly)
        P[:,:,2]-=np.maximum(0.,P[:,:,2]-(.197 if a.n==28 else .193))*(.741-.209*fly)
        P[:,:,1]-=np.maximum(0.,P[:,:,1]-.097)*.814
        P[:,:,1]-=.00273*cyc(-P[:,:,1],.032,.092)
        # Keep the visor itself clear.
        if kind in ('hairline','fray'):
            P[:,:,1]+=.00324*cyc(P[:,:,2],.093,.064)
        elif kind=='side':
            P[:,:,2]+=.0153*cyc(-P[:,:,1],.011,.061)*cyc(P[:,:,2],.103,.012)
            P[:,:,2]+=.0041*cyc(np.abs(P[:,:,0]),.064,.094)*cyc(P[:,:,2],.104,.034)
        crown=cyc(P[:,:,2],.119,.194)
        P[:,:,0]+=crown*(.0028-.0076*np.sin(P[:,:,0]*26.014))
        P[:,:,2]-=crown*(.0086+.00691*cyc(np.abs(P[:,:,0]),.041,.003))
        d=np.abs(P[:,:,0])
        body_curve=cyc(P[:,:,2],.088,.155)
        P[:,:,2]+=body_curve*(.0059+.00087*cyc(d,.061,.002)-.0206*cyc(d,.024,.133))
        # Lift the temples, preserve the darker roots and clear the broad forehead.
        if a.n==28:
            rise=.0198*cyc(-P[:,:,1],.037,.091)*cyc(P[:,:,2],.064,.107)*cyc(P[:,:,2],.17,.112)
            P[:,:,2]+=rise*cyc(d,.083,.049)
            P[:,:,1]+=.0091*cyc(P[:,:,2],.081,.149)*cyc(-P[:,:,1],.033,.10)
            P[:,:,0]+=.0081*cyc(P[:,:,2],.09,.151)*cyc(-P[:,:,1],.013,.086)
        if kind in ('brush','crest'):
            P[:,:,2]+=fly*.00471*cyc(P[:,:,2],.105,.144)*np.sin(pi*u)
            P[:,:,0]-=.0122*cyc(P[:,:,2],.129,.183)*np.sin(1.58*u)
            P[:,:,0]+=fly*.0056*np.sin(twist*u+3.715)*u
        if kind=='side':
            P[:,:,2]-=.00581*cyc(-P[:,:,1],.028,.079)
        P[:,:,0]*=1.-.027*body_curve+.0463*cyc(P[:,:,2],.116,.062)
        if kind=='side':
            P[:,:,0]+=np.sign(P[:,:,0])*.00184*cyc(P[:,:,2],.124,.067)
            P[:,:,2]-=.0193*cyc(P[:,:,2],.14,.066)*cyc(-P[:,:,1],-.046,.015)
        P[:,:,1]+=.00334*cyc(P[:,:,2],.149,.07)*cyc(-P[:,:,1],.012,.067)
        if a.n in (33,34):
            P[:,:,1]*=.952
            P[:,:,0]*=.979
            P[:,:,2]-=.0053*cyc(P[:,:,2],.14,.051)
        P[:,:,2]-=.0046*cyc(P[:,:,2],.155,.176)*cyc(np.abs(P[:,:,0]),.04,.0)
        P[:,:,2]+=.0043*cyc(P[:,:,2],.112,.171)*cyc(np.abs(P[:,:,0]),.016,.063)
        if a.n in (28,30):
            # The crest follows the parting up over the forehead, turns toward
            # his right temple, then rolls away from the lenses. Keep the
            # darker base visible behind wisps in front of the top rim.
            x,y,z=(P[:,:,i] for i in range(3))
            front=cyc(-y,.001,.064)
            fine=cyc(np.abs(x),.097,.024)
            lift=cyc(z,.05,.125)*cyc(z,.195,.159)
            if kind=='fray':
                y+=.0149*u*lift*front
                z+=.0241*u*lift*front
                x-=.0167*lift*front*u
            if kind in ('hairline','brush','crest'):
                z+=(.0067 if a.n==28 else .0053)*front*lift*(.521+.479*fine)
                y+=.0081*front*cyc(z,.194,.136)*cyc(z,.043,.101)
                x-=.0251*cyc(z,.114,.162)*front*cyc(u,.1,.77)
            path=cyc(z,.098,.151)
            z+=path*(-.0044+.0081*cyc(abs(x),.078,.011)+.0025*np.sin(x*84.71-1.781))
            if kind=='hairline':
                x+=.0027*front*lift*np.sin(5.71*u-.838)
                z-=(.0081 if a.n==28 else .0037)*front*lift*cyc(u,.68,.01)
                y-=.0027*front*lift*cyc(u,.68,.01)
            if kind=='crest':
                x-=.0263*path*np.sin(1.377*pi*u)*cyc(abs(x),.089,.051)
                z+=.0031*path*np.sin(pi*u)
            if a.n==30:
                x-=.0033*path*np.sin(28.1*x-1.671)
                z+=.0054*path*cyc(abs(x),.068,.006)+.0042*path*np.sin(46*x+1.066)
            x+=.0127*path*cyc(abs(x),.085,.012)*cyc(z,.143,.189)
            y+=.0047*path*cyc(-y,.014,.09)
            # The reduced lateral volume exposes the temples as he turns.
            x*=1.-(.034 if a.n==28 else .108)*cyc(abs(x),.029,.113)
            if kind=='side':z-=.0043*cyc(z,.11,.044)
        axis=unitv(np.gradient(P,axis=1))
        orient=np.stack([np.cos(ph),.569*np.sin(1.36*ph),np.sin(ph)],axis=2)
        width=unitv(np.cross(axis,orient))
        size=rng.uniform(.000049,.000156,(no,1))
        if kind in ('brush','side','crest'):
            thick0=rng.uniform(0.,1.,(no,1))<.197
            size*=1.+(2.41 if kind!='crest' else 1.147)*thick0
        if kind=='fray':size*=.821
        size*=np.where(fly,.676,1.)
        strip=width*(size*(.04+.96*(1.-u**2.148)))[:,:,None]
        points=np.stack([P-strip,P+strip],axis=2).reshape(-1,3)
        rr=np.arange(no*strand_len,dtype=np.int32).reshape(no,strand_len)[:,:-1].ravel()*2
        faces=np.stack([rr,rr+1,rr+3,rr+2],axis=1)
        bright=scatter(ran(4.8,10.18),1.46)+.609*fly+(.821 if a.n>=30 else -.431)
        if a.n==28:bright=bright-.89*cyc(-P[:,:-1,1],.024,.068)*cyc(P[:,:-1,2],.168,.119)
        shadow=(.216+.784*cyc(u,.0,.412)) if kind in ('brush','hairline') else (.491+.509*cyc(u,.0,.173))
        if kind=='fray':shadow=.417+.527*cyc(u,.0,.637)
        if a.n in (28,30):
            body=.5+.5*np.sin(49.6*P[:,:-1,0]+.98*np.cos(10*P[:,:-1,1]))
            arc=cyc(P[:,:-1,2],.117,.179)
            dark=cyc(-P[:,:-1,1],.011,.073)*(1.-arc)
            bright=bright+arc*(.341+body*1.203)-dark*(1.461 if a.n==28 else 1.946)
            if kind=='side':bright-=.926
            if kind=='fray':bright-=1.227
        pigment=np.clip(np.rint(bright*shadow[:,:-1]),0,len(layers)-1).astype(int)
        # A standalone mesh is several times faster to build with foreach_set.
        name={'crest':'Asymmetric parting','brush':'Crown • lifted','hairline':'Fine roots • hairline','side':'Temple curls','fray':'Wisps above the goggles'}[kind]
        data=bpy.data.meshes.new(name)
        data.vertices.add(len(points));data.vertices.foreach_set('co',np.float32(points).ravel())
        data.loops.add(faces.size);data.loops.foreach_set('vertex_index',faces.astype(np.int32).ravel())
        data.polygons.add(len(faces));data.polygons.foreach_set('loop_start',np.arange(0,faces.size,4,dtype=np.int32))
        for m in layers:data.materials.append(m)
        data.polygons.foreach_set('material_index',pigment.astype(np.int32).ravel())
        data.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
        data.update()
        o=bpy.data.objects.new(name,data);Set.group.objects.link(o);o.parent=cloud
        if kind in ('fray','hairline'):
            o.visible_shadow=False
            o.shape_key_add(name='Rest • curls')
            h=o.shape_key_add(name='Air over crown',from_mix=False)
            q=points.reshape(no,strand_len,2,3).copy()
            q[:,:,:,0]+=(.00266*u**1.34*np.sin(4.0*ang+1.539*u))[:,:,None]
            q[:,:,:,2]+=(.00133*u*np.sin(2.1*ang+u*3.62))[:,:,None]
            h.data.foreach_set('co',np.float32(q).ravel())
            for i in range(1,a.N+1,3):
                h.value=.49+.26*sin(i*.133)+.185*sin(i*.269-1.32)
                key(h,i,'value')
        o['strands']=no
        conform(o)
        return no
    total=0
    for args in [('brush',153,22,19,9401),('crest',106,18,19,887),('side',166,20,17,11924),('hairline',127,17,15,91191),('fray',97,8,17,1109)]:
        if a.n in (28,30) and args[0]=='fray':args=('fray',103,5,17,1109)
        total+=fibers(*args)
    if a.n in (28,30):
        from silver_fine import tousle
        total+=tousle(a,cloud,layers)
    print('White crown',total,'strands',flush=True)
