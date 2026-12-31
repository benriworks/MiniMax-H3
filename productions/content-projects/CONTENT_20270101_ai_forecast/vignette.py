"""Two original, animated examples for the 2027 AI forecast.

Use frame(2, t, duration) for the laundry scene, frame(1, t, duration)
for the airport scene. The timeline is normalized to the narration length.
"""
from functools import lru_cache
from math import cos, hypot, pi, sin, sqrt
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
TOP, BOTTOM = 285, 1300
INK = "#183957"
BLUE, SKY, OCEAN = "#286FAD", "#74CFEC", "#08648A"
CREAM, WHITE = "#FFF6E1", "#FFFEF6"
TEAL, CYAN = "#007865", "#6DF4CE"
RED, YELLOW = "#BF3835", "#FFBC36"


def _ease(u):
    u = min(1.,max(0.,u))
    return u*u*(3-2*u)


def _motion(t, keys):
    for (s, a), (e, b) in zip(keys,keys[1:]):
        if t <= e:
            return a+(b-a)*_ease((t-s)/(e-s))
    return keys[-1][1]


@lru_cache(maxsize=24)
def _font(size):
    f = ImageFont.truetype("C:/Windows/Fonts/NotoSansJP-VF.ttf",size)
    f.set_variation_by_axes([830])
    return f


class _Art:
    """Use display-space coordinates for a twice-sampled moving region."""
    def __init__(self, image, offset=0):
        self.im = image
        self.d = ImageDraw.Draw(image, "RGBA")
        self.offset = offset

    def xy(self,x,y):
        return round(2*x),round(2*(y-self.offset))

    def box(self,x,y,r,b,fill,stroke=None,w=1,rad=0):
        self.d.rounded_rectangle((self.xy(x,y),self.xy(r,b)),radius=round(2*rad),
                                 fill=fill,outline=stroke,width=round(w*2))

    def oval(self,x,y,rx,ry,fill,stroke=None,w=1):
        self.d.ellipse((self.xy(x-rx,y-ry),self.xy(x+rx,y+ry)),fill,stroke,round(w*2))

    def arc(self,x,y,rx,ry,start,end,color,w):
        self.d.arc((self.xy(x-rx,y-ry),self.xy(x+rx,y+ry)),start,end,color,round(w*2))

    def line(self,points,color,w,round_cap=False):
        self.d.line([self.xy(x,y) for x,y in points],color,round(w*2),joint='curve')
        if round_cap:
            for (x,y) in (points[0],points[-1]):
                self.oval(x,y,w/2,w/2,color)

    def poly(self,points,color,outline=None,w=2):
        self.d.polygon([self.xy(x,y) for x,y in points],color,outline,round(w*2))

    def label(self,x,y,text,size,fill=INK):
        f = _font(round(size*2))
        a,b,c,d = f.getbbox(text)
        x,y = self.xy(x,y)
        self.d.text((x-(a+c)/2,y-(b+d)/2),text,font=f,fill=fill)


def _gradient(stops):
    y = np.arange(H*2)/2
    bands = np.stack([np.interp(y,list(stops),channels)
                      for channels in zip(*stops.values())],axis=1)
    return Image.fromarray(np.uint8(np.repeat(bands[:,None,:],W*2,axis=1)))


def _cloud(a,x,y,s):
    a.box(x-88*s,y,x+88*s,y+18*s,WHITE,rad=8*s)
    for dx,r in [(-49,25),(-12,45),(30,33),(64,18)]:
        a.oval(x+dx*s,y,r*s,r*s*.77,WHITE)


def _shine(a,x,y,r,col=YELLOW):
    if r<=1: return
    a.poly([(x,y-r),(x+r*.21,y-r*.22),(x+r*.84,y),(x+r*.21,y+r*.22),
            (x,y+r),(x-r*.21,y+r*.22),(x-r*.84,y),(x-r*.21,y-r*.22)],col)


def _plant(a,x,y):
    for j in range(7):
        bend = (j-3)/3
        r=125-42*abs(bend)
        x2,y2=x+90*bend,y-r
        a.line([(x,y),(x+23*bend,y-r*.58),(x2,y2)],"#416E5A",5)
        shape=[]
        for i in range(24):
            t=i*2*pi/24
            shape.append((x2+cos(t)*21+sin(t)*36*bend,y2+sin(t)*36))
        a.poly(shape,["#42866B","#729E5F","#8EB26C"][j%3])
        a.line([(x2+22*bend,y2-24),(x2-20*bend,y2+22)],"#B9CA82",2)
    a.poly([(x-60,y),(x+60,y),(x+48,y+82),(x-48,y+82)],"#E98952")
    a.box(x-68,y-5,x+68,y+16,"#FFC27D",rad=6)
    a.line([(x-51,y+60),(x+51,y+60)],"#FFD49E",6)


def _room(a):
    # Shoji window in a sunlit laundry room.
    a.box(-15,303,744,890,"#E2AD75",rad=12)
    a.box(-8,322,721,865,"#ADDEEF")
    a.oval(168,448,83,83,"#FFE49D")
    _cloud(a,70,502,.81)
    _cloud(a,533,422,1.25)
    a.poly([(0,672),(267,518),(340,577),(515,478),(728,629),(728,860),(0,860)],"#8DB8BA")
    a.poly([(0,603),(227,661),(392,570),(721,663),(721,857),(0,857)],"#94BA94")
    for j in range(8):
        a.oval(j*98,720-25*cos(j),94,53,"#719F72")
    for x in [110,313,515,717]:
        a.box(x-7,317,x+7,858,"#F7D497")
    for y in [534,725]:
        a.box(-10,y,720,y+12,"#FFE7B1")
    a.box(-10,774,746,946,"#FFF4D6")
    a.box(-10,779,758,808,"#CE9361",rad=8)
    a.box(-10,774,758,797,"#F8CF92",rad=8)
    _plant(a,81,692)
    # Birch shelving, neatly folded linens and ceramic vessels.
    a.box(824,328,1100,931,"#F1C38A",rad=12)
    a.box(845,353,1100,919,"#AD7051")
    for j in range(3):
        a.box(856,366+j*192,1100,522+j*192,"#D9905C",rad=5)
        for k,color in enumerate((("#7EB2AA","#ACD9CC","#F5F4D7"),
                                  ("#EBAC81","#F2CF8F","#FFF2C6"),
                                  ("#6F9EB1","#BBD7C9","#FFFFEB"))[j]):
            y = 520+192*j-43*k
            a.box(874-4*k,y-42,1058-2*k,y,color,"#9F6853",2,18)
            a.line([(899,y-20),(1051-3*k,y-20)],(0,50,60,42),3)
        a.box(830,521+j*192,1080,548+j*192,"#FFD297",rad=4)
    # Warm diagonal shafts of light.
    a.poly([(25,321),(152,321),(810,922),(547,922)],(255,252,224,44))
    a.poly([(329,321),(382,321),(1057,922),(950,922)],(255,252,224,43))
    a.box(0,918,1080,945,"#BD7D50")
    a.box(0,927,1080,1394,"#EEC797")
    for j in range(7):
        a.line([(0,945+66*j),(1080,945+66*j)],"#D59261",3)
        a.line([(0,948+66*j),(1080,948+66*j)],"#FFE0AF",3)
    for x in range(-750,1810,279):
        a.line([(526+(x-526)*.38,927),(x,1394)],"#D8A977",2)
    a.oval(507,1118,486,106,(116,54,37,28))
    a.box(0,1360,1080,1392,"#AD7652")


def _airport(a):
    # Windows look out on layered foothills and the apron.
    a.oval(789,490,219,219,(255,244,188,68))
    a.oval(789,490,127,127,"#FFF7C5")
    _cloud(a,77,436,.87)
    _cloud(a,426,312,.9)
    _cloud(a,920,513,1.14)
    _cloud(a,460,636,1.21)
    a.poly([(0,865),(252,655),(340,742),(557,597),(736,708),(920,619),
            (1080,719),(1080,920),(0,920)],"#AECAD5")
    a.poly([(0,843),(193,750),(447,860),(687,730),(867,789),
            (1080,725),(1080,929),(0,929)],"#80ABBC")
    rng = Random(401)
    for x in range(0,W,57):
        y=rng.randint(771,865)
        a.box(x,y,x+53,903,"#628EA4")
        a.line([(x+10,y+10),(x+10,875)],"#9AC2C5",6)
        for wy in range(y+13,894,18):
            a.line([(x+20,wy),(x+47,wy)],"#F8DEA9",4)
    # Control tower with offset glass panes.
    a.poly([(902,635),(979,635),(998,926),(882,926)],"#CEE2DD")
    a.poly([(949,645),(979,645),(998,926),(958,926)],"#779DB0")
    a.box(883,613,994,662,"#4C849C",rad=5)
    a.poly([(847,556),(1034,556),(1000,620),(875,620)],INK)
    for j in range(6):
        a.poly([(861+j*26,565),(881+j*26,565),(893+j*20,608),(880+j*20,608)],"#76C5E4")
    a.box(840,541,1041,558,WHITE,rad=6)
    a.line([(939,541),(939,447)],INK,4)
    a.oval(939,448,8,8,RED)
    a.box(0,876,1080,958,"#89AA7A")
    a.box(0,911,1080,1065,"#7995A8")
    for x in range(-300,1350,160):
        a.box(x,955,x+97,967,WHITE)
    a.box(0,1017,1080,1318,"#B3CAD0")
    for x in range(-800,1901,207):
        a.line([(500+(x-500)*.31,1017),(x,1324)],"#8AADB7",4)
    for y in [1059,1138,1256]:
        a.line([(0,y),(1080,y)],"#98B8C1",3)
    for x in [27,1062]:
        a.box(x-19,0,x+20,1290,"#4B708B")
        a.box(x-18,0,x-4,1290,"#DAEBED")
    a.box(0,1276,1080,1310,"#4A7386")
    a.poly([(0,0),(233,0),(763,1275),(514,1275)],(255,255,255,32))
    a.poly([(283,0),(339,0),(864,1275),(796,1275)],(255,255,255,29))


@lru_cache(maxsize=2)
def _background(rank):
    if rank==2:
        bg = _gradient({0:(255,246,218),760:(254,225,180),1250:(251,211,164),1920:(255,235,193)})
        _room(_Art(bg))
    else:
        bg = _gradient({0:(64,166,217),435:(138,216,241),800:(255,234,202),
                        1200:(203,228,228),1920:(245,236,212)})
        _airport(_Art(bg))
    low = bg.resize((W,H),Image.Resampling.LANCZOS)
    crop = bg.crop((0,TOP*2,W*2,BOTTOM*2))
    return low, crop


def _basket(a,x,left,front):
    if not front:
        a.oval(x,1178,172,42,(88,50,67,53))
        a.oval(x,1016,160,64,"#935632","#7B4329",7)
        a.oval(x,1016,149,54,"#6A4533","#E1A05A",7)
        return
    arc=[(x+157*cos(j*pi/32),1015+39*sin(j*pi/32)) for j in range(33)]
    a.poly([*arc,(x-131,1169),(x+131,1169)],"#D8944E","#925830",4)
    a.oval(x,1165,132,35,"#A46534","#794326",4)
    for y in range(1158,1014,-20):
        wide=156-(y-1011)*.16
        a.arc(x,y,wide,38,0,180,"#94592C",3)
        a.arc(x,y+1,wide-2,31,0,180,"#FFD28A",6)
    for i in range(-5,6):
        h = sqrt(1-(i/5.2)**2)
        a.line([(x+i*29.3,1018+h*37),(x+i*24,1163+h*31)],"#AD6838",15)
        a.line([(x+i*29.3,1018+h*37),(x+i*24,1163+h*31)],"#FFD594",8)
    a.arc(x,1015,163,47,0,180,"#723B22",27)
    a.arc(x,1015,161,47,0,180,"#FFC87A",18)
    a.arc(x,1013,160,48,0,180,"#FFE7AC",6)
    a.box(x-128,1050,x+128,1159,"#965637",rad=22)
    a.box(x-128,1042,x+128,1151,WHITE,BLUE if left else "#C45D35",6,22)
    a.label(x,1095,"お父さん" if left else "わたし",53,INK if left else "#953316")


def _linen(a,x,y,blue):
    dark,middle,light = (("#2B657F","#75C5E2","#C3F2F8") if blue else
                         ("#A84228","#FB8757","#FFD499"))
    a.box(x-108,y-42,x+108,y+42,middle,dark,5,23)
    a.box(x-102,y-37,x+102,y-11,light,rad=15)
    a.box(x-82,y-8,x+105,y+29,dark,rad=14)
    a.box(x-74,y-2,x+105,y+19,middle,rad=10)
    a.box(x-67,y-38,x-43,y+36,WHITE,rad=3)
    a.box(x-56,y-36,x-50,y+34,middle)
    a.line([(x-82,y+28),(x+91,y+28)],light,4)
    for j in range(6):
        a.line([(x+66+5*j,y-31),(x+66+5*j,y-19)],middle,2)


def _robot_head(a,x,y,t,gaze):
    # Porcelain housing, enamel trim, glass face and independent eye saccades.
    look = gaze*13
    a.line([(x+109,y-80),(x+130,y-153)],INK,13,True)
    a.oval(x+131,y-151,22,22,YELLOW,INK,5)
    a.oval(x+125,y-157,6,6,WHITE)
    for k in (-1,1):
        a.box(x+k*169-32,y-47,x+k*169+32,y+53,"#FFAD32",INK,6,26)
        a.box(x+k*169-25,y-35,x+k*169+25,y+24,"#FFDF78",rad=21)
    a.box(x-182,y-126,x+182,y+126,"#A8C4D1",INK,7,98)
    a.box(x-175,y-119,x+175,y+104,"#F6F9F1",rad=91)
    a.arc(x-57,y-53,77,54,201,262,WHITE,11)
    x += look
    a.box(x-151,y-80,x+151,y+89,"#52758C",rad=73)
    a.box(x-151,y-78,x+151,y+80,"#112F46","#092135",6,70)
    a.box(x-139,y-69,x+139,y+54,"#1C425B",rad=61)
    a.arc(x-59,y-12,69,47,211,267,"#4D7790",6)
    blink = 1-max(0,1-abs(t-.295)/.023,1-abs(t-.657)/.02)
    for k in (-1,1):
        xx=x+k*67+look
        if t<.87:
            a.oval(xx,y-7,16,4+blink*22,CYAN)
            if blink>.6:
                a.oval(xx-4,y-18,5,5,WHITE)
        else:
            a.arc(xx,y+5,23,22,200,340,CYAN,10)
        a.oval(x+k*104,y+27,14,7,"#FC9983")
    a.arc(x+look*.5,y+14,25,19,16,164,CYAN,7)


def _arm(a,shoulder,hand,side):
    sx,sy=shoulder
    hx,hy=hand
    dx,dy=hx-sx,hy-sy
    # Two-link inverse kinematics in the frontal plane.
    distance=max(1,hypot(dx,dy))
    offset=sqrt(max(0,193**2-distance**2/4))
    ex,ey=(sx+hx)/2+side*offset*dy/distance,(sy+hy)/2-side*offset*dx/distance
    for x,y,s in [(sx,sy,68),(ex,ey,51)]:
        a.oval(x,y,s,s,"#6D91A6",INK,6)
        a.oval(x,y,s-16,s-16,"#C1D6E0",INK,4)
        a.oval(x,y,15,15,OCEAN)
    for u,v,width in [((sx,sy),(ex,ey),76),((ex,ey),(hx,hy),66)]:
        p=tuple(.86*b+.14*c for b,c in zip(u,v))
        q=tuple(.20*b+.80*c for b,c in zip(u,v))
        a.line([p,q],INK,width+10,True)
        a.line([p,q],"#BCD0DA",width,True)
        a.line([(p[0]-5,p[1]-8),(q[0]-5,q[1]-8)],WHITE,width-18,True)
        a.line([(p[0]-6,p[1]-12),(q[0]-6,q[1]-12)],"#E3F7FC",10,True)
    a.oval(hx,hy,34,34,OCEAN,INK,6)
    a.oval(ex,ey,23,23,"#65BDBD",INK,5)
    a.oval(ex,ey,8,8,CYAN)


def _laundry(a,t):
    # First coral towel to the right, then blue to the left. Hands open
    # at each deposit and the torso follows the load without sliding it.
    x=_motion(t,[(0,504),(.12,504),(.32,778),(.39,778),(.51,504),(.58,504),
                 (.77,230),(.84,230),(.98,504)])
    y=_motion(t,[(0,902),(.09,983),(.13,983),(.21,810),(.25,810),(.34,1003),
                 (.383,1003),(.44,856),(.54,1063),(.575,1063),(.665,811),
                 (.697,811),(.79,1003),(.831,1003),(.906,831),(1,873)])
    spread=_motion(t,[(0,29),(.091,0),(.33,0),(.39,42),(.49,40),(.547,0),
                       (.79,0),(.85,41),(.98,51)])
    cx=504+(x-504)*.43
    cy=746+(y-920)*.21
    gaze=_motion(t,[(0,0),(.175,1),(.385,1),(.47,0),(.6,-1),(.815,-1),(.933,0)])
    # Torso with a recessed status lamp.
    a.box(414,851,594,966,"#7695A9",INK,5,22)
    a.box(cx-64,cy-131,cx+64,cy+4,"#6A92A4",INK,6,23)
    a.box(cx-145,cy-73,cx+145,cy+195,"#ACCADE",INK,6,87)
    a.box(cx-138,cy-67,cx+138,cy+167,WHITE,rad=81)
    a.box(cx-62,cy+12,cx+62,cy+65,INK,rad=27)
    for j in (-1,0,1):
        a.oval(cx+28*j,cy+39,9,9,CYAN if t>.82 or j<0 else YELLOW)
    for side in (-1,1):
        _arm(a,(cx+147*side,cy+12),(x+side*(118+spread),y-22),side)
    _robot_head(a,cx+16*gaze,cy-201+sin(11*t)*6,t,gaze)
    _basket(a,230,True,False)
    _basket(a,778,False,False)
    a.oval(504,1114,114,24,(102,56,47,max(0,round(63*(1-_ease((t-.57)/.07))))))
    if t<.552:
        _linen(a,504,1063,True)
    elif t<=.804:
        _linen(a,x,y,True)
    else:
        _linen(a,230,1003,True)
    if t<.09:
        _linen(a,504,983,False)
    elif t<=.35:
        _linen(a,x,y,False)
    else:
        _linen(a,778,1003,False)
    for side in (-1,1):
        hx=x+side*(110+spread)
        a.box(hx-30,y-37,hx+30,y+30,"#B3C9D4",INK,5,22)
        a.box(hx-24,y-29,hx+24,y+16,WHITE,rad=17)
        for h in [y-14,y+7]:
            a.line([(hx+side*4,h),(hx-side*23,h)],"#769DAC",3,True)
    for i,bx in enumerate([778,230]):
        _basket(a,bx,bx==230,True)
        done=.36 if not i else .81
        if t>done:
            delta=t-done
            _shine(a,bx+90,936-145*delta,39*sin(pi*min(1,delta/.19)))
            _shine(a,bx-77,930-117*delta,31*sin(pi*min(1,delta/.15)))
    if t>.86:
        _shine(a,cx-239,cy-250,36*_ease((t-.86)/.08))
        _shine(a,cx+217,cy-290,25*_ease((t-.88)/.08))


def _plane(a,x,y,s):
    """A two-engine passenger plane, climbing gently."""
    def p(u,v):
        return x+s*(u+.13*v),y+s*(v-.13*u)
    def poly(color,coords):
        a.poly([p(u,v) for u,v in coords],color)
    poly("#B3C9CE",[(0,-8),(-81,-77),(-54,-77),(61,-10)])
    poly(BLUE,[(-97,-9),(-144,-74),(-119,-77),(-45,-10)])
    poly(CYAN,[(-113,-68),(-72,-34),(-93,-32)])
    poly("#FFD191",[(-142,-72),(-120,-76),(-113,-70),(-137,-65)])
    fuselage=[(-144,-11),(-106,-16),(74,-21),(98,-19),(112,-15),
              (128,-6),(143,1),(146,9),(141,15),(120,19),
              (59,24),(-65,21),(-106,12),(-139,2)]
    poly("#D0E2E6",fuselage)
    poly(WHITE,[(-144,-11),(-106,-16),(74,-21),(98,-19),(112,-15),
                (128,-6),(143,1),(146,8),(43,13),(-77,10),(-139,2)])
    poly("#2C73A1",[(-111,9),(72,16),(138,12),(120,19),(58,24),(-65,21)])
    poly(INK,[(96,-13),(110,-13),(124,-6),(122,-4),(98,-4)])
    for j in range(-89,86,14):
        a.oval(*p(j,-4),3.4*s,4*s,INK)
    poly(BLUE,[(-126,-3),(-162,-25),(-145,-25),(-98,-4)])
    poly("#93B1C2",[(44,4),(-71,63),(-103,65),(-98,55),(-8,4)])
    poly(WHITE,[(34,4),(-71,53),(-102,57),(-8,3)])
    poly(YELLOW,[(-71,53),(-102,57),(-103,65),(-72,63)])
    poly(BLUE,[(24,21),(-21,27),(-23,38),(27,42),(31,29)])
    a.oval(*p(25,31),10*s,12*s,INK,WHITE,2*s)


def _inn(a,x,y,s):
    def box(l,t,r,b,col):
        a.box(x+s*l,y+s*t,x+s*r,y+s*b,col)
    box(-128,54,128,62,"#4E7480")
    for side in (-1,1):
        for dx,r in [(100,22),(121,16)]:
            a.oval(x+side*dx*s,y+28*s,r*s,r*1.43*s,"#359881")
            a.line([(x+side*dx*s,y+28*s),(x+side*dx*s,y+56*s)],INK,4*s)
    box(-87,-59,87,53,WHITE)
    box(54,-59,87,53,"#FFCA85")
    box(-93,-66,93,-52,"#955331")
    box(-76,-80,54,-66,"#C8793E")
    for u in (-72,-40,-8,24,58):
        for v in (-42,-11):
            box(u,v,u+17,v+21,INK)
            box(u+3,v+2,u+16,v+15,"#FFA82B" if u in (-40,24) else "#6DC7D4")
    box(-21,21,21,54,INK)
    box(-2,21,2,54,"#F4D59C")
    box(-40,16,40,25,RED)
    for q in (-67,-47,39,59):
        box(q,26,q+12,44,OCEAN)
    box(-29,52,29,58,"#DEA369")


def _check(a,x,y,r):
    a.oval(x,y,r,r,TEAL,WHITE,4)
    a.line([(x-.48*r,y-.01*r),(x-.12*r,y+.35*r),(x+.47*r,y-.32*r)],WHITE,.2*r,True)


def _ticket(a,x,t,flight):
    # Mirrored proposals rise from below the status bar. The notches,
    # perforation and boarding time visually distinguish each ticket.
    start=.175 if flight else .253
    show=_ease((t-start)/.13)
    if show<=0:return
    check=.72 if flight else .78
    confirmed=t>=check
    y=575+729*(1-show)-13*sin(pi*show)-10*sin(pi*_ease((t-check)/.095))
    border=TEAL if confirmed else (OCEAN if flight else "#B05028")
    a.box(x-190,y+12,x+190,y+427,(20,53,79,74),rad=35)
    a.box(x-192,y,x+192,y+414,WHITE,border,6,35)
    a.box(x-175,y+16,x+175,y+217,("#A4DBF1" if flight else "#FFE2A0"),rad=20)
    if flight:
        _cloud(a,x-109,y+156,.55)
        _cloud(a,x+112,y+58,.59)
        _plane(a,x-26+39*t,y+104-12*sin(4*t),1.01)
    else:
        a.oval(x+97,y+64,30,30,"#FFFDEF")
        _cloud(a,x-114,y+58,.41)
        _inn(a,x,y+123,1.31)
    a.label(x,y+266,"代替便" if flight else "宿泊先",64,border)
    for u in range(-160,162,28):
        a.line([(x+u,y+314),(x+u+12,y+314)],"#9BB4BA",4)
    for k in (-1,1):
        a.oval(x+k*191,y+314,12,12,border)
    a.label(x,y+359,"16:30発" if flight else "駅前・1泊",53,INK)
    if confirmed:
        _check(a,x+136,y+52,44+9*sin(pi*_ease((t-check)/.064)))
        _shine(a,x+65,y+60,29*sin(pi*_ease((t-check)/.16)),WHITE)


def _hand(a,x,y):
    # Human confirmation, with the index finger touching the button.
    contour=[(-11,2),(-9,-6),(-4,-10),(4,-10),(10,-4),(12,28),(19,24),
             (27,23),(34,30),(45,30),(51,37),(60,40),(64,48),(61,82),
             (48,103),(0,103),(-18,75),(-38,48),(-34,40),(-24,37),(-11,48)]
    a.poly([(x+u,y+v) for u,v in contour],WHITE,INK,5)
    for i in (1,2,3):
        a.line([(x+19*i-8,y+23+5*i),(x+19*i-8,y+48+4*i)],INK,4)
    a.box(x-9,y+90,x+57,y+122,BLUE,INK,5,7)
    a.oval(x+43,y+106,5,5,WHITE)


def _travel(a,t):
    # An initial incoming flight is replaced by alternative tickets.
    # Only the traveller's tap (.647) can trigger the two green checks.
    arrival=_ease(t/.16)
    if t<.328:
        departure=_ease((t-.174)/.145)
        _plane(a,282+235*arrival+1020*departure,766-41*arrival-94*departure,2.42)
    base=502-149*_ease((t-.095)/.103)
    a.box(base-145,395,base+145,529,(65,16,29,67),rad=65)
    a.box(base-145,384,base+145,517,RED,WHITE,5,65)
    a.oval(base-83,450,33,33,WHITE)
    for side in (-1,1):
        a.line([(base-83-15,450-15*side),(base-83+15,450+15*side)],RED,9,True)
    a.label(base+40,448,"欠航",69,WHITE)
    show=_ease((t-.128)/.085)
    if show>0:
        bx=732+695*(1-show)
        a.line([(bx-205,450),(bx-166,450)],INK,11,True)
        a.line([(bx-184,430),(bx-164,450),(bx-184,470)],INK,11,True)
        a.box(bx-137,391,bx+175,523,(30,64,98,72),rad=29)
        a.box(bx-137,382,bx+175,513,INK,WHITE,5,29)
        a.label(bx+18,446,"AIが提案",61,WHITE)
    _ticket(a,289,t,True)
    _ticket(a,717,t,False)
    # Draw a confirmation control, then a receipt once both tasks finish.
    show=_ease((t-.32)/.12)
    if show>0:
        x = 502
        y = 1129+358*(1-show)
        press = sin(pi*_ease((t-.606)/.078))
        done=t>=.78
        dy = 10*press
        a.box(x-338,y-63,x+338,y+90,INK,rad=72)
        a.box(x-338,y-77+dy,x+338,y+67+dy,TEAL if done else YELLOW,INK,6,72)
        if done:
            _check(a,x-243,y-4,42)
            a.label(x+46,y-7,"予約変更完了",70,WHITE)
            for side in (-1,1):
                q=_ease((t-.78)/.085)
                _shine(a,x+side*(337+28*q),y-75,47*q)
                _shine(a,x+side*(353+41*q),y+40,27*q,WHITE)
        else:
            a.label(x-22,y-6+dy,"本人が承認",74,INK)
        if .467<t<.75:
            hand=_ease((t-.467)/.15)-_ease((t-.681)/.069)
            if t>.635:
                q=_ease((t-.635)/.115)
                a.oval(x+208,y-6,61*q,61*q,None,WHITE,7*(1-q)+1)
            _hand(a,x+208+136*(1-hand),y-6+dy+238*(1-hand))


def frame(rank: int, t: float, duration: float) -> Image.Image:
    """Return a complete 1080×1920 RGB frame. Add dialogue overlays separately."""
    if rank not in (1,2) or duration<=0:
        raise ValueError("Expected rank 1 or 2, positive duration")
    base, crop = _background(rank)
    canvas = _Art(crop.copy(),TOP)
    progress = min(1.,max(0.,t/duration))
    (_laundry if rank==2 else _travel)(canvas,progress)
    result = base.copy()
    result.paste(canvas.im.resize((W,BOTTOM-TOP), Image.Resampling.LANCZOS),(0,TOP))
    return result
