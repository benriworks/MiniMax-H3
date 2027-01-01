"""Compositing for the vertical New Year episode. Input motion is original H3 video."""
from functools import lru_cache
from math import pi, sin, cos, exp
from random import Random
import cv2 as cv
import numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from edit import *
sys.path.append(str(HERE.parent))
import rank_cg
cv.setNumThreads(1)
W,H=1080,1920
IVORY='#fff8df'; NAVY='#0e1b35'; YELLOW='#ffe288'; GOLD='#ebad42'; VERM='#b41427'; INK='#0a1025'
def ease(x):
    q=max(0,min(1,x))
    return 1-(1-q)**3
@lru_cache(maxsize=28)
def font(px,serif=False,weight=900):
    f=ImageFont.truetype('C:/Windows/Fonts/Noto'+('Serif' if serif else 'Sans')+'JP-VF.ttf',int(px))
    f.set_variation_by_axes([weight])
    return f
@lru_cache(maxsize=200)
def stamp(s,px,fill,stroke,outline,serif=False,weight=900):
    ft=font(px,serif,weight)
    x,y,X,Y=ft.getbbox(s,stroke_width=stroke)
    im=Image.new('RGBA',(X-x+4,Y-y+4))
    ImageDraw.Draw(im).text((2-x,2-y),s,font=ft,fill=fill,stroke_width=stroke,stroke_fill=outline)
    return im
def label(im,xy,s,px,fill,stroke=0,outline=INK,serif=False,weight=900):
    tag=stamp(s,px,fill,stroke,outline,serif,weight)
    x,y=xy; pos=(round(x-tag.width/2),round(y-tag.height/2))
    im.paste(tag,pos,tag)
def plum(d,x,y,size,red=True):
    for q in range(5):
        a=q*2*pi/5+.12
        u=x+sin(a)*size*.57;v=y-cos(a)*size*.57;r=size*.46
        d.ellipse((u-r,v-r,u+r,v+r),fill=VERM if red else IVORY,outline='#fbc97d',width=max(1,round(size*.064)))
    r=.21*size
    d.ellipse((x-r,y-r,x+r,y+r),fill=YELLOW,outline=GOLD,width=2)
@lru_cache(maxsize=12)
def header(rank):
    im=Image.new('RGBA',(W,364))
    d=ImageDraw.Draw(im)
    d.polygon([(0,0),(W,0),(W,262),(526,312),(0,262)],fill='#152548',outline=GOLD,width=7)
    d.polygon([(0,0),(W,0),(W,248),(526,298),(0,248)],fill=NAVY,outline=YELLOW,width=2)
    for right in [False,True]:
        x=1000 if right else 73
        for i in range(4):
            r=i*13+20
            d.arc((x-r,35-r,x+r,35+r),0,360,fill='#654633',width=3)
        plum(d,x+16,47,44,True);plum(d,x-17,101,27,False)
    if rank>0:
        label(im,(532,77),'2027   AI進化予想  ─  仮説' if rank==1 else '2027   AI進化予想',49,YELLOW,serif=True)
        tx=['','シンギュラリティ','ロボットの技能転移','自律型AI研究所','ワールドモデル','世界同時通訳'][rank]
        d.ellipse((56,99,246,291),fill=VERM,outline=GOLD,width=8)
        d.ellipse((67,110,235,280),outline=IVORY,width=2)
        label(im,(151,192),f'{rank}位',68,YELLOW,2,'#701a18',True)
        label(im,(615,190),tx,76,IVORY,2,INK,True)
    else:
        label(im,(538,81),'新 春   2 0 2 7' if rank==0 else '2027   AI進化予想',60,YELLOW,1,'#7c3d19',True)
        label(im,(530,202),'AI進化予想  ベスト5' if rank==0 else 'あなたの第1位は？',82,IVORY,2,INK,True)
    return im
class Player:
    def __init__(self,clip):
        self.src=cv.VideoCapture(str((OSRC if clip in ('him','her','greet','goodbye') else SRC)/clip/'source.mp4'))
        self.n=int(self.src.get(cv.CAP_PROP_FRAME_COUNT));self.fps=self.src.get(cv.CAP_PROP_FPS)
        self.i=-1
        assert self.n>10 and self.fps==24,clip
    def read(self,t):
        k=min(self.n-1,max(0,round(t*self.fps)))
        if k!=self.i:
            if k<=self.i:self.src.set(cv.CAP_PROP_POS_FRAMES,k)
            else:
                for _ in range(k-self.i-1):assert self.src.grab()
            ok,img=self.src.read();assert ok
            self.im=cv.resize(img,(W,H),interpolation=cv.INTER_AREA)[:,:,::-1].copy()
            self.i=k
        return Image.fromarray(self.im)
@lru_cache(maxsize=6)
def getplayer(clip):return Player(clip)
def video(clip,t):return getplayer(clip).read(t)
@lru_cache(maxsize=1)
def shade():
    alpha=np.interp(np.arange(780),[0,130,270,438,779],[0,126,203,234,246]).astype(np.uint8)
    layer=Image.new('RGBA',(W,780),INK);layer.putalpha(Image.fromarray(np.tile(alpha[:,None],(1,W))))
    return layer
def captions(im,turn,time):
    fade=shade();im.paste(fade,(0,H-780),fade)
    selected=turn['caps'][0]
    for c in turn['caps']:
        if time+.0001>=c['start']:selected=c
    lines=selected['text'].split('\n')
    col=YELLOW if turn['speaker']=='male' else '#ffbcb7'
    d=ImageDraw.Draw(im)
    y0=1425
    d.line((119,1294,905,1294),fill='#daa955',width=3)
    d.polygon([(497,1294),(511,1280),(525,1294),(511,1308)],fill=YELLOW)
    plum(d,107,1294,21,turn['speaker']=='female')
    plum(d,918,1294,21,turn['speaker']=='female')
    for j,l in enumerate(lines):
        sz=68
        tag=stamp(l,sz,'white',6,INK)
        assert tag.width<=895,(l,tag.width)
        y=y0+(j-(len(lines)-1)/2)*99+round((1-ease((time-selected['start'])/.105))*10)
        label(im,(508,y+5),l,sz,INK,8,INK)
        label(im,(508,y),l,sz,col if j==len(lines)-1 else '#fffdf4',5,INK)
    if turn['rank']>0:
        for k in range(5):
            start=323+80*k
            d.rounded_rectangle((start,1562,start+57,1570),radius=4,fill=YELLOW if k<=5-turn['rank'] else '#46526a')
def sparkle(im,x,y,r):
    if r<1:return
    pts=[(x+cos(k*pi/4)*r*(.19 if k%2 else 1),y+sin(k*pi/4)*r*(.19 if k%2 else 1)) for k in range(8)]
    ImageDraw.Draw(im).polygon(pts,fill='#fff5ae')
def laboratory(u):
    im=video('lab',u*4.96)
    # Clock advances from the evening to the dawn in the research vignette.
    m=int(22*60+u*9*60)
    d=ImageDraw.Draw(im,'RGBA')
    d.rounded_rectangle((68,351,326,447),radius=26,fill=(8,18,39,209),outline='#eed497',width=3)
    label(im,(196,399),f'{m//60%24:02}:{m%60:02}',62,'#fff0b9')
    return im
def plating(u):
    im=video('robots',u*4.96)
    # Pan down from the eyes to the food before the cut to the entire room.
    if u<.438:
        dy=round(531*ease(max(0,(u-.045)/.35)))
        im.paste(im.crop((0,dy,W,H)),(0,0))
        if dy:im.paste(INK,(0,H-dy,W,H))
    return im
def display(turns,index,k):
    r=turns[index];time=k/FPS;t=(k-r['first'])/FPS;dur=r['duration'];rank=r['rank']
    if r['type']=='rank':return rank_cg.frame(rank,t,dur)
    if index<2:
        im=video('greet',time*.978)
    elif index in (3,5,7,9):
        start={3:1.09,5:1.46,7:1.74,9:.86}[index]
        u=(t-start)/(dur-start)
        if u<0:
            actor,offset={3:('him',.16),5:('her',.14),7:('him',4.36),9:('her',2.33)}[index]
            im=video(actor,t+offset)
        elif index==3:
            import globalcast
            im=globalcast.frame(t-start,dur-start)
        elif index==5:im=video('world',u*4.96)
        elif index==7:im=laboratory(u)
        else:im=plating(u)
    elif index in (11,12):
        start=turns[11]['caps'][1]['start']
        if time<start:im=video('him',.84+t)
        else:
            import singularity
            im=singularity.frame(time-start,turns[12]['stop']/FPS-start)
    else:im=video('goodbye',.10+t*1.34)
    head=header(-1 if index==13 else rank)
    im.paste(head,(0,0),head)
    captions(im,r,time)
    if index in (0,1,13):
        for j,(x,y) in enumerate([(104,386),(916,471),(542,438),(208,1025),(816,1111)]):
            sparkle(im,x,y,29*max(0,sin(4.8*time+j*1.2))**4)
    return im
