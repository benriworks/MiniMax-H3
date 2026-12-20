"""Render the original four H3 takes. Use the spoken PCM envelope only on the current speaker."""
import cv2, math, json
import numpy as np
from functools import lru_cache
from PIL import Image,ImageDraw
from talk import HERE,MOTIONS,OUT,sha,save
from tools.studio.dialogue_avatar import DialogueDriver
from art import place,rounded,AQUA,LEMON,NAVY,WHITE,box,label

LIB=json.loads((HERE/"characters.json").read_bytes())
CACHE=OUT/"_private/duo-motion-r1"
KEYS=[0,8,16,24,32,40,48,56,64,72,80,88,96,104,112,123]
# H3 clip landmarks (mouth centres in 768 x 1344 source frames).
LIPS={
"female-guide":([382,382,382,382,376,370,371,370,370,369,368,372,380,382,383,382],
 [566,567,568,568,570,561,562,570,571,571,571,568,564,564,566,566],
 [33,33,33,33,33,29,27,25,25,25,25,26,31,33,33,33]),
"female-concern":([382,382,382,385,386,387,387,387,385,383,383,382,382,382,382,382],
 [566,566,572,592,603,607,608,608,597,586,584,580,577,575,574,574],
 [33,33,33,29,23,20,19,19,21,21,21,21,21,21,21,21]),
"male-nod":([369,370,374,376,380,387,388,388,383,380,379,378,377,376,375,375],
 [582,582,581,581,584,612,621,593,581,579,578,578,578,578,578,578],
 [44,44,44,44,44,42,41,45,45,45,45,45,45,45,45,45]),
"male-question":([368,368,370,401,434,438,439,439,439,438,434,425,394,370,361,361],
 [583,583,580,583,579,579,580,580,580,580,579,583,578,572,570,571],
 [43,43,48,66,68,69,69,69,69,69,69,69,68,67,67,67])}

def point(k,i):
    return tuple(round(np.interp(i,KEYS,series)) for series in LIPS[k])

def prepare():
    CACHE.mkdir(parents=True,exist_ok=True)
    for item in LIB:
        k=item["id"]
        orig=MOTIONS/item["path"]
        assert orig.stat().st_size==item["bytes"] and sha(orig)==item["sha256"]
        c=cv2.VideoCapture(str(orig))
        assert tuple(c.get(x) for x in (3,4,5,7))==(768,1344,24,124)
        directory=CACHE/k
        directory.mkdir(exist_ok=True)
        for n in range(124):
            ok,bgr=c.read()
            assert ok
            dest=directory/f"{n:03d}.png"
            if not dest.exists():
                assert cv2.imwrite(str(dest),bgr,[cv2.IMWRITE_PNG_COMPRESSION,1])
        c.release()
        print(k,124,flush=True)

@lru_cache(35)
def base(k,n):
    with Image.open(CACHE/k/f"{n:03d}.png") as im:return im.convert("RGB")

def locate(image,k,n):
    # Refine a manually measured anchor to follow the line art on a head turn.
    x,y,w=point(k,n)
    r=w//2
    patch=np.asarray(image.crop((x-r-9,y-17,x+r+10,y+18)).convert("L"),dtype=float)
    ref=np.percentile(patch,70)
    dy,dx=np.mgrid[-17:18,-r-9:r+10]
    weight=np.clip((ref-patch-17),0,110)*np.exp(-dy**2/210)
    weight[np.abs(dx)>r+6]=0
    if weight.sum()<10:raise ValueError((k,n))
    u=(weight*dx).sum()/weight.sum()
    v=(weight*dy).sum()/weight.sum()
    tilt=np.clip(((dx-u)*(dy-v)*weight).sum()/(((dx-u)**2*weight).sum()+.01),-.25,.25)
    return round(x+u),round(y+v),w,round(float(tilt),3)

def measure():
    metrics={};proof=Image.new('RGB',(8*134,4*2*68),'#333344')
    for j,item in enumerate(LIB):
        k=item['id']
        values=[]
        for i in range(124):
            im=base(k,i)
            x,y,w,t=locate(im,k,i)
            values.append([x,y,w,t])
            if i in KEYS:
                idx=KEYS.index(i)
                tile=im.crop((x-62,y-26,x+62,y+26))
                dr=ImageDraw.Draw(tile)
                for edge in [-1,1]:dr.line([(62+edge*w//2,34),(62+edge*w//2,47)],fill="#1166cc",width=2)
                proof.paste(tile,(idx%8*134,(j*2+idx//8)*68))
        metrics[k]=values
    save(CACHE/'positions.json',metrics)
    proof.save(CACHE/'position-check.png')

if __name__=="__main__":
    prepare()
    measure()
@lru_cache(1)
def anchors():
    return json.loads((CACHE/'positions.json').read_bytes())

def speech_level(driver,t,sex):
    if driver is None or not driver.state(t,sex)["opened"]:return 0
    turn=next(tr for tr in driver.turns if tr["start"]<=t<tr["end"] and tr["speaker"]==sex)
    track=driver.gates[turn["voice_path"]]
    i=int((t-turn["start"])*driver.fps)
    avg=sum(track["energy"][max(0,i-1):i+2])/3
    return np.clip(avg/(4.6*track["threshold"]),.22,1)

def speech_mark(im,k,n,level):
    # Keep the head, gaze and hand from the original take. Add a small cel-style
    # speaking shape only within the measured lip region. No facial warping.
    if not level:return im
    x,y,w,m=anchors()[k][n]
    if k=="female-guide" and 48<=n<=86 and level<.45:return im
    lip=im.crop((x-50,y-30,x+50,y+30))
    draw=Image.new('RGBA',(400,240))
    dr=ImageDraw.Draw(draw)
    a=.50*w
    smile=0.053*w
    if k=="female-concern" and n>=25:smile=-.055*w
    h=w*(.125+.233*level)
    if k=="female-guide" and 48<=n<=86:h=max(h,w*.34)
    if k=="male-question":h*=.83
    def point(f,q):
        ang=(1-f*f)**.68
        x0=f*a
        y0=x0*m+smile*(1-2*f*f)+ang*h*(q-.40)
        return (round((50+x0)*4),round((30+y0)*4))
    def shell(q0,q1,col,extent=1):
        u=np.linspace(-extent,extent,23)
        dr.polygon([point(f,q0) for f in u]+[point(f,q1) for f in u[::-1]],fill=col)
    shell(0,1,'#653537')
    shell(.075,.9,'#883d3f',.93)
    if h>6:
        shell(.57,.91,'#d77e78',.66)
        shell(.07,.23,'#fff0d9',.79)
    layer=draw.resize(lip.size,Image.Resampling.LANCZOS)
    result=im.copy()
    result.paste(layer,(x-50,y-30),layer)
    return result

def sample(key,n,level=0):
    assert 0<=n<124
    return speech_mark(base(key,n),key,n,level)

def character(target,key,index,rect,*,level=0,top=235,crop_width=768,cx=384,radius=26,border=None):
    x,y,w,h=rect
    raw=sample(key,index,level)
    dh=round(crop_width*h/w)
    l=cx-crop_width//2
    assert 0<=l<=768-crop_width and 0<=top<=1344-dh,(key,rect,top,dh)
    src=raw.crop((l,top,l+crop_width,top+dh))
    tile=src.resize((w,h),Image.Resampling.BICUBIC)
    target.paste(tile,(x,y),rounded(tile.size,radius) if radius else None)
    if border:box(target,(x,y,x+w-1,y+h-1),None,radius,border,5)
