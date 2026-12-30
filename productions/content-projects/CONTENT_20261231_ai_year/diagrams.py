"""Animated diagrams for a hypothetical 30-seat workshop. No simulated product screenshots."""
from functools import lru_cache
import math
from PIL import Image,ImageDraw,ImageFont,ImageOps
import numpy as np
from timeline import HERE,SRC
W,H=1160,442
INK='#112335'; SOFT='#455a68'; WHITE='#ffffff'; MINT='#69efd0'; CORAL='#ffac81'
GREEN='#007567'; RUST='#a9421c'; AMBER='#ffde70'; BLUE='#3749bb'; LIGHT='#b9ccda'; NIGHT='#070c1c'
TITLES=[
'前の会話までたどれる','スキルの修正をすぐ反映',
'調べる先を自分で選ぶ','開発チームを組む',
'別の会話でも資料を使う','一定間隔で確認を頼む',
'画像生成モデルが進化','離席前の作業を振り返る',
'Excelで収支を計算','完了条件を決めて頼む',
'変化があった時だけ通知','クリア前の会話を再開',
'調査からスライド作成まで','調査と実装が同時に進む',
'ログインの先を任せる','繰り返し処理の内訳を見る',
'会話の合間も作業が続く','会話の横で変更を追う',
'回答の数字を動かして試す','別の視点で見落としを探す',
'仲間と同じ資料を編集','チームの基準でレビュー',
'相談から編集まで一続きに','テストの途中経過が見える']
NOTES=[
'Plus・Pro  ／  チャット履歴の参照がオンの場合','個人用・プロジェクト用のスキルが対象',
'Deep Research  ／  Plus・Proから順次','agent teams  ／  有効化が必要な研究プレビュー',
'File Library  ／  一時チャットを除く','セッション中の実行例  ／  5分は指定した間隔',
'ChatGPT Images 2.0  ／  ポスターは構成例','/recap  ／  手動でも呼び出せる',
'要アドイン  ／  会場費24,000円・印刷費1人100円','/goal  ／  完了の保証はなく、結果の確認が必要',
'Scheduled tasks の更新  ／  最短で1時間ごと','/rewind  ／  外部への操作を取り消す機能とは別',
'ChatGPT Work  ／  利用できる連携先と権限の範囲内','サブエージェントのバックグラウンド実行が標準に',
'Work  ／  Plus・ProのWeb・モバイル版で一部サイトに対応','/usage  ／  回数と消費トークンを処理ごとに表示',
'dots  ／  当初は18歳以上の対象プラン・地域に限定','全画面モードの /diff  ／  未コミットの変更を表示',
'GPT-6 の Intelligent UI  ／  Chatで提供、Pro推論を除く','Claude Mods  ／  対象環境でプラグインを有効化',
'ChatGPT Space  ／  18歳以上のPlusへ順次拡大','/code-review  ／  既定ブランチ直下のファイルを参照',
'ChatとWorkの統合開始  ／  クラウドの編集は中以上の推論','Remote Control  ／  実行中コマンドの出力をライブ表示']
@lru_cache(100)
def font(s,b):
    f=ImageFont.truetype(str(HERE.parents[2]/'studio/public/template-assets/NotoSansJP-Variable.ttf'),s)
    f.set_variation_by_axes([b]);return f
@lru_cache(1600)
def tile(value,size,color,b):
    f=font(size,b);x,y,X,Y=f.getbbox(value)
    t=Image.new('RGBA',(X-x+4,Y-y+4))
    ImageDraw.Draw(t).text((2-x,2-y),value,color,font=f)
    return t
def label(im,x,y,value,size,col=INK,b=750,anchor='c',width=None):
    t=tile(value,size,col,b)
    x=round(x-{'c':.5,'l':0,'r':1}[anchor]*t.width);y=round(y-t.height*.5)
    if width is not None and t.width>width or min(x,y)<0 or x+t.width>im.width or y+t.height>im.height:raise ValueError((value,x,y,t.size,im.size,width))
    im.paste(t,(x,y),t)
def box(im,coords,c,r=20,edge=None,w=3):
    ImageDraw.Draw(im).rounded_rectangle(tuple(round(i) for i in coords),r,c,edge,w)
def ln(im,pts,c=INK,w=5):
    ImageDraw.Draw(im).line(pts,c,w,joint='curve')
def dot(im,x,y,r,col):
    ImageDraw.Draw(im).ellipse((x-r,y-r,x+r,y+r),col)
def ease(t):
    t=min(1,max(0,t));return 1-(1-t)**3
def arrow(im,x,X,y,c=INK,w=8):
    ln(im,[(x,y),(X,y)],c,w);ln(im,[(X-20,y-20),(X,y),(X-20,y+20)],c,w)
def check(im,x,y,sz,c):
    ln(im,[(x-sz,y),(x-sz*.25,y+sz*.67),(x+sz,y-sz*.8)],c,max(4,round(sz*.34)))
def poster(im,x,y,w,h):
    layer=Image.new('RGB',(w,h),BLUE);d=ImageDraw.Draw(layer)
    for i in range(8):d.ellipse((w*.6+i*12,-75+i*17,w*1.14+i*12,h*.6+i*17),outline=MINT,width=6)
    label(layer,26,46,'WORKSHOP',23,MINT,900,'l')
    label(layer,22,h*.43,'AI 勉強会',round(w*.139),WHITE,900,'l')
    box(layer,(25,h-84,w-24,h-22),AMBER,5)
    label(layer,w//2,h-54,'定員 30 人',35,INK,900)
    im.paste(layer,(x,y))
def rightmark(im,x,y,t,col=GREEN):
    r=round(41*ease(t))
    if r>2:dot(im,x,y,r,col)
    if r>30:check(im,x,y,r*.52,WHITE)
def phrase(im,rect,a,b,col=WHITE,fg=INK,sz=48):
    x,y,r,z=rect;box(im,rect,col,17);label(im,(r+x)/2,(z+y)/2-44,a,32,fg,600,width=r-x-28)
    label(im,(r+x)/2,(z+y)/2+36,b,sz,fg,880,width=r-x-26)
def pair(im,t,a,b,c,d,sz=48):
    phrase(im,(52,71,488,370),a,b,WHITE,INK,sz)
    arrow(im,520,631,219);dot(im,520+96*t,219,10,AMBER)
    phrase(im,(667,71,1108,370),c,d,INK,WHITE,sz)
def terminal(im,name):
    box(im,(35,34,1125,408),INK)
    for i,c in enumerate([CORAL,AMBER,MINT]):dot(im,83+i*30,81,8,c)
    label(im,1075,81,name,28,LIGHT,650,'r')
    ln(im,[(63,121),(1096,121)],SOFT,2)
@lru_cache(20)
def fig(p):return Image.open(p).convert('RGB')
def draw(s,p):
    ac=GREEN if s%2==0 else RUST
    pale='#e2f7f1' if s%2==0 else '#ffebdf'
    im=Image.new('RGB',(W,H),pale);dr=ImageDraw.Draw(im)
    t=ease((p-.22)*2.3)
    if s==0:
        box(im,(58,50,751,170),WHITE)
        label(im,95,107,'去年の参加費はいくら？',46,INK,780,'l')
        ln(im,[(110,170),(110,293),(189,293)],GREEN,7);arrow(im,164,213,293,GREEN)
        box(im,(243,207,1099,385),INK)
        label(im,292,251,'元の会話   /   昨年の開催メモ',31,MINT,650,'l')
        label(im,290,323,'参加費は 1,000 円',56,WHITE,900,'l')
        ln(im,[(290,366),(290+455*t,366)],MINT,4)
    elif s==1:
        terminal(im,'SKILL.md')
        label(im,78,184,'+  満席のときは受付を停止',49,CORAL,800,'l')
        label(im,81,304,'保存',48,WHITE,850,'l');arrow(im,245,390,304,WHITE)
        label(im,460,303,'そのまま次の作業へ',48,MINT,880,'l')
        rightmark(im,1028,302,t)
    elif s==2:
        # Authenticated menu, cropped to the actual command. No user text.
        box(im,(45,52,1114,197),WHITE)
        shot=fig(SRC/'menu.png').crop((15,249,348,300)).resize((663,102),Image.Resampling.LANCZOS)
        im.paste(shot,(57,77))
        label(im,1070,108,'ChatGPT Classic',28,SOFT,740,'r')
        label(im,1070,151,'12月31日 撮影',25,SOFT,600,'r')
        label(im,69,290,'会場の公式サイト',49,INK,850,'l');arrow(im,513,639,292,ac)
        label(im,709,290,'調査計画を修正',49,ac,850,'l')
        ln(im,[(69,346),(69+t*988,346)],ac,7)
    elif s==3:
        for j,(a,b) in enumerate([('実装担当','申込フォーム'),('テスト担当','満席時の確認')]):
            y=118+j*206
            ln(im,[(360,221),(492,221),(492,y),(579,y)],ac,7)
            arrow(im,541,599,y,ac)
            box(im,(636,y-79,1113,y+78),WHITE)
            label(im,872,y-35,a,28,ac);label(im,872,y+25,b,46)
        dot(im,222,221,151,INK)
        label(im,222,196,'まとめ役',51,WHITE);label(im,222,267,'チームのリード',28,CORAL)
        dot(im,492,221,11,ac)
    elif s==4:
        for i in range(2):
            x=55+708*i
            box(im,(x,55,x+342,381),WHITE)
            label(im,x+171,125,['会話 A','会話 B'][i],43)
            for j in range(3):box(im,(x+55,195+j*51,x+275-j*13,212+j*51),'#c8deda',8)
        x=round(307+500*t)
        box(im,(x-122,172,x+122,355),INK,13)
        label(im,x,225,'PDF',44,MINT,900);label(im,x,292,'会場資料',38,WHITE)
        label(im,580,76,'ライブラリ',35,ac)
        arrow(im,462,691,132,ac)
    elif s==5:
        terminal(im,'Claude Code')
        label(im,84,181,'/loop 5m   更新状況を確認',51,MINT,810,'l')
        ln(im,[(217,283),(961,283)],SOFT,5)
        for i in range(3):
            x=220+360*i;dot(im,x,283,22 if p<.3*i else 29,MINT if p>=.3*i else SOFT)
            if p>=i*.3:check(im,x,283,14,INK)
            label(im,x,355,f'10:{i*5:02}',35,WHITE)
    elif s==6:
        label(im,268,124,'新しい画像モデル',36,ac)
        label(im,268,216,'Images 2.0',68,INK,900)
        label(im,268,310,'案内をポスターに',43,INK)
        arrow(im,514,602,219,ac)
        box(im,(678,53,1078,416),INK,3)
        poster(im,650,round(28-10*t),400,375)
    elif s==7:
        terminal(im,'Claude Code')
        label(im,77,178,'/recap',52,CORAL,850,'l')
        label(im,82,271,'直前    申込フォームを作成',43,WHITE,720,'l')
        label(im,82,349,'次は    満席時の表示をテスト',43,MINT,720,'l')
        rightmark(im,1017,269,t)
    elif s==8:
        label(im,580,64,'収支 ＝ 人数 × 900円 － 24,000円',44)
        box(im,(65,116,1095,397),WHITE)
        for i,values in enumerate([('参加人数','収支','判定'),('26 人','−600 円','赤字'),('27 人','＋300 円','黒字')]):
            y=164+i*92
            if i==2:box(im,(65,y-45,1095,y+47),MINT if p>.36 else '#b7e2d8',12)
            for x,v in zip([220,587,932],values):label(im,x,y,v,36 if i==0 else 49,RUST if i==1 and x>300 else INK,810)
            if i!=2:ln(im,[(91,y+46),(1068,y+46)],'#b3c8c3',2)
    elif s==9:
        terminal(im,'Claude Code')
        label(im,74,187,'/goal   全テストの通過',50,CORAL,800,'l')
        for j,z in enumerate(['修正','実行','結果を確認']):
            x=199+340*j
            box(im,(x-135,259,x+135,361),MINT if j==min(2,int(p*3)) else WHITE)
            label(im,x,309,z,39)
            if j<2:arrow(im,x+147,x+191,310,WHITE,5)
    elif s==10:
        for j,v in enumerate(['満室','満室','空きあり']):
            x=214+365*j;active=j==2 and p>.36
            box(im,(x-158,56,x+158,380),INK if active else WHITE)
            label(im,x,127,f'{j+9}時',38,CORAL if active else SOFT)
            label(im,x,215,v,52,MINT if active else INK)
            label(im,x,308,'通知する' if active else ('待機' if j==2 else '通知なし'),33,WHITE if active else SOFT)
    elif s==11:
        pair(im,t,'/clear の前','入力欄の相談','/rewind','会話の続きへ',45)
    elif s==12:
        for j,name in enumerate(['会場の資料','講師のメモ','当日の予定']):
            y=96+j*126;box(im,(53,y-46,432,y+46),WHITE)
            dot(im,107,y,13,ac);label(im,150,y,name,39,INK,820,'l')
            ln(im,[(432,y),(508,221)],ac,6)
        arrow(im,508,623,221,ac)
        for k in reversed(range(3)):
            x=667+k*22;y=52+k*24;box(im,(x,y,x+395,y+290),[BLUE,AMBER,INK][k],9)
        label(im,865,125,'当日のスライド',41,WHITE)
        for k in range(5):box(im,(729+k*56,284-round((48+16*k)*(.4+.6*t)),763+k*56,285),MINT,4)
    elif s==13:
        for j,(a,b) in enumerate([('本体','受付フォームの実装'),('補助役','仕様の調査')]):
            y=110+208*j
            label(im,144,y,a,47,INK)
            box(im,(278,y-65,1094,y+65),WHITE)
            box(im,(278,y-65,278+max(90,816*ease(p*(1.12+j*.54))),y+65),[CORAL,AMBER][j])
            label(im,336,y,b,42,INK,820,'l')
        ln(im,[(277,24),(277,419)],RUST,4)
    elif s==14:
        for i,(who,task) in enumerate([('自分','ログイン'),('Work','予約を入力'),('自分','確定を確認')]):
            x=207+i*374;bg=INK if i!=1 else GREEN
            dot(im,x,185,139,bg)
            label(im,x,185,who,51,WHITE)
            label(im,x,368,task,42,INK)
            if i<2:arrow(im,x+150,x+221,185,GREEN,7)
        ln(im,[(830,409),(830+246*t,409)],RUST,6)
    elif s==15:
        terminal(im,'Claude Code')
        label(im,82,181,'/usage',48,CORAL,850,'l')
        label(im,325,181,'3月の /loop を振り返る',40,WHITE,700,'l')
        for i,name in enumerate(['実行回数','総トークン数','最終実行']):
            x=220+360*i;label(im,x,288,name,39,MINT)
            ln(im,[(x-110,346),(x-110+220*ease((p-.13*i)*2.6),346)],CORAL,7)
    elif s==16:
        for j in range(3):
            x=310+j*270;dot(im,x,173 if j!=1 else 147,105 if j!=1 else 129,INK)
        box(im,(222,149,937,293),INK,71)
        label(im,580,159,'dots',65,MINT,900);label(im,580,237,'許可した範囲で作業',37,WHITE)
        ln(im,[(144,352),(1012,352)],GREEN,6)
        for j in range(5):dot(im,144+j*217,352,16,ac)
        dot(im,144+t*868,352,21,AMBER)
        label(im,146,402,'会話',28);label(im,1012,402,'次の会話',28)
    elif s==17:
        terminal(im,'/diff')
        ln(im,[(513,123),(513,387)],SOFT,3)
        label(im,270,188,'会話',34,LIGHT)
        label(im,270,285,'定員を30人に',48,WHITE)
        label(im,813,188,'変更点',34,LIGHT)
        label(im,810,264,'−  limit = 20',44,CORAL)
        label(im,810,344,'+  limit = 30',44,MINT)
    elif s==18:
        n=26+int(p>.4)+3*int(p>.75)
        label(im,291,88,'参加人数',39,SOFT);label(im,287,207,f'{n}人',100,INK,900)
        label(im,860,88,'収支',39,SOFT);amount=n*900-24000
        label(im,859,206,('＋' if amount>0 else '−')+f'{abs(amount):,}円',78,GREEN if amount>0 else RUST,900)
        x=136+(n-25)*178
        ln(im,[(136,333),(1026,333)],'#9bbcb5',10);ln(im,[(136,333),(x,333)],ac,12)
        for j in range(6):
            xx=136+j*178;dot(im,xx,333,12,INK);label(im,xx,389,str(j+25),29,SOFT)
        dot(im,x,333,28,INK);dot(im,x,333,14,MINT)
    elif s==19:
        label(im,580,82,'You should know',62,RUST,880)
        box(im,(69,162,1095,372),INK)
        dot(im,188,266,57,AMBER);label(im,188,265,'?',68,INK,900)
        label(im,300,227,'見落としの例',30,CORAL,700,'l')
        label(im,299,305,'31人目も登録できてしまう？',49,WHITE,820,'l')
    elif s==20:
        box(im,(103,38,1058,401),WHITE,13)
        label(im,165,114,'AI 勉強会のご案内',53,INK,900,'l')
        for j,(a,b) in enumerate([('会場   第1会議室','会場係'),('定員   30 人','受付係')]):
            y=222+j*98;col=GREEN if j==0 else BLUE
            label(im,164,y,a,40,INK,710,'l')
            x=round(592+86*ease(p*2-j*.45));dr.polygon([(x,y-17),(x+11,y+18),(x+33,y+5)],col)
            box(im,(x+36,y-30,x+249,y+32),col,11);label(im,x+142,y,b,29,WHITE)
    elif s==21:
        terminal(im,'REVIEW.md')
        label(im,81,177,'レビューで確かめること',40,CORAL,800,'l')
        for j,a in enumerate(['残り1席で二重に登録できないか','満席の理由が利用者に伝わるか']):
            y=261+j*82;check(im,110,y,18,MINT);label(im,161,y,a,42,WHITE,770,'l')
    elif s==22:
        pair(im,t,'相談','会場はどこ？','同じ会話から','案内文を編集',47)
    elif s==23:
        terminal(im,'Remote Control')
        for j,a in enumerate(['29人目   受付','30人目   受付','31人目   満席を表示']):
            y=174+j*86
            if p>j*.25:
                label(im,79,y,f'0{j+1}',32,LIGHT,700,'l');label(im,209,y,a,43,WHITE,740,'l')
                check(im,1018,y,20,MINT)
    return im
