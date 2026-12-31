"""Render the selected H3 takes, illustrations, and sourced inserts at 24 fps."""
import subprocess,sys,math,time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2
from timeline import *
from diagrams import *
import actors
cv2.setNumThreads(1)
WIDTH,HEIGHT=1920,1080
QUOTES={3:('02-teams','Anthropic','Subagents  /  Agent Teams'),8:('05-excel','OpenAI','スプレッドシート連携'),16:('09-dots','OpenAI','dot 専用のクラウドコンピューター'),20:('11-space','OpenAI','ChatGPT Space の共同編集')}
# An interrogative line is followed by the matching diagram, not its own repeated answer.
QUESTIONS={3:('agent teams','サブエージェント','通信経路の違いは？'),
    7:('セッション復帰','作業コンテキスト','要約のコマンドは？'),
    9:('/loop','/goal','実行条件の違いは？'),
    13:('メインエージェント','サブエージェント','並行実行の変更点は？'),
    16:('dots','タスクの継続実行','実行環境は？'),
    21:('コードレビュー','リポジトリ','規約の共有方法は？')}
EXAMPLE={0:'参照例',1:'パスの例',2:'実機のメニュー',3:'構成例',4:'利用例',5:'実行例',6:'レイアウト例',
          7:'要約例',8:'数式例',9:'設定例',10:'監視例',11:'会話の再開',12:'入出力例',13:'並行処理',
          14:'認証と承認',15:'集計例',16:'実行環境',17:'差分例',18:'操作例',19:'指摘例',20:'共同編集',21:'規約の例',
          22:'設定条件',23:'実行例'}
@lru_cache(4)
def back(side):
    y,x=np.mgrid[:1080:4,:1920:4]
    base=np.full((*x.shape,3),[5.,9.,21.])
    for cx,cy,col,sz in [(150,90,[9,28,40],800),(1700,60,[27,13,46],800),(860,900,[5,10,20],720)]:
        base+=np.exp(-((x-cx)**2+(y-cy)**2)/sz**2)[:,:,None]*col
    im=Image.fromarray(cv2.resize(base.astype('uint8'),(1920,1080)))
    for x in range(23,1920,40):
        for y in range(22,885,40):dot(im,x,y,1,(35,49,65))
    return im
def month_bar(im,m,accent):
    label(im,78,66,'2026',39,WHITE,900,'l')
    for j in range(12):
        x=310+j*126
        if j+1==m:
            box(im,(x-55,27,x+55,103),accent,38);label(im,x,64,str(j+1)+'月',35,INK,900)
        else:
            label(im,x,66,f'{j+1:02}',30,WHITE if j<m else '#9eafc7',700)
        if j<11:ln(im,[(x+56,66),(x+70,66)],SOFT,3)
@lru_cache(20)
def matte(w,h):
    a=np.minimum(np.arange(w),np.arange(w)[::-1])
    f=np.clip(a/(w*.052),0,1)[None,:]*np.clip(np.arange(h)[:,None]/105,0,1)
    return Image.fromarray(np.rint(255*f).astype('uint8'))
def portrait(im,sex,n,level,rect,alt=False,zoom=0):
    key=(('male-nod' if alt else 'male-question') if sex=='male' else ('female-concern' if alt else 'female-guide'))
    raw=actors.sample(key,n,level)
    x,y,w,h=rect
    # Track the dolly in the question take; landmarks are measured in 768x1344.
    mx,my,mw,slope=actors.anchors()[key][n]
    if key=='male-question':
        f=np.clip((mw-43)/25,0.,1.)
        cw=int((562+200*f)*(1-zoom));cx=384+int(26*f)
        top=int(237-125*f+zoom*270)
    else:
        cw=round((559 if sex=='male' else 580)*(1-zoom));cx=357 if key=='female-guide' else 384
        top=round((241 if sex=='male' else 237)+zoom*285)
    ch=round(cw*h/w);left=max(0,min(768-cw,cx-cw//2))
    top=min(top,1344-ch)
    assert top>=0 and left>=0
    pic=raw.crop((left,top,left+cw,top+ch))
    arr=cv2.resize(np.asarray(pic),(w,h),interpolation=cv2.INTER_LINEAR)
    # Lift the near-black studio background into the same navy range as the titles.
    pic=Image.fromarray(cv2.add(arr,(7,11,17,0)))
    im.paste(pic,(x,y),matte(w,h))
@lru_cache(24)
def boardbase(s,left):
    im=back(0).copy()
    entry=sources[s];m=s//2+1;day=int(entry['publication_date'][-2:])
    accent=CORAL if s%2 else MINT
    x=674 if left else 77
    month_bar(im,m,accent)
    label(im,x,168,entry['product'],46,accent,850,'l')
    ver='' if s%2==0 else '   v'+entry['version']
    source=('OpenAI  Release Notes' if s%2==0 else 'Anthropic  Changelog')
    label(im,x+1160,171,f'{source}    {m}/{day:02}{ver}',28,'#b9cadd',600,'r')
    label(im,x-4,260,TITLES[s],72,WHITE,860,'l',1166)
    label(im,x+1,833,NOTES[s],31,'#e2e9f2',620,'l',1175)
    return im
def subtitle(im,cue,cap):
    box(im,(0,880,1920,1080),'#090f1e',0)
    col='#8ad3ff' if cue['speaker']=='male' else '#ffbd85'
    ln(im,[(86,883),(1834,883)],'#293345',2)
    ln(im,[(86,883),(220,883)] if cue['speaker']=='male' else [(1700,883),(1834,883)],col,5)
    lines=cap['text'].split('\n')
    for j,line in enumerate(lines):
        label(im,960,968+(j-(len(lines)-1)/2)*71,line,56,WHITE,690,'c',1710)
def duet(im,s,i,n,lvl,p,sex):
    for side,person in enumerate(['male','female']):
        alt=sex!=person
        portrait(im,person,n if not alt else min(123,int(p*129)),lvl if not alt else 0,
                 (0 if not side else 1316,112,604,775),alt,zoom=.05)
    label(im,960,74,'ChatGPT   ×   Claude Code',67,WHITE,880)
    if s<0:
        label(im,960,222,'2026',150,AMBER,900)
        label(im,960,375,'エージェントの進化',64,WHITE,900)
        if i==0:
            label(im,960,523,'実行環境とタスク制御',45,LIGHT,780)
            for j in range(12):
                x=676+j*52
                h=round(12+51*ease((p-j*.029)*3.1))
                box(im,(x-13,697-h,x+13,697),MINT if j<6 else CORAL,4)
            label(im,960,790,'1月から12月の主要アップデート',34,WHITE)
        else:
            for j,(name,t) in enumerate([('ChatGPT','クラウド実行'),('Claude Code','並行処理')]):
                y=527+146*j
                box(im,(635,y-55,1285,y+58),[MINT,CORAL][j],14)
                label(im,659,y,name,40,INK,900,'l')
                label(im,1255,y,t,39,INK,780,'r')
            label(im,960,809,'公式リリースノートから24件',35,LIGHT,700)
    else:
        label(im,960,223,'2026年の主要な変化',53,AMBER,900)
        for j,(name,t,u) in enumerate([('ChatGPT','Chat と Work の統合','クラウドでの継続実行'),
                                           ('Claude Code','マルチエージェント','完了条件と実行監視')]):
            y=365+266*j
            box(im,(634,y-57,1286,y+154),INK,14,[MINT,CORAL][j])
            label(im,960,y,name,42,[MINT,CORAL][j],900)
            label(im,960,y+66,t,41,WHITE,850)
            label(im,960,y+119,u,37,LIGHT,700)
def ask(im,s,n,p,lvl,sex):
    for side,person in enumerate(['male','female']):
        portrait(im,person,n,lvl if sex==person else 0,(0 if not side else 1316,106,604,775),person!=sex,.045)
    accent=CORAL if s%2 else MINT
    month_bar(im,month(s),accent)
    label(im,960,232,sources[s]['product'],56,accent,880)
    a,b,q=QUESTIONS[s]
    for j,line in enumerate((a,b)):
        y=394+j*130
        box(im,(629,y-50,1291,y+50),INK,14,SOFT,2)
        label(im,960,y,line,47,WHITE,820,width=630)
    ln(im,[(687,650),(687+546*ease(p*1.7),650)],accent,5)
    label(im,960,752,q,49,AMBER,860,width=663)
@lru_cache(8)
def quoteim(s):
    pic,source,headline=QUOTES[s]
    f=SRC/'quotes/public'/f'{pic}.png'
    im=back(0).copy()
    month_bar(im,s//2+1,CORAL if s%2 else MINT)
    label(im,108,171,headline,55,WHITE,850,'l')
    label(im,1806,172,source+'  公式資料   /   2026.12.31 確認',31,LIGHT,630,'r')
    q=ImageOps.contain(fig(f),(1510 if s==3 else 1080,590),Image.Resampling.LANCZOS)
    if s==3:
        im.paste(q,((1920-q.width)//2,520-q.height//2))
        label(im,960,847,'Agent Teams   ／   共有タスクリストとチームメイト間の直接通信',33,CORAL)
    else:
        im.paste(q,(96+(1080-q.width)//2,530-q.height//2))
        for j,line in enumerate({8:['ChatGPT for Excel','サイドバーで指示','ワークシートを編集'],16:['dots','ブラウザーの実行状況','ユーザーへ制御を移行'],20:['ChatGPT Space','ページとスライド','アクセス権の管理']}[s]):
            label(im,1504,388+120*j,line,48 if j==0 else 46,MINT if j==0 else WHITE,840,width=658)
    return im
def get_frame(cue,frame,level=0,noquote=False):
    sec=frame/FPS
    i=cue['idx'];caps=cue['captions']
    cap=next((v for v in caps if v['end']>sec),caps[-1])
    s=cap['scene'];sex=cue['speaker'];left=sex=='male'
    first=min(c['start'] for c in caps if c['scene']==s)
    last=max(c['end'] for c in caps if c['scene']==s)
    if s==caps[0]['scene']:first=cue['first']/FPS
    if s==caps[-1]['scene']:last=cue['last']/FPS
    elapsed=max(0,sec-first)
    q=min(1,elapsed/(last-first))
    asking=(s in QUESTIONS and ((i in (3,7,13,16,21) and s==caps[-1]['scene']) or i==9))
    # Extra time is given to close-ups of diagrams. The original H3 gesture ends at rest.
    use_quote=s in QUOTES and not asking and not noquote
    hold=min(4.15,(last-first)*.49) if use_quote else 0.
    if elapsed<hold:
        im=quoteim(s).copy()
    elif s in (-1,24) or asking:
        im=back(0).copy()
        n=round(q*123)
        if asking:ask(im,s,n,q,level,sex)
        else:duet(im,s,i,n,level,q,sex)
    else:
        x=674 if left else 77
        ratio=max(0,(elapsed-hold)/(last-first-hold))
        full=s in (0,1,2,4,5,6,9,10,11,12,13,14,15,17,18,19,21,22,23) and last-first>=6.2
        stop=.52 if full else 1.
        if s==9:
            goal=next(c['start'] for c in caps if '/goal' in c['text'])
            stop=(goal-first)/(last-first)
        t=ratio
        if s==9:t=0.2 if ratio<stop else .78
        panel=draw(s,t)
        if full and ratio>=stop:
            im=back(0).copy();month_bar(im,month(s),CORAL if s%2 else MINT)
            label(im,107,174,sources[s]['product'],48,CORAL if s%2 else MINT,850,'l')
            label(im,1812,174,TITLES[s],56,WHITE,890,'r',1280)
            im.paste(panel.resize((1531,583),Image.Resampling.BICUBIC),(195,232))
            label(im,960,848,EXAMPLE[s]+'    /    '+NOTES[s],30,LIGHT,670,width=1780)
        else:
            im=boardbase(s,left).copy()
            im.paste(panel,(x,round(335+20*(1-ease(ratio*7)))))
            alt=s in (1,4,10,11,14,16,17,19,21)
            n=round(min(1,ratio/stop)*123)
            portrait(im,sex,n,level,(5 if left else 1294,120,620,764),alt,.02+.085*ease(ratio) if i%3==0 else 0)
            cx=310 if left else 1604
            box(im,(cx-125,803,cx+125,862),NIGHT,27)
            label(im,cx,833,EXAMPLE[s],27,WHITE,680)
    subtitle(im,cue,cap)
    return im

def sheet():
    plan=schedule(True)
    pics=[]
    for cue in plan:
        for c in cue['captions']:
            frame=round((c['start']+c['end'])*FPS/2)
            pics.append(get_frame(cue,frame,.45).resize((398,224),Image.Resampling.LANCZOS))
        for s in sorted(set(c['scene'] for c in cue['captions'])):
            first=min(c['start'] for c in cue['captions'] if c['scene']==s)
            last=max(c['end'] for c in cue['captions'] if c['scene']==s)
            for k in (.02,.27,.51,.8,.95):get_frame(cue,round((first+(last-first)*k)*FPS),.5)
    out=Image.new('RGB',(1600,226*math.ceil(len(pics)/4)),'#383d55')
    for k,pic in enumerate(pics):out.paste(pic,((k%4)*400,(k//4)*226))
    out.save(FR/'preview.jpg',quality=94)
    out.resize((800,out.height//2)).save(FR/'small.jpg',quality=95)
    print(len(pics),'preflight captions')

def render_take(args):
    cue,folder,codec=args
    path=folder/f"cut-{cue['idx']:02}.mp4"
    wav=read_voice(HOME/cue['voice_path'])
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-f','rawvideo','-s','1920x1080','-pix_fmt','rgb24','-r','24','-i','pipe:0',
         '-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v',codec]
    cmd+=(['-preset','p5','-tune','hq','-rc','vbr','-cq','19','-b:v','0','-maxrate','5700k','-bufsize','10M'] if codec=='h264_nvenc' else ['-crf','18','-preset','veryfast','-threads','4'])
    cmd+=['-g','48','-bf','2','-video_track_timescale','24000',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as process:
        try:
            for frame in range(cue['first'],cue['last']):
                k=round((frame/FPS-cue['start'])*SR)
                region=wav[max(0,k-300):max(0,k+1100)]
                v=float(np.mean(region**2)**.5) if len(region) else 0.
                level=0 if v<.009 else min(1,.20+v*7.0)
                im=get_frame(cue,frame,level)
                if frame==cue['last']-1 and cue['idx']==len(rows)-1:im.save((FR if folder.name=='a' else folder)/'last.jpg',quality=95)
                process.stdin.write(im.tobytes())
        finally:process.stdin.close()
        if process.wait()!=0:raise RuntimeError(path)
    return path

def render(edition='a',codec='h264_nvenc'):
    data=load(HERE/'timeline.json')
    tmp=REN/edition
    tmp.mkdir(exist_ok=False)
    start=time.monotonic()
    with ProcessPoolExecutor(max_workers=3) as executor:
        cuts=[]
        for path in executor.map(render_take,[(c,tmp,codec) for c in data['turns']]):
            print(path.name,round(time.monotonic()-start),flush=True)
            cuts.append(f"file '{path.name}'\n")
    (tmp/'list.txt').write_text(''.join(cuts),encoding='ascii')
    subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-f','concat','-safe','1','-i',str(tmp/'list.txt'),'-i',str(VOICE/'master/mix.wav'),
        '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-metadata','title=ChatGPTとClaude Codeの進化 2026年版',str(tmp/(NAME+'.mp4'))],check=True)

if __name__=='__main__':render(*sys.argv[1:])
