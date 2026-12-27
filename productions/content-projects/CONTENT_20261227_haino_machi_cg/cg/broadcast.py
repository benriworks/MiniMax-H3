"""A navy collarless news jacket, tucked bob and small lapel microphone."""
from cvplayer import *

# Measured in the desk frame, in degrees and mm. Solve simultaneously
# for fingertip projection, contact with the script, and inter-hand gap.
FOLD=np.array([[-1.86876,-1.68556,1.19048,-2.05725,1.71604,-8.15291],
               [-4.96625,2.96671,.86623,-4.59166,-1.25350,-11.59836]])

def fold(a,d,j,v):
    from mathutils import Euler
    x=FOLD[j]
    rot=np.asarray(Euler(np.radians(x[:3])).to_matrix())
    r=d['hands'][0,j,:3,:3]
    pts=(v*[.939,.966,.944])@r.T@rot.T+.001*x[3:]
    if not j:
        z=v*1000.
        # Draw the thumb back over the opposite index knuckle.
        w=cyc(z[:,:,0],14.,33.)*np.clip((-z[:,:,1]-15.)/19.,0.,1.)
        pts+=w[:,:,None]*[0.,.00170166,.00028573]
    return pts@np.linalg.inv(r).T

def style(a,measured):
    # Profile offsets from the registered median hair outline. Track the
    # asymmetry of the bob between the side part and the tucked right ear.
    root=next(o for o in a.skull.children if o.name.startswith('Side part'))
    objects=[o for o in root.children_recursive if o.type=='MESH']
    blocks=[]
    for ob in objects:
        v=np.empty(3*len(ob.data.vertices),np.float32)
        ob.data.vertices.foreach_get('co',v)
        blocks.append(v.reshape(-1,3).astype(float))
    sides=np.asarray(measured['envelope'])
    zq=np.arange(-30,128,3)
    orig=np.vstack(blocks)*1e3
    margin=[]
    for z in zq:
        section=orig[np.abs(orig[:,2]-z)<3.,0]
        margin.append(np.percentile(section,[.2,99.8]))
    observed=sides[210-zq]
    desired=np.where(np.abs(observed)[:,1:2]>60,observed,margin)
    change=np.clip(desired-margin,-14.,14.)
    K=np.exp(-.5*((zq[:,None]-zq)/9.8)**2)
    change=K@change/K.sum(1)[:,None]
    print('Bob • cross-sections (mm)',np.round(change[::9],1),flush=True)
    for obj,p in zip(objects,blocks):
        x,y,z=p.T
        weight=cyc(abs(x),.047,.093)
        off=np.where(x<0,np.interp(z*1000,zq,change[:,0]),np.interp(z*1000,zq,change[:,1]))
        x+=.00084*weight*off
        z+=.00131*cyc(z,.093,.14)-.0063*cyc(z,.019,-.043)
        x-=.0038*cyc(z,.088,.156)
        y+=cyc(z,.064,-.001)*cyc(abs(x),.046,.088)*.0094
        z+=.0076*cyc(x,-.054,-.003)*cyc(z,.121,.154)*cyc(x,.071,.006)
        z+=.00139*cyc(-y,.031,.088)*cyc(z,.064,.091)*cyc(z,.128,.087)
        obj.data.vertices.foreach_set('co',np.float32(p.ravel()));obj.data.update()
    for m in bpy.data.materials:
        if not m.name.startswith('Blow dry '):continue
        bs=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
        socket(bs,'Specular IOR Level',.254)
        socket(bs,'Anisotropic IOR Level',.498)
        socket(bs,'Coat Weight',.052)
    # Comb a displaced fan from the part over the right temple. The separated
    # ends curl behind the ear, with a short stray at every few wisps.
    shade=['1a1310','221c18','2f2720','352a21','413530','513f2e','604f42','86715a']
    mats=[mat('Chestnut • '+c,c,.411-.013*j,.077,grain=.13,scale=711,bump=.000071,luster=.043)
          for j,c in enumerate(shade)]
    for j,m in enumerate(mats):
        bs=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
        socket(bs,'Specular IOR Level',.197+.0241*j)
        socket(bs,'Anisotropic IOR Level',.677)
    rng=np.random.default_rng(19597)
    for side in (-1,1):
        n=987 if side<0 else 2245
        t=np.linspace(0,1,32)[None]
        def g(scale):return rng.normal(.0,scale,(n,1))
        u=np.linspace(.0,1.,n)[:,None]
        lift=.00255*np.sin(17*u)+g(.0015)
        phase=g(3.02)
        u+=.017*np.cos(97*u)+g(.0154)
        first=-.033+.0052*u+g(.0013)
        h=.106+.053*u+lift
        if side>0:
            x=first+(.135+.004*u)*np.sin(1.588*t)
            z=h+.0125*np.sin(pi*t*1.51)-(.063+.021*u)*t**1.86
            y=-.089+.051*u-(.005+.0074*u)*np.sin(pi*t)+.081*t**4
        else:
            x=first-.068*np.sin(1.671*t)-.0026*u
            z=h-.053*t+.009*np.sin(pi*t)-.021*t**2.
            y=-.085+.052*u+.067*t**2.35
        x+=.0026*np.sin(7.*t+phase)+side*.0036*np.sin(27*u)*np.sin(pi*t)
        y+=g(.00175)+.00211*np.cos(7.71*t+phase)+lift
        z+=.00171*np.sin(5.141*t+phase)
        p=np.stack([x,y,z],2)
        axis=unitv(np.gradient(p,axis=1))
        normal=unitv(p-[.0,.006,.037])
        sidewise=unitv(np.cross(axis,normal))
        width=rng.uniform(.000081,.000266,(n,1))
        width[::13]*=3.43
        width=width*(.016+.976*np.sin(pi*t)**.521)
        v=sidewise*width[:,:,None]
        points=np.stack([p-v,p+v],2)
        ix=np.arange(n*t.size*2).reshape(n,t.size,2)
        quads=np.stack([ix[:,:-1,0],ix[:,:-1,1],ix[:,1:,1],ix[:,1:,0]],2).reshape(-1,4)
        coloridx=rng.choice(8,n,p=[.17,.21,.18,.145,.144,.087,.049,.015])
        o=mesh('Fan • forehead',points.reshape(-1,3),quads,mats,root,smooth=True,mid=np.repeat(coloridx,t.size-1))
        o.visible_shadow=False


def jacket(a,d):
    body=a.head.parent
    root=body.parent
    for ob in list(body.children):
        if ob.name.startswith(('Lapel','Edge • raised','Fold','Shirtfront','Lavalier','Windscreen','Sweatshirt','Jacket • seam')):
            hide(ob)
    for ob in list(root.children):
        if ob.name.startswith(('Sleeve •','Stitch • arm')):hide(ob)
    shell=mat('Suit • marine serge','263451',.812,grain=.751,scale=853,bump=.000173,luster=.067)
    welt=mat('Tonal welt • jacket','2a3751',.737,grain=.441,scale=862,bump=.000154,luster=.037)
    dark=mat('Under lapel • piping','121b2c',.891)
    knit=mat('Thin knit • cobalt','263253',.885,grain=.739,scale=1128,bump=.000277,luster=.029)
    pearl=mat('Pearl • champagne','dbc29e',.212,.187,.044)
    # Remove the notch in the former double lapels. A flat bound front
    # follows the almost straight lines either side of the presenter's blouse.
    points=np.array([
        [.093,.002,.146,.171,.082],[.162,.003,.158,.173,.083],[.239,.009,.164,.171,.087],
        [.285,.016,.171,.173,.09],[.35,.027,.179,.177,.093],[.395,.033,.182,.173,.087],
        [.45,.042,.173,.177,.081],[.477,.046,.156,.182,.067],[.496,.049,.143,.181,.052],
        [.51,.049,.135,.166,.049],[.523,.051,.121,.153,.047],[.536,.052,.111,.125,.042],
        [.549,.048,.093,.089,.035],[.562,.046,.077,.057,.027],[.566,.045,.072,.046,.022]])
    z,lapel,D,w,back=curve(points[None],131)[0].T[:,:,None]
    t=np.linspace(.0,1.,72)[None,:]
    l=np.linspace(.0,1.,36)[None,:]
    ease_neck=cyc(z,.379,.537)
    for side in (-1,1):
        # Offset the shoulder cap to follow the two different measured widths.
        level=np.rint(609.-1000*z).astype(int).clip(0,434)
        margin=side*d['suit'][level,0 if side<0 else 1]*.001
        delta=np.clip(np.nan_to_num(margin,nan=.183)-.197,-.027,.019)
        reach=w+cyc(z,.558,.492)*cyc(z,.271,.465)*delta*.584+.00313*np.exp(-((z-.499)/.029)**2)
        x0=lapel-.00534*cyc(z,.451,.528)+.0018*np.cos(57*z+2.91*side)*cyc(z,.543,.29)
        theta=t*pi*.862
        x=side*(x0*np.cos(t*pi*.861)**2+(reach-x0*(1.-np.sin(theta)))*np.sin(theta))
        x*=1.-.84*cyc(t,.649,1.)
        y=.019-(D+.019)*np.cos(np.minimum(t/.589,1.)*pi*.5)**1.186
        y+=back*cyc(t,.52,1.)
        y+=.00191*np.sin(5.4*t+z*29.+side)
        hem=.00147*np.cos(15.*t+z*84.)+.00281*np.sin(14.*t+z*38.-side*.82)
        y+=hem*cyc(z,.551,.324)
        x+=side*.00234*np.sin(46*t+z*26)*cyc(z,.523,.412)
        z1=z+.00219*np.sin(13*t+z*18)*cyc(t,.14,.72)-.00971*cyc(z,.485,.553)*cyc(abs(x),.057,.14)
        panel=np.stack([x,y,z1],2)
        fs=grid(t.size,len(z))
        if side<0:fs=[q[::-1] for q in fs]
        g=mesh('Jacket panel • '+str(side),panel.reshape(-1,3),fs,shell,body,smooth=True)
        thick(g,.00249);subdiv(g,1)
        line('Binding • turned',panel[:,0],.00128,welt,body,1,bz=False)
        line('Shadow • inside facing',panel[:,0]+[-side*.0016,.00124,0],.00121,dark,body,1,bz=False)
    # Extend the knit panel below the neckline. The small U-shaped binding
    # and the two sternomastoid ridges are kept from the blocked performance.
    for o in body.children:
        if o.name.startswith(('Blouse','Top binding')):o.data.materials[0]=knit
    u=np.linspace(-1.,1.,39)[None,:]
    H=np.linspace(.152,.455,45)[:,None]
    h=H+u*u*.0036
    x=.064*u+H*.0
    y=-.152-.021*np.exp(-((H-.382)/.082)**2)+.016*u*u+.00103*np.sin(14*u+35*H)*cyc(H,.427,.339)
    o=mesh('Knit inset',np.stack([x,y,h],2).reshape(-1,3),grid(u.size,len(H)),knit,body,smooth=True)
    subdiv(o,1)
    black=mat('Lavalier • black nickel','171a24',.393,.693)
    steel=mat('Lavalier • highlight','5d6066',.347,.499)
    p=V((.0464,-.1787,.434))
    box('Mic clip',p,(.012,.009,.0189),black,body,.00116,rot=(10,0,-9))
    ball('Mic • foam',p+V((-.0031,-.0066,.0098)),(.0064,.0061,.0091),dark,body,n=16,k=10)
    line('Mic • curved clip',[p+V(q) for q in [(.003,-.003,.011),(.006,-.007,.005),(.004,-.008,-.003),(-.006,-.006,-.003)]],.00091,steel,body)
    for o in a.skull.children:
        if o.name.startswith('Ear stud'):
            o.scale*=.718;o.data.materials[0]=pearl
            o.location.z-=.01721
            o.location.x*=1.046
            o.location.y+=.00224
    # The two outermost edges of the throat follow the inner line of the
    # jacket. Bridge the open side with a short, curved upright facing.
    for v in a.s.objects['Neckline'].data.vertices:
        x,y,z=v.co
        u=min(1.,abs(x)/.04)
        s0=1. if x>0 else -1.
        v.co.x+=s0*.00471*u**2*ease(z,.474,.508)*ease(z,.582,.551)
        v.co.y-=.00474*u**3*ease(z,.478,.533)
    neck=a.s.objects['Neck']
    for p in neck.data.vertices:
        x,y,z=p.co
        q=ease(z,.527,.551)*ease(z,.613,.57)
        p.co.x*=1.+.124*q;p.co.y-=.00441*q
    a.s.objects['Seat'].location.z+=.015
    pen=a.s.objects['Pen']
    pen.location.x-=.064
    pen.location.y-=.023
    pen.location.z-=.00171
    sleeves(a,shell,welt,dark)

def sleeves(a,main,seam,lining):
    measured=np.load(DATA/f'joints_19_{a.input}.npz')
    assert measured['uid']==a.data['sha']
    P=measured['P']
    root=a.head.parent.parent
    T=np.linalg.inv(measured['root'])
    width=52
    for k,side in enumerate((1,-1)):
        A=P[:,11+k];E=P[:,13+k];W=P[:,15+k]
        A=A.copy()
        A[:,0]-=.0187*side+.008
        A[:,2]+=.0185 if side<0 else .0133
        E=E.copy()
        E[:,0]+=-.00783+side*.0023
        E[:,2]-=.0098
        W=W.copy()+.001*FOLD[1-k,3:]
        # Follow the curve from the forearm to the metacarpals, where the
        # palms rest against the thin stack of paper.
        W[:,2]+=.00127
        W[:,0]-=.00741*side
        # Separate the front of the cuff from the hand and show the pale
        # inner welt only at the inside of the wrist.
        knots=[];radii=[]
        for u,r in [(-.239,.008),(-.166,.028),(-.104,.042),(-.033,.053),(.092,.051),
             (.33,.051),(.61,.048),(.724,.055),(.807,.052),(.864,.056),(.948,.057),
             (1.,.055),(1.068,.054),(1.152,.054),(1.314,.048),(1.63,.044),
             (1.858,.041),(1.93,.039),(1.98,.038),(2.,.036),(2.012,.034),(2.012,.029),
             (2.008,.025),(2.001,.0213),(1.971,.0206),(1.94,.021)]:
            if u<1.:
                p=A+(E-A)*u
                p[:,2]-=.019*sin(pi*max(u,.0))
            else:
                p=E+(W-E)*(u-1.)
                p[:,0]+=side*.0128*ease(u,1.55,1.987)*ease(u,2.035,1.831)
                p[:,1]-=.00465*ease(u,1.291,1.796)*ease(u,2.018,1.854)
                p[:,2]-=.00628*ease(u,1.011,1.625)*ease(u,2.021,1.833)
            knots.append(p);radii.append(r*.957)
        ids=np.arange(24)
        path0=np.stack(knots,axis=1)
        path=curve(path0[:,ids],103)
        tangent=unitv(np.gradient(path,axis=1))
        ex=unitv(np.cross(tangent,[0.,.17,-1.]))
        ey=unitv(np.cross(tangent,ex))
        radius=np.interp(np.linspace(0,len(ids)-1,103),np.arange(len(ids)),np.array(radii)[ids])
        g=np.linspace(0.,1.,path.shape[1])[None,:,None]
        t=np.arange(width)[None,None,:]*pi2/width
        length=g+.0123*np.sin(3*t+2.1*g)+.00472*np.cos(4*t-6.58*g)
        d=.00185*np.sin(9.05*t+19.*g)+.00177*np.cos(34.61*g+4.*t)
        d+=(.00265*np.cos(103*length+.49)+.00096*np.sin(197*length+2*t))*np.exp(-((g-.396)/.126)**2)
        d+=.00174*np.sin(89.*length+6.*t)*np.exp(-((g-.736)/.123)**2)
        d+=.00093*np.cos(69.3*length+.472)*np.sin(11*t+4*g)
        r=radius[None,:,None]+d*cyc(g,.891,.709)
        x=r*np.cos(t);y=r*np.sin(t)
        points=path[:,:,None,:]+x[:,:,:,None]*ex[:,:,None,:]+y[:,:,:,None]*ey[:,:,None,:]
        # A sleeve can flatten on the edge of the desk.
        points[:,:,:,2]=np.maximum(.82674+.00472*cyc(-points[:,:,:,1],.361,.4),points[:,:,:,2])
        coords=transform(T,points.reshape(a.N,-1,3))
        fs=grid(width,len(radius),True)
        ids=[]
        for i in range(len(radius)-1):
            for j in range(width):
                ids.append(2 if i>=91 else 1 if i in (81,82) or j in (24,25) else 0)
        sleeve=surface('Navy sleeve '+str(side),coords,fs,[main,seam,lining],root,mid=ids,level=1,step=3)
        thick(sleeve,.00145)
        sleeve.modifiers[-1].material_offset=2


def dress(a):
    measured=np.load(DATA/'office_19.npz')
    assert measured['uid']==a.data['sha']
    style(a,measured)
    jacket(a,measured)
    from dexterity import tailor
    hands=np.load(DATA/f'cloth_19_{a.input}.npz')
    assert hands['sha']==a.data['sha']
    tailor(a,hands)
