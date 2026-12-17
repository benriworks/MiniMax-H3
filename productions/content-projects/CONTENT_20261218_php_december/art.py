"""Full HD artwork with cached type, pixel-preserving source insets and moving process diagrams."""
from base import HERE,ROOT,OUT,data
from PIL import Image,ImageDraw,ImageFont,ImageOps
from functools import lru_cache
import numpy as np
import math
from edit import SIZE,FPS

W,H=1920,1080
FONT=ROOT/"studio/public/template-assets/NotoSansJP-Variable.ttf"
NIGHT="#060d20"; BLUE="#2445df"; INK="#0c1b38"; CLOUD="#eff4fc"; WHITE="#ffffff"
MINT="#50edd0"; JADE="#007464"; GOLD="#ffd363"; ROSE="#e44235"; ORANGE="#ff876f"; SLATE="#455772"
GREY="#d7e1f3"; MUTED="#a4b9de"; SKY="#8cafff"; LIME="#c9fc76"
AUDIT={}
@lru_cache(140)
def font(s,w):
    f=ImageFont.truetype(str(FONT),s)
    f.set_variation_by_axes([w])
    return f

@lru_cache(1800)
def glyph(s,size,color,weight):
    f=font(size,weight)
    x0,y0,x1,y1=f.getbbox(s)
    mask=Image.new("L",(x1-x0+10,y1-y0+10))
    ImageDraw.Draw(mask).text((5-x0,5-y0),s,font=f,fill=255)
    mask=mask.crop(mask.getbbox())
    return mask

def label(im,s,x,y,size,color=INK,weight=750,align="c",limit=1770):
    tile=glyph(s,size,color,weight)
    l=round(x-{"c":.5,"l":0,"r":1}[align]*tile.width);t=round(y-tile.height/2)
    if tile.width>limit or l<0 or l+tile.width>im.width or t<0 or t+tile.height>im.height:
        raise ValueError((s,x,y,size,tile.width,limit,l,t))
    im.paste(color,(l,t,l+tile.width,t+tile.height),tile)
    AUDIT[(s,size,x,y)]=dict(text=s,px=size,extent=[l,t,l+tile.width,t+tile.height],max_width=limit)

def box(im,rect,fill,r=25,border=None,bw=2):
    ImageDraw.Draw(im).rounded_rectangle(rect,r,fill=fill,outline=border,width=bw)
def line(im,pts,c,w=5):
    ImageDraw.Draw(im).line(pts,fill=c,width=w,joint="curve")
def dot(im,x,y,r,c):
    ImageDraw.Draw(im).ellipse((x-r,y-r,x+r,y+r),fill=c)
def arrow(im,x,y,x2,c=BLUE,w=10):
    line(im,[(x,y),(x2-5,y)],c,w)
    line(im,[(x2-23,y-22),(x2,y),(x2-23,y+22)],c,w)
def pill(im,s,x,y,w,c=INK,txt=WHITE,size=35):
    box(im,(x-w//2,y-35,x+w//2,y+35),c,35)
    label(im,s,x,y,size,txt,750,limit=w-18)
def check(im,x,y,c=MINT):
    dot(im,x,y,35,c)
    line(im,[(x-16,y),(x-4,y+13),(x+18,y-14)],NIGHT if c==MINT else WHITE,8)
def ease(v):
    a=min(1,max(0,v))
    return 1-(1-a)**3
def browser(im,x,y,w,h,c=BLUE):
    box(im,(x,y,x+w,y+h),WHITE,19,c,6)
    line(im,[(x,y+54),(x+w,y+54)],c,5)
    for n in range(3):dot(im,x+32+26*n,y+28,7,c)
def paper(im,x,y,c,scale=1):
    poly=[(0,0),(70,0),(102,32),(102,130),(0,130)]
    draw=ImageDraw.Draw(im)
    draw.polygon([(x+int(i*scale),y+int(j*scale)) for i,j in poly],fill=c)
    draw.polygon([(x+int(i*scale),y+int(j*scale)) for i,j in [(69,0),(69,33),(102,33)]],fill=GREY)
    for i in [58,78,98]:line(im,[(x+18*scale,y+i*scale),(x+(77 if i<90 else 57)*scale,y+i*scale)],WHITE,round(6*scale))
@lru_cache(3)
def background(dark):
    yy,xx=np.mgrid[0:904,0:1920].astype(np.float32)
    glow=np.exp(-((xx-220)**2+(yy-410)**2)/835000)
    c=[4,10,28] if dark else [250,252,255]
    d=[16,33,70] if dark else [-19,-13,-2]
    band=np.stack([a+b*glow for a,b in zip(c,d)],-1)
    im=Image.new("RGB",(W,H),NIGHT)
    im.paste(Image.fromarray(band.astype('uint8')))
    dr=ImageDraw.Draw(im)
    for i in range(9):
        dr.line([(1230+62*i,843),(1610+62*i,105)],fill="#132444" if dark else "#e6effc",width=2)
    for x in range(18,1900,30):
        for y in (122,854):
            dot(im,x,y,2,"#263b61" if dark else "#c4d6ee")
    return im
def head(im,t,dark):
    c=WHITE if dark else INK
    accent=MINT if dark else BLUE
    box(im,(68,32,197,88),accent,12)
    label(im,"PHP",132,59,37,NIGHT if dark else WHITE,900)
    label(im,"セキュリティ更新",225,59,34,c,750,"l")
    label(im,"2026.12.17",565,60,32,accent,800,"l")
    label(im,f'{t["section"]+1:02}   /   '+t["title"],1842,60,35,c,730,"r")
    line(im,[(66,106),(1854,106)],"#34507c" if dark else "#bdcfe8",3)
def cite(im,s,dark):
    label(im,"出典　"+s,79,867,27,MUTED if dark else SLATE,560,"l",1770)
def caption(im,t,at):
    cap=next((v["text"] for v in t["caps"] if v["start"]-.02<=at<v["end"]),None)
    c=GOLD if t["speaker"]=="male" else MINT
    if cap:
        parts=cap.split("\n")
        assert len(parts)<=2,parts
        for i,s in enumerate(parts):
            label(im,s,960,982+(2*i+1-len(parts))*35,SIZE,WHITE,670,limit=1650)
        box(im,(79,947,89,1017),c,5)
def portrait(im,name,frame,x,y,w,h,crop,outline=False):
    # Use whole motion takes once. A hold is the take's actual final frame.
    f=min(124,max(1,frame+1))
    path=OUT/"motion"/name/f"{f:03}.jpg"
    a,b=crop
    src=Image.open(path)
    hh=round(768*h/w)
    assert a+hh<=1344
    patch=src.crop((0,a,768,a+hh)).resize((w,h),Image.Resampling.BICUBIC)
    if b:patch=ImageOps.mirror(patch)
    im.paste(patch,(x,y),portraitmask(w,h))
    if outline: box(im,(x,y,x+w,y+h),None,38,"#3f5684",4)
@lru_cache(16)
def portraitmask(w,h):
    m=Image.new("L",(w,h))
    ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),38,fill=255)
    return m
@lru_cache(12)
def refimg(k,w):
    pic=Image.open(OUT/"captures/quotes"/(k+".png")).convert("RGB")
    return pic.resize((w,round(w*pic.height/pic.width)),Image.Resampling.LANCZOS)
def ref(im,k,x,y,w):
    pic=refimg(k,w)
    box(im,(x-12,y-12,x+w+12,y+pic.height+12),WHITE,15,"#cedcee",2)
    im.paste(pic,(x,y))
def title(im,s,dark=False,y=218,size=78):
    label(im,s,960,y,size,WHITE if dark else INK,880,limit=1760)
def big(im,s,x,y,size,color,limit):
    label(im,s,x,y,size,color,880,'l',limit)

def intro(im):
    big(im,"11月に更新した",83,255,87,WHITE,1060)
    big(im,"PHP、また更新？",75,397,110,GOLD,1090)
    pill(im,"11月の公式版",309,573,360,"#264779",WHITE,37)
    pill(im,"12月の修正版",896,573,360,MINT,NIGHT,37)
    label(im,"8.4.28",309,720,116,WHITE,850,limit=483)
    arrow(im,561,729,643,MINT,13)
    label(im,"8.4.29",896,720,123,MINT,880,limit=489)
def revisited(im,k,phase):
    if k=="jithead":
        title(im,"深刻度 Critical の5件",size=81)
        for i,(tag,title1,info) in enumerate([("2件","Apache","組み込み方式"),("1件","JIT","処理の高速化"),("2件","文字コード","MySQL とシェル")]):
            x=376+584*i
            chosen=phase and i==1
            box(im,(x-264,344,x+264,757),BLUE if chosen else WHITE,27,GREY,3)
            label(im,tag,x,449,61,MINT if chosen else BLUE,830)
            label(im,title1,x,574,77,WHITE if chosen else INK,850)
            label(im,info,x,689,44,WHITE if chosen else SLATE,730)
        return "php/php-src　12月17日付の個別告知を内容別に分類"
    if k=="remi":
        title(im,"Remi から入れた場合の確認先",size=76)
        ref(im,"remi",257,341,1406)
        label(im,"Remi’s RPM repository  /  12月17日付",960,518,41,SLATE,660)
        box(im,(137,604,833,785),BLUE,26)
        box(im,(1078,604,1783,785),INK,26)
        label(im,"配布の開始",485,692,65,WHITE,850)
        label(im,"サイトへの反映",1430,692,64,MINT,850)
        label(im,"≠",961,688,98,ROSE,800)
        return "Remi Collet　blog.remirepo.net　配布案内の見出しを抜粋"
    if k=="where":
        big(im,"手元の PHP と",89,248,76,WHITE,1110)
        big(im,"サイトの PHP",79,428,110,MINT,1086)
        big(im,"同じバージョン？",88,651,90,WHITE,1050)
        return ""
    if k=="apache":
        big(im,"同じ Apache なら",98,262,83,WHITE,1075)
        big(im,"影響も同じ？",81,447,125,GOLD,1080)
        pill(im,"サイトの実行方式",471,659,705,BLUE,WHITE,45)
        return ""
    raise KeyError(k)
def action(im,t,k,u,age,local):
    if k=="apache":
        # The pair, seen together before moving to the two execution paths.
        if t["key"]=="apache3":
            for x,name in ((1095,"male-nod"),(1486,"female-concern")):
                portrait(im,name,round(local*24),x,241,370,433,(273,False),True)
        else:
            portrait(im,"male-nod",round(local*24),1165,232,322,530,(80,False))
            portrait(im,"female-concern",round(local*24),1503,232,322,530,(80,False))
    if k=="where":
        portrait(im,"female-concern",round(local*24),1196,148,653,700,(280,False),True)
    if k=="sapi":
        if age>3.2:
            box(im,(100,326,920,645),None,28,BLUE,6)
        if age>5.7:box(im,(1000,326,1820,645),None,28,JADE,6)
    if k=="charset2":
        if age>1.9:
            x=510 if u<.65 else 1410
            box(im,(x-418,321,x+418,812),None,28,BLUE,8)
    if k=="impact":
        if age>1.6:
            x=104 if u<.61 else 991
            box(im,(x,338,x+835,758),None,29,GOLD,6)
    if k=="table":
        line(im,[(180,817),(181+int(1558*min(1,u)),817)],BLUE,5)
    if k=="count":
        if age>3.15:
            for i in range(min(5,int((age-3.15)*5))):
                check(im,190+110*i,750)
    if k in ("full","disk"):
        pill(im,"High  /  重大な5件とは別",457,783,548,"#ffdb80",INK,34)
    if k=="memory":
        dot(im,1350,545,19,GOLD)
        line(im,[(1350,557),(1350,589)],ROSE,6)
    if k=="backport" and u>.49:
        line(im,[(1152,742),(1606,742)],MINT,5)
    if k=="ask" and age>=3.1:
        pill(im,"未適用なら、予定日も確認",611,810,947,MINT,NIGHT,40)

@lru_cache(20)
def stage(k,section,name,ed,phase):
    dark=k in {"opening","reply","apache","fpm","where","ask","end","impact","count","hero","confirm"}
    im=background(dark).copy();head(im,dict(section=section,title=name),dark)
    src="PHP開発チーム　News Archive 2026  /  12月17日"
    if ed in ("v02","v03") and k in {"jithead","remi","where","apache"}:
        src=revisited(im,k,phase)
    elif k=="opening" and ed in ("v02","v03"):
        intro(im)
    elif k=="opening":
        big(im,"11月に更新した",83,258,86,WHITE,1080)
        big(im,"PHP、また更新？",75,404,110,GOLD,1090)
        pill(im,"公式版の例",236,577,308,BLUE)
        big(im,"8.4.28",83,712,137,WHITE,550)
        arrow(im,610,720,761,MINT,14)
        big(im,"12月",818,711,95,MINT,343)
    elif k=="reply":
        big(im,"12月分も",88,264,103,WHITE,1110)
        big(im,"反映を確認",80,434,145,MINT,1070)
        label(im,"対象は PHP 8.2 〜 8.6",86,611,61,WHITE,720,"l")
        if ed=="v01":ref(im,"release",89,730,1115)
        else: pill(im,"11月の対応後も要確認",495,762,808,BLUE,WHITE,47)
    elif k=="number":
        title(im,"PHP 8.4 系の修正版",size=85)
        pill(im,"11月19日",483,378,305,SLATE)
        pill(im,"12月17日",1423,378,305,BLUE)
        label(im,"8.4.28",475,545,165,SLATE,850)
        arrow(im,854,549,1053,BLUE,17)
        label(im,"8.4.29",1424,545,174,BLUE,900)
        line(im,[(1491,672),(1680,672)],JADE,14)
        ref(im,"release",150,736,1620)
        src="php.net　11月19日・12月17日のリリース告知"
    elif k=="count":
        title(im,"12月の修正を、重複を除いて数えると" if ed=="v01" else "12月の脆弱性と深刻度",True,size=72 if ed in ("v02","v03") else 65)
        label(im,"15 件",415,447,152,WHITE,870)
        label(im,"CVE の数",415,605,48,MUTED)
        arrow(im,710,452,855,MINT,12)
        label(im,"うち",999,443,48,WHITE)
        label(im,"5 件",1376,442,181,GOLD,880)
        label(im,"Critical  /  最も深刻",1378,605,51,GOLD,800)
        for i in range(15):box(im,(146+110*i,725,234+110*i,776),GOLD if i<5 else "#35568e",11)
        src="PHP 8 ChangeLog  /  php/php-src の個別告知15件（12月18日照合）"
    elif k in ("apache","where","fpm"):
        txt={
          "apache":("うちのサイトは","Apache","どれが関係する？"),
          "where":("PHP のバージョン","手元のPCで","わかる？"),
          "fpm":("別プロセスで動く","PHP-FPM","更新は必要？")}[k]
        big(im,txt[0],102,257,64,WHITE,988)
        big(im,txt[1],92,459,139,MINT,1010)
        big(im,txt[2],95,660,96,WHITE,1030)
        src=""
    elif k=="paths":
        title(im,"同じ Apache でも、動かし方は違う",size=74)
        for i in range(2):
            x=90+i*900
            box(im,(x,332,x+840,785),WHITE,38,GREY,4)
            label(im,["組み込む","別のプロセスに渡す"][i],x+420,401,50,INK,820)
            if not i:
                box(im,(x+80,473,x+760,726),BLUE,24)
                label(im,"Apache",x+420,532,51,WHITE)
                box(im,(x+129,590,x+711,685),WHITE,14)
                label(im,"mod_php",x+420,637,57,BLUE,810)
            else:
                box(im,(x+36,513,x+323,699),INK,22)
                label(im,"Apache",x+180,607,54,WHITE,780)
                arrow(im,x+344,607,x+431,JADE,10)
                box(im,(x+455,513,x+804,699),JADE,22)
                label(im,"PHP-FPM",x+630,607,54,WHITE,790)
        src="php/php-src　CVE-2026-151113  /  CVE-2026-150630"
    elif k in ("two","module"):
        title(im,"mod_php に関わる重大な2件",size=79)
        for i,(n,txt) in enumerate([("151113","内部で処理先が変わるとき"),("150630","別の処理を取り込んで中断したとき")]):
            y=408+i*172
            box(im,(98,y-74,1822,y+74),BLUE if not i else WHITE,22,GREY,3)
            label(im,"CVE-2026-"+n,140,y,45,WHITE if not i else SLATE,740,"l")
            label(im,txt,676,y,58,WHITE if not i else INK,820,"l",1100)
        ref(im,"apache",161,727,1598)
        src="php/php-src　Apacheモジュールに関する2件の告知"
    elif k in ("flow","memory","fixed"):
        fixed=k=="fixed"
        bad=k=="memory"
        c=JADE if fixed else ROSE
        title(im,"修正後は、元の処理が終わるまで待つ" if fixed else
                ("必要なメモリまで解放" if bad else "処理の途中で、もう一度 PHP が動く"),size=72)
        pill(im,"修正後" if fixed else "修正前の例",253,347,312,c)
        label(im,"時間の流れ",1633,345,33,SLATE)
        arrow(im,1754,346,1817,SLATE,5)
        for y,tx in ((477,"フォーム送信"),(643,"エラー表示")):
            label(im,tx,91,y,47,INK,750,"l",326)
            box(im,(466,y-51,1820,y+51),GREY,20)
        if fixed:
            box(im,(466,426,1100,528),BLUE,20)
            label(im,"先に終了",785,477,46,WHITE)
            line(im,[(1127,409),(1127,715)],JADE,5)
            box(im,(1154,592,1818,694),JADE,20)
            label(im,"その後に開始",1485,643,46,WHITE)
            check(im,496,787,JADE)
            label(im,"処理が重ならない",570,787,45,JADE,780,"l")
        else:
            box(im,(466,426,1820,528),BLUE,20)
            label(im,"元の処理が続いている",1136,477,46,WHITE)
            if phase or bad:
                box(im,(856,592,1350,694),ROSE,20)
                label(im,"別のPHP処理",1103,642,47,WHITE)
                line(im,[(1352,541),(1352,714)],ROSE,5)
                if bad:
                    label(im,"ここでメモリを解放",1345,778,47,ROSE,820)
                    line(im,[(1351,551),(1418,551),(1418,507)],GOLD,9)
            if not bad:label(im,"エラーページを PHP で処理する構成の例",961,778,39,SLATE)
        src="php/php-src　CVE-2026-151113　内部リダイレクトの例"
    elif k=="impact":
        title(im,"解放済みのメモリに触れると？",True)
        for i,(txt,sub) in enumerate([("処理の停止","サービスが応答できなくなる"),("コード実行のおそれ","Apache の実行権限で動く")]):
            x=104+887*i
            box(im,(x,338,x+835,758),"#132948",29,"#33537d",3)
            dot(im,x+416,434,44,GOLD if not i else ORANGE)
            label(im,"!",x+416,431,56,NIGHT,900)
            label(im,txt,x+416,559,69,WHITE,850,limit=800)
            label(im,sub,x+416,684,40,MUTED)
        src="php/php-src　CVE-2026-151113　影響はエラー処理などの条件による"
    elif k in ("disk","full"):
        title(im,"PHP-FPM でも起こりうる別の問題" if k=="disk" else "一時ファイルが残り続けると…",size=71)
        browser(im,108,329,663,437)
        label(im,"アップロード処理",438,456,48,INK,810)
        paper(im,300,514,BLUE,1.19)
        label(im,"異常終了",565,592,51,ROSE,840)
        arrow(im,826,555,991,BLUE,14)
        box(im,(1055,329,1808,766),INK,26)
        label(im,"サーバーのディスク",1430,423,49,WHITE)
        label(im,"一時ファイルが残る" if k=="disk" else "空き容量を圧迫",1432,687,49,MINT if k=="disk" else GOLD)
        src="php/php-src　CVE-2024-8928（12月17日公表）　残量表示は説明用の例"
    elif k in ("jit","share"):
        title(im,"高速化機能の JIT を使う場合",size=75)
        pill(im,"標準では無効",953,346,359,INK)
        for idx in range(2):
            x=494+928*idx
            box(im,(x-388,435,x+388,593),WHITE,30,GREY,3)
            label(im,("コンパイル中に強制終了" if phase else "PHPプロセス A") if not idx else
               ("異常終了のおそれ" if phase else "PHPプロセス B"),x,513,53,ROSE if phase else INK,790)
            line(im,[(x,596),(x,685)],ROSE if phase else BLUE,9)
        box(im,(222,677,1698,808),BLUE,28)
        label(im,"複数のプロセスが OPcache を共有",960,740,52,WHITE)
        src="php/php-src　CVE-2026-150691　JIT のコンパイル中にプロセスが強制終了することが条件"
    elif k in ("charset","charset2"):
        title(im,"文字コードに関わる重大な2件")
        for i,(title1,x1,x2,issue,n) in enumerate([
            ("MySQL への接続","mysqlnd ＋ gb18030","文字列の処理に依存","SQL インジェクション","151070"),
            ("外部コマンドの実行","一部の旧来の文字コード","外部入力の渡し方に依存","意図しないコマンド実行","128988")]):
            x=510+i*900
            box(im,(x-418,321,x+418,812),WHITE,28,GREY,4)
            label(im,title1,x,404,56,INK,850)
            label(im,x1,x,511,48,BLUE,780)
            label(im,x2,x,586,41,SLATE)
            box(im,(x-370,656,x+370,764),INK,20)
            label(im,issue,x,708,48,GOLD,810)
        src="php/php-src　左 CVE-2026-151070　右 CVE-2026-128988"
    elif k=="sapi":
        title(im,"確認するのは、公開サイト側の PHP",size=72)
        for i,(a,b,c) in enumerate([("01","バージョン","どの系列・どの配布元か"),("02","実行方式","Apache 組み込みか、FPM か" if ed=="v01" else "apache2handler ／ fpm-fcgi")]):
            x=510+900*i
            box(im,(x-410,326,x+410,645),WHITE,28,GREY,4)
            label(im,a,x,383,41,BLUE,900)
            label(im,b,x,480,69,INK,850)
            label(im,c,x,588,42,SLATE)
        if ed=="v01":ref(im,"manual",155,699,1610)
        else:label(im,"管理画面や運用記録で、サイトごとに照合",960,742,55,JADE,810)
        src="PHP マニュアル　php_sapi_name　実行方式を示す名前の例"
    elif k=="table":
        title(im,"12月17日に公開された PHP 公式版",size=72,y=201)
        box(im,(146,284,1774,807),WHITE,28,GREY,3)
        for i,v in enumerate(data(HERE/"advisories.json")["versions_with_same_ids"]):
            y=347+100*i
            if i==2:box(im,(166,y-48,1754,y+48),BLUE,14)
            col=WHITE if i==2 else INK
            label(im,"PHP "+v[:3]+" 系",421,y,51,col,740)
            arrow(im,803,y,1041,MINT if i==2 else SLATE,8)
            label(im,v,1443,y,66,col if i==2 else BLUE,870)
        src="php.net　公式配布版の一覧。OSパッケージは配布元の情報で確認"
    elif k=="backport":
        title(im,"バージョン番号だけでは判断できない例",size=71)
        box(im,(100,315,1820,802),WHITE,34,GREY,3)
        label(im,"Red Hat",951,399,78,INK,890)
        ref(im,"backport",607,489,706)
        box(im,(154,633,1766,754),INK,19)
        label(im,"配布元の告知",555,690,58,WHITE)
        arrow(im,879,691,1034,MINT,11)
        label(im,"パッケージ番号",1374,690,58,MINT)
        src="Red Hat Customer Portal　バックポートの一般方針。今回の適用状況は製品別に確認"
    elif k=="ask":
        big(im,"契約先に聞く一言",96,230,68,MINT,1111)
        box(im,(86,354,1225,724),WHITE,34)
        for j,s in enumerate(["このサイトの PHP に、","12月17日分の修正は","反映されていますか？"]):
            label(im,s,149,434+j*102,69,BLUE if j==1 else INK,820,"l",1025)
        src=""
    elif k in ("end","confirm"):
        big(im,"更新後の確認" if k=="end" else "更新前後の確認",89,240,88,WHITE,1150)
        for i,s in enumerate(["未適用なら予定日を聞く","ログイン・送信を試す","適用日と結果を記録する"]):
            y=411+i*158
            if i<=phase:check(im,141,y)
            else:dot(im,141,y,15,MUTED)
            label(im,s,225,y,65,WHITE if i<=phase else MUTED,810,"l",1010)
        src=""
    else:raise ValueError(k)
    if src: cite(im,src,dark)
    return im

SHOTS={"confirm":"female-guide","opening":"male-question","reply":"female-guide","apache":"male-question","fpm":"male-nod",
       "where":"male-question","ask":"male-nod","end":"female-guide"}
def frame(t,n,ed):
    k={"apache3":"apache","jit3":"jithead"}.get(t["key"],t["key"])
    local=(n-t["first"])/FPS
    at=n/FPS
    age=max(0,at-t["start"])
    u=age/(t["end"]-t["start"])
    phase=0
    if k=="flow":phase=int(age>2.6)
    if k=="jit":phase=int(age>5.8)
    if k=="end":phase=int(age>2.25)+int(age>5.55)
    if k=="share":phase=int(age>4.25)
    if k=="jithead":phase=int(age>(3.15 if ed=="v03" else 2.75))
    if k=="confirm":phase=int(age>1.75)+int(age>4.15)
    im=stage(k,t["section"],t["title"],ed,phase).copy()
    if k in SHOTS and not (ed in ("v02","v03") and k in ("where","apache")):
        name=SHOTS[k];f=round(local*24)
        if k in ["opening","apache","where"]:
            portrait(im,name,f,1201,133,650,716,(201,False),True)
        else:
            portrait(im,name,f,1262,136,590,712,(248,False),True)
    if k=="number":
        x=round(1373+330*ease((age-4.7)/.55))
        if x>1374:line(im,[(1373,670),(x,670)],JADE,14)
    if k=="paths":
        v=ease((age-3.1)/.65)
        if v>0:box(im,(90,332,930,785),None,38,BLUE,round(8*v)+1)
        if age>5.5:box(im,(990,332,1830,785),None,38,JADE,8)
    if k in ("flow","memory","fixed"):
        if k=="flow":
            dot(im,round(466+820*min(1,age/7)),537,11,BLUE)
            if age>2.6:dot(im,round(856+487*min(1,(age-2.6)/4.7)),706,11,ROSE)
        if k=="fixed":
            x=round(466+634*min(1,age/2.2)) if age<2.2 else round(1154+660*min(1,(age-2.2)/2.4))
            dot(im,x,539 if age<2.2 else 704,13,JADE)
    if k in ("disk","full"):
        nfiles=2+int(3*min(1,u)) if k=="disk" else 5+int(6*min(1,age/2.7))
        for i in range(11):
            x=1117+i*58
            box(im,(x,511,x+45,606),("#ffc653" if i>6 else MINT) if i<nfiles else "#394b67",6)
    if ed in ("v02","v03"):action(im,t,k,u,age,local)
    caption(im,t,at)
    return im
