"""Full HD edition. All painted areas above y=868 are independent from the two subtitle rows."""
from cut import *
from render import back,portrait,quoteim,ask,month_bar,EXAMPLE
from diagrams import (label,box,ln,dot,arrow,ease,check,draw,TITLES,NOTES,
                      INK,SOFT,WHITE,MINT,CORAL,AMBER,LIGHT,NIGHT,tile)
from functools import lru_cache
from PIL import Image,ImageOps,ImageDraw
import cv2
from opening.demo import button
BLUE='#8ad3ff'
LILAC='#c5adff'
ACCENT='#20344d'
def subtitle(im,row,cap):
    box(im,(0,870,1920,1080),'#080f1d',0)
    ln(im,[(70,872),(1850,872)],'#2a394d',2)
    male=row['speaker']=='male'
    ln(im,[(70,872),(252,872)] if male else [(1668,872),(1850,872)],BLUE if male else CORAL,6)
    lines=cap['text'].split('\n')
    for j,line in enumerate(lines):
        label(im,960,970+(j-(len(lines)-1)/2)*82,line,68,WHITE,720,'c',1800)
def side(im,n,lvl,sex,big=False):
    for k,person in enumerate(['male','female']):
        w,h=(638,810) if big else (600,764)
        portrait(im,person,n,lvl if sex==person else 0,(0 if not k else 1920-w,870-h,w,h),person!=sex,.05)
def panels(im,row,cap,sec,level):
    s=cap['scene']
    caps=row['captions'];sex=row['speaker']
    male=sex=='male';m=row['month']
    left=row['first']/FPS if s==caps[0]['scene'] else min(c['start'] for c in caps if c['scene']==s)
    right=row['last']/FPS if s==caps[-1]['scene'] else max(c['end'] for c in caps if c['scene']==s)
    dt=sec-left
    p=dt/(right-left)
    if row['event']=='question' or row['key'] in ['H3','H13'] and s in (3,13):
        ask(im,s,round(p*123),p,level,sex)
        return im
    lead={3:3.28,8:3.8,20:2.84}.get(s,0)
    if dt<lead:return quoteim(s).copy()
    t=(dt-lead)/(right-left-lead)
    full=t>=.5 and right-left-lead>5.35 or s in (5,6,8,10,15,20)
    if s==9:
        start=next(c['start'] for c in caps if '/goal' in c['text'])
        full=sec>=start
    graphic=draw(s,(.8 if full else .21) if s==9 else t)
    accent=CORAL if s%2 else MINT
    month_bar(im,m,accent)
    entry=sources[s];day=int(entry['publication_date'][-2:])
    ver='   v'+entry['version'] if s%2 else ''
    credit=('Anthropic  Changelog' if s%2 else 'OpenAI  Release Notes')+f'    {m}/{day:02}'+ver
    heading={0:'メモリの参照精度を改善',2:'Deep Research',4:'File Library で再利用',
             10:'条件付きのタスク通知',14:'Work の認証後の操作',15:'/usage のループ別統計',
             17:'/diff で変更を比較',21:'REVIEW.md で規約を共有',22:'Chat と Work のタブ統合',
             23:'Remote Control の出力'}.get(s,TITLES[s])
    if full:
        # Enlarge the results and retain release/version and access qualifications.
        label(im,94,168,entry['product'],43,accent,890,'l')
        label(im,1826,169,credit,30,LIGHT,610,'r')
        label(im,960,249,heading,88,WHITE,880,width=1760)
        size=(1358,518)
        im.paste(Image.fromarray(cv2.resize(np.asarray(graphic),size,interpolation=cv2.INTER_CUBIC)),(281,304))
        label(im,960,844,NOTES[s],32,LIGHT,660,width=1770)
    else:
        x=647 if male else 76
        label(im,x,157,entry['product'],45,accent,850,'l')
        label(im,x+1190,160,credit,28,LIGHT,620,'r')
        label(im,x-4,247,heading,88,WHITE,880,'l',1210)
        im.paste(graphic,(x+10,round(322+20*(1-ease(t*6)))))
        label(im,x+590,817,NOTES[s],31,'#e2e9f2',620,width=1220)
        stop=.5 if right-left-lead>5.35 else 1
        portrait(im,sex,round(min(1,t/stop)*123),level,(0 if male else 1304,123,616,747),
                 s in (1,4,10,11,14,16,17,19,21),.025+.04*t)
        cx=305 if male else 1610
        box(im,(cx-148,778,cx+148,842),NIGHT,30)
        label(im,cx,808,EXAMPLE[s],33,WHITE,710)
    return im
@lru_cache(8)
def original(name):
    with Image.open(SRC/'quotes'/(name+'.png')) as f:
        return ImageOps.contain(f.convert('RGB'),(970,511),Image.Resampling.LANCZOS)
@lru_cache(1)
def waveform():
    with wave.open(str(AUD/'opening/intro.wav'),'rb') as f:
        x=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(160,-1,2)
    return np.power(np.max(abs(x),axis=(1,2))/32768,.58)
def press(im,key,t):
    color=CORAL if key=='duet' else MINT
    topic,credit,acct,quote={
        'sound':('Sound','OpenAI  /  Sound System Card    12.23','@OpenAIDevs    12.24',['“We’ve improved sound','generation in ChatGPT','and Codex.”']),
        'dots':('dots','OpenAI  /  ChatGPT Learn・DevDay 2026    09.29','@OpenAI    09.29',['“always-on agents”']),
        'duet':('Claude Duet','Anthropic  /  Claude Duet の紹介    10.21','@claudeai    10.21',['“a proactive agent”'])
    }[key]
    if key!='sound':month_bar(im,9 if key=='dots' else 10,color)
    else:
        label(im,85,82,'2026    /    12.23',36,LIGHT,700,'l')
        label(im,1842,82,'ChatGPT   +   Codex',40,MINT,780,'r')
    label(im,84,193,topic,92,WHITE,910,'l')
    label(im,1836,201,credit,35,LIGHT,660,'r')
    art=original(key)
    im.paste(art,(80,534-art.height//2))
    x=1110
    label(im,x,337,'X    '+acct,41,color,830,'l')
    ln(im,[(x,392),(x+700*ease(t*3),392)],color,4)
    for j,v in enumerate(quote):
        label(im,x,465+j*72,v,54 if key=='sound' else 67,WHITE,850,'l',780)
    if key=='sound':
        for i,v in enumerate(waveform()):
            a=5+v*48
            ln(im,[(x+i*4.4,693-a),(x+i*4.4,693+a)],MINT if i<t*160 else SOFT,3)
        label(im,1460,804,'生成指示の要約　鋭い点火音から低い噴射音へ',32,AMBER,740,width=798)
    else:
        lines=['会話を閉じても','タスクを継続'] if key=='dots' else ['Claude Code とは別の','独立したアプリ']
        for k,v in enumerate(lines):label(im,x,617+89*k,v,55,AMBER,860,'l')
def pointer(im,x,y,color=WHITE,r=1.):
    pts=[(x+r*a,y+r*b) for a,b in [(0,0),(17,72),(34,53),(52,83),(67,73),(47,44),(74,40)]]
    ImageDraw.Draw(im).polygon(pts,fill=color,outline=NIGHT,width=3)
def closing(im,p):
    month_bar(im,9,MINT)
    label(im,960,200,'チャットを閉じたら？',88,WHITE,870)
    k=ease((p-.39)/.22)
    w=round(630*(1-k));h=round(203*(1-k))
    if w>4 and h>4:
        box(im,(960-w,510-h,960+w,510+h),'#25394e',min(36,h))
    if p<.4:
        label(im,435,371,'ChatGPT',48,WHITE,850,'l')
        for j in [1,-1]:ln(im,[(1477,370+16*j),(1509,370-16*j)],WHITE,6)
        label(im,960,516,'出版社への請求を確認',68,WHITE,820)
        for j,v in enumerate([717,504,296]):ln(im,[(521,609+j*26),(521+v,609+j*26)],SOFT,8)
        a=ease(p*3.1)
        pointer(im,round(1060+430*a),round(560-193*a))
    if p>.56:
        label(im,960,470,'dot',110,MINT,900)
        label(im,960,610,'クラウドで処理を継続',62,WHITE,800)
    x=416+round(1090*p)
    ln(im,[(416,786),(1506,786)],SOFT,5)
    ln(im,[(416,786),(x,786)],MINT,8)
    for j in range(3):dot(im,x-j*26,786,15-j*3,MINT)
def invoice(im,p):
    month_bar(im,9,MINT)
    label(im,85,185,'dots',76,MINT,900,'l')
    label(im,1820,185,'OpenAI    /    09.29 公表のテスター事例',35,LIGHT,700,'r')
    label(im,960,304,'出版社への請求漏れを発見',88,WHITE,880)
    for j,(txt,t) in enumerate(zip(['請求漏れを検知','請求書を作成','本人が承認','請求書を送信'],[.19,.47,.64,.79])):
        a=ease((p-t)*10)
        x=302+j*438
        col=AMBER if j==2 else MINT
        y=round(534-18*a)
        if j:
            ln(im,[(x-247,531),(x-190,531)],SOFT,5)
            ln(im,[(x-247,531),(x-247+56*a,531)],col,7)
        box(im,(x-190,y-112,x+190,y+104),col if a else ACCENT,28)
        if a>.8:check(im,x,y-42,22,INK)
        else:label(im,x,y-47,f'0{j+1}',37,col,840)
        label(im,x,y+38,txt,45,INK if a else WHITE,840)
    label(im,960,732,'先回りの調査は読み取り専用',52,WHITE,790)
    label(im,960,811,'タスクの実行には、ユーザーが与えた権限・個別ルール・安全上の制約が適用される',33,LIGHT,690)
def calendar(im,p):
    month_bar(im,10,CORAL)
    label(im,87,181,'Claude Duet',72,CORAL,890,'l')
    label(im,1835,185,'Anthropic    /    10.21 公表のテスター事例',34,LIGHT,720,'r')
    label(im,960,316,'通話の直後にフライト',88,WHITE,860)
    a=ease((p-.27)*4)
    ln(im,[(170,536),(1748,536)],SOFT,6)
    for j in range(23):
        x=170+j*71
        ln(im,[(x,526),(x,544)],LIGHT,3)
    box(im,(264,443,930,592),BLUE,25)
    label(im,597,518,'通話の資料を準備',58,INK,860)
    if a>0:
        x=round(1000+(1-a)*180)
        box(im,(x,443,x+572,592),AMBER,25)
        label(im,x+286,518,'フライト予定',56,INK,850)
        ln(im,[(930,617),(930,636),(x,636),(x,617)],CORAL,7)
    if p>.60:
        y=round(734-35*ease((p-.6)*9))
        box(im,(485,y-55,1435,y+55),CORAL,55)
        label(im,960,y,'本人に日程変更を提案',61,INK,850)
    label(im,960,815,'接続先を数時間おきに確認   ／   予定された処理などは都度承認にならない場合がある',32,LIGHT,680)
def compare(im,key,p):
    final=key=='N14'
    if not final:month_bar(im,10,CORAL)
    else:label(im,960,87,'2026     /     ChatGPT    ×    Claude Code',43,LIGHT,790)
    title={'N9':'次の指示を待たずに検知','N10':'接続先と承認の範囲を確認','N14':'AIアシスタントの転機'}[key]
    label(im,960,214,title,88,WHITE,890)
    for j,(name,col) in enumerate([('dots',MINT),('Claude Duet',CORAL)]):
        cx=514+j*892
        box(im,(cx-419,333,cx+419,720),INK,36)
        label(im,cx,428,name,77,col,860)
        ln(im,[(cx-324,505),(cx-324+648*ease((p-.10*j)*4),505)],col,5)
        a,b=[('請求漏れを発見','本人の承認後に送信'),('予定の近接を検知','本人に日程変更を提案')][j]
        label(im,cx,572,a,55,WHITE,800)
        label(im,cx,657,b,48,col,780)
    label(im,960,796,'両社の公表事例に基づく考察' if key!='N10' else '実行の可否は、設定された権限と操作内容によって変わる',38,LIGHT,720)
def rollout(im,p):
    month_bar(im,12,MINT)
    label(im,960,204,'12月の提供範囲',87,WHITE,890)
    for k,(day,name,head,foot,col) in enumerate([
        ('12.10','Claude Duet','リサーチプレビュー終了','対応地域の Pro・Max・Ultra・Team',CORAL),
        ('12.14','dots','世界展開を拡大','Plus・Pro・全 Business プラン。Enterprise で既定有効',MINT)]):
        y=400+k*238
        active=not k or p>=.49
        box(im,(98,y-105,1822,y+105),INK,25,col if active else SOFT,3)
        label(im,265,y,day,66,col if active else LIGHT,850)
        label(im,464,y-37,name,58,col,850,'l')
        label(im,1001,y-37,head,54,WHITE,830,'l')
        label(im,464,y+50,foot,40,WHITE,680,'l')
    label(im,960,810,'出典   Anthropic「Claude Duet の紹介」・OpenAI「Introducing dots」  更新情報',32,LIGHT,680)
def duo(im,row,p,sec,level):
    n=round(p*123)
    key=row['key']
    if key=='N13':
        # The listener nods in the pause after the sentence. The presenter turns towards him.
        nod=round(np.interp(sec,[262.28,266.1,267.5,268.42,270],[0,25,46,76,108]))
        turn=round(np.interp(sec,[262.28,265.5,268.48,270],[0,47,71,116]))
        portrait(im,'male',nod,0,(0,60,638,810),True,.05)
        portrait(im,'female',turn,level,(1282,60,638,810),False,.05)
    else:side(im,n,level,row['speaker'],True)
    if key in ('N12','N13'):
        label(im,960,110,'2026',57,LIGHT,820)
        notice=NOTIFY<=sec<CLICK
        if sec>=CLICK:
            label(im,960,239,'承認しました',70,MINT,860)
        elif notice:
            y=round(226-22*ease(6*(sec-NOTIFY)))
            box(im,(618,y-57,1302,y+57),AMBER,24)
            label(im,960,y,'確認をお願いします',60,INK,900)
        else:
            label(im,960,226,'あのボタン、もう一度。',46,WHITE,820)
        t=max(0.,sec-CLICK+.4) if key=='N13' else 0.
        pic=button(t).resize((530,545),Image.Resampling.LANCZOS)
        im.paste(pic,(695,293))
        if key=='N13':
            a=ease((sec-262.4)/1.75)*.69+.31*ease((sec-268.48)/.8)
            pointer(im,1240-264*a,772-242*a,WHITE,1.2)
        if sec>CLICK+.1:
            return Image.blend(im,Image.new('RGB',im.size),min(1.,(sec-CLICK-.1)/.4))
    else:
        label(im,960,147,'2026',98,AMBER,910)
        label(im,960,347,'ChatGPT',91,MINT,900)
        label(im,960,468,'×',65,LIGHT,820)
        label(im,960,578,'Claude Code',86,CORAL,900)
        ln(im,[(681,697),(681+558*ease(p*3),697)],SOFT,4)
        label(im,960,763,'進化の12か月',60,WHITE,860)
    return im
def segment(row,frame,level=0):
    sec=frame/FPS
    caps=row['captions']
    cap=next((v for v in caps if v['end']>sec),caps[-1])
    p=(frame-row['first'])/(row['last']-row['first'])
    key=row['key'];im=back(0).copy()
    if key=='N0':press(im,'sound',p)
    elif key in ('N1','N2','N3','N12','N13'):im=duo(im,row,p,sec,level)
    elif key=='N4':closing(im,p)
    elif key=='N5':
        if p<.495:press(im,'dots',min(1,p*2))
        elif p<.72:
            month_bar(im,9,MINT)
            art=original('dots-learn')
            im.paste(art,(86,510-art.height//2))
            label(im,960,171,'OpenAI    /    ChatGPT Learn     “Meet dots”',50,WHITE,830)
            for j,v in enumerate(['dot ごとに','専用のクラウド','コンピューター']):
                label(im,1474,367+j*116,v,72,MINT if j else WHITE,840)
        else:im=quoteim(16).copy()
    elif key=='N6':invoice(im,p)
    elif key=='N7':
        if p<.61:press(im,'duet',p/.61)
        else:
            month_bar(im,10,CORAL)
            portrait(im,'male',round(123*(p-.61)/.39),level,(40,116,643,754),True,.05)
            label(im,1250,253,'Claude Duet',96,CORAL,910)
            for i,v in enumerate(['接続先を数時間おきに確認','対応が必要な予定を通知']):
                y=465+i*163
                box(im,(730,y-66,1780,y+66),INK,27)
                label(im,1255,y,v,61,WHITE,800)
            label(im,1250,791,'Anthropic   /   Claude Duet の紹介    10.21',32,LIGHT,650)
    elif key=='N8':calendar(im,p)
    elif key in ('N9','N10','N14'):compare(im,key,p)
    elif key=='N11':rollout(im,p)
    else:im=panels(im,row,cap,sec,level)
    if sec<row['end']+.24:subtitle(im,row,cap)
    return im
