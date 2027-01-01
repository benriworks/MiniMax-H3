"""One Japanese New Year greeting arrives in several languages, in real time.

The embedded, quantized coastline is derived from Natural Earth 110m land,
public domain, made with Natural Earth. No online access during rendering.
https://www.naturalearthdata.com/about/terms-of-use/
https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson
Source SHA256 9e0729ee253ca7d7a5c4ae9395fb1902264c5377c52e224d13dd85010e2835d9
The geography is real; the routes and translation animations are illustrative.
"""
from base64 import b64decode
from functools import lru_cache
from math import sin, cos, pi, radians, exp, sqrt
from zlib import decompress

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
X, Y, R = 507, 782, 360
LAT = radians(26)
TW, TH = 2880, 1440
AA = cv.LINE_AA
# Quantization in tenths of a degree, deltas reset on each polygon; payload is
# pairs of signed little-endian shorts preceded by the point count per ring.
_LAND = (
    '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'
    'EFIzl4rtGcdTM9pcaIfEnmaup6yvqWp5W/0nOqkBbgXPBs75lTqtpyFrWENbRpA3QtPvEtvP3Wno6Qr0cAW+GmiEKfa7ptxn'
    '3n4+t5BW+vrKemjXPLP4DVUJczG5Dcj6NVULiSrtivl+PGuETgyHXIuZXgAOPm/joFH/Dyz7JWX8jIr7bFeWVcgqAiOSXEV7'
    'f3pax7hT7Qwj7kBZVwqZx+rTFiMbOO99U8XKu6cjfdUumKlP8PeQ9qip+lik84b7VAdoiC/uyeYn2E1azJwxqt90u/Ku81U9'
    'rI+5KfNVoWDhvuVehE06RZmWOH2sfSBbZ6yfymqZKQ/EaC/BTwbCd1NGuQ5JmcWQH/jKDZnItqqnjILr4opzio7kWanQPZAX'
    'zJQ9Joo2rApddmPnT0ki8TyOv4lnnG0sbpEpP2cc8rkiK9Y+n6opjydn3Fa2EYlz7lS8ohQWs6qQq6LCc6ELWNVOJXWmeg01'
    'fkt12JHyYF/7pFeHWNFY7JRMp4dItyC83VKV4yXYHauxzHpZQZhKc11Fzomquw19Ou3LbclUVwV22+3HGL6+xzMaYs6eOPuG'
    'ouF+sZBd5UwzoXICNMmFqe0qDt5rzIX2nL9LwEg31d0Jrsfrm3WFibJMIoWvUW65UnJksscUu3pTCLKlCDfVCWAuXrajmfOK'
    'fU70lvUJYvCazsWIz2QuE/e4TgpSVfQ6r1YVtuRPC/Zj9D376rke74/M3GX0G4BJZFWeUihi1sR85xWPpsrWAp0q1oSjPAGl'
    'zlirX0MEYnWH0WxJWesQa9xSDYcVi1F14jKW/edY51Q13XXnK+pXFNtmqu1N3AGdEZfa3SWxj5G8x1d/Z1pHIibCnctUw6aU'
    'PF1sqN7Qs5exc3c0x7wY6yvyiSb0eQosyXSaUShGvcvoeQPM/TKsll47BDav4/cmvk0Uz3J5kb/rkWjtO5j9NjR1TvkvZd+Q'
    'z9+RBlkpcuh/ze0KyYhst2Dp5OG3df5TQudmVxVb6soXQlVP6nj2CPbwdWBIp8S4mshj28qJeJa9IIY9dMeR350Ebj6A7z1b'
    'V6Vkn9Cf7OYKRl2HXb4i5Igg5RHdgBm4ObHHoTh8XQgzwXOP/F3Mf1jnKLXqRCZUnGDE9fc6WPOMxR/JVxZVI4h1h4Pnz2QT'
    'vp6UqMbo3Am8u1/4HqF9qWpG/VXc8Jw4k5f7SpyrzleC6tSOnOyEMrUJuOoIFuDPUUKdcCf4K52vgxayWp7araFPRxUAJ90H'
    'Whl7UdKjOh8J5BOxfKOvvM7bHmcaqQady3bHOp8zoXIqVGwID6mxhepeAM8zGQ0ZQ4+iNatBHZ28t+0F2HJdyNMQGs6bz13P'
    'KsOb6eyzrPBupow5Ega3VXv1lUPTM6LWrmoqpWoWI2FrU7ZY6oRqT7W9RDeS9pzPEUbC61izNFTxLsXxTUw6EHefqZ4+EXeZ'
    'yqOZjXTFjms61U3AzjpCy0DnqQ0hZaE7HD6nmjqfYZtOLchjOSurLVOxpVDcu4Q2hlrvzPk+vjKQV1HFqbKcS562/H0b8/bF'
    '2Hky1NIp6C0hC+sThVY9efWG046k9+dFqfaP/99WpjRVRW+m/Mi0rrs3B3g+kGtv6vZWWUWi+zvb0EFfFZe6eFdPa+ioGrQq'
    '32gg6tdlCWsVzydLS8WDW6qfNytbKFTTzsU1AnlcKTTv6uQ4Bedvi/8HslF6Qlcxuaks5K4O562o8Jkx6IB8ylUVQp6bp6oG'
    'jLUnLbEsynDS/P2ggeOdikJn/ozDF6p7JD3z9jRSduTrBB7pprrNsgXpOK6/H8K6Bdd4TPznIP5fwlwPIoN/CDpb0Xp4Htiw'
    'E7oZxb0pdCreUv4/UwXwfmUwufOVV3/H54ywmytn5Oq7ZVlZLH+r69RtJs9nLXJVN80YgX2sj6tK+iHt30z+YOarwF3l4AmY'
    '6rzqCWNVaZxYxZIq1JGqQB3zZ/GJbh/mQOCB9nOkLLYmrGDsWazuldTFxT2nGSs+FtWZ5UDrzXRTi9+dKuCh8j6/Hlqex5lY'
    'dwGZFS8KGeuqRsRiQWP1JU73tNemOz489Wct9wllbYmqGW+ShgKd/jWq24tLquv7ivVadZo50GmOE76e1A1Lf3J6Brtwt6rK'
    '3WWecI/WlrkH0J51xhO6XTeTfildR7UCnla3xP160qevAfFWEOMI8e5D5vnoAbR/i+TLhbT06F9WjjFR1Wzq/A2ux4TpH8gb'
    '4U2xJUr0n1knpPdt6QZKqOwcOYq1wzu6xxdqN4hYy8JQ8sjT2WJ4XXhHfvvOvBuWOs0oq1M/1TTydvhDZTeh+dplZI8Ku45E'
    'SyH94QeON1ZYf2JN8qytQKpcOOU1531kQ1X4UJWuTXG/BmwxlOfPC8FDxQtYbe3ekJXVa9DBNd3dCJQNE8+PysdLeQosPTgZ'
    'ntOdvEA2SRy7T7Zc6IZs3e6ER0JyQdaOz4jxMrIHWEELs/1Tvj8klz+ns05/q4f+syU22RDetXRjKYA/1cSs7lVdYoaY+7ni'
    'F0LGmu+7ie5jvaRseQp9sE7qhK6MaT/ViXepDJK7dQNre1oI5c+DaL0cdah8PQBqJcp6B8qvEqyIHh/Z9yHVtupfde3/WyHr'
    'qqRJjOcc79Ad1E+7h8OfQBJWrmnHm6pD7umOzGXtVCZ8ZcxmRZRsrKOTed6mIVvxGfpmVTk4qHg1VQV8UxXCmaqdr8HYPwIq'
    'nZUX5soK72DNrwgdU+FWpvr4VBXpMWyQVaw+xtjUOUys+LWD2bOq8jUQHtcVd3gjyjO5jm7G7FUVRFrqEbRed82KdYfiGuvw'
    'yGF1C4EVs29ijmto8wh+/3dV2/lVeTrfe/94nfkK3huMluVvM7Gy82ZIcEv2wNu13AHqKrQ/1G2lqc5u/hFzv1t3tXydnRj9'
    'JGSnbP8PTgjtGg=='
)


def _clamp(q):
    return max(0.0, min(1.0, q))


def _ease(q):
    q = _clamp(q)
    return q*q*(3-2*q)


def _xy(x, y):
    return (round(x), round(y))


def _field(h, w, octaves, rng):
    s = np.zeros((h, w), np.float32)
    for f, mix in octaves:
        sm = rng.standard_normal((f, f*2)).astype(np.float32)
        s += cv.resize(sm, (w, h), interpolation=cv.INTER_CUBIC)*mix
    return s


def _coasts():
    mask = np.zeros((TH, TW), np.uint8)
    data = np.frombuffer(decompress(b64decode(_LAND)), dtype='<i2')
    i = 0
    while i < len(data):
        count = int(data[i])
        pts = data[i+1:i+1+count*2].reshape(-1, 2).cumsum(0)
        pts = (pts * (.8, -.8) + (TW/2, TH/2)).round().astype(np.int32)
        cv.fillPoly(mask, [pts], 255, lineType=AA)
        i += 1+count*2
    return mask


def _earth_texture():
    rng = np.random.default_rng(715)
    mask = _coasts()
    land = mask.astype(np.float32)/255
    sea = 1-land
    relief = _field(TH, TW, [(24, .44), (53, .28), (118, .24), (320, .15), (880, .13)], rng)
    shore = np.clip(1 - cv.distanceTransform(255-mask, cv.DIST_L2, 3)/38, 0, 1)
    coastal_sea = sea*shore**2
    shorelines = cv.morphologyEx(mask, cv.MORPH_GRADIENT, np.ones((3, 3), np.uint8))/255.
    # Earth in saturated late blue hour, including a drier subtropical belt.
    row = np.abs(np.linspace(90, -90, TH, dtype=np.float32))[:, None]
    dry = np.exp(-((row-24)/10)**2)*np.clip(.68+relief*.75, 0, 1)
    ice = np.clip((row-63+relief*9)/13, 0, 1)
    rough = np.clip((np.roll(relief,-1,axis=0)-np.roll(relief,1,axis=0))*1.5,-.28,.28)
    lum = 1+rough*.67+relief*.25
    colors = np.empty((TH, TW, 3), dtype=np.float32)
    for c,(o,l,d,coast,tip) in enumerate([(8,35,170,7,68),(67,154,146,69,110),(155,139,74,56,90)]):
        colors[:,:,c] = ((o*(1+relief*.16)+coastal_sea*coast)*sea+
                          (l+dry*(d-l))*lum*land + tip*shorelines)
    colors *= (1-.58*ice)[:,:,None]
    colors += (ice*178)[:,:,None]
    # Sparse sweep-like clouds on the actual sphere instead of flat overlays.
    fog = _field(TH, TW, [(23,.62), (61,.34), (129,.24), (329,.21), (712,.17)], rng)
    clouds = np.clip((fog-.40)*.51, 0, .82)**1.15
    clouds += np.clip((fog+.44)*.09, 0, .1)
    colors += (205-colors)*(clouds*.91)[:,:,None]
    # A scattering of cities, biased toward coasts, plus major bright centres.
    lights = np.zeros((TH,TW),np.float32)
    points = np.array([(139.69,35.68),(135.50,34.69),(121.5,31.2),(117.2,39.1),
                       (126.98,37.6),(114.2,22.3),(120.98,14.6),(100.5,13.7),
                       (103.82,1.35),(106.8,-6.2),(151.21,-33.9),(144.9,-37.8),
                       (77.2,28.61),(72.9,19.1),(88.4,22.5),(55.3,25.3),
                       (37.62,55.75),(28.97,41.0),(31.24,30.04),(2.35,48.86),
                       (-3.7,40.42),(-.12,51.5),(13.4,52.5),(12.5,41.9)])
    for lon,lat in points:
        a,b = _xy(TW/2+lon*8,TH/2-lat*8)
        locs = rng.normal((a,b), (16,12), (170,2)).astype(int)
        lights[locs[:,1],locs[:,0]]=rng.uniform(.45,1.35,len(locs))
        cv.circle(lights,(a,b),3,1.2,-1)
    coast_bias = cv.GaussianBlur(shorelines.astype(np.float32),(43,43),10)*8
    lights += (rng.random((TH,TW))<(.0015+coast_bias*.04))*rng.uniform(.3,.94,(TH,TW))
    lights *= land
    lights = cv.GaussianBlur(lights,(7,7),1.2)*3.4 + cv.GaussianBlur(lights,(25,25),6)*2.4
    # All maps use the same longitude / latitude remap below.
    return np.dstack((colors, 255*lights)).clip(0,255).astype(np.uint8)


def _globe_maps():
    v,u=np.mgrid[-R:R,-R:R].astype(np.float32)
    u/=R; v/=-R
    z=np.sqrt(np.maximum(0,1-u*u-v*v))
    delta=np.arctan2(u,z*cos(LAT)-v*sin(LAT))
    latitude=np.arcsin(np.clip(z*sin(LAT)+v*cos(LAT),-1,1))
    px=delta*(TW/(2*pi))+TW/2
    py=TH/2-latitude*(TH/pi)
    # The sun is upper left. Optically thicker air on the projected rim.
    solar=-.747*u+.547*v+.361*z
    day=np.clip((solar+.30)*1.53,0,1)
    shade=(.34+.64*day+.085*solar)[:,:,None]
    spec=np.exp(-((u+.51)**2+(v-.34)**2)*21)[:,:,None]
    scatter=((1-z)**2.3+.35*(1-z)**6)[:,:,None]
    air=scatter*np.array([84,162,223],np.float32)
    air+=spec*np.array([49,60,48],np.float32)
    glow=(1.13-day*.9)[:,:,None]*np.array([1.5,.98,.36],np.float32)
    # Faint meridians are actually wrapped on the globe.
    grid=(np.abs(latitude*12/pi-np.rint(latitude*12/pi))<.005)*12
    air+=grid[:,:,None]
    return px,py,shade,air,glow


def _backdrop():
    rng=np.random.default_rng(641)
    y,x=np.ogrid[:H,:W]
    radius=np.hypot(x-X,y-Y).astype(np.float32)
    space=np.full((H,W,3),(4,10,33),np.float32)
    clouds=_field(H//2,W//2,[(3,.57),(7,.34),(16,.26),(26,.16),(105,.12)],rng)
    nebula=cv.resize(clouds,(W,H))
    haze=np.exp(-((y+.6*x-1220)/236)**2).astype(np.float32)
    space+=np.maximum(0,nebula+.76)[:,:,None]*haze[:,:,None]*np.array([20,15,48],np.float32)
    space+=np.exp(-((radius-R)/195)**2)[:,:,None]*np.array([3,31,68],np.float32)
    space=space.clip(0,255).astype(np.uint8)
    for _ in range(2200):
        a,b=int(rng.integers(W)),int(rng.integers(H))
        p=float(rng.uniform(.13,.98))
        cv.circle(space,(a,b),1 if p>.72 else 0,(174*p,211*p,255*p),-1,AA)
    return space


@lru_cache(maxsize=1)
def _base():
    return _earth_texture(),_globe_maps(),_backdrop()


def _planet(a,longitude,r):
    tex,(px,py,shade,air,glow),_=_base()
    lon=px+longitude*(TW/360)
    texels=cv.remap(tex,lon,py,cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
    sun=shade*texels[:,:,:3]+air+glow*texels[:,:,3:]
    grid=np.abs(lon-120*np.rint(lon/120))
    sun+=np.maximum(0,1.5-grid)[:,:,None]*11
    globe=cv.resize(sun.clip(0,255).astype(np.uint8),(2*r,2*r),interpolation=cv.INTER_LINEAR)
    # Atmospheric corona and a sunrise on the limb.
    v,u=np.ogrid[-r-85:r+85,-r-85:r+85]
    d=np.hypot(u,v).astype(np.float32)-r
    L=np.exp(-np.maximum(d,0)/19)
    zone=a[Y-r-85:Y+r+85,X-r-85:X+r+85]
    cv.add(zone,(L[:,:,None]*np.array([43,140,230],np.float32)).clip(0,255).astype(np.uint8),dst=zone)
    dest=a[Y-r:Y+r,X-r:X+r]
    cv.copyTo(globe,(d[85:-85,85:-85]<=0).astype(np.uint8),dest)
    cv.circle(a,(X,Y),r,(122,213,255),2,AA)
    x=int(X-.72*r);y=int(Y-.694*r)
    gy,gx=np.mgrid[-99:100,-99:100]
    light=np.exp(-np.hypot(gx,gy)/28.)+np.exp(-np.hypot(gx/3,gy*2)/9.)
    z=a[y-99:y+100,x-99:x+100]
    cv.add(z,(light[:,:,None]*[178,138,85]).clip(0,255).astype(np.uint8),dst=z)
    cv.line(a,(x-74,y),(x+74,y),(255,242,212),1,AA)


def _vector(point):
    lo,la=map(radians,point)
    return np.array([cos(la)*sin(lo),sin(la),cos(la)*cos(lo)])


def _screen_basis(longitude):
    d=radians(longitude)
    return np.array([[cos(d),0,-sin(d)],
                     [sin(LAT)*sin(d),-cos(LAT),sin(LAT)*cos(d)],
                     [sin(d)*cos(LAT),sin(LAT),cos(d)*cos(LAT)]])


TOKYO = (139.69,35.68)
# Stagger the main arcs, with secondary signals on quieter tracks.
ROUTES = [
    ((151.21,-33.87),.044,.263,.245,0),
    ((120.98,14.59),.102,.285,.23,1),
    ((103.82,1.35),.181,.401,.27,1),
    ((2.35,48.86),.199,.485,.38,0),
    ((77.2,28.61),.295,.485,.23,1),
    ((-3.70,40.42),.346,.663,.19,0),
    ((55.27,25.2),.46,.695,.23,1),
    ((106.86,-6.2),.55,.766,.18,1),
    ((31.24,30.0),.657,.881,.25,1),
    ((144.96,-37.81),.764,.982,.23,1),
]


@lru_cache(maxsize=16)
def _arc(point,altitude):
    a=_vector(TOKYO)
    b=_vector(point)
    angle=np.arccos(np.dot(a,b))
    x=np.linspace(0,1,96)[:,None]
    # Spherical interpolation lifted above Earth's surface.
    return (np.sin(angle*(1-x))*a+np.sin(angle*x)*b)/sin(angle)*(1+altitude*np.sin(x*pi))


def _signals(a,p,longitude,r):
    basis=_screen_basis(longitude)
    ox,oy,_=(basis@_vector(TOKYO))*r
    source=_xy(ox+X,oy+Y)
    bloom=np.zeros((H,W,3),np.uint8)
    highlights=[]
    for point,start,end,h,secondary in ROUTES:
        if p<=start:continue
        q=_clamp((p-start)/(end-start))
        c=(_arc(point,h)@basis.T)
        path=(c[:,:2]*r+(X,Y)).round().astype(np.int32)
        count=round(q*(len(path)-1))+1
        distance=np.hypot(c[:,0],c[:,1])
        hidden=np.flatnonzero((c[:,2]<0)&(distance<1))
        if len(hidden):count=min(count,int(hidden[0]))
        if count<2:continue
        xy=path[:count]
        gold=(255,185,49);aqua=(51,210,248)
        power=1-.33*_ease((p-end)/.29)
        tone=tuple(int(c*power) for c in (aqua if secondary else gold))
        cv.polylines(bloom,[xy],False,tone,7 if secondary else 13,AA)
        cv.polylines(a,[xy],False,tone,2 if secondary else 4,AA)
        if not secondary:
            cv.polylines(a,[xy],False,(255,245,196),1,AA)
        lead=(q if q<1 else ((p-end)*3.3)%1)
        k=min(count-1,round(lead*(count-1)))
        pos=tuple(xy[k])
        cv.polylines(bloom,[xy[max(0,k-11):k+1]],False,(255,225,131),13,AA)
        cv.circle(bloom,pos,11,(255,241,172),-1,AA)
        highlights.append((pos,4 if secondary else 6))
        if q>=1 and c[-1,2]>0:
            dest=tuple(path[-1])
            cv.circle(bloom,dest,14,tone,-1,AA)
            cv.circle(a,dest,10,(245,233,164),3,AA)
            cv.circle(a,dest,round(14+37*((p-end)*4.3%1)),tone,1,AA)
            highlights.append((dest,6))
    small=cv.resize(bloom,(W//4,H//4),interpolation=cv.INTER_AREA)
    bright=cv.resize(cv.GaussianBlur(small,(15,15),3.9),(W,H))
    cv.addWeighted(a,1,bright,1.07,0,dst=a)
    for pos,radius in highlights:cv.circle(a,pos,radius,(255,255,235),-1,AA)
    for k in range(3):
        q=(p*4.6+k/3)%1
        cv.circle(a,source,round(24+q*86),(255,218,115),max(1,round(5-4*q)),AA)
    cv.circle(a,source,20,(255,231,182),-1,AA)
    cv.circle(a,source,14,(226,36,43),-1,AA)
    cv.circle(a,source,7,(255,249,191),-1,AA)


@lru_cache(maxsize=8)
def _bubble(s,side):
    ja=side==0
    font=ImageFont.truetype('C:/Windows/Fonts/'+('NotoSansJP-VF.ttf' if ja else 'segoeuib.ttf'),60 if ja else 55)
    if ja:font.set_variation_by_axes([850])
    x,y,w,h=font.getbbox(s)
    width=w-x+146
    layer=Image.new('RGBA',(width,176))
    d=ImageDraw.Draw(layer)
    cream=(255,248,226)
    pen=cream if ja else (12,28,60)
    fill=(183,16,39) if ja else cream
    body=(10,21,width-10,140)
    d.rounded_rectangle((4,20,width-4,149),51,fill=(6,17,44,215))
    d.rounded_rectangle(body,46,fill=fill,outline=(251,188,74),width=6)
    anchor={0:width//2,-1:width//2-112,1:width-104,2:width//2-48}[side]
    hi=side==1 or side==-1
    base=32 if hi else 130
    tip=1 if hi else 163
    d.polygon([(anchor-22,base),(anchor,tip),(anchor+23,base)],fill=fill)
    d.line([(anchor-24,base-7 if hi else base+7),(anchor,tip),(anchor+24,base-7 if hi else base+7)],fill=(251,188,74),width=6)
    d.text((103-x,78-(h+y)//2),s,fill=pen,font=font)
    return layer


def _say(im,s,x,y,p,birth,side,death=1.5):
    if p<=birth or p>=death:return
    arrival=_clamp((p-birth)/.083)
    q=(1-(1-arrival)**3+.052*sin(pi*arrival))*_ease((death-p)/.046)
    b=_bubble(s,side).copy()
    d=ImageDraw.Draw(b)
    for j in range(5):
        width=12+round((8+16*sin(67*p-j*.71)**2)*sin(pi*(j+1)/6))
        k=34+12*j
        color='#fff3b1' if side==0 else '#bc2331'
        d.rounded_rectangle((k,80-width,k+7,80+width),radius=4,fill=color)
    if q<.02:return
    if abs(q-1)>.001:b=b.resize((round(b.width*q),round(b.height*q)),Image.Resampling.LANCZOS)
    im.paste(b,(round(x-b.width/2),round(y-b.height/2-14*sin(pi*arrival))),b)


def frame(t:float,duration:float)->Image.Image:
    """Return the full-screen RGB cutaway, leaving head and subtitles to the parent."""
    if duration<=0:raise ValueError('duration must be positive')
    p=_clamp(t/duration)
    longitude=130-16*p-55*_ease((p-.036)/.726)
    r=round(R+39*(1-_ease(p/.38))+4*sin(2*pi*p))
    a=_base()[2].copy()
    _planet(a,longitude,r)
    _signals(a,p,longitude,r)
    im=Image.fromarray(a)
    _say(im,'あけましておめでとう！',509,449,p,-.051,0,.427)
    _say(im,'Happy New Year!',630,1134,p,.243,1)
    _say(im,'Bonne année !',348,440,p,.461,2)
    _say(im,'¡Feliz año nuevo!',388,901,p,.625,-1)
    return im
