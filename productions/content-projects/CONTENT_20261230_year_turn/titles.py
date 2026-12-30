"""Measure and render just the words on the film. The top third stays clear of faces."""
from functools import lru_cache
import sys
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import ImageFont, ImageDraw, Image, ImageFilter

sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from tools.studio.editorial_captions import phrase_lines
FONT='C:/Windows/Fonts/yumin.ttf'
TEXT={
'night':[(.38,4.9,'もうひとつ、\n淹れておきました。'),
         (12.56,18.47,'今年、ほっとしたのって、\nいつだったっけ。'),
         (26.2,32.06,'ここまで来たね。\nお茶にしようか。'),
         (32.84,36.42,'冷めないうちに、どうぞ。'),
         (36.64,41.5,'一年、\nおつかれさまでした。')],
'morning':[(.35,4.96,'あけまして\nおめでとうございます'),
           (5.30,12.12,'今年も、湯気の向こうに\nあなたの席。'),
           (18.84,24.68,'まずは、お餅を\nひっくり返すところから。'),
           (27.96,35.8,'湯気の立つ日が、\nたくさんありますように。\n2027')]}
def pages(part,version):
    if version=='v001':
        return TEXT[part]
    if part=='night':
        return [(.16,4.67,TEXT[part][0][2]),(12.55,18.43,TEXT[part][1][2]),
                (26.15,31.48,TEXT[part][2][2]),(32.9,36.63,TEXT[part][3][2]),
                (36.94,41.34,TEXT[part][4][2])]
    return [(.14,4.52,TEXT[part][0][2]),(5.59,12.02,TEXT[part][1][2]),
            (19.36,24.93,TEXT[part][2][2]),(26.31,29.03,'2027'),
            (29.06,35.85,'湯気の立つ日が、\nたくさんありますように。')]

def ease(t):
    u=max(0.,min(1.,t))
    return u*u*(3-2*u)

@lru_cache(maxsize=12)
def title(text,w,strong):
    size=134
    lines=phrase_lines(text,1792,size,protected=('2027','湯気','ひっくり返す','いつだったっけ','おつかれさまでした'))
    if lines!=text.splitlines(): raise ValueError((text,lines))
    base=Image.new('L',(2160,1044))
    ctx=ImageDraw.Draw(base)
    for i,line in enumerate(lines):
        numeric=line=='2027'
        font=ImageFont.truetype(FONT,168 if text=='2027' else (100 if numeric else size))
        kern=28 if numeric else 5
        length=sum(font.getlength(c) for c in line)+kern*(len(line)-1)
        x=(2160-length)/2+(size*.19 if line.endswith(('。','、')) else 0)
        y=(352 if strong else 410)+186*i+(18 if numeric else 0)
        if len(lines)==1: y+=78
        if len(lines)>2:y-=106
        if text=='2027':
            for x0,x1 in [(475,752),(1408,1685)]:
                ctx.line((x0,y,x1,y),fill=202,width=3)
        for ch in line:
            ctx.text((x,y),ch,font=font,anchor="lm",fill=255,stroke_width=1)
            x+=font.getlength(ch)+kern
    left,top,right,bottom=base.getbbox()
    assert left>=155 and right<=2005 and bottom<908,(text,base.getbbox())
    shadow=Image.new('L',base.size)
    shadow.paste(base,(0,6))
    shadow=shadow.filter(ImageFilter.GaussianBlur(9))
    h=round(w*1044/2160)
    a=cv.resize(np.asarray(base),(w,h),interpolation=cv.INTER_AREA)/np.float32(255)
    b=cv.resize(np.asarray(shadow),(w,h),interpolation=cv.INTER_AREA)/np.float32(255)
    # Soft upper scrim in bright scenes fades before hair and eye highlights.
    y=np.arange(h,dtype=np.float32)[:,None]/h
    veil=(.615 if strong else .21)*(1-np.clip((y-.53)/.47,0,1)**1.6)
    factor=(1-a)*(1-b*.7)*(1-veil)
    premult=a[:,:,None]*np.array([243,251,255],np.float32)+(1-a)[:,:,None]*veil[:,:,None]*np.array([28,18,15],np.float32)
    return cv.merge([factor]*3),premult,base.getbbox()

def inscribe(img,part,t,version):
    for start,end,txt in pages(part,version):
        if not start<=t<end:continue
        a,b,_=title(txt,img.shape[1],part=="morning" or start<1)
        tone=img[:len(a)]
        over=cv.add(cv.multiply(tone,a,dtype=cv.CV_32F),b,dtype=cv.CV_8U)
        strength=ease(min((t-start)/.38,(end-t)/.45))
        cv.addWeighted(tone,1-strength,over,strength,0,dst=tone)
    return img

if __name__=="__main__":
    for k,seq in TEXT.items():
        for start,end,txt in seq:print(k,start,title(txt,720,False)[-1])
