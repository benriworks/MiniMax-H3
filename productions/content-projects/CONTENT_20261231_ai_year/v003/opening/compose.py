"""Nine seconds of picture, no narration or subtitles. Use separate edit_sound.py WAV."""
import subprocess,sys,wave
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from demo import ROOT,FR,SOUND,OUT
FPS=24
NAVY='#071222';WHITE='#f4f8ff';MINT='#74efd3';GOLD='#ffdb69';DIM='#98adc3';GRID='#28445a'
with wave.open(str(SOUND/'intro.wav'),'rb') as audio:
    assert (audio.getframerate(),audio.getnchannels(),audio.getnframes())==(24000,2,216000)
    RAW=np.abs(np.frombuffer(audio.readframes(audio.getnframes()),'<i2').astype(float)/32768).reshape(216000,2).max(1)
@lru_cache()
def font(size,w):
    f=ImageFont.truetype(str(ROOT/'studio/public/template-assets/NotoSansJP-Variable.ttf'),size)
    f.set_variation_by_axes([w])
    return f
def txt(im,x,y,text,size,col=WHITE,w=830,max_w=840):
    face=font(size,w)
    l,t,r,b=face.getbbox(text)
    xx=round(x-l);yy=round(y-(t+b)*.5)
    assert xx+l>=0 and yy+t>=0 and r-l<=max_w and xx+r<=im.width and yy+b<=im.height,(text,l,t,r,b,xx,yy)
    ImageDraw.Draw(im).text((xx,yy),text,font=face,fill=col)
@lru_cache()
def back():
    base=Image.new('RGB',(1920,1080),NAVY)
    draw=ImageDraw.Draw(base)
    for y in range(32,1080,40):
        for x in range(1000,1920,40):
            draw.ellipse((x-1,y-1,x+1,y+1),'#1b3142')
    # Speaker glyph and invitation are fixed throughout the matched-motion comparison.
    x,y=1100,161
    draw.polygon([(x,y-11),(x+11,y-11),(x+26,y-25),(x+26,y+25),(x+11,y+11),(x,y+11)],fill=GOLD)
    for r in (19,30):
        draw.arc((x+21-r,y-r,x+21+r,y+r),-49,49,fill=GOLD,width=5)
    txt(base,1174,y,'音をオンに',42,GOLD,730)
    txt(base,1100,328,'同じボタン。',85,WHITE,880)
    return base
@lru_cache()
def mask():
    xx=np.clip((1050-np.arange(1050))/150,0,1)
    v=xx*xx*(3-2*xx)
    return Image.fromarray(np.broadcast_to(np.rint(v*255).astype(np.uint8),(1080,1050)).copy())
@lru_cache()
def plate(n):
    # First 3 presses use the same frame sequence, including lighting and framing.
    index=n+(1 if n>=19 else 0)
    with Image.open(FR/'button'/f'{index:03}.png') as im:
        return im.convert('RGB').resize((1050,1080),Image.Resampling.LANCZOS)
@lru_cache()
def waveform(start,stop,num):
    data=RAW[start*1000:stop*1000]
    v=np.array([a.max() for a in np.array_split(data,num)])
    return np.power(v/max(.015,v.max()),.55)
def track(im,x,y,w,h,frame,lo,hi,col,step=9):
    dr=ImageDraw.Draw(im)
    a=waveform(lo,hi,w//step)
    f=(frame-lo+.5)/(hi-lo)
    for j,z in enumerate(a):
        u=(j+.5)/len(a)
        dy=round(2+(h-5)*z/2)
        xx=x+j*step+step//2
        dr.rounded_rectangle((xx-step//4,y-dy,xx+step//4,y+dy),2,col if u<=f else '#536b84')
    xx=x+round(f*w)
    dr.line((xx,y-h//2-5,xx,y+h//2+5),GOLD,3)
def first(frame):
    v,k=divmod(frame,24)
    im=back().copy();im.paste(plate(k),(0,0),mask())
    name=('無音','シャッター','電子音','金属ロック')[v]
    col=(DIM,MINT,MINT,GOLD)[v]
    txt(im,1094,519,name,132,col,880,753)
    dr=ImageDraw.Draw(im)
    track(im,1100,755,713,175,frame,v*24,(v+1)*24 if v!=3 else 90,col)
    for j in range(4):
        x=1100+182*j
        dr.rounded_rectangle((x,939,x+162,950),5,col if j==v else GRID)
    return im
def scene(frame):
    if frame<90:return first(frame)
    with Image.open(FR/'launch'/f'{frame:03}.png') as src:
        im=src.convert('RGB')
    if frame>=172:return im
    # The remaining two isolated sound names stay out of the craft's flight path.
    alpha=max(0,min(1,(172-frame)/9))
    tag=Image.new('RGB',(494,123),NAVY)
    jet=frame>=134
    txt(tag,34,60,'噴射' if jet else '動力',61,GOLD if jet else MINT,810)
    track(tag,189,61,269,72,frame,134 if jet else 90,172 if jet else 134,GOLD if jet else MINT,7)
    m=Image.new('L',tag.size)
    ImageDraw.Draw(m).rounded_rectangle((0,0,tag.width-1,tag.height-1),20,round(228*alpha))
    im.paste(tag,(86,74),m)
    return im
def sample(name):
    out=Image.new('RGB',(1338,5*252),NAVY)
    for j,i in enumerate([0,10,24,34,44,58,82,90,122,133,134,146,176,204,215]):
        pic=scene(i)
        out.paste(pic.resize((444,250),Image.Resampling.LANCZOS),(j%3*446,j//3*252))
    out.save(FR/name,quality=95)
def render(path):
    if path.exists():raise FileExistsError(path)
    args=['ffmpeg','-v','error','-nostdin','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-an',
          '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
          '-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','vbr','-cq','17','-b:v','0','-maxrate','28M','-bufsize','36M',
          '-bf','2','-g','48','-video_track_timescale','24000','-movflags','+faststart',str(path)]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
        try:
            for i in range(216):
                im=scene(i)
                proc.stdin.write(im.tobytes())
        finally:proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError(path)
if __name__=='__main__':
    if len(sys.argv)>1:sample(sys.argv[1])
    else:render(OUT/'intro.mp4')
