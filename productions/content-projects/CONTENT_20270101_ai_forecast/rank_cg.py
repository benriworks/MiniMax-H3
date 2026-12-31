"""Original Japanese New Year countdown graphics. Times are local seconds.

Render one RGB video frame with frame(rank, t, duration). The two taiko cues
start the outer seal and land the numeral, respectively. No asset downloads.
Requires Pillow, NumPy, OpenCV and the Windows Noto Serif JP variable font.
"""
from functools import lru_cache
from math import ceil, cos, exp, pi, radians, sin
from random import Random

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
X, Y = 504, 890
HIT1, HIT2 = .04, .29
GOLD, PEARL, RUBY, NIGHT = (255, 210, 105), (255, 247, 211), (183, 21, 32), (15, 23, 48)
AA = cv.LINE_AA


def _p(x, y):
    return int(round(x)), int(round(y))


def _clamp(x):
    return min(1., max(0., x))


def _mix(a, b, s):
    return tuple(int(aa + (bb - aa) * s) for aa, bb in zip(a, b))


def _cubic(s):
    return 1 - (1 - _clamp(s)) ** 3


def _font(size, weight=900):
    f = ImageFont.truetype("C:/Windows/Fonts/NotoSerifJP-VF.ttf", size)
    f.set_variation_by_axes([weight])
    return f


def _flower(a, x, y, r, turn, fill, edge, middle=GOLD):
    for i in range(5):
        h = turn + 2*pi*i/5
        p = _p(x + .53*r*sin(h), y + .53*r*cos(h))
        cv.circle(a, p, round(.45*r), edge, -1, AA)
        cv.circle(a, p, round(.45*r)-max(1, round(.045*r)), fill, -1, AA)
    cv.circle(a, _p(x, y), round(r*.33), fill, -1, AA)
    for i in range(10):
        h = turn + 2*pi*i/10
        p = _p(x + .47*r*sin(h), y + .47*r*cos(h))
        cv.line(a, _p(x, y), p, middle, max(1, round(r*.022)), AA)
        cv.circle(a, p, max(1, round(r*.053)), middle, -1, AA)
    cv.circle(a, _p(x,y), max(1,round(r*.10)), edge, -1, AA)


def _wave_tile():
    """Two staggered rows of seigaiha, continuous at tile boundaries."""
    tile = np.zeros((44, 88), np.uint8)
    for j in range(-1, 5):
        for i in range(-1, 3):
            center = (88*i + 44*(j % 2), j*22)
            cv.circle(tile, center, 44, 0, -1, AA)
            for r in range(44, 1, -8):
                cv.circle(tile, center, r, 180, 1, AA)
    return np.tile(tile, (ceil(H/44),ceil(W/88)))[:H,:W]


def _cloud(a, x, y, sign, scale):
    """Horizontal gilded kasumi clouds."""
    for first, last, dy, depth in [(0,248,0,20), (0,181,26,15),
                                   (0,335,50,14), (124,194,75,7), (224,279,75,7)]:
        q = _p(x + sign * first * scale, y + dy * scale)
        z = _p(x + sign * last * scale, y + dy * scale)
        cv.line(a, q, z, (201,117,44), round(depth*scale)+2, AA)
        cv.line(a, q, z, (255,201,97), round(depth*scale), AA)
        cv.line(a, (q[0],q[1]-3), (z[0],z[1]-3), PEARL, 1, AA)


def _heading(a):
    im = Image.fromarray(a)
    d = ImageDraw.Draw(im)
    f = _font(79, 850)
    letters = "AI進化予想"
    widths = [d.textlength(i, font=f) for i in letters]
    sx = X - (sum(widths) + 8*(len(letters)-1) + 9) / 2
    for letter, width in zip(letters, widths):
        if letter == "進":
            sx += 9
        x = sx + width/2
        d.text((x, 416), letter, font=f, anchor="mm", stroke_width=4,
               fill=(82,11,26), stroke_fill=(82,11,26))
        d.text((x, 411), letter, font=f, anchor="mm", fill=PEARL)
        sx += width + 8
    year = _font(106, 800)
    for x, c in zip((-112,-38,38,112), "2027"):
        d.text((X+x,293), c, font=year, anchor="mm", fill=(91,9,18))
        d.text((X+x,288), c, font=year, anchor="mm", fill=GOLD)
    return np.array(im)


@lru_cache(maxsize=2)
def _backdrop(first):
    py, px = np.ogrid[-Y:H-Y, -X:W-X]
    radius = np.hypot(py, px).astype(np.float32)
    angle = np.arctan2(py, px)
    rays = np.cos(angle*40)
    paper = np.random.default_rng(2027).normal(0,3,(H,W)).astype(np.float32)
    waves = _wave_tile().astype(np.float32)
    glow = np.exp(-((radius-355)/290)**2)
    light = (1.03 - radius/1510 + .25*glow + .065*rays + .08*(rays>0)
             + .038*(rays<-.94) + .00042*waves)
    background = np.empty((H,W,3), dtype=np.uint8)
    for j, (lo, hi) in enumerate(zip((58,1,20), (208,21,20))):
        background[:,:,j] = np.clip(lo+hi*light+(36 if first else 14)*glow+paper,0,255)
    # Deep navy silk and gold wave borders.
    border = (py < -720 + np.abs(px)*.25) | (py > 850 - np.abs(px)*.39)
    for c, k in enumerate(NIGHT):
        background[:,:,c][border] = np.clip((k + .11*waves + paper)[border], 0,255)
    for sign in (1,-1):
        edge = 0 if sign==1 else W
        for yy, slope, offsets in [(170, .25, (0,5,10)),(1740,-.39, (-10,-5,0))]:
            for dy in offsets:
                cv.line(background,(X,yy+dy), (edge,round(yy+dy+slope*abs(edge-X))), GOLD, 2,AA)
    _cloud(background, -10, 186, 1, .78)
    _cloud(background, W+10, 103, -1, 1.08)
    _cloud(background, -10, 1590, 1, 1.08)
    _cloud(background, W+5, 1480, -1, 1.04)
    for x,y,r in [(125,115,67),(210,67,28),(45,52,24),(923,1793,86),
                  (817,1852,43),(980,1655,32)]:
        _flower(background,x,y,r,x*.02, RUBY if r>40 else PEARL,GOLD)
    for sign in (-1,1):
        for shift in (0,6):
            cv.line(background,(X+sign*171,295+shift),(X+sign*264,295+shift),GOLD,2,AA)
        _flower(background,X+sign*291,298,20,.4,GOLD,PEARL,RUBY)
    # Inlaid lacquer plate with a braided rim.
    for r, color in [(411,(110,20,22)),(405,GOLD),(400,(93,27,30)),(395,(234,165,68)),
                     (388,(62,25,32)),(381,GOLD),(377,(18,26,47))]:
        cv.circle(background,(X,Y),r,color,-1,AA)
    cut = radius < 377
    gl = np.exp(-((py+185)**2+(px+75)**2)/(2*207**2))
    for j, k in enumerate((10,15,36)):
        shade = k + (20 if j != 2 else 38)*gl + waves*.053 + paper*.48
        background[:,:,j][cut] = np.clip(shade[cut],0,255)
    for k in range(144):
        h=k*pi/72
        a,b = cos(h),sin(h)
        cv.line(background,_p(X+386*a,Y+386*b),_p(X+397*cos(h+.025),Y+397*sin(h+.025)),
                (252,228,148), 3,AA)
    for r, col in [(360,(167,97,53)),(354,(245,185,93))]:
        cv.circle(background,(X,Y),r,col,2,AA)
    return _heading(background)


def _letter_mask(char, width, height):
    # Oversample before the signed distance transform, retaining sharp serifs.
    glyph = Image.new("L", (1450,1450))
    f = _font(1220)
    ImageDraw.Draw(glyph).text((725,688),char,fill=255,font=f,anchor="mm")
    glyph = glyph.crop(glyph.getbbox())
    return np.pad(np.array(glyph.resize((width,height),Image.Resampling.LANCZOS)), 60)


def _ramp(z, stops):
    idx, rgb = zip(*stops)
    return np.stack([np.interp(z,idx,ch) for ch in zip(*rgb)],axis=2).astype(np.float32)


@lru_cache(maxsize=7)
def _cast(char):
    """Approximate a polished, milled type block using a distance-field bevel.

    Compose its far and near walls as repeated profiles. Normals along the
    milled edge reflect two directional studio lights and a thin rim light.
    """
    digit = char.isdigit()
    w,h = ((317 if char=="1" else 386,557) if digit else (168,183))
    raw = _letter_mask(char,w,h)
    a = (raw>=128).astype(np.uint8)
    dist = cv.distanceTransform(a,cv.DIST_L2,5) - cv.distanceTransform(1-a,cv.DIST_L2,5)
    d = cv.GaussianBlur(dist,(0,0),1.3 if digit else .75)
    ny,nx = np.gradient(d)
    length = np.sqrt(nx*nx+ny*ny+.001)
    light = (nx*.59+ny*.81)/length
    y,x = np.indices(a.shape,dtype=np.float32)
    y = (y-60)/h
    x = (x-60)/w
    v = y + .16*(x-.5) - .09*(x-.5)**2
    if digit:
        stops = [(-.1,(224,129,21)),(.055,(255,222,99)),(.21,(255,255,218)),
                 (.37,(255,218,91)),(.485,(243,161,35)),(.50,(217,126,18)),
                 (.505,(245,160,11)),(.64,(255,193,29)),(.79,(255,248,153)),
                 (.9,(255,203,48)),(1.1,(225,121,11))]
    else:
        stops = [(0,(252,218,117)),(.3,(255,255,228)),(.73,(255,253,211)),(1,(243,184,77))]
    plane = _ramp(v,stops)
    grain = np.random.default_rng(94).normal(0,2.0,a.shape)
    plane += grain[:,:,None]
    bevel = _ramp(light,[(-1,(115,39,4)),(-.79,(186,84,8)),(-.58,(255,168,23)),
                         (-.4,(255,236,132)),(-.18,(158,63,8)),(.37,(243,156,18)),
                         (.63,(255,223,85)),(.92,(255,255,212)),(1,(255,252,183))])
    metal = _ramp(light,[(-1,(74,16,6)),(-.46,(152,52,2)),(.25,(218,111,4)),
                         (.52,(252,191,35)),(1,(116,43,6))])
    depth = 29 if digit else 11
    outer = 8 if digit else 5
    rgb = np.zeros((*a.shape,3),np.uint8)
    wall = metal.astype(np.uint8)
    # Extrusion recedes away from a key light above left.
    # Draw the outline once. Redrawing it on each slice would hide the
    # gold side walls behind the nearer silhouette.
    silhouette = np.zeros((depth+1,round(depth*.48)+1),np.uint8)
    for off in range(depth+1):
        silhouette[depth-off,round(depth*.48)-round(off*.48)] = 1
    mask = cv.dilate(np.uint8(dist>=-outer-4)*255,silhouette,
                     anchor=(round(depth*.48),depth))
    rgb[mask>0] = (65,15,14)
    for off in range(depth,0,-1):
        profile = np.roll(dist, (off,round(off*.48)), (0,1))
        skin = profile >= -outer
        if off == depth - 2:
            rgb[skin] = (255,183,47)
        else:
            strip = np.roll(wall,(off,round(off*.48)), (0,1))
            rgb[skin] = strip[skin]
    def paint(limit, shade):
        gate = np.clip(d-limit+.5,0,1)[:,:,None]
        rgb[:] = np.clip(rgb*(1-gate)+shade*gate,0,255).astype(np.uint8)
        mask[:] = np.maximum(mask,(gate[:,:,0]*255).astype(np.uint8))
    paint(-outer-2, (103,32,5))
    paint(-outer, (255,228,111))
    paint(-outer+2, (144,53,4))
    paint(-.5, bevel)
    if digit:
        paint(11, (245,171,37))
        paint(13, (255,242,140))
        paint(15, plane)
    else:
        paint(4, plane)
    rgba = np.dstack([rgb,mask])
    return rgba, raw


def _project(im, char, cx, cy, scale, yaw, turn, sweep):
    rgba,mask = _cast(char)
    h,w = mask.shape
    if -.4 < sweep < 1.4:
        rgba = rgba.copy()
        a,b = np.ogrid[:h,:w]
        intensity = np.exp(-((b + .4*(a-h/2) - w*sweep)/(.085*w))**2)
        shine = np.uint8(intensity * (mask.astype(np.float32)/255) * 115)
        rgba[:,:,:3] = cv.add(rgba[:,:,:3], cv.cvtColor(shine,cv.COLOR_GRAY2RGB))
    src = np.float32([[0,0],[w,0],[w,h],[0,h]])
    corners = []
    for x,y in src:
        x,y = (x-w/2)*scale,(y-h/2)*scale
        z = x*sin(yaw)
        x *= cos(yaw)
        ratio = 1320 / (1320+z)
        corners.append((cx+ratio*(x*cos(turn)-y*sin(turn)),
                        cy+ratio*(x*sin(turn)+y*cos(turn))))
    corners = np.float32(corners)
    a,b = np.floor(corners.min(0)).astype(int)
    c,d = np.ceil(corners.max(0)).astype(int)
    width,height = int(c-a),int(d-b)
    if width < 1 or height < 1:
        return
    mat = cv.getPerspectiveTransform(src,np.float32(corners-(a,b)))
    layer = cv.warpPerspective(rgba,mat,(width,height),flags=cv.INTER_LINEAR)
    alpha = Image.fromarray(layer[:,:,3])
    shadow = cv.GaussianBlur(layer[:,:,3], (0,0), 7.5)
    im.paste((11,3,17),(a+5,b+12,c+5,d+12),Image.fromarray(shadow))
    im.paste(Image.fromarray(layer[:,:,:3]),(a,b),alpha)


def _fan(a, t, first):
    """A folding New Year fan. Hinged ribs fan out from one rivet."""
    opening = .07 + .93*_cubic((t-.07)/.47)
    base_y = 1713 - 23 * opening
    radius = 403
    degrees = opening*(73 if first else 68) + 2.2*sin(t*4.6)
    n = 24
    tilt = radians(5*sin(t*2.4)*(1-opening))
    def pos(i,r):
        h = radians(degrees*(2*i/n-1))+tilt
        return _p(X+sin(h)*r,base_y-cos(h)*r)
    for j in range(n):
        shade = 1 if j%2 == 0 else .6
        base = _mix((125,38,14), (255,218,103), shade)
        ivory = _mix((140,47,19), (255,249,203), shade)
        red = _mix((97,7,13), (202,21,31), shade)
        def panel(r1,r2,color):
            pts = np.int32([pos(j,r1),pos(j,r2),pos(j+1,r2),pos(j+1,r1)])
            cv.fillConvexPoly(a,pts,color,AA)
        panel(14,radius,(90,29,18))
        panel(100,403,base)
        panel(120,399,red)
        panel(133,391,base)
        panel(143,364,ivory)
        panel(155,352,base if first else red)
        panel(176,317,red if first else base)
        panel(194,295,ivory if first else red)
        panel(210,282,base if first else red)
        cv.line(a,pos(j,14),pos(j,144),base,4,AA)
        cv.line(a,pos(j,140),pos(j,395),_mix(red,base,.45),1,AA)
    cv.line(a,pos(n,14),pos(n,403), GOLD,5,AA)
    cv.line(a,pos(0,14),pos(0,403), GOLD,5,AA)
    if opening > .45:
        for j in range(2,n,4):
            _flower(a,*pos(j,244),round(35*opening),radians(j*9),
                    (162,21,22) if first else PEARL,GOLD,RUBY if not first else PEARL)
    for r,c in [(28,RUBY),(22,GOLD),(15,(96,18,18)),(9,PEARL)]:
        cv.circle(a,_p(X,base_y), r,c,-1,AA)


def _sparkle(a,x,y,r):
    if r<2:
        return
    for w, col in ((1.0,GOLD),(.82,PEARL)):
        shape=[]
        for j in range(16):
            k = (1,.085,.31,.085)[j%4]*r*w
            shape.append(_p(x+cos(j*pi/8)*k,y+sin(j*pi/8)*k*1.22))
        cv.fillPoly(a,[np.int32(shape)],col,AA)
    cv.circle(a,_p(x,y),max(1,round(r*.075)),(255,255,255),-1,AA)


def _burst(a,x,y,t,seed,power):
    if not 0 < t < 1.09:
        return
    rng = Random(seed)
    phase = (1-exp(-2.35*t))*power
    for i in range(55):
        h = (i+rng.uniform(-.25,.25))*pi*2/55
        length = rng.uniform(.65,1.08)*phase
        ux,uy = sin(h)*length,cos(h)*length
        col = PEARL if i%3==0 else GOLD
        for j in range(8):
            p = 1 - j * .038 * (1 - .45*t)
            weight = max(0,1-t*.86-j*.083)
            if weight < .13:
                continue
            q = _p(x+ux*p,y+uy*p+51*t*t)
            cv.circle(a,q,max(1,round(2*weight)),_mix((162,34,17), col,weight),-1,AA)


def _confetti(a,t,rank):
    rng = Random(932 + rank)
    for i in range(215 if rank==1 else 128):
        angle = rng.random()*pi*2
        phase = t - HIT2 + rng.uniform(-.2,.03)
        # Always consume the same seeds, also when a piece is off-screen.
        length = rng.uniform(385,1230)
        size = rng.uniform(6,23)
        rot = angle + t*rng.uniform(-6,7)
        if phase < 0:
            continue
        d = 215 + (length-215)*(1-exp(-phase*3.4))
        x,y = X+cos(angle)*d,Y+sin(angle)*d+236*phase**2-103*phase
        if not (-22<x<W+22 and -22<y<H+22):
            continue
        # Keep the typographic lock-up free of drifting pieces.
        if abs(x-X)<443 and abs(y-Y)<348 or abs(x-X)<267 and 197<y<473:
            continue
        width = max(1, abs(size*.7*sin(t*7+angle*3)))
        points = cv.boxPoints(((x,y),(width,size),rot*180/pi))
        col = _mix((180,66,11), PEARL if i%3==0 else GOLD, .33+width/(size*1.07))
        cv.fillConvexPoly(a,np.int32(points),col,AA)


def frame(rank: int, t: float, duration: float) -> Image.Image:
    """Return frame t, relative to the start of rank's interstitial."""
    if rank not in range(1,6) or duration <= 0:
        raise ValueError("rank must be 1..5 and duration must be positive")
    first = rank == 1
    t = max(0., min(duration,t))
    a = _backdrop(first).copy()
    # Keep the travelling wave behind the title, fan and Japanese lettering.
    for cue in (HIT1,HIT2):
        u = (t-cue)/.43
        if 0 <= u < 1:
            radius = round(396+385*u)
            for r, col, line in ((radius, GOLD, round(8*(1-u))+1),
                                 (radius+19, PEARL, 2)):
                cv.ellipse(a, (X,Y), (r,r), 0, -50, 230, col, line, AA)
    _fan(a,t,first)
    _burst(a, 115, 440, t-HIT1,rank*3,188)
    _burst(a, 948, 459, t-.18,rank,226 if first else 170)
    if first:
        _burst(a,120,1266,t-.41,1,263)
        _burst(a,964,1358,t-.59,2,300)
    _confetti(a,t,rank)
    if first and t > HIT2:
        # Pine needles and a plum spray frame the gold medallion on rank 1.
        opening = _cubic((t-HIT2)/.265)
        for side in (-1,1):
            bx = X + side*302
            by = Y-273
            for j in range(25):
                angle = .20 + j*.042
                length = (128+12*sin(j*2.4))*opening
                q = _p(bx+side*sin(angle)*length,by-cos(angle)*length)
                cv.line(a,(bx,by),q,(248,185,62),3,AA)
                cv.circle(a,q,2,PEARL,-1,AA)
            if opening > .15:
                _flower(a,bx,by,round(65*opening),.28*side,RUBY,GOLD)
                _flower(a,bx+side*62,by+51,round(38*opening),.72*side,PEARL,GOLD,RUBY)
                _flower(a,bx-side*54,by-50,round(27*opening),.47*side,GOLD,PEARL,RUBY)
    for i in range(8 if first else 5):
        h = i*2*pi/(8 if first else 5) + t*.37 + .09*rank
        _sparkle(a,X+cos(h)*396,Y+sin(h)*396,
                 (18+20*first)*max(0.,sin(7*t+i*2.5))**3)
    # Brief local overexposure at each strike, strongest on the winner.
    strength = .22*exp(-((t-HIT1)/.04)**2)+(.33+.14*first)*exp(-((t-HIT2)/.045)**2)
    if strength>.002:
        a = cv.addWeighted(a,1-strength,a,0,250*strength)
    im = Image.fromarray(a)
    reveal = _cubic(t/.183)
    since = max(0., t-HIT2)
    bounce = exp(-10*since)*cos(31*since)
    sweep = -1.2 + 2.60*t
    # 第 and 位 arrive on the first hit, then kick slightly at the landing.
    for side,char in [(-1,"第"),(1,"位")]:
        cx = X+side*(314+83*(1-reveal)+7*bounce)
        _project(im,char,cx,Y+8,.58+.42*reveal,side*(1-reveal)*1.14,
                 side*(-.10*(1-reveal)+.035*bounce), sweep-side*.68)
    # Perspective entrance, settle, then a subtle breathing motion.
    f = _clamp((t-.055)/(HIT2-.055))
    if f > 0:
        s = f*f*(3-2*f)
        scale = (.145+.97*s) if f<1 else 1+.115*bounce+.016*sin(since*3)
        yaw = (1-s)*1.37*(-1 if rank%2 else 1)
        roll = -.18*(1-s)+.018*bounce
        _project(im,str(rank),X-5,Y-6-(1-s)*166,scale,yaw,roll,sweep)
    # A travelling specular highlight continues after the two impacts.
    rgb = np.array(im)
    for i,(x,y) in enumerate([(115,-252),(-145,180),(180,42),(-64,-249)]):
        peak = .38 + i*.25
        if rank==1:
            x *= .41
        _sparkle(rgb,X+x,Y+y,(51+16*first)*exp(-((t-peak)/.093)**2))
    return Image.fromarray(rgb)
