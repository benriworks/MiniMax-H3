"""Vertical artwork, reusing the same voice-driven winter duo and type as v002."""
from sequence import *
sys.path.insert(0,str(HERE.parent/'v002'))
from render import portrait
from diagrams import box,dot,label,ln,ease,tile,fig,check,arrow
from PIL import Image,ImageDraw,ImageOps
from functools import lru_cache
import cv2
cv2.setNumThreads(1)
W,H=1080,1920
NIGHT='#080f20';WHITE='#f9fcff';SOFT='#bccce2';GREEN='#68f5cb';ORANGE='#ffab82';YELLOW='#ffe282';INK='#0b1e33'
TITLES=[
    [],['チャット','履歴の参照'],['agent','teams'],['/loop','定期実行'],['Images','2.0'],['/goal','完了条件'],['変更時に','通知'],
    ['並行実行','が標準に'],['/usage','使用量'],['dots','常時稼働'],['GPT-6','Intelligent UI'],['レビュー','規約を共有'],['Chat と','Work を統合'],[]]
SOURCE=HOME/'Source/v001/quotes/public'
def txt(im,x,y,t,size,c=WHITE,b=850,w=930,anc='c'):label(im,x,y,t,size,c,b,anc,w)
def accent(i):return [YELLOW,GREEN,ORANGE][0 if i in(0,13) else 1+rows[i]['scene']%2]
@lru_cache(4)
def bg(ac):
    y,x=np.mgrid[0:H:5,0:W:5]
    raw=np.full((len(y),x.shape[1],3),[7.,12.,27.])
    for a,b,r,c in [(60,410,690,[7,47,46] if ac==GREEN else [67,25,26] if ac==ORANGE else [16,32,53]),(1060,720,610,[32,16,57]),(540,1850,520,[12,16,33])]:
        raw+=np.exp(-((x-a)**2+(y-b)**2)/r**2)[:,:,None]*c
    im=Image.fromarray(cv2.resize(raw.astype('uint8'),(W,H)))
    for x in range(6,W,35):
        for y in range(10,1280,35):dot(im,x,y,1,'#304052')
    for j in range(3):
        ImageDraw.Draw(im).arc((-1560,80+j*85,1470,1660+j*85),248,345,fill='#304058',width=2)
    return im
def header(im,i,ac):
    for n in range(12):
        x=58+n*79
        box(im,(x,90,x+66,100),ac if n<i else '#364259',5)
    txt(im,62,164,'2026',56,WHITE,900,163,'l')
    box(im,(248,124,426,214),ac,17)
    txt(im,337,166,str(i)+' 月',52,INK,900,160)
    txt(im,936,166,sources[rows[i]['scene']]['product'],57,WHITE,860,488,'r')
def head(im,i,ac,p,level):
    r=rows[i]
    n=round(123*min(1,p))
    # Headroom and eye line match the animated 9:16 thumbnails.
    portrait(im,r['speaker'],n,level,(529,222,551,642),i in [3,6,8,11],.045+.09*ease(p))
    a,b=TITLES[i]
    txt(im,59,405,a,[0,89,100,111,87,116,95,94,104,140,97,90,90][i],ac,920,476,'l')
    txt(im,57,550,b,[0,82,103,81,125,87,109,87,87,84,63,84,74][i],WHITE,920,478,'l')
    for k in range(8):
        h=int(5+25*math.sin(math.pi*(k+1)/9)*(.5+.45*math.sin(p*17+k*1.2))*(1+level))
        box(im,(64+k*25,699-h,77+k*25,699+h),ac,6)
    txt(im,278,695,f'{i:02} / 12',36,SOFT,650,228,'l')
def duo(im,p,sex,level):
    for j,s in enumerate(['male','female']):
        portrait(im,s,round(p*123),level if sex==s else 0,(j*532,412,548,755),sex!=s,.07+.08*ease(p))
def captions(im,tx,c):
    lines=tx.split('\n')
    for j,t in enumerate(lines):
        txt(im,500,1442+(j-(len(lines)-1)/2)*86,t,59,WHITE,850,882)
    ln(im,[(70,1552),(930,1552)],'#32425c',3)
    ln(im,[(413,1552),(587,1552)],c,6)
@lru_cache(4)
def quote(i):
    if i==2:
        return fig(SOURCE/'02-teams.png').crop((620,0,1444,552)).resize((840,563),Image.Resampling.LANCZOS)
    return ImageOps.contain(fig(SOURCE/'09-dots.png'),(810,750),Image.Resampling.LANCZOS)
def quote_frame(im,i,p):
    pic=quote(i);ac=accent(i)
    txt(im,495,326,'agent teams' if i==2 else 'dots',82,ac,930,881)
    im.paste(pic,((1000-pic.width)//2,415))
    if i==2:
        h=1055
        txt(im,500,h,'共有タスクリスト',55,WHITE)
        txt(im,500,h+86,'チームメイト間の直接通信',53,YELLOW)
    else:
        txt(im,500,1238,'専用クラウドコンピューター',50,YELLOW)
def panel(im,i,p):
    ac=accent(i);t=ease(p*1.7)
    x0,y0=55,835
    d=Image.new('RGB',(891,456),INK)
    col='#93afd2'
    def a(x,y,v,size,c=WHITE,w=833,b=820):txt(d,x,y,v,size,c,b,w)
    def rail(y):ln(d,[(46,y),(842,y)],'#375067',3)
    if i==1:
        a(445,80,'回答の出典リンク',50,ac)
        for y,span in [(154,594),(202,454)]:
            box(d,(85,y,85+span,y+19),'#486681',9)
        box(d,(72,278,822,408),ac,20)
        a(446,337,'参照した会話を開く  ↗',53,INK)
        ln(d,[(119,386),(119+653*t,386)],INK,4)
    elif i==2:
        a(445,71,'Shared Task List',55,ac)
        rail(137)
        for j,v in enumerate(('実装','テスト')):
            x=208+470*j
            box(d,(x-153,190,x+153,385),WHITE,22)
            a(x,242,'Teammate '+('A' if j==0 else 'B'),34,INK)
            a(x,324,v,49,INK)
        for j in range(2):
            y=266+j*64
            pos=(p*3+.5*j)%1
            ln(d,[(361,y),(525,y)],ac,4)
            dot(d,362+162*(pos if j==0 else 1-pos),y,13,YELLOW)
    elif i==3:
        a(445,79,'/loop 5m',76,ac)
        a(445,177,'デプロイ状態を取得',47,WHITE)
        ln(d,[(148,287),(738,287)],'#56738a',8)
        ln(d,[(148,287),(148+590*t,287)],ac,8)
        for j in range(3):
            x=148+j*295;on=t>=j*.5
            dot(d,x,287,31,ac if on else '#60748d')
            if on:check(d,x,287,15,INK)
            a(x,380,f'+{5*(j+1)}分',50,WHITE)
    elif i==4:
        a(235,143,'Thinking',58,ac);a(235,226,'／ Pro',54,ac)
        a(236,348,'推論付き生成',44,WHITE)
        box(d,(468,35,820,422),WHITE,12)
        for j in range(4):
            r=round(82-18*j)
            dot(d,631+(j-1)*16,157,r,['#00394d','#2079c0','#40b5b2','#ffb578'][j] if p>.13*j else col)
        for x,y,w in [(522,289,240),(522,341,170)]:
            box(d,(x,y,x+max(12,t*w),y+21),INK,6)
    elif i==5:
        a(445,72,'/goal   全テストの通過',56,ac)
        rail(137)
        for k,name in enumerate(['API テスト','結合テスト']):
            y=218+137*k
            a(234,y,name,53,WHITE)
            ok=p>k*.42+.16
            box(d,(486,y-45,807,y+48),GREEN if ok else '#375067',16)
            a(647,y,'PASSED' if ok else '実行中',49,INK if ok else WHITE)
    elif i==6:
        a(445,72,'Scheduled tasks',60,ac)
        for j,tag in enumerate(['変更なし','変更なし','更新あり']):
            x=166+278*j;on=p>.46 and j==2
            box(d,(x-126,155,x+126,403),ac if on else '#2b4357',13)
            a(x,214,str(9+j)+'時',45,INK if on else WHITE)
            a(x,295,tag if j!=2 or on else '確認中',42,INK if on else WHITE)
            a(x,365,'通知' if on else '—',37,INK if on else col)
    elif i==7:
        for k,tag in enumerate(['メインエージェント','サブエージェント']):
            y=71+167*k
            a(445,y,tag,45,WHITE)
            box(d,(89,y+58,804,y+92),'#344960',14)
            box(d,(89,y+58,89+max(30,715*min(1,p*(1.05 if not k else 1.73))),y+92),ac if not k else YELLOW,14)
        a(445,385,'完了通知 ↑' if p>.58 else '非同期タスクを実行',43,YELLOW)
    elif i==8:
        a(445,72,'/loop 5m の集計例',54,WHITE)
        rail(137)
        a(444,249,'3,600',108,ac)
        a(445,374,'3回  ×  1,200 トークン',51,WHITE)
        ln(d,[(183,319),(183+530*t,319)],ac,5)
    elif i==9:
        a(445,69,'専用クラウド環境',58,ac)
        rail(138)
        a(445,213,'チャットを閉じた後',48,WHITE)
        box(d,(87,276,797,389),'#1a3845',44)
        for j in range(12):
            c=GREEN if j<=p*13 else '#41657c'
            box(d,(119+55*j,304,160+55*j,362),c,11)
    elif i==10:
        q=int(p>.3)+int(p>.67)
        a(445,70,'Intelligent UI',62,ac)
        a(445,162,'リクエスト  10,000件',43,WHITE)
        a(445,265,f'エラー  {10+20*q}件    {(10+20*q)/100:.1f}%',55,YELLOW)
        ln(d,[(100,365),(791,365)],'#648296',11)
        x=100+(1+q*2)*135
        ln(d,[(100,365),(x,365)],ac,11);dot(d,x,365,30,ac);dot(d,x,365,12,INK)
    elif i==11:
        a(445,72,'/code-review',58,ac)
        rail(133)
        a(445,211,'デフォルトブランチ直下',48,WHITE)
        box(d,(109,276,783,392),WHITE,19)
        a(445,331,'REVIEW.md',69,INK)
        ln(d,[(213,377),(213+t*467,377)],'#d9582b',5)
    elif i==12:
        x=int(211+73*t)
        for k,z in enumerate(['Chat','Work']):
            xx=x if k==0 else 890-x
            box(d,(xx-160,50,xx+160,180),ac,24)
            a(xx,111,z,60,INK)
        a(445,256,'同じ会話で',50,WHITE)
        a(445,357,'クラウド上の編集',64,YELLOW)
    # 891 px in the 9:16 safe area, no downscaled landscape card.
    mask=mask_panel()
    im.paste(d,(x0,y0),mask)
@lru_cache(1)
def mask_panel():
    m=Image.new('L',(891,456),0)
    ImageDraw.Draw(m).rounded_rectangle((0,0,890,455),32,fill=255)
    return m
NOTES=['','当時の Plus・Pro で履歴参照が有効な場合','リサーチプレビュー・明示的に有効化','セッション内で定期実行','ChatGPT Images 2.0・推論付き','完了条件の達成は保証されない','変更を検知した場合に通知','メインの処理中も並行して実行','実行回数と消費トークン数の例','ユーザーが許可した範囲で実行','Chat での操作例・Pro 推論は対象外','ローカルの /code-review が参照','推論レベル Medium 以上・順次提供','']
def bridge(i,k):
    ac=accent(i);im=bg(ac).copy();p=(k+.5)/8
    for j in range(3):
        r=round(338+118*p+69*j)
        for a in [0,180]:
            u=round(p*63+j*20+a)
            ImageDraw.Draw(im).arc((510-r,877-r,510+r,877+r),start=u,end=u+122,width=12-j*4,fill=[ac,'#536883','#2a3e5b'][j])
    txt(im,506,198,'2026',69,WHITE)
    txt(im,507,850+int(65*(1-ease(p*2))),f'{i:02}',338,ac,950)
    txt(im,505,1079,'月',112,WHITE)
    for j in range(12):
        x=91+73*j
        box(im,(x,1404,x+51,1428),ac if j<i else '#41536d',9)
    return im
def draw(r,k,level=0):
    i=r['idx'];s=r['scene'];ac=accent(i)
    if k<r['cut']:return bridge(i,k-r['first'])
    clock=k/FPS
    p=max(0,min(1,(k-r['cut'])/(r['last']-r['cut'])))
    tx=next((v['text'] for v in r['captions'] if v['end']>clock),r['captions'][-1]['text'])
    im=bg(ac).copy()
    if i in (0,13):
        for n in range(12):
            x=74+75*n
            box(im,(x,100,x+60,113),GREEN if n<6 else ORANGE,6)
        txt(im,505,201,'2026  /  AIの進化',64,YELLOW)
        txt(im,503,329,'ChatGPT × Claude Code',69,WHITE,940,930)
        duo(im,p,r['speaker'],level)
        box(im,(51,1119,951,1270),YELLOW,23)
        txt(im,501,1190,'会話の後、AIは？' if i==0 else '継続するタスク実行',79,INK,930,865)
        txt(im,504,1637,'1月から12月の主要アップデート' if i==0 else '出典と提供条件は概要欄へ',41,SOFT)
    else:
        header(im,i,ac)
        q=i in (2,9) and clock<r['captions'][0]['end']
        if q:quote_frame(im,i,p)
        else:
            start=r['captions'][0]['end'] if i in (2,9) else r['cut']/FPS
            u=max(0,min(1,(clock-start)/(r['last']/FPS-start)))
            head(im,i,ac,u,level)
            panel(im,i,u)
        qsrc=('Anthropic  /  Claude Code Docs' if i==2 else 'OpenAI  /  ChatGPT Learn') if q else ('Anthropic  /  v'+sources[s]['version'] if s%2 else 'OpenAI  /  ChatGPT Release Notes')
        txt(im,500,1610,NOTES[i],37,WHITE,650,881)
        when='2026.12.31 確認' if q else sources[s]['publication_date'].replace('-','.')
        txt(im,500,1688,qsrc+'    '+when,30,SOFT,600,884)
    captions(im,tx,ac)
    return im
def thumb():
    im=bg(YELLOW).copy()
    txt(im,525,205,'2026',143,YELLOW,920)
    txt(im,525,410,'ChatGPT',148,GREEN,950)
    txt(im,525,592,'Claude Code',129,ORANGE,950)
    for j,s in enumerate(['male','female']):
        portrait(im,s,52 if s=='male' else 79,0,(j*532,655,548,753),False,.12)
    box(im,(50,1309,1004,1529),YELLOW,28)
    txt(im,524,1411,'AIの進化 12選',117,INK,940,925)
    txt(im,523,1632,'1月 ▶ 12月',63,WHITE,880)
    im.save(EXP/(NAME+'-thumbnail.jpg'),quality=95,subsampling=0)
    im.resize((324,576),Image.Resampling.LANCZOS).save(FR/'thumb-small.jpg',quality=94)
def sheet():
    thumb(); frames=[]
    for r in plan(True):
        for x in [.19,.8]:
            f=draw(r,round(r['cut']+x*(r['last']-r['cut'])),.3)
            frames.append(f.resize((270,480),Image.Resampling.LANCZOS))
    frames.extend([bridge(9,k).resize((270,480)) for k in [0,2,5,7]])
    out=Image.new('RGB',(1080,480*8))
    for j,img in enumerate(frames):out.paste(img,((j%4)*270,(j//4)*480))
    out.resize((808,2873)).save(FR/'check.jpg',quality=92)
if __name__=='__main__':sheet()
