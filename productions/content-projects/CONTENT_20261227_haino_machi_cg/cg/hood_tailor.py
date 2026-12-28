"""A bias-cut hood with an unbroken binding, and a softer gathered neckline."""
from cvplayer import *


def smooth_ring(p):
    # Circular only around the circumference. The opening stays a free edge.
    for _ in range(5):
        p=p*.312+np.roll(p,1,axis=2)*.344+np.roll(p,-1,axis=2)*.344
    for _ in range(3):
        p[:,1:-1]+=.299*(p[:,:-2]+p[:,2:]-2.*p[:,1:-1])
    return p


def fold(a,section,band):
    f=a.age[:,None,None]
    t=np.linspace(0.,1.,28)[None,:,None]
    q=np.arange(84)[None,None,:]*pi2/84.
    side=np.sin(q);high=np.cos(q)
    retracted=cyc(f,76.,88.)
    release=cyc(f,79.,94.)
    # Soften the rolling shadows on the crown before she reaches up. Keep
    # the small area caught between her fingertip and the thumb unchanged.
    grip=cyc(f,40.,50.)*cyc(f,81.,74.)*cyc(side,.277,-.452)*cyc(high,-.884,-.396)*cyc(t,.487,.16)
    active=1.-grip
    source=section.copy()
    X,Y,Z=section.transpose(3,0,1,2)
    soft=smooth_ring(source)
    weight=(.826-.324*cyc(f,40.,58.)+.221*retracted)*active
    section+=(soft-section)*weight[...,None]
    # A rounded but slightly peaked crown. Long, small folds bend under
    # tension at the outer edge. Along the central seam the seam allowance
    # shows through the raised fleece as a shallow ridge with shaded edges.
    early=cyc(f,73.,55.)*active
    crown=cyc(high,-.14,.83)*cyc(t,.91,.542)
    cusp=np.exp(-np.square(side/.116))*cyc(high,.53,.897)
    tuck=np.exp(-np.square((np.abs(side)-.161)/.078))*cyc(high,.57,.914)
    root=cyc(t,.045,.352)*cyc(t,.836,.57)
    shift=(cusp*.00814-tuck*.00362)*(.31+.69*root)
    shoulder=cyc(np.abs(side),.52,.981)*cyc(high,-.621,-.24)
    # Relax the upper left-hand folds without altering the tracked fingers.
    X+=early*(-.00463*side*shoulder-.00611*side*cyc(high,-.144,.736)*root)
    wave=t+.035*np.sin(4.*q+.38)+.014*np.cos(9*q-7*t)
    pleat=.00127*np.cos(55.*wave+.16*f*.081)*np.sin(pi*t)**.719
    pleat+=.00184*np.cos(37.1*t+7.*q)*np.sin(pi*t)
    bias=early*(pleat+shift+.00267*crown)
    X+=bias*side
    Y-=bias*cyc(t,.38,.074)
    Z+=bias*high
    # Slide over the ears and let the two sides roll out into a soft rim.
    # The centre is already under the nape while the sides are falling.
    free=cyc(t,.656,.13)*cyc(high,-.785,-.106)
    u=cyc(f,76.,88.)*free
    X-=(.103*X)*u
    Y+=(.0127+.0122*np.sin(pi*t))*u
    Z-=u*(.0236+.0117*side**2)
    # Turn the outer boundary inwards with a convex profile. High corners
    # of an unrolled cut make sharp points after a fast release.
    border=cyc(t,.291,.0)*cyc(high,-.816,-.183)*cyc(f,76.,85.)
    X-=.00879*side*border
    Y-=.0063*high*border
    Z-=.0124*border
    Z+=.0089*release*cyc(t,.512,.167)*cyc(high,-.711,-.189)
    ear=cyc(side,.126,.926)*cyc(high,-.884,.039)*cyc(t,.633,.205)*cyc(f,76.,83.)*cyc(f,96.,86.)
    Y+=.036*ear
    X-=.0152*ear
    Z-=.046*ear
    soft=smooth_ring(section.copy())
    d=cyc(f,77.,88.)*cyc(t,.906,.086)
    section+=.813*d[...,None]*(soft-section)
    if hasattr(a,'yoke'):
        settle(a,section,side,high,t,f)
    rim=band.reshape(a.N,84,8,3)
    rim+=(section[:,0]-source[:,0])[:,:,None,:]
    # Retain the author's vertex order as the binding rolls backwards.
    centre=section[:,0]
    turn=cyc(f,76.,86.)[:,:,:,None]
    rim[:]=centre[:,:,None,:]+(rim-centre[:,:,None,:])*(1.+.188*turn)
    assert np.isfinite(section).all()
    return section


def settle(a,section,side,high,t,f):
    # She lifts the crown of the hood. The bottom of the binding stays at
    # the base of the throat, then turns outward and rests on the shoulder.
    x,y,z=section.transpose(3,0,1,2)
    near=cyc(-high,.297,.92)
    at_throat=near*cyc(t,.61,.077)
    k=cyc(f,77.,88.)
    roll=np.sin(6.4*t*pi)
    X=.119*side+.0044*high*cyc(t,.491,.0)
    Y=-.115-.013*roll+.217*t+.083*(1.+high)
    Z=.474+.049*np.sqrt(side**2+.0021)-.0233*t+.00487*roll
    Z=Z+.0049*side+.0037*np.cos(t*19.+7.1*side)-.0021*k+.021*cyc(f,86.,72.)
    x+=at_throat*(X-x)
    y+=at_throat*(Y-y)
    z+=at_throat*(Z-z)
    z+=.0135*cyc(-high,.718,.976)*np.abs(side*1.99)*cyc(t,.342,.029)
    # After the crown clears her head let the upper part roll open,
    # showing the warm sky along its rim. Fold the bag up at the nape.
    open_back=cyc(f,79.,88.)*cyc(t,.697,.139)*(1.-near)
    outer=.1345+.0096*roll+.0031*np.sin(t*31.-side*4.)
    XX=side*outer+.0085*cyc(high,.2,.86)*np.sin(t*pi*1.9)
    YY=.124*high+.006+.167*t-.0087*np.sin(t*pi*5.1)
    ZZ=.571+.020*high-.111*t-.00631*roll-.025*near
    ZZ=ZZ+.009*np.cos(10.42*side+3.3*t)+.014*cyc(-side,.37,.881)
    x+=open_back*(XX-x)
    y+=open_back*(YY-y)
    z+=open_back*(ZZ-z)
    # The fold on her left flares open; the far corner is compressed by
    # the wrist, and drops slightly later than the near corner.
    x+=.0103*open_back*cyc(side,.211,.951)
    y-=.0164*open_back*cyc(side,.42,.996)
    z-=.0027*open_back*cyc(side,.22,.941)
    # A local height field of the two moving sleeve heads. Supersample the
    # grid texels before smoothing their upper envelope. Give the outer
    # faces and the folded edge a little room for the lining thickness.
    g=.004
    def tex(p):
        return p/g+[56.,43.]
    ctrl=a.yoke.copy()
    envelope=np.zeros((len(ctrl),113,90),'f')+.31
    sx,sy,sz=ctrl.transpose(2,0,1)
    j,i=np.rint(tex(ctrl[:,:,:2])).astype(int).transpose(2,0,1)
    ix,iy=np.where((j>=0)&(j<113)&(i>=0)&(i<90)&(np.abs(sx)<.177))
    np.maximum.at(envelope,(ix,j[ix,iy],i[ix,iy]),sz[ix,iy])
    for d in [1,2,1,2]:
        envelope=np.maximum(envelope,np.maximum(np.roll(envelope,1,axis=d),np.roll(envelope,-1,axis=d)))
    for _ in range(3):
        for d in [1,2]:
            envelope=.432*envelope+.284*(np.roll(envelope,1,axis=d)+np.roll(envelope,-1,axis=d))
    w,h=tex(section[...,:2]).transpose(3,0,1,2)
    u=np.clip(np.floor(w).astype(int),0,111)
    v=np.clip(np.floor(h).astype(int),0,88)
    a0=np.clip(w-u,0.,1.)
    b0=np.clip(h-v,0.,1.)
    layer=np.arange(len(x))[:,None,None]
    L=envelope[layer,u,v]*(1.-a0)+envelope[layer,u+1,v]*a0
    H=envelope[layer,u,v+1]*(1.-a0)+envelope[layer,u+1,v+1]*a0
    floor=L+(H-L)*b0+.0115
    margin=floor-z
    move=.5*(margin+np.hypot(margin,.0065))
    for _ in range(5):
        m=move
        q=.56*m+.22*(np.roll(m,-1,axis=2)+np.roll(m,1,axis=2))
        q[:,1:-1]+=.25*(q[:,2:]+q[:,:-2]-2.*q[:,1:-1])
        move=np.maximum(q,m-.00052)
    z+=move*cyc(z,.276,.359)
    # A slight tuck at the nape leaves space for her thumb after release.
    pinch=cyc(-side,.546,.958)*cyc(t,.431,.021)*cyc(f,87.,102.)
    x+=.0225*pinch
    z-=.014*pinch*cyc(z,.541,.575)
    return section


def channel(a,body,section,top,rib,seam):
    # Where the inner facing folds back over the front, turn the free edge
    # into the yoke. An extra row tucked below the chest closes the V.
    if hasattr(a,'yoke'):
        face=section[:,0,30:55]
        v=np.linspace(0.,1.,19)[None,:,None]
        across=np.linspace(-1.,1.,25)[None,None,:]
        m=cyc(abs(across),.91,.336)
        cover=np.repeat(face[:,None],19,1)
        cover[:,:,:,0]*=1.-.074*v
        cover[:,:,:,1]+=v*(.023-.017*m)-.00219*np.sin(v*pi)*m
        cover[:,:,:,1]+=.0154*cyc(v,.531,1.)
        cover[:,:,:,2]-=v*(.092-.012*m)
        cover[:,:,:,2]+=.0026*np.sin(8.117*across+14.2*v)*m
        shield=surface('Hood • facing under throat',cover,grid(25,19),top,body,level=1)
        thick(shield,.00164)
    # Twin lines of running stitch on the rolling edge. Positive normals
    # face outward at the centre and follow the warp as the hood falls.
    h=section
    axis=unitv(np.gradient(h,axis=1))
    tangent=unitv(np.roll(h,-1,axis=2)-np.roll(h,1,axis=2))
    N=unitv(np.cross(tangent,axis))
    if N[0,3,0,2]<0:N*=-1
    fabric=mat('Hood • lockstitch','525462',.827,.013,grain=.584,scale=402,bump=.000217)
    ink=mat('Hood • pressed seam','1d1f27',.871,grain=.191,scale=181,bump=.00032)
    for i,radius,m in [(2,.00104,ink),(3,.00057,fabric)]:
        p=h[:,i]+N[:,i]*.0013
        p=np.concatenate([p,p[:,:1]],axis=1)
        trace('Hood • topstitch',p,radius,m,body,k=5)
    for j in [1,83]:
        path=h[:,:21,j,:]+.00174*N[:,:21,j,:]
        trace('Seam • twin needle',path,.00062,ink,body,level=1,k=5)
    s=a.s
    for key,factor in [('Golden edge',1.14),('Window return',1.47),('Sky return',1.588)]:
        if key in s.objects:s.objects[key].data.energy*=factor
    s.view_settings.exposure+=.098

def fall(x,y,z,d,s,c):
    # Smooth across the chest and gather towards the armpits. Keep the
    # original bottom hem and the outer edge of the pocket in place.
    front=cyc(s,-.019,-.624)
    high=cyc(z,.266,.421)
    normal=cyc(z,.076,.226)*cyc(z,.525,.391)
    control=cyc(z,.094,.242)*cyc(z,.516,.454)*front
    y0=y.copy()
    # Local average along the body axis, leaving the shoulder line intact.
    for _ in range(4):
        y0[9:-9]+=.21*(y0[:-18]-2.*y0[9:-9]+y0[18:])
    y+=.86*control*(y0-y)
    gathered=cyc(np.abs(x),.061,.172)
    d*=1.-.773*control
    d+=normal*(.0029*np.cos(113.*x+14.31*z-.74*np.cos(61.*z))+.00383*np.cos(151.*x-31.02*z))*gathered
    d-=.00347*normal*front*np.exp(-((x-.208*z+.018)/.014)**2)
    side=cyc(np.abs(c),.55,.957)
    x+=.0085*c*side*high
    z+=.0121*side*high
    y+=.00421*front*high
