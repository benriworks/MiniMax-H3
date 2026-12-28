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
        frames=[(n,f) for n,f,*_ in ACTION]
        captions=[info[-1] for info in ACTION]
    for row,(n,f) in enumerate(frames):
        detail,old,testsz=DETAILS.get(n,('0,0,1,1','',0))
        if hands:detail='0.159,0.392,0.839,0.674'
        idx=limits(n)[0]+f-1
        x0,y0,x1,y1=map(float,detail.split(','))
        a,b=int(x0*1080)//2*2,int(y0*1920)//2*2
        sw,sh=int((x1-x0)*1080)//2*2,int((y1-y0)*1920)//2*2
        if gesture:_,_,old,(a,b,sw,sh),_=ACTION[row]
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
    notes=[title('灰の街',left,39,54),title('手の演技と衣服の動き' if gesture else '凪の手とスマホ' if hands else '科学者の表情と視線' if scientist else '凪の表情と視線',left+216,56,32,'a2c6bc'),
           title('同じ時刻・同じ画角    ／    '+('本編用のレンダー' if final else '造形確認用の試写'),width-606,60,25,'b5c1c3')]
    headings=('原作','ひとつ前の造形','手と衣装を調整した版') if gesture else ('原作','前のモデル','OpenCVで計測・再造形')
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
    if gesture:path=RECORDS/'Action_Comparison.jpg'
    if proof is not None:
        path=Path(proof)
        assert not path.resolve().is_relative_to(DST.resolve())
    path.parent.mkdir(parents=True,exist_ok=True)
    cmd=args+['-filter_complex',';'.join(filters),'-map','[out]','-frames:v','1','-threads','3','-q:v','2','-update','1','-n',str(path)]
    sp.run(cmd,check=True)
    print(path.name,width,total,path.stat().st_size)
    if gesture and proof is None:
        jput(QC/'action-guide.json',dict(image=path.name,sha256=sha(path),source=sha(MASTER),rows=[
            dict(cut=n,frame=f,old=old,now=CUTS[n].tag,crop=rect,description=heading,
                hashes=[sha(FRAMES[tag]/f'{n:02d}'/f'{f:04d}.png') for tag in (old,CUTS[n].tag)])
            for n,f,old,rect,heading in ACTION]))
if __name__=='__main__':compare('final' in sys.argv[1:],'scientist' in sys.argv[1:],'hands' in sys.argv[1:],'actions' in sys.argv[1:])
