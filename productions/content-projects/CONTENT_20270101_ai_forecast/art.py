"""Compositing for the vertical New Year episode. Input motion is original H3 video."""
from functools import lru_cache
from math import pi, sin, cos, exp
from random import Random
import cv2 as cv
import numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from edit import *
import rank_cg, vignette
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
        label(im,(532,77),'2027   AI進化予想',49,YELLOW,serif=True)
        tx=['','旅のAIエージェント','家事ロボット','オフライン検索','動画の部分編集','声を保つ同時通訳'][rank]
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
        self.src=cv.VideoCapture(str(SRC/clip/'source.mp4'))
        self.n=int(self.src.get(cv.CAP_PROP_FRAME_COUNT));self.fps=self.src.get(cv.CAP_PROP_FPS)
        self.i=-1
        assert self.n>10 and self.fps==24,clip
    def read(self,t):
        k=min(self.n-1,max(0,round(t*self.fps)))
        if k!=self.i:
            if k!=self.i+1:self.src.set(cv.CAP_PROP_POS_FRAMES,k)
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
def flakes(im,t):
    rng=Random(20)
    d=ImageDraw.Draw(im,'RGBA')
    strength=ease((t-.95)/.65)*ease((4.38-t)/.42)
    if strength<=0:return
    for _ in range(210):
        z=rng.uniform(.23,1)
        x=rng.randint(0,W)+sin(t*2+z*13)*37
        y=(rng.randint(0,H)+t*z*290)%H
        r=2+z**3*9
        if (170<x<922 and 560<y<935):r*=.45
        d.ellipse((x-r,y-r,x+r,y+r),fill=(255,255,255,round((150+80*z)*strength)))
def filmstrip(im,t,dur):
    flakes(im,t)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((107,1060,913,1215),34,fill=NAVY,outline=YELLOW,width=4)
    label(im,(507,1112),'この区間だけ雪' if .95<t<4.38 else '元の映像',46,IVORY)
    d.rounded_rectangle((160,1164,862,1178),7,fill='#8390a4')
    d.rounded_rectangle((160+702*.95/dur,1157,160+702*4.38/dur,1185),10,fill='#9ee3f5')
    cx=round(160+702*t/dur)
    d.ellipse((cx-17,1154,cx+17,1188),fill='#ffb442',outline='#fffdeb',width=4)
def translation(im,t):
    if t<1.0:return
    d=ImageDraw.Draw(im,'RGBA')
    for i,(s,x,w,color,tx) in enumerate([('初笑い！',303,339,NAVY,IVORY),('First laugh!',710,420,IVORY,NAVY)]):
        q=ease((t-1.-i*.68)/.31)
        if not q:continue
        y=1045+round((1-q)*63)
        d.rounded_rectangle((x-w/2,y-66,x+w/2,y+66),37,fill=color,outline=GOLD,width=4)
        label(im,(x,y),s,57,tx)
        for j in range(28):
            phase=sin(t*9.3-j*.43-.68*i)**2*.67+sin(t*13+j*.55-i*3)**2*.33
            a=6+int(phase*42*(sin(pi*j/28)**.48))
            xx=x-153+j*11
            d.rounded_rectangle((xx,1187-a,xx+7,1187+a),3,fill='#ffe199' if i==0 else '#fffdf1')
    if t>1.68:label(im,(483,1043),'›',78,YELLOW,4,INK)
@lru_cache(maxsize=1)
def paper():
    top=np.array([244,226,184]);bt=np.array([255,246,225])
    y=np.arange(H)[:,None,None]/H
    arr=top*(1-y)+bt*y
    n=np.random.default_rng(200).normal(0,2.5,(H,W,1))
    return Image.fromarray((arr+n).clip(0,255).astype(np.uint8))
def searchscene(t,dur):
    im=paper().copy()
    d=ImageDraw.Draw(im)
    p=t/dur
    for i in range(10):
        plum(d,40 if i%2 else 997,361+i*94,34+(i*7)%21,i%3==0)
    d.rounded_rectangle((128,347,897,1272),radius=65,fill=NAVY,outline=GOLD,width=7)
    label(im,(526,414),'機内モード　｜　端末内',44,'#c7e6fd')
    d.rounded_rectangle((162,478,862,593),30,fill=IVORY)
    label(im,(516,532),'二人が笑った瞬間',59,INK)
    b=video('goodbye',.5+min(4.1,4.1*p))
    tile=b.crop((0,415,1080,1190)).resize((698,500),Image.Resampling.LANCZOS)
    im.paste(tile,(163,626))
    if p<.56:
        y=round(630+487*(p/.56))
        d.rectangle((163,y-6,861,y+5),fill='#50ffe4')
        label(im,(514,1193),'検索中'+'.'*((int(t*5)%3)+1),51,IVORY)
    else:
        d.rounded_rectangle((177,641,847,1114),29,outline=YELLOW,width=6)
        label(im,(515,1193),'見つけました！',55,YELLOW)
        for x in [120,908]:sparkle(im,x,835,45*max(0,sin((p-.56)*pi*3.6)))
    return im
def display(turns,index,k):
    r=turns[index];time=k/FPS; t=(k-r['first'])/FPS;dur=r['duration'];rank=r['rank']
    if r['type']=='rank':return rank_cg.frame(rank,t,dur)
    if index<2:
        im=video('greet',time*.978)
    elif index==3:
        im=video('him',.16+t*.68)
        translation(im,t)
    elif index==5:
        im=video('her',2.82+t*.97)
        filmstrip(im,t,dur)
    elif index==7:
        if t<2.42: im=video('him',4.36+t)
        else:im=searchscene(t-2.42,dur-2.42)
    elif index==9:
        if t<1.72:im=video('her',.18+t)
        else:im=vignette.frame(2,t-1.72,dur-1.72)
    elif index in (11,12):
        start=turns[11]['first']/FPS; elapsed=time-start
        if elapsed<1.75:im=video('him',.78+elapsed)
        else:im=vignette.frame(1,elapsed-1.75,turns[12]['stop']/FPS-start-1.75)
    else:im=video('goodbye',.10+t*1.34)
    head=header(-1 if index==13 else rank)
    im.paste(head,(0,0),head)
    captions(im,r,time)
    if index in (0,1,13):
        for j,(x,y) in enumerate([(104,386),(916,471),(542,438),(208,1025),(816,1111)]):
            sparkle(im,x,y,29*max(0,sin(4.8*time+j*1.2))**4)
    return im
