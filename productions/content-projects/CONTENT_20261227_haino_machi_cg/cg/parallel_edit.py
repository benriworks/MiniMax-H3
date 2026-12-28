"""Matched-frame comparison. Both gates are letterbox-free, full height and equal.

The panels run on the same time base, with an unmodified single copy of the
production AAC. Scene marks are generated from the same source as Blender VSE.
"""
from finish import *

W=344
ACTIVE=608
GUTTER=1920-W*2-ACTIVE*2
FONT=Path(os.environ['WINDIR'])/'Fonts'
MINCHO='yumindb.ttf'
GOTH='YuGothB.ttc'
BOLD='seguibl.ttf'
LIGHT='YuGothM.ttc'
MONO='consolab.ttf'
FONTS=[MINCHO,GOTH,BOLD,LIGHT,MONO]
GOLD='e9b478'
CYAN='81d8ce'
TEXT='f2f1ea'
DIM='9baeb0'
FAINT='536369'
CAPTIONS=[
    '屋上を跳ぶ','着地','立ち上がる','フードを外す','扉が開く','追手',
    '振り返る凪','銃口の先','隠していた荷物','足元の火花','跳躍','開く傘',
    '３日前','排水口','倒れる人々','非常階段','路地を覆う霧','逃げる人影',
    '臨時ニュース','市境の封鎖','隔離施設','届いた知らせ','捜索灯','遠くの煙',
    '現在','配管の廊下','ポンプ室','科学者','凪の瞳','スイッチ',
    '水しぶき','発砲','二人の距離','最期の言葉','凪の涙','閉まる扉']
assert len(CAPTIONS)==36 and GUTTER==16

def fontfile(file):
    p=FONT/file
    if not p.exists():raise FileNotFoundError(p.name)
    return p.as_posix().replace(':',r'\:')

def caption(t,x,y,pt,fg=TEXT,font=GOTH,timing=None,vertical='text'):
    assert not any(a in t for a in "';")
    line=f"drawtext=fontfile='{fontfile(font)}':text='{t}':fontsize={pt}:fontcolor=0x{fg}:x={x}:y={y}:y_align={vertical}:fix_bounds=0"
    if timing is not None:line+=f":enable='between(n,{timing[0]},{timing[1]})'"
    return line

def bar(x,y,w,h,c):return f'drawbox=x={x}:y={y}:w={w}:h={h}:color=0x{c}:t=fill'

def slate(left,base,duration):
    tint=GOLD if left else CYAN
    pos=44
    # Static pressure of the vignette is kept outside both moving images.
    u='X/W' if left else '(1-X/W)'
    halo=f'(0.28+0.72*{u})*exp(-pow((Y/H-0.44)/0.406,2))'
    start=[f'color=c=black:s={W}x1080:r=24:d=0.02,format=gbrp',
       f"geq=r='9+9*{halo}':g='15+18*{halo}':b='18+20*{halo}'",
       "noise=alls=3:allf=u",
       bar(pos,61,256,1,FAINT),bar(pos,60,44,3,tint),
       bar(pos,1018,256,1,FAINT),bar(pos,1017,44,3,tint)]
    if left:
        for i,j in enumerate('灰の街'):
            start.append(caption(j,pos-1+i*68,94,64,TEXT,MINCHO))
        start.extend([caption('H A I   N O   M A C H I',pos+1,179,16,DIM,BOLD),
                      caption('原作',pos-1,503,55,TEXT,GOTH),
                      caption('O R I G I N A L',pos,587,16,tint,BOLD)])
    else:
        start.extend([caption('映像比較',pos-1,106,43,TEXT,GOTH),
                      caption('S I D E   B Y   S I D E',pos+1,179,16,DIM,BOLD),
                      caption('3DCG',pos-1,503,65,TEXT,BOLD),caption('版',pos+193,514,39,TEXT,GOTH),
                      caption('A N I M A T I O N',pos,587,16,tint,BOLD)])
    start.extend([bar(pos,471,43,4,tint),bar(pos,881,256,2,'405459')])
    dyn=[]
    if left:
        start.extend([caption('C U T',pos,848,16,DIM,BOLD),
                      caption('/  36',pos+77,915,24,DIM,MONO)])
        for c in CUTS.values():
            span=c.start-base,c.stop-base-1
            if span[1]<0 or span[0]>=duration:continue
            dyn.append(caption(c.code,pos,897,53,tint,MONO,span))
            dyn.append(caption(CAPTIONS[c.n-1],pos,965,24,TEXT,GOTH,span))
    else:
        start.extend([caption('T I M E',pos,848,16,DIM,BOLD),
                      caption(r'/ 02\:59',pos+154,916,23,DIM,MONO)])
        # Hours need no field here. Show seconds and a separate smooth rail.
        mm=r'%{eif\:trunc((n+'+str(base)+r')/1440)\:d\:2}'
        ss=r'%{eif\:mod(trunc((n+'+str(base)+r')/24)\,60)\:d\:2}'
        dyn.append(caption(mm+r'\:'+ss,pos,899,50,tint,MONO))
    suffix='L' if left else 'R0'
    start+=[f'loop=loop=-1:size=1:start=0,trim=end_frame={duration},setpts=N/(24*TB)',*dyn]
    start+=['scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1']
    return ','.join(start)+'['+suffix+']'

def scheme(base=0,count=TOTAL):
    assert 0<=base and base+count<=TOTAL
    fx=[slate(True,base,count),slate(False,base,count)]
    fx+=[f'color=0x{CYAN}:s=256x4:r=24,trim=end_frame={count}[done]',
         f'color=0x32484c:s=256x4:r=24,trim=end_frame={count}[left]',
         f"[done][left]hstack=shortest=1,crop=256:4:x='256-trunc(256*(n+{base}+1)/{TOTAL})':y=0:exact=1[progress]",
         '[R0][progress]overlay=x=44:y=972:shortest=1[R]']
    for i,stream in enumerate('AB'):
        matrix='bt601' if i==0 else 'bt709'
        fx.append(f'[{i}:v]trim=end_frame={count},setpts=N/(24*TB),'
                  f'scale={ACTIVE}:1080:in_range=tv:out_range=tv:in_color_matrix={matrix}:out_color_matrix=bt709:'
                  'flags=lanczos+accurate_rnd+full_chroma_int,setsar=1,'
                  f'format=yuv420p[{stream}]')
    fx+=[f'color=c=0x071010:s={GUTTER}x1080:r=24,trim=end_frame={count}[sep]',
         '[L][A][sep][B][R]hstack=inputs=5:shortest=1,setsar=1,format=yuv420p,'
         'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[out]']
    return ';'.join(fx)

def sample(n,index,version):
    c=CUTS[n]
    if not 1<=index<=c.length:raise ValueError(index)
    base=c.start+index-1
    current=clip(c)[0]
    verified_part(c,current)
    dst=QC/f'compare-{version}'/f'{c.ident}-{index:03d}.png'
    dst.parent.mkdir(exist_ok=True,parents=True)
    ff('-ss',f'{base/24:.10f}','-i',MASTER,'-ss',f'{(index-1)/24:.10f}','-i',current,
       '-filter_complex',scheme(base,1).replace('[out]',',scale=in_color_matrix=bt709,format=rgb24[out]'),
       '-map','[out]','-frames:v','1','-threads','2','-update','1',dst)
    print('STILL',dst,flush=True)

def comparison(version=None,first=13,last=14):
    # For a proof use the same picture-only H.264 tracks as the final conform.
    # Never add an out-of-context sample of the score to a comparison proof.
    base=0
    count=TOTAL
    edition='final' if version is None else version
    directory=QC/('compare-'+edition)
    directory.mkdir(exist_ok=True,parents=True)
    if sha(MASTER)!=SOURCE_SHA or audio_sha(MASTER)!=TRACK:raise ValueError('Reference mismatch')
    if version:
        ids=range(first,last+1)
        base=CUTS[first].start
        count=CUTS[last].stop-base
        part_file=EDIT/f'pair-{edition}.ffconcat'
        selected=[clip(CUTS[k])[0] for k in ids]
        for k,p in zip(ids,selected):verified_part(CUTS[k],p)
        part_file.write_text('ffconcat version 1.0\n'+''.join("file 'parts/%s'\n"%p.name for p in selected),encoding='utf8')
        inputs=['-ss',f'{base/24:.10f}','-i',MASTER,'-f','concat','-safe','1','-i',part_file]
        audio=['-an']
        dst=directory/'layout.mp4'
    else:
        if not CG.exists() or jget(EDIT/'conform.json')['sha256']!=sha(CG):raise ValueError('Finish grade first')
        inputs=['-i',MASTER,'-i',CG]
        audio=['-map','0:a:0','-c:a','copy','-metadata:s:a:0','language=jpn']
        dst=AB
    if dst.exists():raise FileExistsError(dst)
    graph=scheme(base,count)
    script=directory/'sidebars.ffscript'
    script.write_text(graph,encoding='utf8')
    tmp=dst.with_suffix('.'+uuid.uuid4().hex[:10]+'.partial.mp4')
    marks=','.join(f'{(c.start-base)/24.:.8f}' for c in CUTS.values() if base<=c.start<base+count)
    print('Layout',edition,base,count,flush=True)
    ff(*inputs,'-/filter_complex',script,'-map','[out]',*audio,'-map_chapters','-1','-map_metadata','-1',
       '-metadata','title=灰の街｜原作と3DCG版の同時比較','-c:v','libx264','-threads','6','-preset','slow',
       '-crf','14','-profile:v','high','-level:v','4.1','-pix_fmt','yuv420p','-fps_mode','passthrough',
       '-g','120','-force_key_frames',marks,'-sc_threshold','0','-bf','3','-video_track_timescale','12288',
       *COLOUR,'-movflags','+faststart',tmp)
    info=inspect(tmp)
    v=info['streams'][0]
    assert (v['width'],v['height'],v['start_pts'],int(v['nb_frames']),v['duration_ts'],v['avg_frame_rate'])==(1920,1080,0,count,512*count,'24/1'),v
    # Some FFmpeg builds inherit the untagged opening sidebar on hstack.
    assert all(v.get(k)=='bt709' for k in ('color_space','color_transfer','color_primaries')),v
    assert v.get('color_range')=='tv' and v['pix_fmt']=='yuv420p'
    if version:assert len(info['streams'])==1
    else:
        assert info['streams'][1]['duration_ts']==8592000 and audio_sha(tmp)==TRACK
    os.replace(tmp,dst)
    jput(directory/'layout.json',dict(edition=edition,reference=SOURCE_SHA,start=base,frames=count,
         output=dst.name,sha256=sha(dst),bytes=dst.stat().st_size,fonts={fn:sha(FONT/fn) for fn in FONTS},
         left=W,right=W+GUTTER+ACTIVE,width=ACTIVE,height=1080,composition_sha=sha(script),
         matrix_left='untagged, same as original FFmpeg preview (601 limited -> 709 limited)',
         matrix_right='709 limited',audio=None if version else TRACK))
    print('Comparison',dst,dst.stat().st_size,flush=True)

if __name__=='__main__':
    if sys.argv[1]=='final':comparison()
    elif sys.argv[1]=='preview':comparison(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
    elif sys.argv[1]=='test':
        for p in sys.argv[3:]:
            n,f=map(int,p.split(':'))
            sample(n,f,sys.argv[2])
