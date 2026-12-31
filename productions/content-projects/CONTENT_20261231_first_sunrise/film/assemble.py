"""Generate vertical frames with legible timed text. Render into a new edition only."""
import sys,time,json,hashlib,argparse,math
from pathlib import Path
from functools import lru_cache
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from world import World, ROOT
sys.path.insert(0,str(ROOT))
from tools.studio.editorial_captions import phrase_lines, PROTECTED
from tools.studio.explainer_canvas import FONT

MINCHO=Path('C:/Windows/Fonts/yumindb.ttf')
W,H=1080,1920
X=508
WHITE='#fffdfa'
GOLD='#ffdb8c'
BLUE='#63dfff'
SCARLET='#ff885e'
PALE='#d2e4f4'
ink='#061223'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def ramp(t,lo,hi):
    x=min(1,max(0,(t-lo)/(hi-lo)))
    return x*x*(3-2*x)
def fade(t,start,end,length=.18):
    return ramp(t,start,start+length)*(1-ramp(t,end-length,end))

@lru_cache(maxsize=125)
def make_type(s,px,weight,col,serif):
    font=ImageFont.truetype(str(MINCHO if serif else FONT),px)
    if not serif:font.set_variation_by_axes([weight])
    w=max(1,round(px/64.)) if serif else 0
    a,b,c,d=font.getbbox(s,stroke_width=w)
    m=26
    face=Image.new('RGBA',(c-a+m*2,d-b+m*2))
    ImageDraw.Draw(face).text((m-a,m-b),s,col,font=font,stroke_width=w,stroke_fill=col)
    mask=face.getchannel('A')
    bb=mask.getbbox()
    under=Image.new('RGBA',face.size)
    for blur,offset in ((8,4),(2,2)):
        inkLayer=Image.new('RGBA',face.size,'#040e20')
        inkLayer.putalpha(mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(blur)))
        under.alpha_composite(inkLayer,(0,offset))
    under.alpha_composite(face)
    return under,bb

def lettering(pic,s,y,size,col=WHITE,weight=780,x=X,serif=False,op=1.0,registry=None,now=0):
    if op<=.001:return
    tile,bb=make_type(s,size,weight,col,serif)
    a,b,c,d=bb
    left,upper=round(x-(a+c)*.5),round(y-(b+d)*.5)
    bounds=(a+left,b+upper,c+left,d+upper)
    assert bounds[0]>=52 and bounds[2]<=952 and bounds[1]>=110 and bounds[3]<=1618,(s,bounds)
    if registry is not None:
        key=(s,size,x,serif)
        if key not in registry:
            # Explicit line break by meaning. Validate with the common caption engine as well.
            lines=phrase_lines(s,916,size,protected=PROTECTED+('初日の出','観測地点','波長','散乱','元日','夕日','太陽','大気'))
            assert lines==[s],(s,lines)
            registry[key]=dict(display=s,box=list(bounds),size=size,serif=serif,start=now,end=now)
        entry=registry[key];entry['end']=now
        box=entry['box'];box[:]=[min(box[0],bounds[0]),min(box[1],bounds[1]),max(box[2],bounds[2]),max(box[3],bounds[3])]
    alpha=tile.getchannel('A')
    if op<.999:alpha=alpha.point(lambda v:round(v*op))
    pic.paste(tile,(left,upper),alpha)

@lru_cache(maxsize=3)
def shade_mask(ending):
    v=np.arange(H)
    up=np.clip((700-v)/530,0,1)
    low=np.clip((v-1090)/420,0,1)
    a=(np.maximum(up*.59,low*(.53 if ending else .15))*255).astype(np.uint8)
    return Image.fromarray(np.broadcast_to(a[:,None],(H,W)).copy())
def shade(pic,ending):
    pic.paste((9,12,33),(0,0,W,H),shade_mask(ending))

def ornament(pic,y,op):
    if op<=0:return
    q=Image.new('RGBA',(510,80))
    d=ImageDraw.Draw(q)
    col=(255,229,167,round(245*op))
    d.line((18,45,190,45),col,2)
    d.line((320,45,493,45),col,2)
    d.arc((232,22,278,68),180,360,col,width=4)
    d.line((216,45,294,45),col,4)
    d.line((235,54,275,54),col,2)
    for i in range(5):
        a=(i*32+26)*math.pi/180
        d.line([(255+r*math.cos(a),45-r*math.sin(a)) for r in [32,40]],col,3)
    pic.paste(q,(X-255,y-40),q)

def sine(pic,t):
    # The relative spacing is qualitative. Both colours propagate to the right.
    d=ImageDraw.Draw(pic)
    for y,col,n in ((556,BLUE,6.6),(665,SCARLET,4.5)):
        pts=[]
        for j in range(240):
            x=j/239
            pts.append((378+round(453*x),y+round(25*math.sin(2*math.pi*((x-.214*t)*n))*min(1.,x*9.,(1.-x)*9.))))
        d.line(pts,col,6,joint='curve')
def swatches(pic,t):
    d=ImageDraw.Draw(pic)
    for x,color in ((267,(255,251,237)),(737,(255,136,87))):
        r=45
        img=Image.new('RGBA',(212,212))
        q=ImageDraw.Draw(img)
        for k in range(100,42,-1):
            q.ellipse((106-k,106-k,106+k,106+k),fill=(*color,round(140*(1-k/100)**2)))
        q.ellipse((106-r,106-r,106+r,106+r),fill=(*color,255))
        pic.paste(img,(x-106,548-106),img)
    ln=round(375+245*ramp(t,18.62,19.4))
    d.line((374,548,ln,548),fill=PALE,width=5)
    d.line([(ln-17,534),(ln,548),(ln-17,562)],fill=PALE,width=5)

class Composition:
    def __init__(self,media,edition):
        self.media=media
        self.version=edition
        self.reg={}
        self.world=World()
        self.seq=media/'Frames/v001/sea'
    def paint(self,n):
        t=n/30.
        def up(a,b):return ramp(t,a,b)
        def on(a,b,f=.18):return fade(t,a,b,f)
        if n<90 or n>=690:
            src=n if n<90 else n-600
            pic=Image.open(self.seq/f'{src:04d}.png').convert('RGB')
            shade(pic,n>=690)
            if 61<=n<90 or 690<=n<715:
                blend=up(2.04,2.975) if n<90 else 1.-up(23.,23.78)
                pic=Image.blend(pic,Image.fromarray(self.world.render(n)),blend)
        else:pic=Image.fromarray(self.world.render(n))
        def label(*args,**kw):lettering(pic,*args,**kw,registry=self.reg,now=n)
        d=ImageDraw.Draw(pic)
        if n<77:
            a=1.-up(2.08,2.54)
            delta=round(13*(1.-up(0,.74)))
            ornament(pic,167+delta,a)
            label('なぜ、初日の出は',310+delta,92,WHITE,serif=True,op=a)
            label('赤いのか？',481+delta,131,GOLD,serif=True,op=a)
        if 77<=n<166:
            a=on(2.57,5.37,.145)
            label('光の通り道を',233,79,WHITE,op=a)
            label('比べてみよう',352,91,GOLD,op=a)
            if 99<=n<=134:
                d.line([(295,526),(356,526),(401,564)],BLUE,3)
                d.ellipse((397,560,405,568),fill=BLUE)
                label('大気',526,50,BLUE,720,223)
                label('地球',995,60,WHITE,680,518)
        if 92<=n<701:
            label('模式図　縮尺は実際と異なります',1560,38,PALE,640,op=on(2.98,23.12))
        if 160<=n<699:
            # Site labels do not follow either source of incoming light.
            label('同じ観測地点',1156,43,WHITE,760,760,op=on(5.39,23.10))
            if 165<=n<691:
                d.line((782,1081,782,1110),WHITE,2)
            if t<9.24:
                a=on(5.385,9.232,.14)
                label('太陽が高い昼',302,100,GOLD,830,op=a)
                label('大気を通る距離は',1327,69,WHITE,op=a)
                label('短い',1440,93,GOLD,op=a)
                label('太陽',567,50,GOLD,x=615,op=a)
            elif t<12.98:
                a=on(9.23,12.93,.14)
                label('太陽が低い日の出',302,87,GOLD,830,op=a)
                label('大気を斜めに',1327,70,WHITE,op=a)
                label('長く通る',1440,92,GOLD,op=a)
                label('太陽',918,49,GOLD,x=138,op=on(9.40,12.93,.135))
            if 5.61<t<12.91:
                label('大気',819,50,BLUE,780,316,op=on(5.61,12.91))
                d.line([(316,863),(316,904),(370,993)],BLUE,3)
                d.ellipse((365,988,375,998),fill=BLUE)
            if 6.64<t<12.88:
                d.line((716,874,716,1050),GOLD,4)
                for y in (874,1050):d.line((704,y,729,y),GOLD,4)
                label('短い' if t<9.23 else '昼の距離',947,46,WHITE,800,581)
            if 10.86<t<12.92:
                d.line((192,1097,782,1097),GOLD,4)
                for x in (192,782):d.line((x,1085,x,1111),GOLD,4)
                label('長い',1150,53,GOLD,800,441)
            if 12.93<t<18.45:
                a=on(12.93,18.45,.132)
                label('波長の短い',231,80,WHITE,op=a)
                label('青い光ほど',356,105,BLUE,860,op=a)
                if 13.18<t<18.35:
                    sine(pic,t)
                    label('青い光',556,51,BLUE,x=235)
                    label('赤い光',665,51,SCARLET,x=235)
                label('空気の分子に当たって',1328,64,WHITE,op=a)
                label('いろいろな方向へ散乱',1434,71,BLUE,op=a)
            if 18.46<t<23.26:
                a=on(18.46,23.08,.138)
                label('まっすぐ届く光は',227,80,WHITE,op=a)
                label('赤みが目立つ',354,103,SCARLET,850,op=a)
                if 18.62<t<22.96:
                    swatches(pic,t)
                    label('大気に入る前',662,47,WHITE,x=267)
                    label('届いた光',662,47,SCARLET,x=737)
                label('青い光も一部は届く',1386,71,WHITE,op=a)
        if n>=700:
            a=up(23.44,23.78)
            ornament(pic,193,a)
            label('元日だけじゃない。',350,85,WHITE,serif=True,op=a)
            b=up(25.,25.33)
            label('夕日が赤いのも',1304,84,WHITE,serif=True,op=b)
            label('同じ理由。',1457,118,GOLD,serif=True,op=b)
        return pic

def write_cover(media):
    p=media/'Exports/v002/thumbnail.jpg'
    cover=Image.open(media/'Frames/v001/sea/0063.png').convert('RGB')
    shade(cover,True)
    ornament(cover,175,1.)
    lettering(cover,'なぜ、初日の出は',327,94,WHITE,serif=True)
    lettering(cover,'赤いのか？',502,144,GOLD,serif=True)
    with p.open('xb') as f:cover.save(f,format='JPEG',quality=97,subsampling=0)

def build(media,edition):
    c=Composition(media,edition)
    r=media/'Renders'/edition
    dest=r/'picture.avi'
    if dest.exists():raise FileExistsError(dest)
    enc=cv2.VideoWriter(str(dest),cv2.VideoWriter_fourcc(*'FFV1'),30,(W,H))
    assert enc.isOpened()
    tick=time.monotonic()
    for i in range(870):
        rgb=np.asarray(c.paint(i))
        enc.write(cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR))
        if i%150==0:print(i,round(time.monotonic()-tick,2),flush=True)
    enc.release()
    with (r/'layout.json').open('x',encoding='utf8') as f:
        json.dump(dict(labels=list(c.reg.values()),frames=870,rate=30,edition=edition,
                       serif=sha(MINCHO),sans=sha(Path(FONT)),picture=sha(dest),
                       world=sha(Path(__file__).with_name('planet.glsl')),
                       shader=sha(Path(__file__).with_name('world.py')),
                       timing=sha(Path(__file__))),f,ensure_ascii=False,indent=2)
    print('finished',len(c.reg),round(time.monotonic()-tick,2))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    parser.add_argument('edition',choices=['v002','cover'])
    a=parser.parse_args()
    if a.edition=='cover':write_cover(a.root)
    else:build(a.root,a.edition)
