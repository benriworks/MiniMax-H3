"""Title frames from a matched shot. All photography comes from the two time lines."""
from parallel_edit import *
import sys

KEY=7
FRAME=116
FILM='Hai-no-Machi_3DCG_v01'
PAIR='Hai-no-Machi_COMPARISON_v01'
WHITE='f9f4e9'
SUN='efbf86'
POOL='8ae1d6'

def shade(y0,y1,alpha,edge):
    # Smooth falloff behind the title, leaving the actor's eyes in open light.
    q=f'clip((Y/H-{y0})/{y1-y0:.4f},0,1)'
    k=f'({q}*{q}*(3-2*{q}))'
    f=f'(1-{alpha}*{k})*(1-{edge}*pow(2*X/W-1,2))'
    return "format=gbrp,geq="+':'.join(f"{ch}='{ch}(X,Y)*{f}+{b}*{k}'" for ch,b in [('r',2),('g',5),('b',6)])

def word(t,x,y,size,c=WHITE,font=GOTH,drop=3):
    return caption(t,x,y,size,c,font)+f':shadowcolor=0x061117@0.91:shadowx={drop//2}:shadowy={drop}'

def logotype(cx,cy,k):
    # Closed optical space between two heavy, full-height Mincho characters
    # and a much smaller hiragana. The baseline follows the two vertical stems.
    return [word(g,round(cx+dx*k),round(cy+dy*k),round(size*k),colour,MINCHO,round(5*k))
            for g,dx,dy,size,colour in
            [('灰',-365,-113,274,WHITE),('の',-86,-42,176,SUN),('街',88,-117,274,WHITE)]]

def large_plate():
    curves,saturation=grade(KEY)
    program=';'.join(['[0:v]'+curves[0],*curves[1:]]).replace('sigma=18:','sigma=36:')
    return program+f',format=yuv444p,eq=saturation={saturation},format=gbrp'

def portrait(z=1):
    fx=[large_plate() if z==2 else '[0:v]scale=1080:1920:in_color_matrix=bt709:flags=lanczos,format=gbrp',
        shade(.585,.916,.859,.143),*logotype(511*z,1376*z,1.086*z),
        bar(118*z,1611*z,114*z,4*z,SUN),bar(796*z,1611*z,112*z,4*z,SUN),
        word('3DCG',266*z,1585*z,62*z,POOL,BOLD,3*z),word('短編ドラマ',467*z,1580*z,61*z,WHITE,GOTH,3*z)]
    return ','.join(fx)+',format=yuvj444p[out]'

def pair(z=1):
    # Equal crop and magnification. Two restrained colour cues repeat the
    # guide rails of the side-by-side master.
    crop=f'crop=1080:1216:0:312,scale={960*z}:{1080*z}:flags=lanczos:in_color_matrix=bt709,setsar=1,format=gbrp'
    base=f'[1:v]{crop}[a];[0:v]{crop}[b];[a][b]hstack=inputs=2,'
    fx=[shade(.599,.982,.881,.166),
        bar(958*z,0,4*z,750*z,'acc9ce@0.72'),
        bar(54*z,54*z,10*z,98*z,SUN),word('原作',87*z,64*z,85*z,WHITE,GOTH,4*z),
        bar(1016*z,54*z,10*z,98*z,POOL),word('3DCG',1051*z,67*z,91*z,WHITE,BOLD,4*z),
        *logotype(960*z,871*z,1.067*z),
        bar(204*z,865*z,274*z,5*z,SUN),bar(1442*z,865*z,274*z,5*z,POOL)]
    return base+','.join(fx)+',format=yuvj444p[out]'

def make(label):
    high=label=='uhd'
    z=2 if high else 1
    folder=POST/'UHD' if high else POST if label=='final' else QC/('posters-'+label)
    folder.mkdir(parents=True,exist_ok=True)
    preview=QC/('posters-'+label)
    preview.mkdir(parents=True,exist_ok=True)
    c=CUTS[KEY]
    t=(c.start+FRAME-1)/24.
    original=MASTER
    cut=clip(c)[0]
    assert sha(original)==SOURCE_SHA
    verified_part(c,cut)
    recipe={'start_frame':c.start,'local_frame':FRAME,'master_seconds':t,
            'poster_source':sha(cut),'reference':sha(original),
            'fonts':{q:sha(FONT/q) for q in (GOTH,MINCHO,BOLD)},'files':[]}
    for name,mode,dim,small in [(FILM,portrait,(1080,1920),(216,384)),(PAIR,pair,(1920,1080),(384,216))]:
        dim=tuple(x*z for x in dim)
        path=folder/(name+('_cover_4K.jpg' if high else '_cover.jpg'))
        source=['-ss',f'{(FRAME-1)/24.:.8f}','-i',cut]
        if mode==pair:
            source+=['-ss',f'{t:.8f}','-i',original]
        elif high:
            large=DAILY/'poster-uhd-01'/c.code/f'{FRAME:04d}.png'
            first=inspect(large,True)['streams'][0]
            assert (first['width'],first['height'])==dim and first['codec_name']=='png'
            assert c.tag=='turn9' and c.checked(True)
            source=['-i',large]
            recipe['portrait']={'source_sha256':sha(large),'scene_sha256':sha(c.scene),
                'render':'2160 x 3840, Cycles CPU 84 spp. Same 3D take, frame 116'}
            recipe['comparison']='Identical HD crops 1080 x 1216 at (0,312), upscaled with Lanczos, vector type at target resolution'
            gallery=BLOG/'stills'
            gallery.mkdir(exist_ok=True,parents=True)
            art=gallery/'nagi-turn-2160x3840.jpg'
            if not art.exists():
                ff(*source,'-filter_complex',large_plate()+',format=yuvj444p[out]','-map','[out]',
                   '-frames:v',1,'-c:v','mjpeg','-q:v',2,'-threads',2,'-update',1,art)
            ins=inspect(art,True)['streams'][0]
            assert (ins['width'],ins['height'])==dim and int(ins['nb_read_frames'])==1
            recipe['still']={'name':art.name,'bytes':art.stat().st_size,'sha256':sha(art)}
        if not path.is_file():
            ff(*source,'-filter_complex',mode(z),'-map','[out]',
               '-frames:v',1,'-c:v','mjpeg','-threads',2,'-q:v',2,'-update',1,path)
        low=preview/(name+'_small.jpg')
        if not low.is_file():
            ff('-i',path,'-vf',f'scale={small[0]}:{small[1]}:flags=lanczos','-q:v',2,'-threads',2,'-update',1,low)
        for p,size in [(path,dim),(low,small)]:
            track=inspect(p,True)['streams'][0]
            assert (track['width'],track['height'])==size and int(track['nb_read_frames'])==1
            assert 3000<p.stat().st_size<2_000_000*z*z and track['codec_name']=='mjpeg'
            print(p.name,p.stat().st_size,'bytes',size,flush=True)
        recipe['files'].append({'name':path.name,'sha256':sha(path),'bytes':path.stat().st_size,
                                'dimensions':dim,'thumbnail_view':small})
    jput(preview/'check.json',recipe)
if __name__=='__main__':make(sys.argv[1])
