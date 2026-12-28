"""Compare a time-locked crop of the source, earlier model and newly modelled actor."""
from reel import *
from pathlib import Path
import subprocess as sp
DETAILS={
 7:('0.204,0.148,0.949,0.605','r47f',876),
 22:('0.23,0.174,0.755,0.443','r44j',967),
 35:('0.1,0.131,0.985,0.56','r42i',849),
 28:('0.144,0.066,0.843,0.54','r37f','dr10'),
 30:('0.375,0.245,0.886,0.566','r39e','dr09'),
 34:('0.056,0.142,0.51,0.433','r41g','dr09')
}
JFONT="fontfile='C\\:/Windows/Fonts/YuGothB.ttc'"
def title(h,x,y,pt,tint='e5eeed'):
    return f"drawtext={JFONT}:text='{h}':fontsize={pt}:fontcolor=0x{tint}:x={x}:y={y}"
# Earlier takes from the same reconstruction. The comparison uses the
# same frame, cropping rectangle and scale for all three columns.
ACTION=[
 (4,16,'grip14',(184,1320,794,564),'膝に手をつく　　指と袖口'),
 (25,1,'sideJ',(258,812,528,354),'留め具を外す　　手袋と金具'),
 (25,76,'sideJ',(140,760,802,672),'柵をくぐる　　上着の裾と膝'),
 (30,28,'oil12',(0,1060,536,532),'スイッチに手を伸ばす　　親指のつけ根'),
 (32,48,'stand24',(0,348,856,628),'狙いを定める　　指と手首')
]
ROOFTOP=[
 (1,88,'r45e',(394,678,582,492),'屋上の縁を越える　　フードと靴'),
 (2,55,'fold8',(0,1060,550,574),'着地と手首　　手袋と袖の折り返し'),
 (3,64,'rise8',(0,1240,1080,680),'体を起こす　　袖のたわみと床'),
 (10,35,'view5',(352,646,398,346),'風を受けて走る　　前髪と後ろ髪'),
 (10,78,'view5',(296,644,624,572),'踏み出す　　肩の荷物と親指')
]
OPTICS=[
 (28,1,'lens14',(254,384,546,590),'地図の反射と口元'),
 (28,44,'lens14',(220,456,620,556),'顔を伏せる　　光の幅と視線'),
 (28,69,'lens14',(306,510,606,560),'操作盤を見下ろす　　レンズの曲面'),
 (28,102,'lens14',(342,478,618,560),'光を遮る手袋　　影と反射'),
 (28,118,'lens14',(266,364,616,574),'顔を上げる　　笑みと額のしわ')
]
GLANCE=[
 (6,57,'r50b',(184,564,360,344),'ドアの灯り　　手前の追手の視線'),
 (6,85,'r50b',(586,588,338,344),'奥の追手　　夕日とレンズ'),
 (24,14,'sideI',(530,378,548,586),'横顔と襟足　　首からフードまで'),
 (24,53,'mist04',(492,1070,312,354),'指を握る　　袖口から見える手'),
 (24,62,'sideI',(492,608,588,648),'振り向く　　肩と袖の付け根'),
 (24,112,'sideI',(562,266,518,528),'風が吹く　　髪とフード'),
 (26,1,'drain7',(512,1204,448,444),'通路に倒れた警備兵　　目元・耳・あごひも')
]
BOARDS={
 'glance':(GLANCE,'Glance_Comparison.jpg','glance-guide.json','追手と凪　目元、衣服、風の中の横顔','造形と動きを調整した版'),
 'actions':(ACTION,'Action_Comparison.jpg','action-guide.json','手の演技と衣服の動き','手と衣装を調整した版'),
 'rooftop':(ROOFTOP,'Rooftop_Comparison.jpg','roof-guide.json','屋上の動きと風','衣装と動きを調整した版'),
 'optics':(OPTICS,'Visor_Comparison.jpg','visor-guide.json','科学者の目元と笑み','反射と口元を調整した版')
}
def compare(final=False,scientist=False,hands=False,gesture=False,proof=None):
    args=['ffmpeg','-nostdin','-v','error','-filter_complex_threads','2']
    bands=[];filters=[]
    total=189
    left=62;w=548;space=12
    cols=[left+i*(w+space) for i in range(3)]
    width=left*2+w*3+space*2
    frames=((28,1),(30,119),(34,5)) if scientist else ((7,61),(22,73),(35,74))
    captions=('操作盤を見つめる','スイッチを掲げる','最期の言葉') if scientist else ('振り向く','知らせを受ける','涙をこらえる')
    if hands:
        frames=((22,1),(22,85),(22,120))
        captions=('通知を読む','涙がこぼれる','スマホを下ろす')
    if gesture:
        assert final and not scientist and not hands
        choices,board,log,legend,heading=BOARDS['actions' if gesture is True else gesture]
        frames=[(n,f) for n,f,*_ in choices]
        captions=[info[-1] for info in choices]
    for row,(n,f) in enumerate(frames):
        detail,old,testsz=DETAILS.get(n,('0,0,1,1','',0))
        if hands:detail='0.159,0.392,0.839,0.674'
        idx=limits(n)[0]+f-1
        x0,y0,x1,y1=map(float,detail.split(','))
        a,b=int(x0*1080)//2*2,int(y0*1920)//2*2
        sw,sh=int((x1-x0)*1080)//2*2,int((y1-y0)*1920)//2*2
        if gesture:_,_,old,(a,b,sw,sh),_=choices[row]
        h=int(w*sh/sw/2)*2
        total+=h+58
        base=FRAMES/old/f'{n:02d}'/f'{f:04d}.png'
        crop=f'crop={sw}:{sh}:{a}:{b},'
        preview=testsz if scientist else 'vfx07_detail_'+detail
        if hands:preview='stay6_detail_'+detail
        sample=FRAMES/CUTS[n].tag/f'{n:02d}'/f'{f:04d}.png' if final else DAILY/preview/f'{n:02d}'/f'{f:04d}.png'
        if proof is not None and not sample.is_file():sample=base
        assert all(f.is_file() for f in (base,sample)),(base,sample)
        for col,p in enumerate((MASTER,base,sample)):
            args+=['-threads','2']
            if col==0:args+=['-ss',f'{idx/24:.9f}']
            args+=['-i',str(p)]
            pre=crop if (final or col<2) else ''
            if not final and col==2 and scientist:
                pre=f'crop=round(iw*{sw/1080}):round(ih*{sh/1920}):round(iw*{a/1080}):round(ih*{b/1920}),'
            filters.append(f'[{3*row+col}:v]trim=end_frame=1,setpts=PTS-STARTPTS,{pre}scale={w}:{h}:flags=lanczos,setsar=1,format=gbrp[t{row}{col}]')
        bands.append((n,idx,h))
    total+=48
    filters+= [f'color=0x101719:s={width}x{total}:r=1:d=1,format=gbrp[B0]']
    cur='B0'
    y=189
    notes=[title('灰の街',left,39,54),title(legend if gesture else '凪の手とスマホ' if hands else '科学者の表情と視線' if scientist else '凪の表情と視線',left+216,56,32,'a2c6bc'),
           title('同じ時刻・同じ画角    ／    '+('本編用のレンダー' if final else '造形確認用の試写'),width-606,60,25,'b5c1c3')]
    headings=('原作','調整前の造形' if gesture=='glance' else 'ひとつ前の造形',heading) if gesture else ('原作','前のモデル','OpenCVで計測・再造形')
    for i,label in enumerate(headings):
        notes.append(title(label,cols[i],130,32,'fcce8b' if i==2 else 'f2f6f7'))
    for row,(n,idx,h) in enumerate(bands):
        y+=48
        clock=f'{idx//1440:02d}分{idx//24%60:02d}秒'
        if gesture:clock+=f' {idx%24:02d}コマ　／　{n:02d}　'
        notes.append(title(clock+'  '+captions[row],left,y-37,24,'abc4c8'))
        for col in range(3):
            new=f'Y{row}{col}'
            filters.append(f'[{cur}][t{row}{col}]overlay=x={cols[col]}:y={y}:format=gbrp:shortest=1[{new}]')
            cur=new
        y+=h+10
    filters.append(f'[{cur}]'+','.join(notes)+',format=yuvj444p[out]')
    path=RECORDS/('Nagi_Model_Comparison.jpg' if final else 'Nagi_Model_Study_07.jpg')
    if scientist:path=RECORDS/('Scientist_Model_Comparison.jpg' if final else 'Scientist_Model_Study_10.jpg')
    if final and scientist and CUTS[34].tag!='carve5':path=RECORDS/'Scientist_Expression_Comparison.jpg'
    if hands:path=RECORDS/('Nagi_Hands_Comparison.jpg' if final else 'Nagi_Hands_Study_06.jpg')
    if final and not hands and not scientist and CUTS[35].tag!='still7':path=RECORDS/'Nagi_Expression_Comparison.jpg'
    if final and scientist and CUTS[28].tag not in ['lens14','chemG','dr10']:
        path=RECORDS/'Scientist_Current_Comparison.jpg'
    if gesture:path=RECORDS/board
    if proof is not None:
        path=Path(proof)
        assert not path.resolve().is_relative_to(DST.resolve())
    path.parent.mkdir(parents=True,exist_ok=True)
    cmd=args+['-filter_complex',';'.join(filters),'-map','[out]','-frames:v','1','-threads','3','-q:v','2','-update','1','-n',str(path)]
    if gesture and proof is None and path.exists():
        # A board can already exist after a previous capture. Only sign
        # the existing file if the new render agrees, byte for byte.
        import time
        check=QC/(path.stem+'-check-'+str(time.time_ns())+'.jpg')
        sp.run([*cmd[:-1],str(check)],check=True)
        if sha(path)!=sha(check):raise ValueError('Board contents changed. Select a fresh edition.')
    else:sp.run(cmd,check=True)
    print(path.name,width,total,path.stat().st_size)
    if gesture and proof is None:
        jput(QC/log,dict(image=path.name,sha256=sha(path),source=sha(MASTER),rows=[
            dict(cut=n,frame=f,old=old,now=CUTS[n].tag,crop=rect,description=heading,
                hashes=[sha(FRAMES/tag/f'{n:02d}'/f'{f:04d}.png') for tag in (old,CUTS[n].tag)])
            for n,f,old,rect,heading in choices]))
if __name__=='__main__':
    mode=[k for k in BOARDS if k in sys.argv[1:]]
    assert len(mode)<2
    compare('final' in sys.argv[1:],'scientist' in sys.argv[1:],'hands' in sys.argv[1:],mode[0] if mode else False)
