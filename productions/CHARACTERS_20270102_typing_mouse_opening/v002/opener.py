"""Longer 24 fps openers, taken from the user's approved vertical originals."""
import json, hashlib, subprocess, sys, wave, os, math
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageFont, ImageDraw
import cv2 as cv

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]))
from tools.studio.editorial_captions import phrase_lines

HOME=Path('E:/CodexMedia/Libraries/ShortsOpeners/20270102')
SOURCE=HOME/'Source/v001'
OUT=HOME/'Exports/v002'
CACHE=HOME/'Cache/v002'
AUD=HOME/'Audio/v002'
FR=HOME/'Frames/v002'
manifest=json.loads((SOURCE/'manifest.json').read_bytes())
clips=[SOURCE/i['name'] for i in manifest['sources']]
raw=HOME/'Audio/v001/music-3s-954f6b57e1c8.wav'
FONT='C:/Windows/Fonts/NotoSansJP-VF.ttf'
FPS=24
RATE=48000
TOP='その作業、'
FOCUS='AI'
END='に任せたら？'
INK='#101d38'
SUN='#ffe033'
PAPER='#fffffa'
DEST=['01-typing-5s.mp4','02-mouse-5s.mp4','03-opener-clean-7s.mp4','04-opener-sample-7s.mp4']
cv.setNumThreads(1)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def setup():
    for d in (OUT,CACHE,AUD,FR):d.mkdir(parents=True,exist_ok=True)
    os.environ['TEMP']=os.environ['TMP']=str(CACHE)
    for p,entry in zip(clips,manifest['sources']):
        assert digest(p)==entry['sha'] and p.stat().st_size==entry['bytes']
    assert digest(raw)=='0721c6d345b2a7636a777928147e8013ad88d16997031af9d0a51ff54c86f789'
    for s,px,width in [(TOP,82,520),(FOCUS+END,108,890)]:
        assert phrase_lines(s,width,px,('AI',))==[s]

def curve(f,start,length):
    q=min(1,max(0,(f-start)/length))
    return q*q*(3-2*q)

@lru_cache(None)
def typeface(px):
    face=ImageFont.truetype(FONT,px)
    face.set_variation_by_axes([950 if face.get_variation_axes()[0]['maximum']>=950 else 900])
    return face

def word(im,x,cy,text,px,fill,stroke=0,edge=INK):
    font=typeface(px)
    a,b,c,d=font.getbbox(text)
    ImageDraw.Draw(im).text((x-a,round(cy-(b+d)/2)),text,font=font,fill=fill,
                           stroke_width=stroke,stroke_fill=edge)
    return x+c-a

@lru_cache(None)
def label(first,glow):
    if first:
        im=Image.new('RGBA',(526,134))
        d=ImageDraw.Draw(im)
        d.polygon([(15,18),(519,18),(502,125),(0,125)],fill=SUN)
        d.polygon([(22,7),(526,7),(509,114),(5,114)],fill=INK)
        for x in [45,65]:d.polygon([(x,32),(x+10,32),(x,88),(x-10,88)],fill=SUN)
        right=word(im,84,60,TOP,82,PAPER)
        assert right<497
        return im.rotate(2.4,expand=True,resample=Image.Resampling.BICUBIC)
    im=Image.new('RGBA',(930,204))
    for v,stroke,col,face1,face2 in [(8,16,INK,INK,INK),(0,15,PAPER,PAPER,PAPER),
                                       (0,10,INK,INK,INK),(0,0,INK,SUN,PAPER)]:
        x=word(im,28,97+v,FOCUS,148,face1,stroke,col)
        right=word(im,x+13,101+v,END,108,face2 if not glow or stroke else SUN,stroke,col)
        assert right<905
    return im.crop(im.getbbox()).rotate(1.8,expand=True,resample=Image.Resampling.BICUBIC)

def positioned(im,piece,x,y,size=1,opacity=1):
    w,h=piece.size
    if size!=1:piece=piece.resize((round(w*size),round(h*size)),Image.Resampling.LANCZOS)
    if opacity<1:
        piece=piece.copy()
        piece.putalpha(piece.getchannel('A').point(lambda i:round(i*opacity)))
    im.alpha_composite(piece,(round(x-piece.width/2),round(y-piece.height/2)))

def title(k):
    layer=Image.new('RGBA',(1080,568))
    if k<24 or k>=164:return layer
    fade=1-curve(k,156,8)
    x=530
    q=curve(k,23,6)
    positioned(layer,label(True,False),x-36*(1-q),225-23*(1-fade),1,q*fade)
    if k>=36:
        q=curve(k,35,6)
        scale=.92+.10*q-.02*curve(k,41,4)
        positioned(layer,label(False,k>=117),x,395+22*(1-q)-18*(1-fade),scale,q*fade)
    if 102<=k<136:
        q=curve(k,102,13)
        exitq=curve(k,125,11)
        hit=curve(k,114,3)*(1-curve(k,117,3))
        arrow=Image.new('RGBA',(180,180))
        d=ImageDraw.Draw(arrow)
        pts=[(41,40),(61,130),(78,107),(103,144),(121,132),(95,96),(127,89)]
        d.polygon(pts,fill=PAPER)
        d.line(pts+[pts[0]],fill=INK,width=7,joint='curve')
        if 117<=k<126:
            bloom=curve(k,116,10)
            for angle in [-2.95,-2.2,-1.45,-.57]:
                a=14+23*bloom
                b=a+22*(1-bloom)
                d.line([(41+r*math.cos(angle),40+r*math.sin(angle)) for r in (a,b)],fill=SUN,width=6)
        positioned(layer,arrow,935+(1-q)*65+52*exitq,480+(1-q)*25+22*exitq,1-.11*hit,q*(1-exitq))
    return layer

def mix(path):
    with wave.open(str(raw),'rb') as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getframerate())==(2,2,RATE)
        a=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,2)/32768.
    result=np.zeros((7*RATE,2))
    def hit(t,start,end,rate,db):
        v=a[round(start*RATE):round(end*RATE)]
        q=np.arange(0,len(v)-1,rate)
        y=np.column_stack([np.interp(q,np.arange(len(v)),v[:,i]) for i in [0,1]])
        y[:144]*=np.linspace(0,1,144)[:,None]
        y[-480:]*=np.linspace(1,0,480)[:,None]
        p=round(t*RATE)
        result[p:p+len(y)]+=y*(10**(db/20))
    # A light typing rhythm with short breaks. Each attack is drawn from the saved foley.
    for t,start,end,rate,db in [
        (.105,.19,.54,1,-3),(.62,.54,1.1,.99,-2),(1.19,1.14,1.52,1.02,-4),
        (1.41,.19,.56,1.055,-2),(1.88,.52,1.11,.938,0),(2.53,1.15,1.56,.974,-2),
        (2.84,.55,1.1,1.07,-1),(3.46,.19,.54,.975,-3),(3.79,.55,1.09,1.04,-3),
        (4.645,1.88,2.45,1,0)]:
        hit(t,start,end,rate,db)
    result*=.48/np.max(abs(result))
    with wave.open(str(path),'wb') as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(RATE)
        f.writeframes(np.rint(result*32767).astype('<i2').tobytes())

def preview():
    grid=Image.new('RGB',(4*290,3*516))
    for j,k in enumerate([0,24,30,40,67,90,110,116,117,123,145,167]):
        cap=cv.VideoCapture(str(clips[int(k>=90)]));cap.set(cv.CAP_PROP_POS_FRAMES,k%90)
        ok,bgr=cap.read();assert ok;cap.release()
        img=Image.fromarray(cv.cvtColor(bgr,cv.COLOR_BGR2RGB))
        fg=title(k)
        img.paste(fg,(0,0),fg)
        grid.paste(img.resize((290,516),Image.Resampling.LANCZOS),(290*(j%4),516*(j//4)))
    path=FR/(sys.argv[2]+'.jpg')
    assert not path.exists()
    grid.save(path,quality=95)

def render():
    opts=['-c:v','libx264','-preset','fast','-crf','14','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart']
    target=[OUT/name for name in DEST]
    wav=AUD/'operation-7s.wav'
    if any(p.exists() for p in target+[wav]):raise FileExistsError('Use a new output folder for changes')
    mix(wav)
    # Feed only the separate motion graphics layer. The source remains 1080 x 1920 at native speed.
    graph=('[0:v]split[af][ac];[1:v]split[bf][bc];'
        '[af]trim=end_frame=120,setpts=PTS-STARTPTS[single1];'
        '[bf]trim=end_frame=120,setpts=PTS-STARTPTS[single2];'
        '[ac]trim=end_frame=90,setpts=PTS-STARTPTS[one];'
        '[bc]trim=end_frame=78,setpts=PTS-STARTPTS[two];'
        '[one][two]concat=n=2:v=1:a=0,split[base][clean];'
        '[base][3:v]overlay=x=0:y=0:shortest=1:format=yuv420[sample]')
    cmd=['ffmpeg','-nostdin','-n','-v','error','-filter_complex_threads','3',
         '-i',clips[0],'-i',clips[1],'-i',wav,'-f','rawvideo','-pix_fmt','rgba','-s','1080x568','-r','24','-i','pipe:0',
         '-filter_complex',graph]
    for i,layer in enumerate(['single1','single2','clean','sample']):
        cmd+=['-map','['+layer+']']
        if i>1:cmd+=['-map','2:a:0','-c:a','aac','-b:a','224k','-ar','48000']
        cmd+=opts+[target[i]]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        try:
            for k in range(168):
                enc.stdin.write(title(k).tobytes())
        finally:
            enc.stdin.close()
        assert enc.wait()==0

if __name__=='__main__':
    setup()
    if sys.argv[1]=='preview':preview()
    elif sys.argv[1]=='render':render()
    else:raise ValueError(sys.argv[1])
