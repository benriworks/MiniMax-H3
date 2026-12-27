"""Seated pose of the heroine. Two cloth rails describe each sharply flexed knee."""
from cvplayer import *
from anatomy import Skeleton

def elbow(d,p,el,pos,s,k):
    # The hand hidden behind the handset must not pull the elbow out of frame.
    # The OpenCV landmarks follow the outside of the sleeve, not the joint.
    if 'sleeve_cues' not in d:
        cues=np.load(DATA/'wardrobe_22.npz')['measured']
        t=np.arange(len(cues))
        w=np.exp(-.5*((t[:,None]-t[None,:])/2.31)**2)
        d['sleeve_cues']=np.einsum('ft,tkc->fkc',w/w.sum(1,keepdims=True),cues)
    points=d['sleeve_cues'][k]
    m=d['camera'][k]@d['root'][k]
    film=d['film'][k]
    ray=lambda xy,z:m[:3,:3].T@((np.r_[(xy-film[:2])/film[2],1.]*z)-m[:3,3])
    depth=lambda v:(m[:3,:3]@v+m[:3,3])[2]
    end=cyc(k,93.,119.)
    shift=.021+.007*end
    p=p+[-.004*s,shift,.017]
    zi=depth(el)
    radius=.049*film[2]/zi
    xy=points[2+int(s>0)]+[-s*.86*radius,-.48*radius+.34*radius*end]
    # Small adjustments along the camera ray preserve arm length.
    r=ray(xy,zi)
    axis=(r-ray(xy,.0))/zi
    offsets=np.linspace(-.054,.049,50)[:,None]
    v=r+offsets*axis
    loss=((norm(v-p)-.285)/.014)**2+((norm(v-np.array(pos))-.255)/.014)**2+(offsets[:,0]/.048)**2
    weights=np.exp(-.5*(loss-np.min(loss))/.27)
    pt=weights@v/weights.sum()
    pt[0]=s*max(.191,abs(pt[0]))
    return p,.817*pt+.183*el

def seat(root,s,label,ma,seam):
    rails=[
       (.079,.035, .048,.047,-.021,.024),(.083,.076,.097,.108,-.074,.057),
       (.085,.079, .109,.184,-.112,.113),(.081,.075,.071,.266,-.141,.178),
       (.078,.073, .007,.352,-.166,.236),(.076,.070,-.057,.417,-.183,.297),
       (.073,.067,-.115,.476,-.193,.333),(.071,.064,-.165,.502,-.202,.351),
       (.071,.064,-.213,.513,-.209,.359),(.071,.064,-.253,.502,-.215,.357),
       (.071,.064,-.281,.473,-.221,.343),(.071,.064,-.303,.419,-.229,.315),
       (.072,.065,-.322,.37,-.238,.287),(.072,.063,-.352,.319,-.249,.261),
       (.071,.062,-.372,.269,-.257,.233),(.068,.059,-.387,.245,-.265,.212),
       (.066,.06,-.398,.227,-.271,.2),(.065,.055,-.401,.216,-.274,.193),
       (.063,.05,-.395,.207,-.278,.19),(.063,.045,-.389,.203,-.282,.186),
       (.061,.04,-.377,.196,-.291,.184),(.06,.039,-.371,.182,-.292,.18)]
    W=80
    H=len(rails)*4-3
    cx,width,yo,zo,yi,zi=curve(np.array(rails)[None],H)[0].T[:,:,None]
    t=np.arange(W)[None,:]*pi2/W
    u=np.linspace(0.,len(rails)-1.,H)[:,None]
    g=cyc(u,4.,11.)*cyc(u,20.,16.)
    # Fabric is stretched over the kneecap, gathered at the top of the gaiter.
    f=.021*np.sin(t*4.-u*.88)+.017*np.cos(9*t+u*.621+.481*s)
    f+=g*(.018*np.cos(4*t+1.77*u)+.021*np.sin(2.*t-2.06*u+1.07*s))
    f-=.052*cyc(u,7.5,12.)*np.exp(-((u-15.88+.748*np.cos(t*2.-.58*s)+.257*np.sin(3.*t))/.393)**2)
    f+=.039*np.exp(-((u-16.5+.711*np.cos(t*2.-.61*s))/.782)**2)
    f-=.041*np.exp(-((u-12.2+.918*np.cos(t)+.522*s)/.619)**2)*cyc(np.sin(t),-.27,.82)
    c=(1.+f)*np.cos(t)
    edge=(1.+np.sin(t)*(1.+f))*.5
    y=yo*edge+yi*(1.-edge)
    z=zo*edge+zi*(1.-edge)
    z+=(.0041*np.cos(t*4.+.317*u+s)+.0034*np.sin(t*2.-.96*u))*(.164+.8*cyc(u,10.,15.))
    z+=.0037*s*cyc(u,2.,6.)*cyc(u,13.,8.)
    x=cx*s+width*c
    x=s*(.002+.002*np.logaddexp(.0,(s*x-.002)/.002))
    p=np.stack((x,y,z),axis=2)
    o=mesh('Cargo trousers • '+label,p.reshape(-1,3),grid(W,H,True),ma,root,smooth=True)
    subdiv(o)
    # Sew along the outside seam, following the knee all the way to the hem.
    j=1 if s>0 else W//2-1
    for k,l in [(j,.000741),(j+s,.00037)]:
        pts=p[3:-3,k].copy()
        pts[:,0]+=s*.000189
        line('Topstitch • fell',pts,l,seam,root,bz=False)
    return o

def outside(obj,knee):
    mod=obj.modifiers.new('Relax at the knee','SHRINKWRAP')
    mod.target=knee;mod.wrap_method='NEAREST_SURFACEPOINT';mod.wrap_mode='OUTSIDE'
    mod.offset=.0027

def sleeves(root,sk,s,label,mats,knee,pose):
    cloth,welt,rib=mats
    profile=[(-.069,.012),(-.065,.032),(-.051,.055),(-.034,.066),
       (-.007,.073),(.034,.075),(.066,.071),(.114,.062),(.153,.058),
       (.211,.056),(.245,.058),(.268,.06),(.289,.058),(.317,.057),(.357,.053),
       (.401,.051),(.425,.051),(.445,.052),(.461,.049),(.472,.044),
       (.482,.038),(.491,.033),(.503,.032),(.512,.029)]
    W,H=76,123
    z,r=curve(np.array(profile)[None],H)[0].T[:,:,None]
    t=np.arange(W)[None,:]*pi2/W
    pinch=cyc(z,.021,.173)*cyc(z,.491,.457)
    drift=.436*np.sin(2*t+z*21.)+.311*np.cos(3*t-z*32.+s)
    f=.036*np.sin(5*t+z*17.+s*.36)+.022*np.sin(7*t-z*28.+drift)
    f+=.013*np.sin(10*t-z*16.+drift*1.5)+.011*np.sin(6*t-z*71.)
    # Short overlapping diagonal folds. No regular ridges around the arm.
    for i,(pos,slant,width,phase,amp) in enumerate([
       (.081,.03,.006,-.52,.057),(.133,-.047,.008,1.25,.096),(.221,.031,.008,1.09,.092),
       (.257,-.029,.008,-2.416,.083),(.296,.032,.009,-1.031,.12),(.326,.038,.011,-.764,.112),
       (.374,-.03,.008,2.13,.077),(.424,.021,.011,2.76,.115),(.458,-.011,.007,-1.11,.114)]):
        h=t*1.+phase*s+(.18*i-.72)
        x=(z-pos-slant*np.sin(h)-.006*drift)/width
        g=amp*(.61+.39*np.cos(h-.54))
        f+=g*(.84*np.exp(-((x-1.27)/1.36)**2)-1.18*np.exp(-(x**2)))
    f*=.626*cyc(z,-.061,.042)*cyc(z,.512,.466)+.48*pinch
    cut=.055+.041*np.sin(t+.21*s)+.0081*np.sin(2.*t+.485*s)
    f-=.028*np.exp(-((z-cut)/.00512)**2)+.028*np.exp(-((z-cut-.009)/.0076)**2)
    f+=.022*np.exp(-((z-cut-.004)/.0061)**2)
    f+=.031*np.sin(81*z-1.78*np.sin(t*2.-s*.21))*cyc(z,.021,.178)*cyc(z,.486,.421)
    x=(1.+f)*r*np.cos(t)
    y=(1.+f)*r*np.sin(t)
    v=z+.00644*pinch*np.cos(3*t+z*46.+.84*s)
    p=np.stack((x,y,v),axis=2)
    obj=mesh('Sleeve • '+label,p.reshape(-1,3),grid(W,H,True),cloth,root,smooth=True)
    sk.bind(obj,'arm',s)
    subdiv(obj);outside(obj,knee)
    for depth,rad,m in [(0.,.000844,cloth),(.0031,.000429,rib),(-.00341,.000406,rib)]:
        j=np.arange(W)
        pt=np.interp(cut[0]+depth,z[:,0],np.arange(H))
        row=np.floor(pt).astype(int)
        pos=p[row,j]+(p[row+1,j]-p[row,j])*(pt-row)[:,None]
        a=unitv(np.roll(pos,-1,axis=0)-np.roll(pos,1,axis=0))
        b=unitv(np.cross(a,p[row+1,j]-p[row,j]))
        c=np.cross(a,b)
        h=np.arange(7)[None,:,None]*pi2/7.
        center=pos+(.00037+rad*.74)*b
        tube=(center[:,None,:]+rad*(b[:,None,:]*np.cos(h)+c[:,None,:]*np.sin(h)))
        faces=grid(7,W+1,True)
        ob=mesh('Inset seam • shoulder',tube.reshape(-1,3),[tuple(k%(W*7) for k in face) for face in faces],m,root,smooth=True)
        sk.bind(ob,'arm',s);subdiv(ob)
    widths=[(.469,.036),(.478,.0365),(.482,.039),(.485,.0399),(.487,.0393),
            (.488,.0386),(.489,.03905),(.491,.0392),(.494,.039),(.516,.0376),
            (.535,.0353),(.538,.035),(.539,.0345),(.54,.0348),(.541,.0348),
            (.543,.034),(.544,.033),(.545,.031),(.544,.0285),(.541,.0261),(.536,.025)]
    def pull(i,a,p):
        r=1.+.016*cos(a*59.)+.016*cos(4*a-p.z*27.)+.019*sin(7*a+1.21*s+.127*i)
        r+=.033*cos(2.*a+.763*s)*sin(1.37+i*.13)+.053*ease(i,7.,15.)
        return V((p.x*r,p.y*r,p.z+.00284*sin(3.*a+.28*s)+.0015*sin(a*6.+.183*i)+.0031*cos(a+s*2.)*ease(i,2.,12.)+.0044*ease(i,3.,15.)))
    base=np.array([[tuple(pull(j,t,V((w*cos(t),w*sin(t),z)))) for t in angles(192)] for j,(z,w) in enumerate(widths)])
    track=[]
    # Approach the sleeve along the forearm, then rotate the inner wrist
    # opening to bisect the changing angle between wrist and forearm.
    ramp=cyc(np.arange(len(base)),2.,16.)[:,None,None]
    for pos,M,forward,ratio in pose:
        axis=M[:,2]
        aim=unitv(.407*axis+.593*forward)
        q=V(axis).rotation_difference(V(aim))
        target=np.array(q.to_matrix())@M
        local=base.copy()
        local[:,:,2]=(local[:,:,2]-.54)*ratio
        a=local@M.T
        local[:,:,2]=base[:,:,2]-.5497
        b=local@target.T
        v=a*(1.-ramp)+b*ramp
        track.append(v+pos)
    yoke=surface('Cotton sleeve • '+label,np.array(track),grid(192,len(base),True),rib,root,level=1,step=2)
    outside(yoke,knee)
    yoke.data.materials.append(welt)
    for face in yoke.data.polygons:
        if face.index//192 in (4,6,12,14):face.material_index=1

def fold(a,root,mats,d):
    cloth,welt,thread=mats
    rib=mat('Fine rib knit','393d3f',.847,grain=.554,scale=938,bump=.000212,luster=.041)
    pants=mat('Brushed cotton • warm grey','14191e',.871,.0,.004*a.gain,grain=.681,scale=589,bump=.000741,luster=.041)
    seam=mat('Trouser seam','202428',.875,.0,.004*a.gain,grain=.47,scale=473,bump=.00031)
    sk=Skeleton.__new__(Skeleton)
    sk.rig=next(o for o in root.children if o.type=='ARMATURE')
    sk.dims={'arm':(.285,.255),'leg':(.402,.405)}
    for o in list(root.children):
        if o.name.startswith(('Folded • ribbed cuff','Seam • cuff','Sleeve • ','Cargo trousers • ','Stitch • arm','Stitch • leg')):
            hide(o);o.name='Draft | '+o.name
    for s,name in [(-1,'R'),(1,'L')]:
        knee=seat(root,s,name,pants,seam)
        sleeves(root,sk,s,name,(cloth,welt,rib),knee,d['cuff'][s])
    from storeroom_dressing import dressing
    dressing()
