"""Portrait cut. Camera rectangles are keyed on 320x180 proxies, with no aspect stretching."""
from pathlib import Path
import sys,json,functools,math
from PIL import Image,ImageDraw,ImageFont
import cv2 as cv,numpy as np
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools.studio.editorial_captions import phrase_lines
W,H,FPS,FRAMES=1080,1920,30,1296
FONT=ROOT/'studio/public/template-assets/NotoSansJP-Variable.ttf'
WHITE='#fffefa';GOLD='#ffdb56';MINT='#6af4e0';NAVY='#071b31'
cv.setNumThreads(4)
# dest start, id, camera in-out, focus x,y and width at both ends.
shots=[
 (0,'car',59.65,61.1,(119,90,200),(119,90,179)),
 (1.43,'door',30.16,31.26,(160,97,152),(127,103,135)),
 (2.57,'box',63.34,65.63,(152,116,148),(177,74,136)),
 (5.47,'inspect',36.18,38.30,(134,89,142),(163,114,142)),
 (7.52,'tail',47.46,49.48,(109,95,113),(129,99,120)),
 (9.45,'hood',12.7,14.68,(175,87,186),(170,84,162)),
 (11.38,'door',30.20,32.52,(167,100,166),(135,100,158)),
 (13.38,'box',62.45,65.55,(156,112,153),(180,86,144)),
 (16.46,'box',65.55,65.78,(184,78,139),(184,78,126)),
 (17.18,'box',65.78,67.88,(183,85,145),(127,106,150)),
 (19.46,'park',4.36,5.6,(232,94,171),(225,106,162)),
 (20.41,'aerial',274.07,275.75,(159,66,214),(159,69,198)),
 (22.10,'out',10.55,13.38,(226,97,182),(184,89,181)),
 (24.33,'reverse',338.79,340.58,(159,64,192),(160,65,199)),
 (26.08,'sign',36.96,39.65,(189,114,150),(145,84,167)),
 (28.08,'empty',59.84,61.19,(174,99,177),(208,88,154)),
 (29.39,'empty',62.40,64.00,(130,84,193),(149,90,194)),
 (31.51,'back',41.28,46.79,(152,89,130),(165,88,124)),
 (34.69,'back',47.74,48.72,(151,97,155),(156,111,143)),
 (35.86,'hood',14.6,17.85,(183,87,175),(181,90,161)),
 (38.55,'lock',35.30,36.15,(143,93,177),(128,82,170)),
 (39.93,'car',60.11,61.60,(119,93,193),(119,89,163))]
# 2-line graphic captions are editorial summaries, not a verbatim transcript.
cards=[
 (0,0,'カーシェアの鍵','どこにある？','三井のカーシェアーズ','ホンダ  ヴェゼル'),
 (2.57,0,'実は、車の中。','','助手席の前に注目',''),
 (5.47,1,'出発前の点検','','車を一周して','キズやタイヤを確認'),
 (9.45,2,'スマホで解錠','','アプリで「利用開始」','準備項目を確認して再タップ'),
 (13.38,3,'鍵は助手席の前','','グローブボックスを開く','車種によって場所は異なります'),
 (17.18,3,'鍵を回して抜く','','返却','貸出'),
 (20.41,4,'出庫したら','','青い看板は','空いた枠の中央へ'),
 (24.33,5,'予約時間内に返却','','出発した場所の','元の駐車枠に停める'),
 (26.08,5,'看板も元どおり','','青い看板を車の前へ',''),
 (28.08,6,'エンジンを切る','','車内を掃除して','忘れ物をチェック'),
 (31.51,7,'鍵を差して回す','','貸出','返却'),
 (34.69,8,'まだ終わりません','','鍵を戻したら、車の外へ',''),
 (36.05,8,'アプリで施錠','','「利用終了」をタップ','準備項目を確認して再タップ'),
 (38.70,8,'最後に確認','','ドアの施錠','利用終了メール'),
 (41.74,9,'返却完了！','','ドアの施錠','利用終了メール'),
 (19.46,4,'看板をよけて出庫','','','')]
def f(t):return int(round(t*FPS))
def ease(a):
    x=max(0,min(a,1));return x*x*(3-2*x)
def active(seq,n):return max((f(x[0]),i) for i,x in enumerate(seq) if f(x[0])<=n)[1]
@functools.lru_cache(maxsize=42)
def font(size,weight=810):
    p=ImageFont.truetype(str(FONT),size)
    p.set_variation_by_axes([weight]);return p
def poly(d,pts,c,w):
    d.line(pts,fill=c,width=w,joint='curve')
    r=w//2
    for x,y in pts:d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def symbol(d,x,y,k='key',rad=35):
    d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=GOLD)
    if k=='key':
        d.ellipse((x-17,y-19,x+4,y+2),outline=NAVY,width=5)
        poly(d,[(x+1,y),(x+15,y+14),(x+19,y+10)],NAVY,5);poly(d,[(x+9,y+8),(x+13,y+4)],NAVY,4)
    elif k=='done':poly(d,[(x-14,y),(x-4,y+10),(x+14,y-10)],NAVY,6)
    elif k=='lock':
        d.arc((x-12,y-20,x+12,y+8),180,360,fill=NAVY,width=5)
        d.rounded_rectangle((x-16,y-6,x+16,y+17),radius=5,fill=NAVY)
        d.ellipse((x-3,y,x+3,y+7),fill=GOLD)
    elif k=='mail':
        d.rounded_rectangle((x-18,y-12,x+18,y+12),radius=3,outline=NAVY,width=4)
        poly(d,[(x-16,y-9),(x,y+2),(x+16,y-9)],NAVY,3)
@functools.lru_cache(maxsize=40)
def graphics(i):
    t,j,a,b,c,e=cards[i]
    im=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(im)
    labels=[]
    def txt(x,y,v,s,col=WHITE,weight=850):
        if not v:return
        font0=font(s,weight)
        assert phrase_lines(v,840,s,protected=('三井のカーシェアーズ','グローブボックス','利用終了','利用開始'))==[v],(v,s)
        bx=font0.getbbox(v)
        xx=x-bx[0];yy=y-bx[1]
        rect=(x,y,xx+bx[2],yy+bx[3])
        assert rect[0]>=74 and rect[1]>=167 and rect[2]<=917 and rect[3]<=1550,(v,rect)
        d.text((xx+1,yy+3),v,font=font0,fill=(0,0,0,110),stroke_width=2,stroke_fill=(0,0,0,65))
        d.text((xx,yy),v,font=font0,fill=col)
        labels.append([v,rect])
    if j==0:
        symbol(d,119,218)
        txt(177,197,'三井のカーシェアーズ',44,WHITE,710)
        txt(77,314,a,108 if i==0 else 103)
        if b:txt(75,456,b,125,GOLD)
        if i==0:
            d.rounded_rectangle((87,1348,102,1492),radius=7,fill=GOLD)
            txt(134,1350,'借り方と返し方',53)
            txt(135,1438,e,40,MINT,680)
        else:txt(86,1388,c,75,GOLD)
    else:
        # Number and chapter name share one fixed baseline.
        phase='予約したら' if j==1 else ('借りるとき' if j<5 else '返すとき')
        d.rounded_rectangle((86,185,192,253),radius=18,fill=GOLD)
        s=font(46,900);d.text((139,215),f'{min(8,j):02}',fill=NAVY,font=s,anchor='mm')
        txt(218,197,phase,43,WHITE,710)
        txt(86,312,a,91 if len(a)<=8 else 82,GOLD if j==9 else WHITE)
        if i in [5,10]:
            txt(87,1281,'キーボックスの表示',43,WHITE,650)
            txt(85,1367,c,85)
            poly(d,[(309,1414),(415,1414)],MINT,10)
            poly(d,[(384,1383),(416,1414),(384,1445)],MINT,10)
            txt(470,1353,e,106,GOLD,900)
        elif i in (13,14):
            for k,words in enumerate((c,e)):
                symbol(d,122,1344+105*k,('lock','mail')[k] if i==13 else 'done')
                txt(185,1308+105*k,words,68,WHITE if i==13 else GOLD)
        elif i in (3,4,12):
            txt(85,1305,c,70 if i!=4 else 64,GOLD)
            txt(87,1429,e,48,WHITE,690)
        elif e:
            txt(87,1298,c,60,WHITE,720)
            txt(84,1400,e,79,GOLD,880)
        else:txt(84,1352,c,69,GOLD)
    if i in (3,12):
        d.rounded_rectangle((83,492,521,583),radius=46,fill=(6,30,54,240))
        d.polygon([(113,540),(167,511),(146,563),(139,542)],fill=MINT)
        txt(193,518,'位置情報をオン',40,WHITE,710)
    for k,(v,rect) in enumerate(labels):
        for u,r in labels[k+1:]:
            assert min(rect[2],r[2])<=max(rect[0],r[0]) or min(rect[3],r[3])<=max(rect[1],r[1]),(v,u)
    # Flatten only visible bands, leaving the demonstration sharp.
    bands=[]
    for top,bot in [(160,605),(1240,1518)]:
        x=np.asarray(im.crop((0,top,W,bot)))
        alpha=np.ascontiguousarray(np.repeat(x[:,:,3:],3,axis=2))
        bands.append((top,bot,cv.multiply(np.ascontiguousarray(x[:,:,2::-1]),alpha,scale=1/255),255-alpha))
    return bands,labels

@functools.lru_cache(maxsize=8)
def gradient(mode):
    y=np.arange(H).astype('float32')
    def blend(a,b):
        x=np.clip((y-a)/(b-a),0,1);return x*x*(3-2*x)
    top=615 if mode==1 else 490
    if mode==2:
        v=blend(462,550)*(1-blend(1130,1205))
    else:
        v=(.06+.94*blend(70,top+190))*(1-.97*blend(1090,1655))
        v*=.74+.26*blend(top-100,top+130)
        v*=1-.46*blend(1150,1330)
    ink=np.array([46,24,7],dtype='float32')
    bg=((1-v)[:,None]*ink[None,:]).astype('uint8')
    return np.repeat(np.round(v*255).astype(np.uint8)[:,None,None],W*3,axis=1).reshape(H,W,3),np.repeat(bg[:,None,:],W,axis=1)
def animate(pic,n,i):
    gold=(86,219,255);mint=(224,244,106)
    if i in (1,4,5,10):
        periods={1:(4.83,5.43,595,809,135),4:(16.42,17.18,579,797,126),5:(17.18,17.66,561,808,118),10:(31.55,32.42,672,754,101)}
        ta,tb,x,y,r=periods[i]
        if ta<=n/30<tb:
            t=(n/30-ta)/(tb-ta)
            a=min(1,t*5,(1-t)*7)
            rr=int(r*(1+.19*(1-a)))
            for ang in range(0,360,90):
                cv.ellipse(pic,(x,y),(rr,rr),0,ang+11,ang+11+int(59*a),gold,8,cv.LINE_AA)
    if i>1:
        for k in range(8):
            x=88+101*k;end=x+86
            col=mint if k+1<cards[i][1] else (gold if k+1==cards[i][1] else (100,80,57))
            cv.line(pic,(x,1553),(end,1553),col,7,cv.LINE_AA)
    if i in (6,7) and (20.46<n/30<21.95 or 24.4<n/30<26.0):
        cv.rectangle(pic,(347,531),(732,1171),gold,5,cv.LINE_AA)
class Portrait:
    def __init__(self,base):
        self.base=base;self.cache=base/'Cache/v001';self.src=json.loads((self.cache/'selection.json').read_text())
        self.id=None;self.idx=None;self.cap=None
    def camera(self,ident,time):
        i=round((time-self.src[ident]['source_start'])*30)
        assert 0<=i<self.src[ident]['frames'],(ident,time,i)
        if self.id!=ident or i<self.idx or i>self.idx+5:
            if self.cap is not None:self.cap.release()
            self.cap=cv.VideoCapture(str(self.cache/(ident+'.avi')))
            self.id=ident;self.idx=i-1
            if i:self.cap.set(1,i)
        while self.idx<i:
            ok,self.buf=self.cap.read();assert ok,(ident,i)
            self.idx+=1
        return self.buf
    def paint(self,n,cover=False):
        k=active(shots,n);i=active(cards,n)
        start,name,s0,s1,first,last=shots[k]
        until=f(shots[k+1][0]) if k+1<len(shots) else FRAMES
        u=(n-f(start))/(until-f(start))
        cx,cy,w=[a+(b-a)*ease(u) for a,b in zip(first,last)]
        img=self.camera(name,s0+(s1-s0)*u)
        mode=2 if name in ('aerial','reverse') else (1 if not i else 0)
        if mode==2:
            # Avoid the baked-in horizontal captions by cropping to the parking diagram.
            img=img[:9*138]
            cy=68
            w=189
        # Align the hand and key on each side of a close cut.
        if k==2:
            cx=np.interp(u,[0,.46,.72,1],[141,142,169,185])
        if k==7:
            cx=np.interp(u,[0,.4,.62,.87,1],[157,157,144,176,187])
        if k==9:
            cx=np.interp(u,[0,.50,.79,1],[182,160,136,124])
        if name=='sign':
            cx=np.interp(u,[0,.32,1],[187,165,150])
        if mode==1: cy-=1
        if name=='car' and n>1100:cy+=10
        # Match a physical point in source coordinates to image center, using uniform scale.
        T=np.array([[w*9/W,0,cx*9-w*4.5],[0,w*9/W,cy*9-w*9*914/W]],np.float32)
        raw=cv.warpAffine(img,T,(W,H),flags=cv.WARP_INVERSE_MAP|cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        # Obscure dashboard QR, reflections at the window line and borders outside the source.
        if mode!=2:
            ymin=0
            if name=='box':ymin=np.interp(s0+(s1-s0)*u,[62,63,64.5,65.45,65.98,66.7,67.9],[54,51,50,29,29,39,57])
            if name=='door':ymin=33
            if name=='back':ymin=37
            if name=='tail':ymin=32
            top=max(0,round((ymin*9-T[1,2])/T[0,0]))
            bottom=min(H,round((img.shape[0]-T[1,2])/T[0,0]))
            if top>0:
                end=min(H,top+82)
                soft=cv.resize(cv.resize(raw[:end],(14,15),interpolation=cv.INTER_AREA),(W,end),interpolation=cv.INTER_LINEAR)
                raw[:top]=soft[:top]
                for m in range(top,end,5):
                    frac=ease((m-top)/82)
                    cv.addWeighted(soft[m:m+5],1-frac,raw[m:min(end,m+5)],frac,0,dst=raw[m:min(end,m+5)])
            if bottom<H:
                low=max(0,bottom-92)
                fall=cv.resize(cv.resize(raw[low:],(12,11),interpolation=cv.INTER_AREA),(W,H-low),interpolation=cv.INTER_LINEAR)
                for m in range(low,bottom,5):
                    frac=ease((m-low)/92)
                    cv.addWeighted(fall[m-low:m-low+5],frac,raw[m:m+5],1-frac,0,dst=raw[m:m+5])
                raw[bottom:]=fall[bottom-low:]
        mask,bg=gradient(mode)
        result=cv.add(cv.multiply(raw,mask,scale=1/255),bg)
        for top,bot,txt,alpha in graphics(i)[0]:
            p=result[top:bot]
            cv.add(cv.multiply(p,alpha,scale=1/255),txt,dst=p)
        animate(result,n,i)
        return result
def board(items,cols,width):
    thumbs=[cv.resize(pic,(width,round(width*16/9)),interpolation=cv.INTER_AREA) for pic in items]
    while len(thumbs)%cols:thumbs.append(thumbs[-1]*0)
    return np.vstack([np.hstack(thumbs[i:i+cols]) for i in range(0,len(thumbs),cols)])
samples=[12,54,142,194,248,314,367,433,506,551,633,704,752,818,881,922,955,1020,1056,1121,1173,1211,1269,1294]
def render(base,version,action):
    sub=base/'Renders'/version; sub.mkdir(exist_ok=True,parents=True)
    dest=base/'Exports'/version;dest.mkdir(exist_ok=True,parents=True)
    for i in range(len(cards)):graphics(i)
    film=Portrait(base)
    if action.startswith('preview'):
        out=sub/(action+'.jpg');assert not out.exists()
        cv.imwrite(str(out),board([film.paint(n) for n in samples],6,233),[1,94])
        return
    if action=='render':
        out=sub/'film.avi';assert not out.exists()
        movie=cv.VideoWriter(str(out),cv.VideoWriter_fourcc(*'MJPG'),30,(W,H));assert movie.isOpened()
        with (sub/'layout.json').open('x',encoding='utf8') as f0:
            json.dump(dict(fps=FPS,frames=FRAMES,shots=shots,labels=[(c[0],graphics(i)[1]) for i,c in enumerate(cards)]),f0,indent=2,ensure_ascii=False)
        for n in range(FRAMES):
            pic=film.paint(n)
            if n==24:
                thumb=dest/'thumbnail.jpg';assert not thumb.exists()
                cv.imwrite(str(thumb),pic,[1,96])
            movie.write(pic)
            if n%180==0:print(n,flush=True)
        movie.release()
if __name__=='__main__':render(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
