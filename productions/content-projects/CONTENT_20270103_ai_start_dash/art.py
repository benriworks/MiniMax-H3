"""AIでスタートダッシュ！ Vertical composition and the animated 5-step edit."""
from layout import *
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
from functools import lru_cache as cache
import math,cv2
import numpy as np
import game,actors
cv2.setNumThreads(1)
DARK='#0b132d'; NAVY='#101a39';INK='#060c24'; SUN='#ffe142'; CYAN='#45edee'; WHT='#fffef5'; CORAL='#ff7863'
RZ=Image.Resampling
def clamp(x):return min(max(x,0.),1.)
def ramp(t,a,b):
    x=clamp((t-a)/(b-a));return x*x*(3-2*x)
def enter(x):
    u=clamp(x)-1
    return 1+2.7*u**3+1.7*u**2
def paste(im,v,x,y,anchor=.5,blend=1):
    if blend<=0:return
    if blend<1:
        v=v.convert('RGBA')
        v.putalpha(v.getchannel('A').point(lambda a: a*blend))
    im.paste(v,(round(x-v.width*anchor),round(y-v.height*.5)),v if v.mode=='RGBA' else None)
def resize(v,w,method=RZ.LANCZOS):
    w=max(1,round(w))
    return v.resize((w,round(v.height*w/v.width)),method)
@cache(100)
def font(s,weight=900):
    f=ImageFont.truetype(str(FONT),s);f.set_variation_by_axes([weight]);return f
@cache(512)
def label(txt,s,c=WHT,stroke=0,edge=INK,weight=900):
    f=font(s,weight)
    a,b,e,h=f.getbbox(txt,stroke_width=stroke)
    v=Image.new('RGBA',(e-a+10,h-b+10))
    ImageDraw.Draw(v).text((5-a,5-b),txt,font=f,fill=c,stroke_width=stroke,stroke_fill=edge)
    return v.crop(v.getbbox())
def text(im,x,y,txt,s,c=WHT,stroke=0,edge=INK,weight=900,anchor=.5,cap=1000):
    v=label(txt,s,c,stroke,edge,weight)
    if v.width>cap:raise ValueError((txt,v.width,cap))
    paste(im,v,x,y,anchor)
def slab(d,x,y,w,h,slant,fill):
    d.polygon([(x+slant,y),(x+w,y),(x+w-slant,y+h),(x,y+h)],fill)
def star(d,x,y,r,c):
    d.polygon([(x-r,y),(x-r*.22,y-r*.22),(x,y-r),(x+r*.22,y-r*.22),(x+r,y),(x+r*.22,y+r*.22),(x,y+r),(x-r*.22,y+r*.22)],c)
@cache(6)
def base(theme):
    pal=[(14,65,120),(15,89,110),(78,38,119),(12,70,115),(24,53,119),(37,52,116)]
    y,x=np.mgrid[0:H,0:W].astype('f')
    g=np.exp(-((x-410)**2/580000+(y-680)**2/610000))
    dots=np.random.default_rng(18).normal(0,1.3,x.shape)
    im=Image.fromarray(np.stack([np.clip(a+g*b+dots,0,255) for a,b in zip((4,9,30),pal[theme])],axis=-1).astype('uint8'))
    d=ImageDraw.Draw(im,'RGBA')
    for i in range(0,2040,76): d.line((0,i,W,i),fill=(167,210,255,14),width=2)
    for i in range(0,W,76): d.line((i,0,i,H),fill=(167,210,255,14),width=2)
    for i in range(13):
        for j in range(42):
            r=int(4*(13-i)/13)
            for x0,y0 in [(i*20,j*20+620),(W-i*20,j*20+510)]:
                d.ellipse((x0-r,y0-r,x0+r,y0+r),(180,230,255,60))
    for yy,c in [(1720,(86,201,250,27)),(1760,(82,165,255,26)),(1820,(50,150,240,20))]:
        d.polygon([(0,yy+65),(W,yy-145),(W,yy-75),(0,yy+88)],c)
    return im
def bg(t,k):
    im=base(k).copy()
    d=ImageDraw.Draw(im,'RGBA')
    for i in range(18):
        x=(53+97*i+35*t)%1120-20; y=(71+i*287-22*t)%H
        star(d,x,y,3+(i%7)*(1+math.sin(t*3+i)),(179,231,255,120))
    return im
def slanted_title(word,s,c=WHT):
    a=label(word,s,c,9,INK)
    outline=label(word,s,c,14,WHT)
    v=Image.new("RGBA",(outline.width+10,outline.height+16))
    v.paste(label(word,s,INK,14,INK),(4,12),outline)
    paste(v,outline,v.width/2,outline.height/2)
    paste(v,a,v.width/2,outline.height/2)
    return v.rotate(2.8,expand=True,resample=RZ.BICUBIC)
@cache(8)
def tag(word,s):
    a=label(word,s,SUN)
    v=Image.new('RGBA',(a.width+140,a.height+54)); d=ImageDraw.Draw(v)
    slab(d,0,10,v.width-4,v.height-10,22,SUN);slab(d,4,0,v.width-4,v.height-12,22,INK)
    for i in [30,49]:slab(d,i,17,24,v.height-46,15,CYAN)
    paste(v,a,v.width/2+13,v.height/2-5)
    return v.rotate(3,expand=True,resample=RZ.BICUBIC)
@cache(6)
def head(glow):
    v=Image.new('RGBA',(1020,200))
    for sw,ec,dy in [(15,INK,9),(14,WHT,0),(9,INK,0),(0,INK,0)]:
        f=font(100); d=ImageDraw.Draw(v)
        for i,ch in enumerate('スタートダッシュ！'):
            c=(SUN if glow and i==8 else WHT)
            d.text((72+i*106,76+dy),ch,anchor='mm',font=f,fill=c if sw==0 else ec,stroke_width=sw,stroke_fill=ec)
    return v.crop(v.getbbox()).rotate(2.5,expand=True,resample=RZ.BICUBIC)
def runner(im,t,cx,cy,w):
    spr=game.sprite((t*2.5)%1)
    paste(im,resize(spr,w,RZ.NEAREST),cx,cy)
def intro(im,t,lead='AIで'):
    if t<1:return im
    a=tag(lead,104); k=enter((t-.99)/.25)
    paste(im,resize(a,a.width*(.82+.18*k)),525,181-28*(1-k),blend=clamp(k))
    if t>=1.5:
        v=head(t>=MUSIC_AT);k=enter((t-1.47)/.25)
        paste(im,resize(v,v.width*(.88+.12*k)),531,350+(1-k)*55,blend=clamp(k))
    d=ImageDraw.Draw(im)
    if 4.36<t<5.25:
        u=ramp(t,4.36,4.79); x=round(957+(1-u)*180+145*ramp(t,4.96,5.25)); y=round(349+(1-u)*136+82*ramp(t,4.96,5.25))
        pts=[(x+a,y+b) for a,b in [(0,0),(14,89),(31,67),(52,101),(68,91),(46,57),(78,54),(0,0)]]
        d.polygon(pts,WHT);d.line(pts,INK,7,joint='curve')
    if t>=MUSIC_AT:
        u=clamp((t-MUSIC_AT)/.42)
        for i in range(8):
            r=math.pi*i/4
            star(d,940+math.cos(r)*115*u,338+math.sin(r)*105*u,21*(1-u),SUN)
        for x,w in [(60,635),(845,158)]:
            d.rectangle((x,534,x+w,551),INK);d.rectangle((x+5,537,x+w-5,543),CYAN)
        k=clamp((t-4.87)/1.54);x=-40+643*k+14*math.sin(k*math.pi)
        runner(im,min(t,6.43),x,475-4*math.sin(t*31),145)
        if t>6.39: text(im,697,466,'!',69,SUN,6,INK)
    return im

NAMES=['','Proプランを契約','ローカルPCを用意','イベントに参加','AIと試作する','一人に遊んでもらう']
@cache(6)
def step_panel(n):
    v=Image.new('RGBA',(1040,305)); d=ImageDraw.Draw(v)
    for j in range(5):
        slab(d,65+j*182,12,168,10,4,SUN if j<n else '#41546e')
    for j in range(3):slab(d,46+22*j,73,55,163,32,[CYAN,'#337bc9',INK][j])
    slab(d,102,77,172,173,30,INK);slab(d,95,65,172,173,30,SUN)
    text(v,180,151,str(n),151,INK)
    s=[0,79,76,84,90,74][n]
    text(v,291,147,NAMES[n],s,WHT,4,INK,900,0,738)
    slab(d,271,219,690,6,2,CYAN)
    return v
def step(im,t,n):
    local=t-STEPS[n-1]
    pane=step_panel(n)
    k=enter((local+.02)/.29)
    paste(im,pane,521-(1-k)*975,232)
def motion(key,t,lv):
    # H3 clips are sampled on their native 24fps clock.
    return actors.sample(key,min(123,max(0,round(t*24))),float(lv))
@cache(16)
def edgefade(w,h,kind):
    y,x=np.ogrid[:h,:w]
    a=np.ones((h,w),'f')
    if kind!='crop':
        a*=np.minimum(1,y/135)
        a*=np.minimum(1,(h-y)/114)
    return Image.fromarray((a*255).astype('uint8'))
def hero(im,key,t,level,y=902,scale=1.60):
    a=motion(key,t,level)
    h=round(1270/scale)
    w=round(W/scale)
    x=(a.width-w)//2
    v=a.crop((x,580-h//2+30,x+w,580+h//2+30)).resize((W,1270),RZ.BICUBIC)
    im.paste(v,(0,y-635),edgefade(W,1270,'fade'))
def circle(im,key,t,level,x,y,size,accent=CYAN):
    a=motion(key,t,level);xx,yy,_,_=actors.anchors()[key][min(123,max(0,round(t*24)))]
    r=223
    a=a.crop((xx-r,yy-r-52,xx+r,yy+r-52)).resize((size,size),RZ.BICUBIC)
    mask=Image.new('L',(size,size))
    ImageDraw.Draw(mask).ellipse((0,0,size-1,size-1),fill=255)
    d=ImageDraw.Draw(im)
    r=size//2
    for b,c in [(13,INK),(8,accent),(3,WHT)]:
        d.ellipse((x-r-b,y-r-b,x+r+b,y+r+b),fill=c)
    im.paste(a,(x-r,y-r),mask)
def pair(im,t,lv1,lv2,y=856):
    h=895
    a=motion('male-nod',t,lv1).crop((133,206,607,993)).resize((556,h),RZ.BICUBIC)
    b=motion('female-guide',t*.86,lv2).crop((132,203,631,1011)).resize((552,h),RZ.BICUBIC)
    band=Image.new('RGB',(1080,h))
    band.paste(a);band.paste(b,(528,0))
    d=ImageDraw.Draw(band);d.line((540,34,540,h-25),CYAN,4)
    im.paste(band,(0,y-h//2),edgefade(1080,h,'fade'))
def caption(im,txt,who,cy=1476,x=515,size=68):
    words=txt.split('\n');accent=CYAN if who=='male' else SUN
    d=ImageDraw.Draw(im,'RGBA')
    for n,w in enumerate(words):
        a=label(w,size,WHT)
        assert a.width<905,(w,a.width)
        y=round(cy+(n-(len(words)-1)/2)*(size+37))
        width=max(260,a.width+78)
        h=size+32
        left=round(x-width*.5)
        slab(d,left,y-h//2,width,h,15,(4,10,30,240))
        slab(d,left+12,y-h//2,24,h,15,accent)
        paste(im,a,x+7,y)
@cache(40)
def crop(src,box,w):
    return resize(Image.open(SRC/'refs/_private'/(src+'.jpg')).convert('RGB').crop(box),w)
def quotes(im,dt):
    d=ImageDraw.Draw(im)
    for i,(title,ref,site,box,accent) in enumerate([
        ('Claude Pro','claude-pro','claude.com', (681,577,795,660),CORAL),
        ('ChatGPT Pro','chatgpt-pro','chatgpt.com',(1383,520,1545,612),CYAN)]):
        k=enter((dt-.10-1.1*i)/.32)
        y=round(625+i*365+(1-k)*80)
        if k<=0: continue
        d.rounded_rectangle((72,y-147,983,y+147),30,fill=INK,outline=accent,width=5)
        text(im,118,y-38,title,62,WHT,anchor=0,cap=470)
        text(im,119,y+64,site,35,accent,weight=700,anchor=0)
        snap=crop(ref,box,318 if i==0 else 367)
        paste(im,snap,749,y)
    if dt>1.2:text(im,520,1227,'出典　Claude・ChatGPT 公式料金ページ',34,'#d2e0ef',weight=650)
def event(im,dt):
    d=ImageDraw.Draw(im)
    claude=dt>=2.00
    a='Claude' if claude else 'OpenAI Academy'
    title='コミュニティイベント' if claude else 'ChatGPT セミナー'
    x=520+round((1-enter((dt-(2.00 if claude else .14))/.29))*900)
    if x>1300:return
    text(im,x,505,a,60,CORAL if claude else CYAN)
    text(im,x,630,title,78)
    d.rounded_rectangle((x-458,744,x+458,1166),25,fill=WHT)
    if claude:
        paste(im,crop('claude-community',(617,138,1403,443),858),x,954)
    else:
        paste(im,crop('academy',(262,70,1088,302),870),x,895)
        paste(im,crop('academy',(76,6,298,62),363),x,1077)
    text(im,510,1242,'出典　'+('claude.com/ja/community' if claude else 'academy.openai.com'),37,'#d1e8ff',weight=650)
def desk(im,dt,lv,cut):
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((114,416,950,1020),26,INK,outline='#7389ac',width=8)
    d.rounded_rectangle((138,443,926,938),10,'#1e304f')
    # Keep the game a surprise. Reuse the opening footage inside the editing monitor.
    im.paste(cut.resize((183,327),RZ.BILINEAR),(337,458))
    for j,word in enumerate(('映像','音声','字幕')):
        y=478+108*j
        d.rounded_rectangle((152,y,311,y+82),9,'#143e60')
        text(im,230,y+39,word,33,CYAN)
    for i,(s,c) in enumerate([('MP4',SUN),('1080p',WHT),('24 fps',WHT)]):
        text(im,803,515+i*96,s,42,c,weight=800)
    for j,col in enumerate([CYAN,'#ac87fa',SUN]):
        for x in range(153,906,129):
            d.rounded_rectangle((x,804+42*j,x+117,837+42*j),4,fill=col)
    q=ramp(dt,.26,4.4)
    d.line((149+755*q,797,149+755*q,929),WHT,6)
    d.ellipse((519,965,540,986),CYAN)
    d.polygon([(464,1022),(605,1022),(636,1096),(430,1096)],'#8398bd')
    d.rounded_rectangle((355,1095,698,1110),5,'#b8cbe8')
    circle(im,'female-guide',dt,lv,199,1154,244,SUN)
    text(im,642,1185,'書き出し完了' if q>=1 else '書き出し中  '+str(int(100*q))+'%',55,SUN)
    d.rounded_rectangle((383,1250,899,1277),10,'#15315b')
    if q>.01:d.rounded_rectangle((383,1250,383+516*q,1277),10,CYAN)
def prompt(im,dt,lv):
    d=ImageDraw.Draw(im)
    circle(im,'male-nod',dt,lv,220,628,280)
    text(im,436,563,'Codex',80,CYAN,anchor=0)
    text(im,435,685,'ゲームの仕様',61,WHT,anchor=0)
    d.rounded_rectangle((74,875,976,1268),36,INK,outline='#6781b1',width=4)
    s1='スペースキーでジャンプ。';s2='穴を1つ越えたらゴール。'
    for i,txt in enumerate([s1,s2]):
        amount=int(clamp((dt-.05-i*1.74)/1.34)*len(txt))
        line=txt[:amount]
        if line:text(im,122,973+115*i,line,59,WHT,anchor=0)
        if amount<len(txt) and dt>.05+i*1.74:
            x=121+(label(line,59).width if line else 0)
            d.rectangle((x,945+i*115,x+5,1009+i*115),CYAN)
    d.ellipse((828,1134,936,1242),SUN if dt>3.62 else '#2b3e5d')
    d.line((882,1157,882,1213),INK,11);d.line([(858,1181),(882,1157),(906,1181)],INK,10)
    text(im,124,1189,'入力する指示',38,'#a7bedc',weight=750,anchor=0)
def play(im,t,m,f,txt,who):
    if t<45.1:g=game.scene('idle',(t-42.02)/3.08)
    elif t<48.6:g=game.scene('fail',min(1,(t-45.1)/2.25))
    elif t<51.35:g=game.scene('shrink',(t-48.6)/2.75)
    else:g=game.scene('win',(t-51.35)/3)
    im.paste(g,(0,364));d=ImageDraw.Draw(im)
    d.rectangle((0,359,W,364),WHT);d.rectangle((0,1324,W,1329),WHT)
    if 45.1<t<46.65 or 51.35<t<52.9:
        off=t-(45.1 if t<50 else 51.35)
        active=.50<off<.77
        offy=11 if active else 0
        d.rounded_rectangle((330,1142,739,1263),16,INK)
        d.rounded_rectangle((333,1144+offy,736,1246+offy),12,SUN if active else WHT)
        text(im,536,1195+offy,'スペース',52,INK)
    if 47.28<t<48.53:text(im,518,808,'もう一度！',103,SUN,10)
    if 49.25<t<51.3:
        w=round(400-200*ramp(t,48.875,50.8))
        d.line((369,858,369+w,858),INK,18)
        for pos,sign in [(369,1),(369+w,-1)]:
            d.polygon([(pos,858),(pos+32*sign,829),(pos+32*sign,887)],INK)
        text(im,369+w//2,769,'幅を半分に',62,WHT,6,INK)
    if t>=53.56:
        v=slanted_title('GOAL!',128,SUN);paste(im,v,443,641)
    if t>=44:
        girl=46.25<t<48.54 or t>=51.35
        key='female-concern' if girl and t<51 else 'female-guide' if girl else 'male-nod'
        sec=t-(51.35 if t>=51.35 else 48.54 if t>=48.54 else 46.25 if girl else 44)
        circle(im,key,sec,f if girl else m,196,1539,271,SUN if girl else CYAN)
        if txt:
            if '難しい' in txt:txt='あっ、ここ\n難しい！'
            caption(im,txt,who,1507,658,57)
def assemble(t,opening,txt,who,lv):
    if t<7:return intro(opening,t)
    n=sum(t>=s for s in STEPS)
    im=bg(t,n)
    m=lv if who=='male' else 0;f=lv if who=='female' else 0
    if t<10.12:
        hero(im,'male-question',t-7+.52,m,892,1.59)
        paste(im,tag("今年の目標",72),520,216)
    elif t<11:
        hero(im,'female-guide',t-10.12+1.89,f,875,1.58)
        paste(im,slanted_title('この5つ！',116,SUN),524,297)
        txt=None
    elif t<13.75:quotes(im,t-11)
    elif t<19:
        hero(im,'female-guide',t-13.75,f,936,1.46)
        v=tag('利用上限' if t>=15.52 else 'フロンティアモデル',66)
        paste(im,v,524,479)
        if t>=17.46:
            paste(im,slanted_title('この2点を確認！',86,SUN),520,1470)
            txt=None
    elif t<21.84:
        hero(im,'male-nod',t-19,m,910,1.67)
    elif t<27:desk(im,t-21.84,f,opening)
    elif t<31.5:event(im,t-27)
    elif t<35:hero(im,'male-question',t-31.5+.67,m,920,1.5)
    elif t<38.32:
        hero(im,'female-guide',t-35+.80,f,937,1.57)
        paste(im,tag('まずは1画面',61),524,461)
    elif t<42.02:
        prompt(im,t-38.32,m);txt=None
    elif t<54.84:
        play(im,t,m,f,txt,who);txt=None
        if t<44: text(im,515,1490,'さっそくプレイ！',78,SUN,5)
    else:
        pair(im,t-54.84,m,f,845)
        if t<56.87:
            paste(im,tag('ゲーム完成！',79),518,254)
        else:
            paste(im,tag('あなたは今日、',69),515,277)
            paste(im,slanted_title('何を作る？',141,SUN),515,1445)
            txt=None
            runner(im,t,round(120+(t-56.87)*350),1706,175)
    if n and t<54.84:step(im,t,n)
    if txt:caption(im,txt,who)
    return im
