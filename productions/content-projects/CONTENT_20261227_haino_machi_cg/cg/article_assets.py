"""Make three-column article figures using the measured time and fixed framing."""
import re
from reel import *
from portable_cache import checked_copy
from portrait_sheet import source
from model_book import text

ASSETS=BLOG/'assets'
QCART=QC/'article'
OLD={7:'r47f',22:'r44j'}
DRAFT='article-draft-v01.md'
TITLES=['原作','初期モデル','修正版']

def origins(n,f):
    c=CUTS[n]
    assert c.checked(True)
    return [(MASTER,'v08',c.start+f-1),(FRAMES/OLD[n]/c.code/f'{f:04d}.png',OLD[n],None),
            (c.path(f),c.tag,None)]
def face():
    data=[]
    for mode in ('wire','clay','look'):
        p=QC/'model/final34/C07'/mode/'0116.png'
        b=jget(p.with_suffix('.json'))
        assert b['tag']==CUTS[7].tag and b['sha']==sha(CUTS[7].scene) and b['image']==sha(p)
        assert b['frame']==116 and b['studio_frame']==[102,312,966,966]
        data.append((p,'turn9 / '+mode,None))
    return data
def alternate():
    return [(source(7,116,a,'release','keylight'),f'Portrait 07 / {a:+d}',None) for a in [-42,0,42]]
def describe(path):
    record=dict(name=path.name,bytes=path.stat().st_size,sha256=sha(path))
    if path.suffix in ('.png','.jpg','.mp4'):
        v=next(s for s in inspect(path)['streams'] if s.get('codec_type')=='video')
        record.update(width=v['width'],height=v['height'])
    return record
def gallery(slug,images,headings,wh,shot,frame,crop,kind):
    out=ASSETS/f'{slug}.jpg'
    w,h=wh
    pad=16
    W=w*3+4*pad
    H=h+pad+124
    params=[]
    layers=[f'color=c=0x111c20:s={W}x{H}:d=1:r=1,format=gbrp[bg0]']
    caption=[]
    parts=[]
    for i,(p,tag,t) in enumerate(images):
        spec=describe(p)
        if t is not None:assert spec['sha256']==SOURCE_SHA
        part=dict(tag=tag,**spec)
        if t is not None:
            params+=['-ss',f'{t/24:.9f}']
            part['sourceFrameZeroBased']=t
        params+=['-threads',2,'-i',p]
        x=i*(w+pad)+pad
        cut=''
        if crop:
            x0,y0,w0,h0=crop
            assert w0>=w and h0>=h and x0+w0<=spec['width'] and y0+h0<=spec['height']
            cut=f'crop={w0}:{h0}:{x0}:{y0},'
        else:
            assert w<=spec['width'] and h<=spec['height']
            assert abs(w/h-spec['width']/spec['height'])<.002
        part['cropXYWH']=crop or [0,0,spec['width'],spec['height']]
        parts.append(part)
        layers.append(f'[{i}:v]trim=end_frame=1,setpts=PTS-STARTPTS,{cut}scale={w}:{h}:flags=lanczos,setsar=1,format=gbrp[item{i}]')
        layers.append(f'[bg{i}][item{i}]overlay=x={x}:y=122:format=gbrp:shortest=1[bg{i+1}]')
        caption.append(text(headings[i],f'{x+w//2}-tw/2','(122-th)/2',66,'f4efe3' if i!=2 else 'f1c781'))
    layers.append('[bg3]'+','.join(caption)+',format=yuvj444p[out]')
    spec=dict(cut=shot,frameOneBased=frame,tc=tc(CUTS[shot].start+frame-1),type=kind,inputs=parts,
              panel=[w,h],labels=headings,layout='left to right',preparedFor='article-draft-v01.md')
    note=QCART/(slug+'.json')
    if not out.exists():
        assert not note.exists()
        ff(*params,'-filter_complex',';'.join(layers),'-map','[out]','-frames:v',1,'-threads',3,'-q:v',2,'-update',1,out)
        jput(note,dict(**spec,**describe(out)))
    item=dict(**spec,**describe(out))
    assert item==jget(note) and item['width']==W and item['height']==H
    for size in (360,700):
        dst=QCART/f'{slug}-{size}.png'
        if not dst.exists():
            ff('-i',out,'-vf',f'scale={size}:-2:flags=lanczos','-frames:v',1,'-update',1,dst)
        assert describe(dst)['width']==size
    print(out.name,W,H,out.stat().st_size)
    return item

def draft(folder):
    # Links in the repository sources list are local to Git. The portable
    # review folder includes its own succinct local image register.
    p=SRC.parent/DRAFT
    if not (folder/DRAFT).exists():checked_copy(p,folder/DRAFT)
    assert (folder/DRAFT).read_text(encoding='utf8').rstrip()==p.read_text(encoding='utf8').rstrip()
    used=re.findall(r'!\[.*?\]\(assets/(.*?)\)',p.read_text(encoding='utf8'))
    table=['# 『灰の街』記事の挿絵候補','','v01　記事草稿用。ブログへの掲載は未実施。','',
           '比較はいずれも左から原作、初期モデル、修正版。CG比較には本編の色調整前の素材を使いました。',
           '時刻は分・秒・コマの順に記し、1秒は24コマです。','',
           '| 絵 | 時刻 | 大きさ | 見るところ |','|---|---|---|---|']
    records=[]
    for fn in used:
        item=jget(QCART/(Path(fn).stem+'.json'))
        assert sha(folder/'assets'/fn)==item['sha256']
        records.append(item)
        table.append(f"| [{fn}](assets/{fn}) | {item['tc']} | {item['width']}×{item['height']} | {item['type']} |")
    still=folder/'stills/nagi-turn-2160x3840.jpg'
    big=describe(still)
    assert (big['width'],big['height'])==(2160,3840)
    assert len(used)==4 and len(set(used))==4
    table+=['','[文字なしの高解像度スチル](stills/nagi-turn-2160x3840.jpg)も同梱しています。',
            '','[原作の動画](https://youtu.be/AYTjoQCdwsw)と制作者が持つ原作の映像・人物設定を使いました。新規の外部画像引用はありません。',
            '公開用のブログへの配置、案内役バナー、公開用のアイキャッチと公開設定はこの草稿に含みません。']
    meta=dict(project='HAI-CG',version=JOB,frameRate=FPS,draft=describe(folder/DRAFT),assets=records,still=big)
    js=folder/'asset-manifest.json'
    if not js.exists():jput(js,meta)
    assert jget(js)==meta
    report=folder/'SOURCES_JA.md'
    expected='\n'.join(table)+'\n'
    if not report.exists():report.write_text(expected,encoding='utf8')
    assert report.read_text(encoding='utf8')==expected
    print('Found',len(records),'illustrations for',DRAFT)
if __name__=='__main__':
    ASSETS.mkdir(exist_ok=True,parents=True);QCART.mkdir(exist_ok=True,parents=True)
    gallery('turn-comparison',origins(7,61),TITLES,[848,902],7,61,[180,298,848,902],'振り向いたときの視線と肩')
    gallery('phone-comparison',origins(22,85),TITLES,[780,582],22,85,[148,736,780,582],'スマホと指の重なり')
    gallery('face-construction',face(),['メッシュ','陰影','質感と光'],[848,848],7,116,None,'同じ顔に対する3種類の表示')
    if 'partial' not in sys.argv[1:]:
        gallery('turn-around',alternate(),['右から','正面','左から'],[800,976],7,116,None,'人物確認用のカメラと照明で同じ瞬間を撮影')
        draft(BLOG)
