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
    socket(bs,'Emission Strength',.528*a.gain)
    socket(bs,'Metallic',.144)
    socket(bs,'Roughness',.479)
    socket(bs,'Specular IOR Level',.201)
    socket(bs,'Coat Weight',.041)
    socket(bs,'Coat Roughness',.369)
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
    y-=g*.00074*np.exp(-(x/.0095)**2)*cyc(z,.0,.027)
    shell=mesh('Compressed silicone • bridge',Q.reshape(-1,3),walls(H,W),mm,m,smooth=True)
    subdiv(shell,1);hide(old)
    lo=cyc(z,-.024,.044)
    mix=.418+.249*lo
    mix+=.229*np.exp(-(x/.00767)**2)*cyc(-y,.0,.042)*cyc(z,-.003,.031)
    mix-=.044*np.exp(-((z-.018)/.014)**2)
    mix+=.112*np.exp(-((abs(x)-.025)/.011)**2-((z+.009)/.009)**2)
    mix-=.282*relief*g
    mix-=.118*np.exp(-((abs(x)-.014)/.0094)**2-((z+.009)/.018)**2)*g
    mix-=.12*np.exp(-((abs(x)-.027)/.0118)**2-((z+.018)/.0093)**2)
    mix-=.086*cyc(y,-.043,-.009)*cyc(z,.042,.021)
    mix+=.055*cyc(y,-.012,-.003)*cyc(z,.051,.025)
    rubber(a,shell,np.clip(mix,0.,1.))
    inlay=mat('EPDM • rim','778e96',.413,.15,.167*a.gain,grain=.351,scale=918,bump=.00019)
    lining=mat('EPDM • inner','18242a',.561,.04,.037*a.gain,grain=.219,scale=1741,bump=.00019)
    steel=mat('Blue steel • dull','516e72',.389,.423,.147*a.gain,grain=.325,scale=1294,bump=.000246)
    for j in (0,W//2):
        s=1 if j==0 else -1
        low=Q[14:-33,(j-s*4)%W].copy()
        low[:,0]-=(.00053+.00197*cyc(low[:,2],.013,.036))*s
        line('Sealing land',low,.000384,inlay,m,bz=False)
        line('Flange at the cheek',Q[19:-44,j]-[s*.00075,0.,0.],.000287,lining,m,bz=False)
    for o in list(m.children):
        if o.name.startswith(('Raised vent','Recess')):hide(o)
        if o.name.startswith('Embossed breathing slots'):
            o.location.z-=.00576
            o.data.materials[0]=steel
        if o.name.startswith('Filter assembly'):
            s=1 if o.location.x>0 else -1
            o.rotation_euler=deg((13.,0.,48.3*s))
            o.location.x=s*.02285
            o.location.y-=.00279
            o.location.z+=.00237
            for b in o.children:
                if b.name.startswith('Seal'):b.data.materials[0]=steel
                if b.name.startswith('Honeycomb'):b.data.materials[0]=steel
                if b.name.startswith('Valve') and b.location.y>=-.001:b.data.materials[0]=inlay
            for u,diameter in [(-.0069,.0168),(-.0039,.0176)]:
                hoop('Cartridge • rib',(0.,u,0),diameter,.000652,inlay if u<-.005 else steel,o,(90,0,0),56)
        if o.name.startswith('Harness clip'):
            s=1 if o.location.x>0 else -1
            o.location.x=s*.0447
            o.location.y-=.00327
            o.location.z-=.00611
            for b in list(o.children):
                if b.name.startswith('Strap clamp'):b.data.materials[0]=inlay
                if b.name.startswith('Harness'):b.data.materials[0]=lining
            for z0 in np.linspace(-.009,.009,24):
                line('Webbing fibres',[(s*dx,-.00402,z0+.00017*sin(j+z0*318.)) for j,dx in enumerate(np.linspace(.00031,.019,19))],.000186,inlay,o,bz=False)
    # Four patches of ash, each much smaller than the lens housing.
    rng=np.random.default_rng(29)
    warm=mat('Ash • ochre','867e64',.831,.021,.083*a.gain,grain=.331,scale=1783,bump=.000241)
    for count in range(108):
        j=rng.integers(39,76);k=rng.integers(66,118)
        p=Q[j,k]
        if abs(p[0])<.011 or p[1]>-.024:continue
        r=rng.uniform(.000052,.000219)
        ball('Ash on silicone',p,(r,r*1.24,r*.73),warm if count%3 else lining,m,n=7,k=5)
    print('Reshaped filter housings',flush=True)
