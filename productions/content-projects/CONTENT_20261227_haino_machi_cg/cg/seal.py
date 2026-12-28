"""Close shot of the respirator. A recessed valve, flexible cheek seal and offset filters."""
from cvplayer import *
from ocular import mixrgb,shades

def rubber(a,o,mix):
    old=o.data.materials[0]
    mat0=old.copy()
    mat0.name='Silicone • graphite with rubbed edges'
    o.data.materials[0]=mat0
    t=mat0.node_tree
    bs=next(k for k in t.nodes if k.type=='BSDF_PRINCIPLED')
    bs.location=(1219,380)
    next(k for k in t.nodes if k.type=='OUTPUT_MATERIAL').location=(1554,427)
    attr=o.data.attributes.new(name='Compression',type='FLOAT',domain='POINT')
    attr.data.foreach_set('value',np.float32(mix.ravel()))
    q=newnode(t,'ShaderNodeAttribute',(-917,631))
    q.attribute_name=attr.name
    col=shades(t,q.outputs['Fac'],[(.0,'182c2d'),(.182,'203936'),(.382,'344b52'),
               (.561,'50676e'),(.765,'69858b'),(.97,'87a8ab')],-627,647)
    coord=newnode(t,'ShaderNodeTexCoord',(-1694,1196))
    noise=newnode(t,'ShaderNodeTexNoise',(-1328,1163))
    socket(noise,'Scale',617);socket(noise,'Roughness',.75);socket(noise,'Detail',2.81)
    t.links.new(coord.outputs['Object'],noise.inputs[0])
    ash=shades(t,noise.outputs[0],[(.26,'656f73'),(.51,'a5b9b9'),(.766,'c3c6c6'),(.788,'eaeadf')],-817,1183)
    scaled=mixrgb(t,col,ash,.28,26,911,'MULTIPLY')
    illum=mixrgb(t,scaled,(.421,.448,.484,1),.691,319,782,'MULTIPLY')
    t.links.new(illum,bs.inputs['Base Color'])
    t.links.new(scaled,bs.inputs['Emission Color'])
    socket(bs,'Emission Strength',.423*a.gain)
    socket(bs,'Metallic',.144)
    socket(bs,'Roughness',.467)
    socket(bs,'Specular IOR Level',.211)
    socket(bs,'Coat Weight',.063)
    socket(bs,'Coat Roughness',.412)
    socket(bs,'Sheen Weight',.014)

def seal(a,m):
    old=next(o for o in m.children if o.name.startswith('Silicone nose'))
    mm=old.data.materials[0]
    W=122
    P=np.array([v.co[:] for v in old.data.vertices]).reshape(-1,W,3)
    arc=np.arange(W)[None,:]*pi2/W
    P[:,:,1]-=.0071*np.maximum(-np.sin(arc),0.)**37*np.exp(-((P[:,:,2]-.001)/.0061)**2)
    H=115
    Q=curve(P.transpose(1,0,2),H).transpose(1,0,2)
    x,y,z=Q.transpose(2,0,1)
    g=cyc(-y,.023,.055)
    relief=np.exp(-((x/.00771)**2+((z+.0059)/.00711)**2)**1.27)
    y+=.00361*relief*g
    # Rolls at the mould parting line sit just outside the cheek, indenting
    # the upper half around the bridge. These two lines are real geometry.
    # Smooth the measured 497-pixel silhouette in bridge coordinates. The
    # outer mask must meet the skin without a visible hard plastic parting line.
    correction=np.interp(z,[-.053,-.023,-.004,.006,.019,.031,.036,.041,.045,.047,.0482,.0488],
        [1.,1.,.973,.964,.966,1.017,1.004,.934,.907,1.031,1.094,1.231])
    for _ in range(15):
        correction[1:-1]+=.327*(correction[2:]+correction[:-2]-2.*correction[1:-1])
    x*=correction
    for _ in range(16):
        Q[1:-1]+=.291*(Q[2:]+Q[:-2]-2.*Q[1:-1])
    y-=g*.00053*np.exp(-(x/.0104)**2)*cyc(z,.0,.027)
    # Shallow thumb depression and the rounded perimeter of the moulded lip.
    # Its upper crescent catches a secondary reflection of the factory light.
    rho=np.hypot(x/.00781,(z+.00554)/.00691)
    rim=np.exp(-((rho-1.12)/.327)**2)
    y+=g*(.00114*np.exp(-rho**4)-.00161*rim*cyc(z,-.0144,-.00216))
    air=np.hypot((np.abs(x)-.0231)/.0148,(z+.0221)/.0156)
    seat=np.exp(-((air-1.134)/.172)**2)*g
    y-=seat*.00171
    x*=1.+.064*cyc(z,.0363,.0483)
    shell=mesh('Compressed silicone • bridge',Q.reshape(-1,3),walls(H,W),mm,m,smooth=True)
    subdiv(shell,1);hide(old)
    lo=cyc(z,-.024,.044)
    mix=.418+.249*lo
    mix+=.229*np.exp(-(x/.00767)**2)*cyc(-y,.0,.042)*cyc(z,-.003,.031)
    mix-=.044*np.exp(-((z-.018)/.014)**2)
    mix+=.112*np.exp(-((abs(x)-.025)/.011)**2-((z+.009)/.009)**2)
    mix-=.343*relief*g
    mix+=.097*rim*cyc(z,-.0097,-.0017)*g-.103*seat
    mix-=.118*np.exp(-((abs(x)-.014)/.0094)**2-((z+.009)/.018)**2)*g
    mix-=.12*np.exp(-((abs(x)-.027)/.0118)**2-((z+.018)/.0093)**2)
    mix-=.086*cyc(y,-.043,-.009)*cyc(z,.042,.021)
    mix+=.055*cyc(y,-.012,-.003)*cyc(z,.051,.025)
    if a.edition not in ('signal3','signal4'):
        from mould import tint
        mix=tint(a,Q,mix)
    rubber(a,shell,np.clip(mix,0.,1.))
    inlay=mat('EPDM • rim','435865',.346,.21,.099*a.gain,grain=.351,scale=918,bump=.00019)
    lining=mat('EPDM • inner','18242a',.561,.04,.037*a.gain,grain=.219,scale=1741,bump=.00019)
    steel=mat('Blue steel • dull','344955',.379,.381,.1001*a.gain,grain=.325,scale=1294,bump=.000246)
    graphite=mat('Oxidised clip','183439',.323,.22,.074*a.gain,grain=.317,scale=497,bump=.00026)
    for j in (0,W//2):
        s=1 if j==0 else -1
        low=Q[14:-33,(j-s*4)%W].copy()
        low[:,0]-=(.00053+.00197*cyc(low[:,2],.013,.036))*s
        line('Sealing land',low,.000384,inlay,m,bz=False)
        line('Flange at the cheek',Q[19:-44,j]-[s*.00075,0.,0.],.000287,lining,m,bz=False)
    for o in list(m.children):
        if o.name.startswith(('Raised vent','Recess')):hide(o)
        if o.name.startswith('Embossed breathing slots'):
            o.location.z-=.01121
            o.location.y+=.00145
            o.scale.x*=.853
            o.data.materials[0]=steel
        if o.name.startswith('Filter assembly'):
            s=1 if o.location.x>0 else -1
            o.rotation_euler=deg((16.,0.,54.72*s))
            o.location.x=s*.01872
            o.location.y-=.00501
            o.location.z-=.00118
            o.scale.x*=.981
            o.scale.z*=1.049
            for b in o.children:
                if b.name.startswith('Seal'):b.data.materials[0]=steel
                if b.name.startswith('Honeycomb'):b.data.materials[0]=steel
                if b.name.startswith('Valve') and b.location.y>=-.001:b.data.materials[0]=inlay
            for u,diameter in [(-.0069,.0168),(-.0039,.0176)]:
                hoop('Cartridge • rib',(0.,u,0),diameter,.000652,inlay if u<-.005 else steel,o,(90,0,0),56)
        if o.name.startswith('Harness clip'):
            s=1 if o.location.x>0 else -1
            o.location.x=s*.0466
            o.location.y-=.00337
            o.location.z-=.00781
            o.scale.x*=.867
            for b in list(o.children):
                if b.name.startswith('Strap clamp'):b.data.materials[0]=graphite
                if b.name.startswith('Retainer'):b.data.materials[0]=inlay
                if b.name.startswith('Harness'):b.data.materials[0]=lining
            for z0 in np.linspace(-.009,.009,24):
                line('Webbing fibres',[(s*dx,-.00402,z0+.00017*sin(j+z0*318.)) for j,dx in enumerate(np.linspace(.00031,.019,19))],.000172,graphite,o,bz=False)
    # Four patches of ash, each much smaller than the lens housing.
    rng=np.random.default_rng(29)
    warm=mat('Ash • ochre','867e64',.831,.021,.083*a.gain,grain=.331,scale=1783,bump=.000241)
    for count in range(108):
        j=rng.integers(39,76);k=rng.integers(66,118)
        p=Q[j,k]
        if abs(p[0])<.011 or p[1]>-.024:continue
        r=rng.uniform(.000052,.000219)
        ball('Ash on silicone',p,(r,r*1.24,r*.73),warm if count%3 else lining,m,n=7,k=5)
    if a.edition not in ('signal3','signal4','signal5'):
        # Shift the focal plane 6 mm into the head to favour her lower lids
        # over the filters. Capture before changing any interpolated keys.
        lens=a.s.camera.data.dof
        curve0=[]
        for f in range(1,a.N+1):
            a.s.frame_set(f)
            curve0.append(lens.focus_distance)
        for f,value in enumerate(curve0,1):
            lens.focus_distance=value+.00642
            key(lens,f,'focus_distance')
        lens.aperture_fstop=12.12
        a.s.frame_set(1)
    print('Reshaped filter housings',flush=True)
