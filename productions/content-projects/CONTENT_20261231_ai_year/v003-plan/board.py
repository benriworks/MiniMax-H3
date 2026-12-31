"""Editorial board, using only existing original media. No audio synthesis or movie production."""
import hashlib, io, json, math, os, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
MEDIA=Path('E:/CodexMedia/Projects')
YEAR=MEDIA/'AIYear2026'
SFX=MEDIA/'CodexSoundNext20261231'
DUO=ROOT/'outputs/content-projects/CONTENT_20261219_skydive_windows/_private/duo-motion-r1'
CACHE=YEAR/'Cache/v003-plan'
OUT=YEAR/'Exports/v003-plan'
FR=YEAR/'Frames/v003-plan'
SOURCE=YEAR/'Source/v003-plan'
for p in (CACHE,OUT,FR,SOURCE): p.mkdir(exist_ok=True,parents=True)
os.environ['TMP']=os.environ['TEMP']=str(CACHE)
sys.path.insert(0,str(CACHE/'rllib'))
import fitz, reportlab, fontTools
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from fontTools.ttLib import TTFont as Font
from fontTools.varLib.instancer import instantiateVariableFont
from pypdf import PdfReader
def read(p):return json.loads(p.read_bytes())
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
src={x['key']:x for x in read(HERE/'sources.json')['sources']}
old=read(HERE.parent/'sources.json')['sources']
assert len(old)==24 and all(x['publication_date'][5:7]==f'{i//2+1:02}' for i,x in enumerate(old))
used={}
def note(p):
    p=Path(p)
    for pre,base in [('repo',ROOT),('media',MEDIA)]:
        if p.is_relative_to(base):
            key=pre+'/'+p.relative_to(base).as_posix()
            used[key]={'bytes':p.stat().st_size,'sha256':hashfile(p)}
            return p
    raise ValueError(p)
font=note(ROOT/'studio/public/template-assets/NotoSansJP-Variable.ttf')
for w,n in [(500,'medium'),(800,'bold')]:
    dest=CACHE/f'noto{w}.ttf'
    if not dest.is_file():
        f=Font(font)
        instantiateVariableFont(f,{'wght':w},inplace=True,updateFontNames=True)
        f.save(dest)
    pm.registerFont(TTFont(n,str(dest)))
W,H=960,1250
pdf=OUT/'AI-2026-v003-plan.pdf'
build=CACHE/'proof.pdf'
c=canvas.Canvas(str(build),pagesize=(W,H),pageCompression=1)
c.setTitle('2026年のChatGPTとClaude Code｜映像構成案 v003')
c.setAuthor('AI Year 2026')
ink='#0B1827';bg='#F6F6F0';forest='#025D51';mint='#72F4CE';flame='#A83914';peach='#FFA582'
sun='#FFDD64';silver='#A7BCCE';white='#FFFFFF';grey='#415569';line='#A1B4BB';blue='#2353A1';darkline='#37495D'
blueGrey='#192E43'
def box(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def rule(x,y,end,col,t=1):
    box(x,y,end-x,t,col)
def text(x,y,txt,size=21,color=ink,f='medium',width=860,align='l',url=None):
    w=pm.stringWidth(txt,f,size)
    if w>width+.01:raise ValueError((txt,round(w,1),width))
    x=x-w if align=='r' else x-w/2 if align=='c' else x
    assert x>=0 and x+w<=W and y-size>0 and y+size*.23<H,(x,y,w,txt)
    c.setFont(f,size);c.setFillColor(HexColor(color));c.drawString(x,H-y,txt)
    if url:
        rule(x,y+5,x+w,color,1)
        c.linkURL(src[url]['url'] if url in src else url,(x,H-y-8,x+w,H-y+size),relative=0,thickness=0)
    return w
def b(x,y,t,size=21,col=ink,**kw):return text(x,y,t,size,col,'bold',**kw)
def image(p,x,y,w,h,center=(.5,.5)):
    raw=Image.open(note(p)).convert('RGB')
    if p.name=='064.png':
        raw=raw.crop((80,157,680,1190))
    preview=ImageOps.fit(raw,(w*2,h*2),method=Image.Resampling.LANCZOS,centering=center)
    d=io.BytesIO();preview.save(d,format='JPEG',quality=94,subsampling=0);d.seek(0)
    c.drawImage(ImageReader(d),x,H-y-h,w,h)
def head(page,name,dark=False):
    box(0,0,W,H,ink if dark else bg)
    a=mint if dark else forest
    tc=white if dark else ink
    b(51,54,'2026     /     ChatGPT  ×  Claude Code',18,a)
    b(909,54,name+'      /      0'+str(page),17,tc,align='r')
    rule(51,79,909,darkline if dark else line)
    rule(51,1190,909,darkline if dark else line)
    text(51,1225,'映像構成案   v003      /      2026.12.31',16,silver if dark else grey)
    text(909,1225,'下線は出典へのリンク     •     時刻は編集目標',16,silver if dark else grey,align='r')
def waveplot(p,x,y,w,h,color):
    with wave.open(str(note(p)),'rb') as file:
        a=np.frombuffer(file.readframes(file.getnframes()),dtype='<i2').reshape(-1,2).astype(float)
    amps=np.array([np.max(abs(g)) for g in np.array_split(a,w//4)])
    for j,t in enumerate(amps):
        v=max(1.2,.5*h*(t/max(amps))**.68)
        box(x+j*4,y+h*.5-v,2.6,2*v,color)
def seconds(v):return f'{v//60:02}:{v%60:02}'
def end():c.showPage()
def opening():
    head(1,'オープニング   00:00 – 00:27',True)
    b(48,155,'この音も、AIが作った。',54,white)
    b(906,155,'04:30',40,sun,align='r')
    text(53,201,'ChatGPTとClaude Codeの一年を、12月の効果音デモから始める。',24,silver)
    image(SFX/'Frames/v001/button/same/0020.jpg',52,232,367,288,(.5,.58))
    image(SFX/'Frames/v001/launch/0073.jpg',427,232,481,288,(.5,.53))
    for i,(nm,lab,col) in enumerate([('camera','シャッター',mint),('game','電子音',sun),('lock','金属ロック',peach),('charge','動力',peach),('launch','噴射',peach)]):
        x=[53,245,428,590,752][i]
        waveplot(SFX/f'Audio/v001/{nm}.wav',x,535,150,50,col)
        b(x+75,615,lab,18,col,align='c')
    for j,(k,v) in enumerate([('00:00','無音で赤いボタンを押す。同じ動きにシャッター音、次に電子音。'),
        ('00:03','もう一度押す。金属音、動力の上昇音、噴射音を重ね、宇宙船が発進。'),
        ('00:09','男性「今の５つの効果音、Codexに文章で指示して作ったんだ。」')]):
        b(52,675+j*42,k,21,sun)
        text(155,675+j*42,v,21,white,width=754)
    text(53,805,'指示の要約「鋭い点火音から低い噴射音へ」。実波形と公式の告知を表示。',19,silver)
    rule(52,840,907,darkline)
    image(DUO/'male-question/041.png',52,865,150,218,(.5,.40))
    image(DUO/'female-guide/064.png',206,865,150,218,(.5,.43))
    b(384,899,'00:13   /   女性',17,mint)
    text(384,939,'「今年のAIの進化には、感謝したいね。」',21,white,width=520)
    b(384,982,'00:16   /   男性',17,peach)
    text(384,1019,'「開発を支えた各社のエンジニアの皆さん、',21,white,width=520)
    text(384,1053,'　本当にありがとうございます。」',21,white)
    b(53,1121,'00:21   女性「今私たちがここにいるのも、AIのおかげかもしれないね」',22,sun,width=857)
    text(52,1165,'12/23  OpenAI 発表',17,mint,url='gpt')
    text(298,1165,'Sound System Card',17,mint,url='card')
    text(908,1165,'12/24  X   @OpenAIDevs',17,mint,url='soundX',align='r')
    end()
cuts=[27,39,58,71,83,103,115,135,148,181,218,230,252]
def month_page(half):
    head(half+2,['上半期   00:27 – 01:55','下半期   01:55 – 04:12'][half])
    b(49,154,['実行条件をどう指定する？','次の指示を待たずに動くAIへ'][half],48,ink)
    text(51,203,['2月の通信経路と5月の完了条件を拡大。ほかの月は変更点を一文で。','9月のdotsと10月のClaude Duetに計70秒を配分。具体例は次のページへ。'][half],21,grey)
    b(52,269,'開始',19,grey)
    b(187,269,'ChatGPT',26,forest,url='gpt')
    b(559,269,'Claude Code',26,flame,url='code')
    for j in range(6):
        i=j+6*half;y=290+j*140
        n,g,a,h,d,em=rows[i];hot=n!='要点'
        assert len([g,a,h,d])==4
        if hot:box(39,y,882,139,'#D7EFE6' if n!='転機' else '#FAE9BD')
        rule(39,y,921,line)
        b(52,y+54,f'{i+1:02}月',32,ink)
        text(53,y+90,seconds(cuts[i]),20,grey)
        b(53,y+120,f'{cuts[i+1]-cuts[i]}秒',16,grey)
        for k,(title,detail,col) in enumerate([(g,a,forest),(h,d,flame)]):
            idx=i*2+k; xx=187+372*k
            b(xx,y+43,title,22,col,width=355,url=old[idx]['url'])
            text(xx,y+84,detail,19,ink,width=355)
        b(188,y+121,n,17,forest if n=='重点' else flame if n=='転機' else grey)
        text(246,y+121,em,17,grey,width=661)
    rule(39,1130,921,line)
    text(51,1164,'各月の秒数には次の月への移行を含む。重点は実行方法の変化と映像で示せる差で選ぶ。',17,grey)
    end()
def turn():
    head(4,'転機   02:28 – 03:38',True)
    b(50,154,'チャットを閉じた、そのあと。',48,white)
    text(52,203,'専用の実行環境と接続先への権限が、調査・提案・承認の順序を変える。',21,silver)
    for k,(key,name,dt,q,color) in enumerate([('dots','dots','09 / 29','“always-on agents”',mint),('duet','Claude Duet','10 / 21','“a proactive agent”',peach)]):
        x=52+441*k
        rule(x,244,x+416,color,4)
        b(x,293,dt+'     /     '+src[key]['speaker'],21,color)
        b(x,358,name,46,white,url=key)
        text(x,409,q,28,color)
        text(x,447,'X   '+src[key+'X']['speaker']+'    原投稿',17,silver,url=key+'X')
        for j,(title,line1,line2) in enumerate(steps[k]):
            y=492+j*137
            box(x,y+7,6,98,color)
            b(x+24,y+29,title,22,color,width=385)
            text(x+24,y+68,line1,19,white,width=385)
            text(x+24,y+98,line2,19,white,width=385)
    rule(51,904,909,darkline)
    b(51,948,'ここがアシスタントの転機',26,sun)
    text(52,995,'男性「どちらも、人が次の指示を出す前に、必要なことを見つけている。」',21,white)
    text(52,1033,'女性「どのアプリを接続するか。どの操作で承認を求めるか。そこも重要だね。」',21,white)
    text(52,1096,'事例は両社が公表した利用例を図で再構成。チャットを閉じる動作は映像上の演出。',18,silver)
    text(52,1130,'Claude Duetは独立したアプリ。Claude Codeの10月の更新とは別枠で扱う。',18,silver)
    text(52,1164,'「転機」はこの動画の解釈。市場シェアや業界初を示す主張はしない。',18,silver)
    end()
def coda():
    head(5,'アイキャッチと結び   04:12 – 04:30')
    b(51,156,'11の月替わりを、音でつなぐ。',47)
    text(52,203,'各0.5秒、24fpsで12フレーム。月の数字は切り替え後も同じ位置に残す。',21,grey)
    for j,(num,lab,note1) in enumerate([('02','２本の信号が交差','チームメイト間の通信'),('09','点が画面の外まで進む','dotのバックグラウンド実行'),('10','１本の線が２本に分岐','Claude Duetの提案と確認')]):
        x=52+292*j
        box(x,241,272,155,ink)
        col=[mint,sun,peach][j]
        b(x+14,354,num,94,col)
        b(x+130,349,'月',29,col)
        for i in range(17):
            if j==0:ys=[278+i*5,358-i*5]
            if j==1:ys=[320+math.sin(i*.28)*18]
            if j==2:ys=[319+max(0,i-6)*3.8,319-max(0,i-6)*3.8]
            for yy in ys:box(x+174+i*5,yy,4,4,col)
        b(x,437,lab,20,ink,width=272)
        text(x,472,note1,17,grey,width=272)
    text(52,525,'他の月は、文書の移動・下線・進捗バーなど、直前の図を次の月の数字に変える。',19,grey)
    rule(52,561,907,line)
    b(52,615,'04:12',26,flame)
    b(178,615,'最初の赤いボタンに戻る',30)
    image(SFX/'Frames/v001/button/same/0016.jpg',52,647,271,205,(.5,.53))
    for j,txt in enumerate(['男性「最初は、押すたびに音が変わった。」','女性「今は私たちが押す前に、AIのほうから','　　　知らせてくれるようになったね。」','押す直前に通知音。画面に「確認をお願いします」。','二人が顔を見合わせ、承認のクリックで暗転。']):
        text(351,678+j*38,txt,20,ink if j<3 else forest,width=565)
    rule(52,893,907,line)
    b(52,942,'文字・声・出典の見せ方',26)
    for j,t in enumerate(['フルHDで見出し88px・字幕68pxを目安に、最大２行。機能名は途中で分割しない。',
        '声は音程を保ち約1.2倍。実音の比較は等速。感謝のあとに間を取り、発話中はBGMを下げる。',
        '各社の公式発表はロゴと見出しを含むヘッダーを引用し、公開日と出典を画面に残す。',
        'Xの原文は短く抜粋。実音の生成と編集を区別し、既存の音源と波形を使う。']):
        text(52,983+j*40,t,17.5,grey,width=858)
    for x,k,t in [(52,'sound','音の生成条件'),(237,'dev','OpenAI 開発者ブログ'),(486,'dots','OpenAI 公式発表'),(703,'duet','Anthropic 公式発表')]:
        text(x,1160,t,18,blue,url=k)
    end()
rows=[
('要点','メモリの参照精度','出典から過去の会話を開く','スキルのホットリロード','再起動せず変更を反映','回答から参照元へ戻る矢印を出し、更新したSKILL.mdのパスに切り替える。'),
('重点','Deep Research','対象サイトと調査計画を指定','agent teams の試験公開','チームメイトが直接通信','サブエージェントとの違いを、共有タスクリストと通信経路で示す。'),
('要点','File Library','別のチャットでファイルを再利用','/loop','プロンプトをセッション内で反復','デプロイ状況を５分ごとに確認する例を、５月と８月にも使用。'),
('要点','ChatGPT Images 2.0','推論付きの画像生成で構図を検討','/recap','直前の作業内容を要約','Thinking または Pro の条件を画面に残し、要約は完了・未完で分ける。'),
('重点','スプレッドシート連携','Excel・Google Sheetsで世界展開','/goal','完了条件を指定して処理を継続','/loop は５分間隔。/goal は全テスト成功が条件。達成は保証されない。'),
('要点','Scheduled tasks','指定した変更を検知したら通知','/rewind','/clear 前の会話を再開','会話の再開と外部システムの復元を区別。次の月へ通知の波形をつなぐ。'),
('重点','ChatGPT Work','連携先を横断し、資料を生成','サブエージェント','バックグラウンド実行が既定に','処理を継続するメインエージェントへ、完了通知が戻る瞬間を拡大。'),
('要点','Work のブラウザー','一部サイトで認証後の操作に対応','/usage','ループ別のトークン消費量を表示','本人の認証と重要操作の承認を分ける。３月の実行例から１回の消費量を算出。'),
('転機','dots','専用クラウドでタスクを継続','/diff','全画面モードで差分を並べて表示','チャットを閉じても処理は続く。請求漏れの発見から承認・送信までを追う。'),
('転機','GPT-6 と Intelligent UI','対話中にUIコンポーネントを表示','Claude Mods','You should know が見落としを指摘','別アプリのClaude Duetを追加。予定の時間が近すぎると気づく場面を描く。'),
('要点','ChatGPT Space','18歳以上のPlusに順次拡大','REVIEW.md','/code-review が規約を参照','共同編集と、デフォルトブランチのルートに置くレビュー規約を見せる。'),
('重点','Chat と Work のタブ統合','Medium以上でクラウド編集','Remote Control','実行中のコマンド出力を確認','10日、Duetが研究プレビューを終了。14日、dotsの提供範囲が世界に拡大。')]
steps=[[('01   請求漏れに気づく','あるテスターのdotが、出版社への','請求が漏れていることを発見した。'),('02   請求書を用意する','dotが請求書を作成。本人が内容を','承認したあとに、送信した。'),('03   調査と実行の権限を分ける','先回りの調査は読み取り専用。','操作の可否は権限・承認規則に従う。')],
[('01   通話とフライトの予定を照合','通話の前に資料を準備。直後に','搭乗予定があることにも気づいた。'),('02   日時の変更を提案する','日程を動かすかどうかを本人に確認。','提案が届いたところで画を止める。'),('03   重要な操作の前に確認する','接続先は数時間おきに確認。予約済みの','タスクでは毎回の承認を省く場合も。')]]
def render():
    opening();month_page(0);month_page(1);turn();coda();c.save()
    doc=PdfReader(build)
    assert len(doc.pages)==5
    text_all=''.join(p.extract_text() for p in doc.pages)
    assert '今私たちがここにいるのも、AIのおかげかもしれないね' in text_all
    href=[x.get_object()['/A']['/URI'] for p in doc.pages for x in p['/Annots']]
    assert set(href)=={s['url'] for s in list(src.values())+old}
    subprocess.run(['pdftoppm','-scale-to','1210','-png',str(build),str(FR/'board')],check=True)
    print(len(doc.pages),len(href),len(set(href)),build.stat().st_size)
    if '--publish-pdf' in sys.argv:
        with pdf.open('xb') as f:f.write(build.read_bytes())
        manifest={'inputs':used,'sha256':hashfile(pdf),'bytes':pdf.stat().st_size,'pages':len(doc.pages),'links':len(href),'reportlab':reportlab.Version,'fontTools':fontTools.__version__}
        (SOURCE/'check.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf8')
    with (CACHE/'months.md').open('w',encoding='utf8') as f:
        for i,(n,g,a,h,d,em) in enumerate(rows):
            f.write(f'| {seconds(cuts[i])} | {i+1}月・{n} | [{g}]({old[i*2]["url"]})　{a} | [{h}]({old[i*2+1]["url"]})　{d} | {em} |\n')
if __name__=='__main__':render()
