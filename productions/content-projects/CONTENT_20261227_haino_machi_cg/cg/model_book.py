"""Compose the topology and clay passes with the matching lit or graded performance."""
from finish import clip,verified_part
from reel import *

def text(s,x,y,h,c='f2f0ed',font='YuGothB.ttc'):
    return f"drawtext=fontfile='C\\:/Windows/Fonts/{font}':fontsize={h}:fontcolor=0x{c}:text='{s}':x={x}:y={y}"

def rule(x,y,w,h,c):
    return f'drawbox=x={x}:y={y}:w={w}:h={h}:t=fill:color=0x{c}'

def design(label,shots,study=False):
    if not shots or any(i not in [7,34] for i in shots):raise ValueError(shots)
    w=720
    left=56
    G=16
    W=w*3+left*2+G*2
    H=246+(w+112)*len(shots)+126
    names={7:'灰原 凪',34:'科学者'}
    notes={7:'屋上で振り向く',34:'最期の言葉'}
    x=[left+i*(w+G) for i in range(3)]
    ink='e9efeb';steel='9ab9ba';umber='ebc388'
    info=[text('灰の街',left-3,36,84,ink,'yumin.ttf'),rule(left+285,51,2,71,'688081'),
        text('人物造形',left+330,56,49,ink),text('BLENDER     /     CHARACTER STUDY', 'w-tw-56',64,32,steel,'arialbd.ttf'),
        rule(left,154,W-2*left,2,'385053')]
    inputs=[];filt=[];items=[]
    for j,heading in enumerate(('顔のメッシュ','形と陰影','質感と照明' if study else '本編の表情')):
        info+= [text(f'0{j+1}',x[j],192,35,umber,'arialbd.ttf'),text(heading,x[j]+66,185,36,ink)]
    filt.append(f'color=0x0a161a:s={W}x{H}:r=1:d=1,format=gbrp[canvas]')
    cur='canvas'
    for row,n in enumerate(shots):
        c=CUTS[n]
        stamp=c.ident
        f=116 if n==7 else 45
        base=QC/'model'/label/f'C{c.code}'
        turn=base/'wire'/f'{f:04d}.png'
        mold=base/'clay'/f'{f:04d}.png'
        a,b=[jget(z.with_suffix('.json')) for z in (turn,mold)]
        for key in ['shot','frame','mesh','vertices','edges','faces','keys','tag','sha','studio_frame']:
            assert a[key]==b[key]
        assert a['tag']==c.tag and a['sha']==sha(c.scene)
        assert a['image']==sha(turn) and b['image']==sha(mold)
        assert a['frame']==f and a['shot']==n
        if study:
            neg=base/'look'/f'{f:04d}.png'
            light=jget(neg.with_suffix('.json'))
            for key in ['shot','frame','mesh','vertices','edges','faces','keys','tag','sha','studio_frame']:
                assert light[key]==a[key]
            assert light['kind']=='look' and light['image']==sha(neg)
        else:
            neg=clip(c)[0]
            verified_part(c,neg)
            assert jget(neg.with_suffix('.json'))['sha256']==sha(neg)
        xy=a['studio_frame']
        y=246+(w+112)*row
        sec=(c.start+f-1)//24
        info+=[text(names[n],left,y+26,40),text(notes[n],left+214,y+35,30,steel),
               text(f'{sec//60} 分 {sec%60:02d} 秒 {((c.start+f-1)%24):02d} コマ','w-tw-56',y+34,29,steel),
               rule(left,y+79,5,w,umber)]
        for col,path in enumerate((turn,mold,neg)):
            i=3*row+col
            inputs+=['-threads','2']
            pre=''
            if col==2 and not study:
                inputs+=['-ss',f'{(f-1)/FPS:.9f}']
                u,v,p,q=xy
                pre=f'format=yuv444p,crop={p}:{q}:{u}:{v}:exact=1,'
            inputs+=['-i',path]
            filt.append(f'[{i}:v]trim=end_frame=1,setpts=PTS-STARTPTS,{pre}scale={w}:{w}:flags=lanczos,setsar=1,format=gbrp[item{i}]')
            filt.append(f'[{cur}][item{i}]overlay={x[col]}:{y+79}:format=gbrp:shortest=1[page{i}]')
            cur=f'page{i}'
        items.append(dict(shot=stamp,frame=f,masterFrame=c.start+f-1,clay=b['image'],wire=a['image'],negative=sha(neg),
                          scene=a['sha'],bounds=xy,faces=a['faces'],vertices=a['vertices']))
    assert all((item['vertices'],item['faces'])==(2606,4228) for item in items)
    info.extend([rule(left,H-122,W-2*left,2,'385053'),
        text('顔の基本形は 2,606 頂点、4,228 面。髪・眼球・口内は別の形状です。',left,H-87,32,'bdcfca'),
        text('OpenCV   /   Blender 5.1.2   /   Cycles','w-tw-56',H-81,28,umber,'arial.ttf')])
    filt.append(f'[{cur}]'+','.join(info)+',format=yuvj444p[out]')
    prefix='HainoMachi_Modeling' if len(shots)>1 else 'Modeling_'+CUTS[shots[0]].code
    outdir=RECORDS
    out=outdir/(prefix+('_Study.jpg' if study else '.jpg'))
    outdir.mkdir(parents=True,exist_ok=True)
    if out.exists():raise FileExistsError(out)
    ff(*inputs,'-filter_complex',';'.join(filt),'-map','[out]','-frames:v',1,'-q:v',2,'-threads',2,'-update',1,out)
    meta=inspect(out)['streams'][0]
    assert meta['width']==W and meta['height']==H
    jput(QC/'model'/label/(out.stem+'.json'),dict(label=label,source='Cycles' if study else 'graded',image=out.name,sha256=sha(out),items=items,width=W,height=H))
    print(out.name,W,H,out.stat().st_size)

if __name__=='__main__':
    args=sys.argv[1:]
    design(args[0],[int(f) for f in args[1].split(',')],'--study' in args)
