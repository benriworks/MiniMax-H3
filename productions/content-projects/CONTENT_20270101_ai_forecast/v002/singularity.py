"""An imagined sequence of successive AI designs for the New Year episode.

RGB rendering only. No pre-rendered images. All progress and random phases are
functions of the playhead, so separate cuts can be rendered out of order.
"""
from functools import lru_cache
from math import cos, sin, pi, exp
import cv2 as cv
import numpy as np
from PIL import Image

W,H=1080,1920
AA=cv.LINE_AA
TAU=2*pi
CYAN=(48,202,255)
VIOLET=(162,135,255)
GOLD=(255,163,49)
PEARL=(255,248,218)
SUN=(255,209,99)
WHITE=(248,254,255)


def _s(a,b,t):
    q=min(1.,max(0.,(t-a)/(b-a)))
    return q*q*(3.-2.*q)


def _point(x,y):
    return (round(x),round(y))


def _col(rgb,v):
    return tuple(min(255,max(0,int(k*v))) for k in rgb)


def _lerp(a,b,f):
    return tuple(x+(y-x)*f for x,y in zip(a,b))


def _fog(shape,seed):
    rng=np.random.default_rng(seed)
    h,w=shape
    layer=np.zeros((h,w),np.float32)
    for n in [4,9,17,36,77,153,303]:
        cloud=rng.standard_normal((n,round(n*w/h)),dtype=np.float32)
        layer+=cv.resize(cloud,(w,h),interpolation=cv.INTER_CUBIC)*(4/n)**.53
    return layer


@lru_cache(maxsize=1)
def _space():
    """Violet and blue gas layered behind the translucent network."""
    rng=np.random.default_rng(27)
    h,w=H//2,W//2
    v,u=np.mgrid[0:h,0:w].astype('f')
    u=(u-w*.5)/w
    v=(v-h*.42)/w
    neb=_fog((h,w),272)
    wisps=_fog((h,w),314)
    belt=np.exp(-((v+.49*u+.126*neb)**2)*8.)
    torus=np.exp(-((np.hypot(u,v)-.56-.059*wisps)**2)*62.)
    noise=np.maximum(0,1.55+neb*.65+wisps*.56)
    base=np.empty((h,w,3),'f')
    base[:]=(3,6,24)
    for density,col in ((noise**2*belt,(2,3,7)), (torus*(1.25+.59*wisps)**2,(5,2,9)),
                        (np.exp(-np.square(3*v+u))*np.maximum(neb+.43,0)**2,(1,9,11))):
        base+=density[...,None]*np.array(col,'f')
    img=cv.resize(np.clip(base,0,255).astype('uint8'),(W,H),interpolation=cv.INTER_CUBIC)
    grains=rng.normal(0,1.55,(H,W)).astype('int16')
    img=np.clip(img.astype('int16')+grains[...,None],0,255).astype('uint8')
    x=rng.integers(0,W,15200)
    y=rng.integers(0,H,15200)
    values=(rng.random(len(x))**5*131)[:,None]
    img[y,x]=np.clip(img[y,x]+values*np.array([.72,.85,1.]),0,255)
    for j in range(430):
        x,y=int(rng.integers(0,W)),int(rng.integers(0,H))
        color=WHITE if j%4 else SUN
        cv.circle(img,(x,y),1 if j%7 else 2,_col(color,.3+.54*rng.random()),-1,AA)
    return img


@lru_cache(maxsize=12)
def _grad(col):
    y,x=np.mgrid[-192:192,-192:192].astype('f')/192
    dist=x*x+y*y
    z=np.maximum(0,np.exp(-dist*4.2)*(1-dist))
    return (z[...,None]*np.array(col,'f')).astype('uint8')


def _glow(out,x,y,rad,color,gain=1.,aspect=1.):
    if gain<.006 or rad<1:return
    rx,ry=int(rad),max(1,round(rad*aspect))
    x,y=_point(x,y)
    xa,xb=max(x-rx,0),min(x+rx,W)
    ya,yb=max(y-ry,0),min(y+ry,H)
    if xb<=xa or yb<=ya:return
    g=cv.resize(_grad(color),(2*rx,2*ry))
    p=out[ya:yb,xa:xb]
    cv.addWeighted(p,1,g[ya-y+ry:yb-y+ry,xa-x+rx:xb-x+rx],gain,0,dst=p)


def _flare(out,x,y,r,color,gain):
    if r<1 or gain<.03:return
    _glow(out,x,y,r*3,color,.57*gain)
    _glow(out,x,y,r*5,color,.52*gain,.052)
    _glow(out,x,y,r*1.4,color,.79*gain)
    _glow(out,x,y,r*.54,WHITE,1.82*gain)
    if gain>.6:
        for a in (.09,1.66):
            dx,dy=cos(a)*r,sin(a)*r
            cv.line(out,_point(x-dx,y-dy),_point(x+dx,y+dy),_col(WHITE,min(1,gain*1.75)),1,AA)
        cv.circle(out,_point(x,y),max(1,round(r*.11)),WHITE,-1,AA)


@lru_cache(maxsize=4)
def _sphere(n):
    """Fibonacci shell triangulated by its four nearest cells."""
    k=np.arange(n)
    y=(2*k+1)/n-1.
    a=k*pi*(3-np.sqrt(5))
    r=np.sqrt(1.-y**2)
    pts=np.column_stack([r*np.cos(a),y,r*np.sin(a)])
    rng=np.random.default_rng(108)
    pts*=rng.uniform(.938,1.03,(n,1))
    dist=np.sum((pts[:,None]-pts[None])**2,axis=2)
    links=np.argsort(dist,axis=1)[:,1:6]
    edges=sorted({tuple(sorted((j,int(k)))) for j,row in enumerate(links) for k in row})
    return pts,np.array(edges),rng.random(n)*TAU


def _orientation(t):
    a=cos(t);b=sin(t);c=cos(.52*t+.32);d=sin(.52*t+.32)
    return np.array([[a,b*d,-b*c],[0,c,d],[b,-a*d,a*c]])


def _mesh(out,center,r,theta,color,n=199,inside=False):
    xyz,edges,ph=_sphere(n)
    q=xyz@_orientation(theta)
    q[:,[0,1]]*=1+.082*q[:,2:3]
    q*=(1+np.sin(ph+theta*2.1)*.036)[:,None]
    pix=np.rint(q[:,:2]*r+center).astype('i').tolist()
    z=(1+q[:,2])*.5
    lit=.55+.45*np.cos(theta*4.5+np.arange(n)*.65)
    bright=(z[edges[:,0]]+z[edges[:,1]])*.5
    bright*=.61+.39*np.sin(theta*4.+np.arange(len(edges))*.29)**2
    bins=np.minimum(11,np.int32(bright*11.99))
    palette=[_col(color,(.20+.62*(k/11)**1.15) if not inside else .44+.54*(k/11)) for k in range(12)]
    for a,bins_id in enumerate(bins.tolist()):
        p0,p1=edges[a]
        if inside and bins_id<2:continue
        cv.line(out,pix[p0],pix[p1],palette[bins_id],1,AA)
    lights=(.4+z*.76)*(.48+.52*lit)
    for i in np.argsort(z):
        v=float(lights[i])
        point=pix[i]
        small=max(1,round(r*.011*v))
        if v>.73:
            cv.circle(out,point,small+2,_col(color,.94),-1,AA)
            cv.circle(out,point,small,WHITE,-1,AA)
        elif v>.24:
            cv.circle(out,point,small,_col(color,.76+v*.26),-1,AA)
    if not inside and r>72:
        u=np.mod(theta*.42+np.arange(len(edges))*.618,1.)
        p=q[edges[:,0]]*(1-u[:,None])+q[edges[:,1]]*u[:,None]
        for x,y,z in p[(p[:,2]>.30)&(bins>8)][::2]:
            cv.circle(out,_point(center[0]+r*x,center[1]+r*y),max(1,round(r*.008)),WHITE,-1,AA)


def _core(out,x,y,r,theta,color,phase):
    if r<4:return
    center=_point(x,y)
    _glow(out,x,y,r*1.75,color,.25)
    _glow(out,x,y,r*1.33,color,.12)
    if r>39:
        _mesh(out,center,r,theta,color,199 if r>154 else 99)
        _mesh(out,center,r*.68,-theta*.71,color,61,True)
    # Coil orbital filaments, individual light packets orbiting in 3D.
    angles=np.linspace(0,TAU,129)
    for j in range(4):
        a=theta*.36+j*1.28+phase
        minor=.23+.13*sin(theta*.7+j*.87)
        for ring in range(2):
            large=(1.1+j*.077+ring*.026)*r
            xx=np.cos(angles)*large
            yy=np.sin(angles)*minor*large
            trace=np.column_stack((x+xx*cos(a)-yy*sin(a),y+xx*sin(a)+yy*cos(a)))
            b=int((theta*33+j*41+ring*84)%128)
            path=np.roll(np.int32(trace[:-1]),-b,axis=0)
            cv.polylines(out,[path],True,_col(color,.46 if not ring else .30),1,AA)
            cv.polylines(out,[path[:25]],False,color,1,AA)
            cv.polylines(out,[path[:9]],False,WHITE,1,AA)
            if ring==0:
                px,py=map(int,path[0])
                _flare(out,px,py,r*(.065+.024*sin(theta*4+j)),color,.91)
    _glow(out,x,y,r*.91,color,.31)
    _flare(out,x,y,r*(.19+.035*sin(theta*5.5)),color,1.04)
    _glow(out,x,y,r*1.81,color,.43,.016)


def _ribbon(img,start,end,time,progress,color):
    """Light runs from the designing core toward its successor."""
    if progress<.001:return
    s=np.array(start,dtype='f')
    dv=np.array(end,dtype='f')-s
    perp=np.array([-dv[1],dv[0]])/np.linalg.norm(dv)
    u=np.linspace(0.,progress,98)
    center=s+u[:,None]*dv
    glow=16+66*(np.sin(u*pi)**.74)
    for j in range(16):
        phase=j*2.4+u*17.-time*3.5
        xy=center+perp*(np.sin(phase)*glow*(.14+j/24)+29*np.sin(pi*u))[:,None]
        line=np.rint(xy).astype('i')
        cv.polylines(img,[line],False,_col(color,.40+.5*j/15),1,AA)
        pt=int((time*1.2+j*.241)%1*97)
        cv.polylines(img,[line[max(0,pt-9):pt+1]],False,WHITE,2,AA)
    if progress<1.:
        _flare(img,*center[-1],36,color,1.0)


def _compose_cells(img,p):
    theta=p*10.8
    move=_s(.105,.265,p)
    split=_s(.30,.50,p)
    fly=_s(.54,.74,p)
    one=_lerp(_lerp((512,777,294),(238,977,144),move),(193,967,119),split)
    two=_lerp((738,602,188),(771,954,145),split)
    tri=(426,566,170)
    one=_lerp(one,(-238,1539,312),fly)
    two=_lerp(two,(1459,1614,390),fly)
    tri=_lerp(tri,(516,788,390),fly)
    tri=(*tri[:2],tri[2]*(1.-_s(.688,.774,p)))
    origin=_s(.16,.265,p)
    successor=_s(.345,.47,p)
    if p<.7:_ribbon(img,one[:2],two[:2],theta,origin,VIOLET)
    if p<.7:_ribbon(img,two[:2],tri[:2],theta,successor,GOLD)
    if p<.68:
        _core(img,*one,theta,CYAN,.37)
        _core(img,two[0],two[1],two[2]*_s(.24,.307,p),theta*1.42,VIOLET,.75)
    _core(img,tri[0],tri[1],tri[2]*_s(.435,.524,p),theta*1.7,GOLD,.46)
    for pos,when,color in ((two,.255,VIOLET),(tri,.463,GOLD)):
        pulse=exp(-((p-when)/.022)**2)
        if pulse>.015:
            _glow(img,*pos[:2],260,color,pulse)
            _glow(img,*pos[:2],580,color,.85*pulse,.052)


@lru_cache(maxsize=1)
def _dust():
    rng=np.random.default_rng(203)
    n=2310
    return (rng.random(n)*TAU,rng.random(n),rng.random(n),rng.standard_normal(n))


def _tunnel(img,p):
    """A travelling camera follows accelerating pulses to a sunlit horizon."""
    amt=_s(.472,.672,p)*(1-_s(.824,.996,p))
    if amt<=0:return
    a,speed,off,fuzz=_dust()
    rate=(p-.47)
    z=(off+speed*.095+rate*(.89+7.*rate)*(1+speed*.21))%1.
    # Accelerating rays; different camera depths and path lengths.
    a=a+rate*6.8+3.15*(1-z)**1.7
    rad=(.01+z*z)*890
    x=515+np.cos(a)*rad
    y=773+np.sin(a)*rad
    drag=1.-(.011+speed*.168)*_s(.53,.768,p)
    end=a+(1-drag)*.78*(1-z)
    x0=515+np.cos(end)*rad*drag
    y0=773+np.sin(end)*rad*drag
    visible=(x>-100)&(x<W+100)&(y>40)&(y<H-100)
    val=(.27+.76*speed**2)*amt
    col=np.where((fuzz>.1)[:,None],np.array([255,182,59]),np.array([255,239,175]))
    pal=np.int32(col*val[:,None]).clip(0,255)
    coords=np.int32(np.column_stack((x0,y0,x,y,1+(z*speed*2.4))))[visible]
    for (ax,ay,bx,by,w),c in zip(coords.tolist(),pal[visible].tolist()):
        cv.line(img,(ax,ay),(bx,by),c,w,AA)
    for j in range(7):
        orbit=(j/7+rate*rate*2.82+rate*.2)%1.
        r=orbit**1.5*670
        a=orbit*6.-p*13
        if r<18:continue
        gain=amt*min(1,(1-orbit)*8.)
        _flare(img,515+cos(a)*r,773+sin(a)*r,50*orbit+19,SUN,gain)


@lru_cache(maxsize=1)
def _dawn():
    """Atmospheric limb and lights on the dark side of a curved planet."""
    v,u=np.mgrid[0:H,0:W].astype('f')
    noise=cv.resize(_fog((H//3,W//3),305),(W,H))
    fbm=cv.resize(_fog((H//2,W//2),171),(W,H))
    rng=np.random.default_rng(27)
    x=u-510
    y=v-810
    line=y-(x*x)/3100
    depth=np.maximum(0,line)
    normal=np.clip(1-depth/630,0,1)
    tex=3*np.maximum(0,fbm*.72+noise*.66+1.)**1.8
    e=np.clip(normal**2*(6+tex),0,110)
    city=np.maximum(0,(noise-fbm*.41-.38))*np.maximum(0,fbm+.61)
    point=np.maximum(0,rng.random((H,W),dtype=np.float32)-.91)**2
    city=cv.GaussianBlur(point*city*171000*normal,(3,3),0)
    planet=np.stack([.32*e+city+2,.54*e+.73*city+6,e+np.minimum(110,city*.44)+19],axis=-1)
    haze=np.exp(-np.abs(line)*.009)
    far=np.exp(-np.abs(line)*.041)
    gold=np.exp(-(x*x)/1.4e5)
    planet+=haze[...,None]*np.array((2,23,79),'f')
    planet+=far[...,None]*np.array((42,82,117),'f')
    planet+=(far*gold)[...,None]*np.array((211,97,39),'f')
    planet+=np.exp(-np.abs(line)*.32)[...,None]*np.array((184,222,255),'f')
    mask=np.clip(1+line/140,0,1)
    planet*=mask[:,:,None]
    mask=np.clip(.5+.1*line,0,1)
    return cv.convertScaleAbs(planet),np.uint8(mask*255)


def _sunrise(img,p):
    amount=_s(.747,.88,p)
    if amount==0:return
    planet, mask = _dawn()
    # Occlude light trails below the curved limb, not a flat screen-space line.
    region=img[800:]
    shade=cv.convertScaleAbs(mask[800:],alpha=amount)
    cv.subtract(region,cv.multiply(region,cv.cvtColor(shade,cv.COLOR_GRAY2RGB),scale=1/255),dst=region)
    cv.addWeighted(img,1.,planet,amount,0,dst=img)
    spread=_s(.763,.95,p)
    y=804-spread*115
    _glow(img,515,y,758,GOLD,.42*amount,.46)
    _glow(img,515,y,446,SUN,.24*amount,.54)
    _glow(img,515,y,740,PEARL,.55*amount,.016)
    _flare(img,515,y,87+22*spread,SUN,amount*.83)
    if spread>.2:
        cv.circle(img,_point(515,y),int(41*spread),WHITE,-1,AA)


def frame(t:float,duration:float)->Image.Image:
    if duration<=0:raise ValueError("The interlude must have positive duration")
    p=max(0.,min(1.,t/duration))
    bg=_space().copy()
    a,b,c,d=_dust()
    # Twinkling stars at varying optical depths.
    for j in range(70):
        x,y=W*b[j],H*c[j]
        strength=max(0,sin(a[j]+p*(10+9*b[j])))**4
        _flare(bg,x,y,4+13*strength,CYAN if j%3 else SUN,.7*strength)
    bodies=np.zeros_like(bg)
    if p<.775:_compose_cells(bodies,p)
    sparks=np.zeros_like(bg)
    _tunnel(sparks,p)
    cv.add(bodies,sparks,dst=bodies)
    cv.add(bg,bodies,dst=bg)
    low=cv.resize(bodies,(W//4,H//4),interpolation=cv.INTER_AREA)
    for sigma,gain in ((1.35,.49),(5.1,.39)):
        diff=cv.GaussianBlur(low,(0,0),sigma)
        cv.addWeighted(bg,1.,cv.resize(diff,(W,H)),gain,0,dst=bg)
    _sunrise(bg,p)
    flash=exp(-((p-.772)/.047)**2)
    if flash>.01:
        _glow(bg,515,776,772,GOLD,flash*.48,.72)
        _glow(bg,515,776,531,PEARL,flash*.85,.53)
        _glow(bg,515,776,617,PEARL,flash*1.16,.067)
    return Image.fromarray(bg)
