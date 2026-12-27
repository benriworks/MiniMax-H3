"""Short wet locks and stray fibres over Nagi's crown and the nape of her neck."""
from cvplayer import *

def comb(root,front=True):
    for o in list(root.children_recursive):
        if o.name.startswith(('Wind tips','Hair • lifted','Wind blown','Feathered temple')):
            hide(o)
    rng=np.random.default_rng(38147)
    tones=['06090d','0b1014','0d151b','141e24','1b2b36','25404b']
    pal=[]
    for j,c in enumerate(tones):
        m=mat('Soaked lock • '+c,c,.381-.023*j,.018,grain=.149,scale=1354,luster=.028)
        bs=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
        socket(bs,'Anisotropic IOR Level',.621)
        socket(bs,'Specular IOR Level',.117+.035*j)
        socket(bs,'Coat Weight',.057)
        socket(bs,'Coat Roughness',.18)
        pal.append(m)
    # Centre-part broken into clumps. A broader strand marks the mass of a wet
    # tuft. Tapered fibres follow with small independent kinks and curved tips.
    count=22;seeds=156 if front else 137
    k=39
    def g(std):return rng.normal(0.,std,(seeds,1,1))
    def delta(std):return rng.normal(0.,std,(seeds,k,1))
    sun=np.linspace(-pi,pi,seeds,endpoint=False)[:,None,None]+g(.018)
    side=np.sin(sun);face=np.cos(sun)
    t=np.linspace(0,1,count)[None,None,:]
    h=.036 if front else .033
    fringe=cyc(face,.493,.836)
    end=-.028+.024*face+.091*fringe
    end+=.059*np.exp(-((face-.26)/.494)**2)
    end+=.0057*np.sin(19.61*sun)+.0067*np.cos(9.*sun+.34)+g(.0071)
    end=end+delta(.0047)
    if front:end+=.013*fringe-.0055*np.exp(-((face-.68)/.16)**2)
    else:end-=.017*np.maximum(.0,-face)
    end+=.0045*cyc(face,-.652,-.91)
    free=(rng.random((seeds,k,1))<.113).astype(float)
    end-=free*.0078
    end=np.clip(end,-.061,.125)
    nick=delta(.0026)+g(.0026)
    phi=g(3.34)+delta(.263)
    ang=np.arccos((end-h)/.1265)*(.054+.946*t**.905)
    a=sun+.234*(1-t)**2+.087*t*np.sin(3.*sun)
    a=a+g(.051)*np.sin(pi*t)+.018*np.sin(7.61*t+phi)+delta(.021)*(.31+.69*t)+.012*free*np.sin(7.1*t+phi)
    height=(.0057+g(.00387))*np.sin(pi*t)+nick+.0017*np.sin(8*t+phi)+.00231*free
    height+=.00219*(1-t)**2+free*t*t*.00747
    height+=np.sin(pi*t)*(.00314*np.cos(9.17*t+phi)+.0024*np.sin(13.*t-phi)+.00277)
    height+=.00161*np.sin(14.*t+phi)*np.sin(t*pi)**.636
    si=np.sin(ang);ca=np.cos(a);sa=np.sin(a)
    x=(.0943+height)*si*sa-.008*(1-t)**2
    y=.0087-(.1145+height)*si*ca+.019*(1.-t)**2
    z=h+(.1277+height)*np.cos(ang)+.0014*np.cos(9.*t+phi)*t
    # Ease the ends away from the temples. Longer at the nape.
    y+=.0181*t*t*np.exp(-((face-.493)/.296)**2)+.0094*t*t*np.maximum(0.,-face)
    z+=.0024*np.sin(t*3.03+phi)
    high=z>.1639
    z[high]=.1639+.0061*np.tanh((z[high]-.1639)/.0061)
    if not front:
        # Sideburns to the front of the ear. The lower hairline is brushed
        # behind the helix where the upper strap turns towards the crown.
        low=cyc(z,.087,.014)
        keep=cyc(abs(x),.054,.082)*cyc(y,-.082,-.023)*cyc(y,.097,.022)
        y+=low*keep*(.048*cyc(y,-.029,.014)-.014)
        z+=.027*low*keep*cyc(y,.070,.001)
        x*=1.-.179*low*keep
    sp=np.stack([x,y,z],-1)
    rad=rng.uniform(.000082,.000284,(seeds,k,1))*(1.-.42*free)
    rad[:,0]=.002978;rad[:,1]=.001193;rad[:,2]=.000863
    taper=(.017+.972*(1.-t**1.94)**.927)*(.27+.73*cyc(t,0.,.387))
    q=rad*taper
    offset=np.stack([ca*q,sa*q,.471*np.sin(11.72*t+phi)*q],-1)
    vv=np.stack([sp-offset,sp+offset],axis=-2).reshape(-1,3)
    ix=np.arange(len(vv)).reshape(-1,count,2)
    fs=np.stack([ix[:,:-1,0],ix[:,:-1,1],ix[:,1:,1],ix[:,1:,0]],axis=-1).reshape(-1,4)
    base=rng.choice(len(tones),size=(seeds,k),p=[.182,.337,.219,.147,.093,.022])
    base[:,0]=rng.choice([0,1,2],size=seeds)
    base[:,3]=rng.choice([2,3,4,5],size=seeds)
    obj=mesh('Swept crown • damp hairs',vv,fs,pal,root,smooth=True,mid=np.repeat(base.ravel(),count-1))
    obj.visible_shadow=True
    print('Crown',seeds*k,'strands',flush=True)

def harness(mask):
    # The two straps originally intersected the skin. Re-route one over the
    # ear and the lower one around the jaw, returning behind the hairline.
    for o in mask.children:
        if o.name.startswith('Mask elastic'):hide(o)
        if o.name.startswith('Metal bridge'):
            o.scale.x*=1.294
            o.scale.z*=1.063
            o.location.y-=.00122
        if o.name.startswith('Rivet'):
            o.location.x*=1.289
            o.location.y-=.00119
            o.location.z+=.00189
        if o.name.startswith('Filter assembly'):
            o.scale.x*=1.106;o.scale.y*=1.078;o.scale.z*=1.144
            o.location.x*=1.062
            o.location.z+=.0033
    rubber=mat('Rubber strap • buckled','293638',.633,grain=.296,scale=516,bump=.000124)
    piping=mat('Braid • mask','405154',.533,grain=.839,scale=477,bump=.000253)
    metal=mat('Keeper • metal','516366',.307,.63)
    for s in (-1,1):
        for j in (0,1):
            ctrl=[(.065,-.012,-.002),(.073,-.002,.002),(.077,.006,.012),(.080,.021,.031),
                (.083,.036,.048),(.084,.049,.069),(.084,.067,.081),(.082,.088,.09),(.063,.129,.057),(.026,.149,.061)] if not j else [
                (.064,-.009,-.004),(.071,-.001,-.004),(.076,.012,-.002),(.077,.027,-.005),(.079,.047,-.007),
                (.081,.079,-.004),(.079,.094,-.004),(.068,.136,-.002),(.029,.165,.004)]
            pts=curve(np.asarray(ctrl)[None],91)[0]
            pts[:,0]*=s
            tangent=unitv(np.gradient(pts,axis=0))
            across=unitv(np.cross(tangent,[s,0.,0.]))
            h=.00611 if not j else .0046
            strips=pts[:,None]+np.linspace(-h,h,5)[None,:,None]*across[:,None]
            o=mesh('Binding • respirator',strips.reshape(-1,3),grid(5,len(pts)),rubber,mask,smooth=True)
            thick(o,.00146);subdiv(o,1)
            for offset in [-1,1]:
                side=pts+.871*h*offset*across+[.00078*s,0.,0.]
                line('Edge of strap',side,.000384,piping,mask,0,bz=False)
        box('Band clasp',(.072*s,-.002,.0005),(.0044,.015,.017),metal,mask,.0017,rot=(14,0,-21*s))

def crop_crown(a):
    """Match the compressed crop above the wet hairline, keeping the eyes fixed."""
    for o in list(a.skull.children):
        if o.name.startswith(('Crown lock','Breeze','Flagged lock')):
            hide(o)
        elif o.name.startswith('Short cut • underlayer'):
            o.scale=(.968,.928,.752)
            o.location.z=.0124
        elif o.name.startswith('Fitted hairline'):
            o.scale=(1.014,.979,.787)
            o.location.z=.0177
        elif o.name.startswith('Swept crown • damp hairs'):
            o.scale=(.977,.918,.758)
            o.location.z=.0129
        elif o.name.startswith('Locks • at the nape'):
            o.scale=(1.062,.978,.941)
            o.location.z+=.00321
    for m in bpy.data.materials:
        if m.name.startswith(('Soaked lock • ','Keratin • ','Groom ')):
            bs=next((b for b in m.node_tree.nodes if b.type=='BSDF_PRINCIPLED'),None)
            if not bs:continue
            socket(bs,'Roughness',.481)
            socket(bs,'Coat Weight',.016)
            socket(bs,'Specular IOR Level',.128)
            socket(bs,'Anisotropic IOR Level',.368)
