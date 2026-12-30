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
QUOTES={3:('02-teams','Anthropic','エージェント同士の分担'),8:('05-excel','OpenAI','表計算の中で依頼'),12:('07-work','OpenAI','連携先を横断して調査'),16:('09-dots','OpenAI','専用のクラウド環境'),20:('11-space','OpenAI','共同編集の場'),23:('12-remote','Anthropic','Remote Control の更新')}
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
    ln(im,[(86,883),(220,883)],col,5)
    lines=cap['text'].split('\n')
    for j,line in enumerate(lines):
        label(im,960,968+(j-(len(lines)-1)/2)*71,line,56,WHITE,690,'c',1710)
def duet(im,i,n,lvl,p,sex):
    outro=i>24
    for side,k in enumerate(['male','female']):
        a=i in (1,26) if side==0 else i in (0,25)
        portrait(im,k,n if k==sex else min(123,int(p*136)),lvl if k==sex else 0,(0 if not side else 1316,112,604,775),a,zoom=.045)
    label(im,960,74,'ChatGPT   ×   Claude Code',67,WHITE,880)
    if not outro:
        label(im,960,217,'2026',142,AMBER,900)
        label(im,960,357,'どこまで任せる？',66,WHITE,900)
        if i==0:
            poster(im,658,469,287,304)
            box(im,(972,469,1260,773),INK,9,SOFT,3)
            label(im,1116,534,'申込サイト',39,CORAL,830)
            label(im,1116,609,'上限 30 人',42,WHITE,870)
            rightmark(im,1116,705,p*2)
        else:
            for k,(name,a) in enumerate([('ChatGPT','案内を作る'),('Claude Code','受付を試す')]):
                y=508+136*k;box(im,(632,y-50,1288,y+59),[MINT,CORAL][k],12)
                label(im,660,y+5,name,40,INK,900,'l');label(im,1255,y+5,a,41,INK,850,'r')
            label(im,960,794,'1月から12月までの主な更新',35,LIGHT,700)
    else:
        label(im,960,237,'最後に確かめるのは？' if i==25 else '定員を照合する',59,WHITE,900)
        for j,(a,b) in enumerate([('案内の定員','30人'),('申込サイトの上限','30人')]):
            y=402+154*j
            box(im,(629,y-58,1291,y+67),[MINT,CORAL][j],10)
            label(im,657,y+4,a,42,INK,790,'l')
            label(im,1255,y,'？' if i==25 else b,60,INK,900,'r')
        if i==26:
            rightmark(im,725,742,ease(p*3),GREEN);label(im,1007,741,'31人目は満席に',50,AMBER,890)
        else:label(im,960,741,'案内  ＋  受付のテスト',47,AMBER,860)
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
        label(im,960,847,'右の Agent Teams は、担当同士が連絡を取り合う',33,CORAL)
    else:
        im.paste(q,(96+(1080-q.width)//2,530-q.height//2))
        for j,line in enumerate({8:['ChatGPT for Excel','左側で依頼','右側に予算表'],16:['dots','下部に操作状況','人に切り替え可能'],20:['ChatGPT Space','一緒に編集する','メンバーを招待']}[s]):
            label(im,1504,388+120*j,line,48 if j==0 else 52,MINT if j==0 else WHITE,840)
    return im
def get_frame(cue,frame,level=0,noquote=False):
    sec=frame/FPS
    i=cue['idx'];d=cue['last']-cue['first'];pos=frame-cue['first'];p=pos/d
    caps=cue['captions']
    cap=next((v for v in caps if v['end']>sec),caps[-1])
    s=cap['scene'];sex=cue['speaker'];left=sex=='male'
    # One take per shot, ending in a neutral pose.
    n=min(123,round(p*123))
    if s in (-1,24):
        im=back(0).copy()
        duet(im,i,n,level,p,sex)
    else:
        first=max(cue['first']/FPS,min(c['start'] for c in caps if c['scene']==s))
        last=max(c['end'] for c in caps if c['scene']==s)
        q=max(0,min(1,(sec-first)/(last-first)))
        show=s in (3,8,16,20) and not noquote and q<.47 and last-first>5.5
        if show:im=quoteim(s).copy()
        else:
            im=boardbase(s,left).copy()
            x=674 if left else 77
            panel=draw(s,q)
            if s in (5,9,13,17,18,21,23) and q>.38:
                im=back(0).copy();month_bar(im,cue['month'],CORAL if s%2 else MINT)
                label(im,121,186,sources[s]['product'],49,CORAL if s%2 else MINT,850,'l')
                label(im,1799,185,TITLES[s],56,WHITE,890,'r')
                im.paste(panel.resize((1508,575),Image.Resampling.BICUBIC),(206,243))
                label(im,960,849,('試算例' if s==18 else '勉強会の例')+'    /    '+NOTES[s],30,LIGHT,670)
                subtitle(im,cue,cap)
                return im
            im.paste(panel,(x,round(335+24*(1-ease(q*8)))))
            alt=(i in [3,5,7,14,20,22,24] if left else i in [10,12,16,19])
            portrait(im,sex,n,level,(5 if left else 1294,120,620,764),alt,.035+.094*ease(q) if i%3==0 else 0)
            cx=310 if left else 1604
            box(im,(cx-123,803,cx+123,862),NIGHT,27)
            label(im,cx,833,'勉強会の例' if s!=2 else '実際のメニュー',27,WHITE,680)
    subtitle(im,cue,cap)
    return im
def sheet():
    out=Image.new('RGB',(4*460,8*263),'#383d55')
    j=0
    for cue in schedule(True):
        for s in sorted(set(c['scene'] for c in cue['captions'])):
            c=next(c for c in cue['captions'] if c['scene']==s)
            last=max(e['end'] for e in cue['captions'] if e['scene']==s)
            if s==10 and cue['idx']==12 or s==14 and cue['idx']==16:continue
            pic=get_frame(cue,round(FPS*(c['start']+.62*(last-c['start']))),.55,True)
            out.paste(pic.resize((456,257),Image.Resampling.LANCZOS),(j%4*460,j//4*263))
            j+=1
        for c in cue['captions']:get_frame(cue,round((c['start']+c['end'])*FPS/2),.4)
    print(j)
    out.save(FR/'preview.jpg',quality=94)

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
                if frame==cue['last']-1 and cue['idx']==26:im.save((FR if folder.name=='a' else folder)/'last.jpg',quality=95)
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
        '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-metadata','title=2026年のChatGPTとClaude Code',str(tmp/'AI-2026.mp4')],check=True)

if __name__=='__main__':render(*sys.argv[1:])
