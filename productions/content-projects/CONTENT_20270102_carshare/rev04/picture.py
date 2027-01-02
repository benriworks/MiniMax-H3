"""Carshare revision 4. Frame-local crops, masked handheld footage and true holds."""
import sys,json,hashlib,functools
from pathlib import Path
import cv2 as cv,numpy as np
from PIL import Image,ImageDraw
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from portrait import Portrait,gradient,font,phrase_lines,symbol,board,ease,f,W,H,WHITE,MINT,GOLD,NAVY
FRAMES=1799
FPS=30
cv.setNumThreads(3)
# Start, camera, first and last proxy frame (inclusive), focus x y width in 320x180 proxy coordinates.
shots=[
(0,'car',118,157,119,90,196),
(2.03,'door',67,67,162,94,143),
(3.39,'box',165,165,184,82,141),
(5.97,'door',91,91,146,99,153),
(8.62,'@intro'),
(11.16,'@time'),
(13.90,'@car'),
(16.10,'@confirm'),
(19.02,'inspect',70,70,129,92,134),
(20.99,'tail',95,95,111,92,116),
(22.65,'@start'),
(25.80,'@ready'),
(28.98,'door',70,105,144,101,142),
(30.25,'door',138,138,162,96,165),
(31.30,'box',165,165,182,83,150),
(34.13,'box',174,221,159,92,151),
(36.55,'park',73,73,216,92,176),
(38.38,'aerial',62,112,159,68,189),
(40.02,'out',158,158,161,89,196),
(42.10,'reverse',84,127,159,68,189),
(44.53,'sign',254,254,153,87,165),
(46.83,'empty',57,57,173,86,181),
(48.19,'empty',162,162,156,103,183),
(49.03,'back',128,290,162,91,136),
(51.92,'@end'),
(55.21,'lock',189,210,138,90,193),
(56.85,'car',121,174,119,96,181)]
# Labels and footage update independently.
cards=[
(0,0,'カーシェアの鍵','どこにある？','予約から返却まで'),
(3.39,0,'実は、車の中。','助手席の前に注目',''),
(5.97,0,'じゃあ、ドアは？','鍵は車の中…',''),
(8.62,1,'スマホで開きます','予約もドアの解錠も','アプリひとつで'),
(11.16,1,'日時と場所を指定','乗る場所と時間を選ぶ',''),
(13.90,1,'乗りたい車を選ぶ','空いている車の','「予約」をタップ'),
(16.10,1,'予約を確定','日時と料金を確認して','「予約を確定する」'),
(19.02,2,'出発前に点検','車を一周して','キズやタイヤを確認'),
(22.65,3,'アプリでドアを解錠','車のそばで','「利用開始」をタップ'),
(25.80,3,'出発準備を確認','下までスクロールして','青い「利用開始」を押す'),
(28.98,3,'ドアのロックを解除','ドアを開けると…',''),
(30.25,3,'開きました！','次は、車の鍵です',''),
(31.30,4,'鍵は助手席の前','グローブボックスの中','車種によって場所は異なります'),
(34.13,4,'鍵を回して抜く','返却','貸出'),
(36.55,5,'看板をよけて出庫','車の前を空けてから','車を出します'),
(40.02,5,'出庫したら','青い看板は','空いた枠の中央へ'),
(42.10,6,'予約時間内に返却','出発した場所の','元の駐車枠に停める'),
(44.53,6,'看板も元どおり','青い看板を車の前へ',''),
(46.83,7,'エンジンを切る','車内を掃除して','忘れ物をチェック'),
(49.03,7,'鍵を差して回す','貸出','返却'),
(51.92,8,'降りたらアプリで施錠','「利用終了」を押して','確認後にもう一度押す'),
(55.21,8,'最後に確認','ドアの施錠','利用終了メール'),
(58.00,8,'返却完了！','ドアの施錠','利用終了メール')]
# Official guide excerpts, bounds (x0,y0,x1,y1), displayed width and vertical centre.
quotes={
'intro':[('start_ready',9,5,486,294,741,855)],
'time':[('book_time',610,424,1084,933,568,863)],
'car':[('book_location',5,4,477,185,736,689),('book_car',4,313,480,414,736,969)],
'confirm':[('book_confirm',615,4,1083,185,740,755),('book_confirm',613,839,1085,932,768,1035)],
'start':[('start_ready',6,5,489,294,639,737),('start_card',145,712,420,765,714,1034)],
'ready':[('start_ready',591,217,1072,443,650,726),('start_ready',591,883,1075,977,768,1030)],
'end':[('end_ready',591,73,1074,278,634,735),('end_ready',591,884,1075,979,768,1026)]}
def idx(rows,n):return max(i for i,r in enumerate(rows) if f(r[0])<=n)
def until(rows,k):return f(rows[k+1][0]) if k+1<len(rows) else FRAMES
def checks(v):return hashlib.sha256(v.read_bytes()).hexdigest()
def static_card(d,x0,y0,x1,y1,fill,rad=24):
    d.rounded_rectangle((x0,y0,x1,y1),radius=rad,fill=fill)
def auth_screen(root,k,im,d,txt):
    name=shots[idx(shots,f(cards[k][0]))][1][1:]
    items=quotes[name]
    for j,(fn,x,y,r,b,w,mid) in enumerate(items):
        p=root/(fn+'.jpg')
        with Image.open(p) as src:
            assert 0<=x<r<=src.width and 0<=y<b<=src.height
            patch=src.crop((x,y,r,b)).convert('RGB').resize((w,round(w*(b-y)/(r-x))),Image.Resampling.LANCZOS)
        l=502-w//2;top=mid-patch.height//2
        assert top>=510 and top+patch.height<1171,(name,top,patch.height)
        static_card(d,l-13,top-13,l+w+13,top+patch.height+13,WHITE,23)
        im.paste(patch,(l,top))
    credit='アプリで予約' if name in ('time','car','confirm') else 'アプリで利用'
    txt(84,1206,'引用　三井のカーシェアーズ「'+credit+'」',34,'#bacedf',570)
    txt(85,1456,'※アプリデザインはリニューアル',42,WHITE,680)
    txt(125,1514,'されている可能性があります',42,WHITE,680)
def art(k,root):
    at,j,title,one,two=cards[k]
    app=shots[idx(shots,f(at))][1].startswith('@')
    im=Image.new('RGBA',(W,H),(7,26,48,255) if app else (0,0,0,0))
    d=ImageDraw.Draw(im)
    labels=[]
    def txt(x,y,v,s,col=WHITE,weight=830):
        if not v:return
        assert phrase_lines(v,850,s,protected=('三井のカーシェアーズ','グローブボックス','利用終了','利用開始'))==[v],(v,s)
        ft=font(s,weight);l,t,r,b=ft.getbbox(v)
        rect=[x,y,x+r-l,y+b-t]
        assert x>=74 and y>=160 and rect[2]<=939 and rect[3]<=1567,(v,s,rect)
        for u,q in labels:
            assert min(q[2],rect[2])<=max(q[0],x) or min(q[3],rect[3])<=max(q[1],y),(v,u)
        if not app:d.text((x-l+1,y-t+3),v,font=ft,fill=(0,0,0,120),stroke_width=2,stroke_fill=(0,0,0,55))
        d.text((x-l,y-t),v,font=ft,fill=col)
        labels.append([v,rect])
    if j==0:
        symbol(d,119,218)
        txt(173,196,'三井のカーシェアーズ',44,WHITE,710)
        txt(78,315,title,104 if k!=2 else 90)
        if not k:
            txt(77,453,one,122,GOLD,900)
            static_card(d,86,1343,100,1494,GOLD,6)
            txt(131,1343,two,62)
            txt(132,1445,'ホンダ  ヴェゼル',43,MINT,680)
        else:txt(86,1380,one,74,GOLD)
    else:
        phase='予約する' if j==1 else ('借りるとき' if j<6 else '返すとき')
        static_card(d,86,184,192,253,GOLD,18)
        d.text((139,215),f'{j:02}',anchor='mm',fill=NAVY,font=font(46,900))
        txt(218,197,phase,44,WHITE,710)
        txt(85,305,title,90 if len(title)<=9 else 78,GOLD if k==22 else WHITE)
        if app:
            if k in (8,20):
                txt(87,442,'位置情報をオンにして操作',46,MINT,750)
            elif k==5:txt(87,439,'車種は表示例です',46,MINT,750)
            elif k==3:txt(87,439,'三井のカーシェアーズ',48,MINT,750)
            else:txt(87,439,'アプリで予約' if k<7 else 'アプリで解錠',46,MINT,750)
            auth_screen(root,k,im,d,txt)
            if two:
                txt(85,1277,one,52,WHITE,710)
                txt(85,1351,two,67,GOLD,890)
            else:txt(85,1316,one,68,GOLD)
        elif k in (13,19):
            txt(85,1265,'キーボックスの表示',46)
            txt(86,1369,one,83)
            d.line((310,1413,411,1413),fill=MINT,width=11)
            d.line([(380,1381),(414,1413),(380,1445)],fill=MINT,width=11)
            txt(481,1357,two,106,GOLD)
        elif k in (21,22):
            for u,line in enumerate((one,two)):
                symbol(d,122,1337+108*u,('lock','mail')[u] if k==21 else 'done')
                txt(183,1302+108*u,line,68,WHITE if k==21 else GOLD)
        elif k==12:
            txt(85,1301,one,69,GOLD)
            txt(85,1418,two,49,WHITE,720)
        elif two:
            txt(85,1280,one,57,WHITE,740);txt(85,1381,two,78,GOLD,860)
        else:txt(85,1348,one,72,GOLD)
    if app:return np.asarray(im)[:,:,2::-1].copy(),labels
    bands=[]
    for top,bot in ((165,608),(1238,1524)):
        pix=np.asarray(im.crop((0,top,W,bot)))
        a=np.repeat(pix[:,:,3:],3,axis=2).copy()
        bands.append((top,bot,cv.multiply(pix[:,:,2::-1].copy(),a,scale=1/255),255-a))
    return bands,labels
class Cut:
    def __init__(self,base):
        self.base=base
        self.source=Portrait(base)
        self.app=base/'Source/v004/app'
        manifest=json.loads((self.app/'manifest.json').read_text(encoding='utf-8'))
        for row in manifest['images']:
            assert checks(self.app/row['file'])==row['sha256']
        self.comp=json.loads((base/'Cache/v004/tracks.json').read_text())
        self.art=[art(i,self.app) for i in range(len(cards))]
        self.last=None;self.cache=None
    def paint(self,n):
        k=idx(shots,n);i=idx(cards,n)
        a,name,*info=shots[k]
        start=f(a);stop=until(shots,k);u=(n-start)/max(1,stop-start-1)
        overlay=self.art[i][0]
        if name.startswith('@'):
            img=overlay.copy()
        else:
            low,high,x,y,w=info
            frame=round(low+(high-low)*u)
            if self.last==(k,frame,i):
                img=self.cache.copy()
            else:
                src=self.source.camera(name,self.source.src[name]['source_start']+frame/30)
                mode=2 if name in ('aerial','reverse') else (1 if i==0 else 0)
                if mode==2:src=src[:138*9]
                if k==15:x=np.interp(u,[0,.4,.85,1],[181,158,131,130])
                if k==23:x=np.interp(u,[0,.25,.75,1],[152,165,158,150])
                if k==12:x=np.interp(u,[0,.7,1],[157,135,133])
                if name=='lock':x=137-8*u
                crop=np.array([[w/W,0,x-w/2],[0,w/W,y-w*914/W],[0,0,1]],float)
                if name in self.comp and low!=high:
                    data=self.comp[name];crop=np.array(data['transforms'][frame-data['first']])@crop
                mat=(crop[:2]*9).astype('float32')
                p=cv.warpAffine(src,mat,(W,H),flags=cv.WARP_INVERSE_MAP|cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
                if mode!=2:
                    ym={'tail':33,'door':36,'back':40}.get(name,0)
                    if name=='box':ym=31 if frame<=180 else 48
                    if name=='back' and frame>236:ym=36
                    if name=='empty':ym=49
                    top=max(0,round((ym*9-mat[1,2]+max(0,-mat[1,0]*W))/mat[1,1]))
                    bottom=min(H,round((src.shape[0]-mat[1,2]-max(0,mat[1,0]*W))/mat[1,1]))
                    for section,h in [(p,top),(p[::-1],H-bottom)]:
                        if not h:continue
                        end=min(H,h+76)
                        blur=cv.resize(cv.resize(section[:end],(14,16),interpolation=cv.INTER_AREA),(W,end))
                        section[:h]=blur[:h]
                        for j in range(h,end,4):
                            c=ease((j-h)/76)
                            section[j:j+4]=cv.addWeighted(blur[j:j+4],1-c,section[j:j+4],c,0)
                mask,bg=gradient(mode);img=cv.add(cv.multiply(p,mask,scale=1/255),bg)
                for top,bot,tx,al in overlay:
                    img[top:bot]=cv.add(cv.multiply(img[top:bot],al,scale=1/255),tx)
                self.cache=img.copy();self.last=(k,frame,i)
        gold=(86,219,255);mint=(224,244,106)
        if name in ('aerial','reverse'):cv.rectangle(img,(348,530),(731,1173),gold,5,cv.LINE_AA)
        if i in (1,12):
            cx,cy=(552,795) if i==1 else (567,796)
            r=130
            v=ease(u*4)
            for alpha in range(0,360,90):
                cv.ellipse(img,(cx,cy),(r,r),0,alpha+10,alpha+11+int(64*v),gold,8,cv.LINE_AA)
        if cards[i][1]:
            phase=cards[i][1];line=1586 if name.startswith('@') else 1549
            for j in range(8):
                x=88+101*j
                col=mint if j+1<phase else (gold if j+1==phase else (100,80,57))
                cv.line(img,(x,line),(x+86,line),col,7,cv.LINE_AA)
        return img
samples=sorted(set([0,FRAMES-1]+[(f(r[0])+until(shots,i))//2 for i,r in enumerate(shots)]+[f(r[0])+13 for r in cards if r[0] in (58.0,)]))
def run():
    base=Path(sys.argv[1]);v=sys.argv[2];action=sys.argv[3]
    dest=base/'Renders'/v; exp=base/'Exports'/v
    exp.mkdir(parents=True,exist_ok=True);dest.mkdir(parents=True,exist_ok=True)
    film=Cut(base)
    if action.startswith('preview'):
        path=dest/(action+'.jpg')
        assert not path.exists()
        out=board([film.paint(n) for n in samples],6,270)
        assert cv.imwrite(str(path),out,[1,95])
        return
    assert action=='render'
    path=dest/'film.avi';assert not path.exists()
    with (dest/'layout.json').open('x',encoding='utf8') as f0:
        json.dump(dict(frames=FRAMES,shots=shots,labels=[(cards[k][0],ll) for k,(_,ll) in enumerate(film.art)],quotes=quotes),f0,indent=2,ensure_ascii=False)
    out=cv.VideoWriter(str(path),cv.VideoWriter_fourcc(*'MJPG'),FPS,(W,H));assert out.isOpened()
    for n in range(FRAMES):
        img=film.paint(n)
        if n==24:
            thumb=exp/'thumbnail.jpg';assert not thumb.exists()
            assert cv.imwrite(str(thumb),img,[1,96])
        out.write(img)
        if n%300==0:print(n,flush=True)
    out.release()
if __name__=='__main__':run()
