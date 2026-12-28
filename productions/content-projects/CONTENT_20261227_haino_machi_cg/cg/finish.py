"""Conform at 24 fps, grade each shot, reproduce the source's five original graphics.
The encoded picture-only cuts are also the independent editing assets for Blender VSE.
"""
from reel import *
import argparse,uuid,shutil

# Output values for input density steps 0,16,48,96,156,211,255. RGB trims are
# strongest in the middle of the range. Do not normalise each frame or pump the fog.
TONE={
 1:((0,8,36,85,140,196,248),(-3,0,2),1.06,.046),
 2:((0,10,41,91,145,197,246),(0,-1,8),1.016,.052),
 3:((0,10,41,91,145,197,246),(0,-1,8),1.016,.052),
 4:((0,12,45,96,157,213,253),(-1,0,1),1.012,.049),
 5:((0,9,40,100,156,209,250),(4,1,-1),.97,.083),
 6:((0,9,41,93,148,203,244),(-5,0,3),1.03,.066),
 7:((0,10,42,88,154,210,249),(-3,0,3),1.02,.041),
 8:((0,8,37,98,169,223,252),(-3,0,2),1.06,.041),
 9:((0,8,44,106,161,212,250),(-5,2,2),1.02,.038),
 10:((0,8,39,102,156,206,251),(-3,1,1),1.02,.069),
 11:((0,12,43,96,156,214,252),(-3,1,1),.986,.059),
 12:((0,12,36,88,153,208,251),(-4,1,3),.94,.043),
 13:((0,9,36,81,141,202,253),(-2,0,3),.92,.033),
 14:((0,9,34,76,143,209,251),(-5,0,2),.92,.042),
 15:((0,7,39,88,149,211,251),(-5,0,4),.897,.047),
 16:((0,9,39,86,156,221,252),(-3,1,3),.885,.073),
 17:((0,9,33,91,181,232,252),(1,0,1),.863,.045),
 18:((1,17,50,93,156,217,252),(-3,0,2),.974,.041),
 19:((0,17,49,96,166,218,250),(-1,1,1),.973,.032),
 20:((0,8,34,84,152,219,253),(0,0,-1),.946,.052),
 21:((0,13,42,90,158,213,253),(-1,1,3),.97,.123),
 22:((0,12,44,100,166,211,249),(-2,1,2),.96,.023),
 23:((0,10,43,90,160,226,255),(-2,0,1),.96,.179),
 24:((0,11,44,96,160,215,249),(-1,0,2),.96,.043),
 25:((0,8,46,99,175,225,253),(0,1,-1),.854,.059),
 26:((0,10,40,88,154,210,253),(-2,0,1),.94,.144),
 27:((0,18,55,101,161,211,252),(-2,1,3),.97,.062),
 28:((0,9,33,79,145,211,251),(-4,0,3),.94,.056),
 29:((0,16,55,105,163,214,249),(3,1,0),.976,.061),
 30:((0,16,54,101,158,210,253),(-4,1,4),.98,.047),
 31:((0,9,36,85,156,221,252),(-4,1,2),1,.057),
 32:((0,11,38,90,165,219,253),(-4,0,3),1.01,.068),
 33:((0,12,43,89,147,201,252),(-4,1,2),.98,.037),
 34:((0,14,54,109,168,213,251),(-5,1,6),1.02,.041),
 35:((0,9,44,92,156,209,250),(2,-1,0),.934,.038),
 36:((2,21,57,101,163,217,254),(-3,0,6),.962,.148)}
assert TONE.keys()==CUTS.keys()
def channels(y,trim):
    def curve(offset):
        v=[min(255,max(0,z+o*offset)) for z,o in zip(y,[0,.26,.71,1,1,.5,0])]
        assert all(m<h for m,h in zip(v,v[1:]))
        return ' '.join(f'{p/255:.6f}/{q/255:.6f}' for p,q in zip([0,16,48,96,156,211,255],v))
    return ':'.join(ch+"='"+curve(d)+"'" for ch,d in zip('rgb',trim))

def grade(n,tag=None):
    y,trim,sat,bloom=TONE[n]
    if n==6 and tag=='amber06':bloom=.132
    rgb=channels(y,trim)
    # Work on full-range RGB before the HD matrix conversion. Soft halation is restricted
    # to light sources and highlights. News text and time cards are layered afterwards.
    head=f"format=gbrp,curves=interp=pchip:{rgb},format=gbrp,split[plate][pick]"
    knee="clip((val-149)*2.34,0,255)"
    glow=f"[pick]lutrgb=r='{knee}':g='{knee}':b='{knee}',gblur=sigma=18:steps=2,format=gbrp[halo]"
    screen=f"[plate][halo]blend=all_mode=screen:all_opacity={bloom:.3f}:shortest=1,format=gbrp"
    if n==6 and tag=='amber06':
        # Broad fixed fill on the actors and a softer transition into the
        # foreground concrete. Never key brightness on an opening eyelid.
        dusk=channels((0,9,37,78,136,201,245),(-4,0,4))
        fill=channels((7,23,58,108,157,212,249),(-9,1,7))
        key=("clip(Y/137,0,1)*(0.37+0.63*exp(-pow((Y-196)/46,2))"
             "+0.63*clip((Y-313)/77,0,1))")
        expr=f"255*clip(({key}),0,1)"
        region=(f"nullsrc=size=270x480:rate=24:duration=0.04,format=gbrp,"
                f"geq=r='{expr}':g='{expr}':b='{expr}',loop=loop=119:size=1:start=0,"
                "setpts=N/24/TB,scale=1080:1920:flags=bilinear,format=gbrp[graduated]")
        base="format=gbrp,split[skybase][facebase]"
        window="[sky][fill][graduated]maskedmerge,format=gbrp,split[plate][pick]"
        return [base,f"[skybase]curves=interp=pchip:{dusk},format=gbrp[sky]",
                f"[facebase]curves=interp=pchip:{fill},format=gbrp[fill]",
                region,window,glow,screen],.993
    if n==36:
        # Broad scattered light. Keep it independent of the key on the shoes.
        # Narrow cyan bloom remains in the final slit after the courtyard is concealed.
        head=head.replace('split[plate][pick]','split=3[plate][pick][sun]')
        bright="clip((val-191)*4.5,0,255)"
        broad=(f"[sun]scale=540:960:flags=area,format=gbrp,lutrgb=r='{bright}':g='{bright}':b='{bright}',"
               "colorchannelmixer=rr=.98:gg=0:gr=.805:bb=0:br=.522,gblur=sigma=33:steps=3,"
               "scale=1080:1920:flags=bilinear,format=gbrp[scatter]")
        scatter="[local][scatter]blend=all_mode=screen:all_opacity=.179:shortest=1,format=gbrp"
        glow=glow.replace("sigma=18:steps=2,format", "sigma=20:steps=3,colorchannelmixer=rr=.73:gg=.947:bb=1.32,format")
        return [head,glow,screen+'[local]',broad,scatter],sat
    if n==21:
        # Bloom of the floodlights is applied to linear-time moving images upstream
        # of the news captions. The buses and faces are below the second knee.
        head=head.replace('split[plate][pick]','split=3[plate][pick][flood]')
        warm=("clip((val-218)*8,0,255)")
        fall=(f"[flood]scale=540:960:flags=area,format=gbrp,lutrgb=r='{warm}':g='{warm}':b='{warm}',"
              "colorchannelmixer=rr=1:gg=0:gr=.805:bb=0:br=.356,split[short][long]")
        core="[short]gblur=sigma=8:steps=3[glint]"
        spill="[long]gblur=sigma=26:steps=3[spread]"
        combine=("[glint][spread]blend=all_expr='min(255,A*0.891+B*1.52)':shortest=1,"
                 "scale=1080:1920:flags=bilinear,format=gbrp[flare]")
        overlay="[soft][flare]blend=all_mode=screen:all_opacity=.872:shortest=1,format=gbrp"
        return [head,glow,screen+'[soft]',fall,core,spill,combine,overlay],sat
    return [head,glow,screen],sat
def overlay_inputs(n):
    events=[]
    if n-1 in BANDS:
        # Original v08 uses inclusive news intervals. The outgoing caption is still
        # present on exactly the first frame following each interval, also at 105 s.
        events.append((n-1,'tail'))
    if n in BANDS:events.append((n,'news'))
    if n in AT:events.append((n,'title'))
    return events
def graph(n,sample=None,tag=None):
    pre,saturation=grade(n,tag or CUTS[n].tag)
    events=overlay_inputs(n)
    filters=[]
    start='[0:v]setpts=PTS-STARTPTS,setsar=1,'
    if sample:start+='scale=1080:1920:flags=lanczos,setsar=1,'
    filters.extend([start+pre[0],*pre[1:-1],pre[-1]+'[rgb]'])
    prev='rgb'
    if n in BANDS:
        top,height=BANDS[n]
        rear='1080:936:0:524' if n==19 else f'1080:{height}:0:{top}'
        filters+=['[rgb]split[rear][sharp]',
            f'[rear]crop={rear},scale=-2:1920:flags=bicubic,crop=1080:1920,setsar=1,gblur=sigma={51 if n==19 else 21}:steps=3[wash]',
            f'[sharp]crop=1080:{height}:0:{top}[mid]',
            f'[wash][mid]overlay=0:{top}:format=gbrp:shortest=1[news]']
        prev='news'
    inputs=[]
    for index,(key,kind) in enumerate(events,1):
        inputs+=['-loop','1','-framerate','25','-t','2.6' if kind=='title' else '5','-i',GFX[key]]
        mod='';enable=''
        if kind=='title':
            a=AT[n][1]-CUTS[n].start/FPS
            mod=f',fade=t=in:st=0:d=0.4:alpha=1,fade=t=out:st=2.1:d=0.5:alpha=1,setpts=PTS-STARTPTS+{a:.3f}/TB' if sample is None else ''
        if kind=='tail':
            enable=":enable='eq(n,0)'" if sample is None else f":enable='{int(sample==1)}'"
        filters+= [f'[{index}:v]format=rgba{mod},format=gbrap[layer{index}]',
                  f'[{prev}][layer{index}]overlay=0:0:format=gbrp:alpha=straight:eof_action=pass{enable}[mark{index}]']
        prev=f'mark{index}'
    # Unsharp and grain on Y only. Limit grain to one or two code values.
    filters+=[f'[{prev}]scale=1080:1920:in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv444p,'
              f'eq=saturation={saturation:.3f},unsharp=5:5:0.29:3:3:0,noise=c0_seed={12024+n}:c0s=3:c0f=t+u,'
              'format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[out]']
    return inputs,';'.join(filters)
COLOUR=['-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv']
BASE=['-map','[out]','-an','-c:v','libx264','-threads','5','-preset','slow',
      '-crf','14','-profile:v','high','-level:v','4.1','-pix_fmt','yuv420p','-g','120','-sc_threshold','0',
      '-bf','3','-r','24','-video_track_timescale','12288',*COLOUR,'-movflags','+faststart']
def clip(c):
    if not c.checked(True):raise ValueError('Incomplete source '+c.ident)
    extra,filters=graph(c.n,tag=c.tag)
    ingredients=dict(cut=c.n,revision=c.tag,frames=c.length,scene_sha=sha(c.scene),filter=filters,encoding=BASE,
        overlays=[(i,name,sha(GFX[i])) for i,name in overlay_inputs(c.n)])
    key=hashlib.sha256(json.dumps(ingredients).encode()).hexdigest()[:12]
    out=EDIT/'parts'/f'{c.ident}_{key}.mp4'
    return out,extra,filters,ingredients
def verified_part(c,p):
    s=inspect(p)['streams']
    assert len(s)==1
    v=s[0]
    assert int(v['nb_frames'])==c.length and v['time_base']=='1/12288' and int(v['duration_ts'])==512*c.length
    assert v['start_pts']==0 and v['r_frame_rate']=='24/1' and (v['width'],v['height'])==(1080,1920)
    assert v['pix_fmt']=='yuv420p' and v['color_space']=='bt709'
def render_cut(c):
    out,extra,filters,recipe=clip(c)
    meta=out.with_suffix('.json')
    if out.exists():
        verified_part(c,out)
        if not meta.exists() or sha(out)!=jget(meta)['sha256']:raise ValueError('Part must be reviewed '+out.name)
        print('Checked',out.name,flush=True);return out
    out.parent.mkdir(parents=True,exist_ok=True)
    stage=out.with_suffix('.'+uuid.uuid4().hex[:10]+'.writing.mp4')
    print('Encoding',c.ident,c.length,flush=True)
    ff('-framerate',FPS,'-start_number','1','-i',c.path(),*extra,'-filter_complex',filters,*BASE,'-frames:v',c.length,stage)
    verified_part(c,stage)
    os.replace(stage,out)
    jput(meta,dict(**recipe,sha256=sha(out),bytes=out.stat().st_size))
    print('Encoded',out.name,flush=True)
    return out


def finish_video(parts,dst=CG):
    """Copy the stream packets, including the original AAC delay and tail. No implicit trim."""
    if sha(MASTER)!=SOURCE_SHA or audio_sha(MASTER)!=TRACK:raise ValueError('Original film or mix changed')
    if len(parts)!=36:raise ValueError('Incomplete sequence')
    for n,p in enumerate(parts,1):
        assert clip(CUTS[n])[0]==p
        verified_part(CUTS[n],p)
    dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.exists():raise FileExistsError(dst)
    key=uuid.uuid4().hex[:10]
    concat=EDIT/('sequence-'+key+'.ffconcat')
    concat.write_text('ffconcat version 1.0\n'+''.join("file 'parts/%s'\n"%p.name for p in parts),encoding='utf8')
    tmp=dst.with_suffix('.'+key+'.partial.mp4')
    ff('-f','concat','-safe','1','-i',concat,'-i',MASTER,
       '-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
       '-c','copy','-metadata','title=灰の街｜3DCGアニメーション','-metadata:s:a:0','language=jpn',
       '-video_track_timescale','12288','-movflags','+faststart',tmp)
    video,audio=inspect(tmp)['streams']
    assert video['nb_frames']=='4296' and video['start_pts']==0 and video['duration_ts']==TOTAL*512
    assert audio['start_pts']==0 and audio['duration_ts']==8592000 and audio_sha(tmp)==TRACK
    os.replace(tmp,dst)
    jput(EDIT/'conform.json',dict(filename=dst.name,sha256=sha(dst),bytes=dst.stat().st_size,original=SOURCE_SHA,
             audio_sha=TRACK,parts=[dict(name=p.name,sha256=sha(p)) for p in parts]))
    print('Conformed',dst,dst.stat().st_size,flush=True)
    return dst

def proof(c,label,frames=None):
    full=c.checked()
    folder=QC/label/c.code
    folder.mkdir(parents=True,exist_ok=True)
    checks=frames or ([1,c.length//2,c.length] if full else c.samples(3,True))
    for f in checks:
        src=c.path(f,not full)
        if not src.exists():raise FileNotFoundError(src)
        out=folder/f'{f:04d}.png'
        if out.exists():continue
        extra,filters=graph(c.n,f,c.tag)
        # Still-image proof at the current source frame. Title opacity follows original
        # 25fps PNG input, on top of the 24fps edit, to within one video frame.
        if c.n in AT:
            sec=(f-1)/FPS-.28
            amount=max(0,min(1,sec/.4,(2.6-sec)/.5))
            filters=filters.replace('format=rgba,format=gbrap','format=rgba,colorchannelmixer=aa=%.6f,format=gbrap'%amount)
        filters=filters.replace('[out]',',scale=432:768:in_color_matrix=bt709:flags=lanczos,format=rgb24[out]')
        ff('-framerate','24','-i',src,*extra,'-filter_complex',filters,'-map','[out]','-frames:v','1','-threads','2','-update','1',out)
    print(c.ident,checks,'proof',flush=True)
    return [folder/f'{f:04d}.png' for f in checks]

def choose(n):
    if n=='all':return list(CUTS)
    if n=='ready':return [c.n for c in CUTS.values() if c.checked()]
    nums=[]
    for k in n.split(','):
        if '-' in k:
            l,h=map(int,k.split('-'));nums.extend(range(l,h+1))
        else:nums.append(int(k))
    if len(set(nums))!=len(nums) or not all(i in CUTS for i in nums):raise ValueError(n)
    return nums

def main():
    p=argparse.ArgumentParser()
    p.add_argument('operation',choices=['parts','picture','proof'])
    p.add_argument('selection',nargs='?',default='all')
    p.add_argument('--label',default='grade1')
    p.add_argument('--frames')
    a=p.parse_args()
    selected=choose(a.selection)
    if a.operation=='proof':
        for n in selected:proof(CUTS[n],a.label,[int(q) for q in a.frames.split(',')] if a.frames else None)
    else:
        if a.operation=='picture' and selected!=list(CUTS):raise ValueError('Expected all 36 cuts')
        parts=[render_cut(CUTS[n]) for n in selected]
        if a.operation=='picture':finish_video(parts)
if __name__=='__main__':main()
