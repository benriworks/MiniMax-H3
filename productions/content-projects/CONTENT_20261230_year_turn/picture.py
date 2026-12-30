"""Assemble the two 24 fps films from approved takes. Input audio is never mapped."""
import argparse,json,subprocess,sys,time
from pathlib import Path
from functools import lru_cache

import cv2 as cv
import numpy as np
from titles import pages,title,inscribe,ease

cv.setNumThreads(5)
FPS=24
# (output end, source, in point, out point)
CUTS={
    'night':[(5.50,'offer',.04,6.54),(12.5,'seasons',1.5,9),
             (18.5,'wonder',.21,6.21),(22.5,'seasons',.0,1.60),
             (32.5,'toast',0,9.40),(42,'reflection',.1,9.60)],
    'morning':[(2.75,'reflection',8.11,10.12),(5.75,'wish',0,2.75),
               (12.5,'fresh',.02,6.55),(15.75,'bake',0,3.25),
               (19.75,'joy',.42,4.42),(25.75,'bake',3.32,9.32),
               (36,'wish',.12,9.40)]
}
def timeline(part,version):
    if version!='v001' and part=='morning':
        return [(2.75,'reflection',8.11,10.12),(5.5,'wish',0,1.95),
                (12.5,'fresh',.02,6.55),(15.75,'bake',0,3.25),
                (19.75,'joy',.71,4.96),(25.75,'bake',3.32,9.32),
                (36,'wish',1.96,9.40)]
    if version!='v001' and part=='night':
        return [(5.25,'offer',.04,6.54),(12.5,'seasons',1.53,9.12),
                (18.5,'wonder',.21,6.21),(22.5,'seasons',0,1.56),
                (766/24,'toast',0,9.40),(42,'reflection',0,195/24)]
    return CUTS[part]

def rawframes(p,start,stop,n):
    cap=cv.VideoCapture(str(p))
    assert cap.isOpened(),p
    fps=cap.get(cv.CAP_PROP_FPS)
    total=int(cap.get(cv.CAP_PROP_FRAME_COUNT))
    assert abs(fps-24)<.001 and stop<total/fps+.06,(p,start,stop,total/fps)
    points=np.rint(np.linspace(start*fps,stop*fps-1,n)).astype(int).clip(0,total-1)
    k=-1
    for point in points:
        if point>k:
            while point>k:
                if not cap.grab():raise IOError((p,k))
                k+=1
            ok,fr=cap.retrieve()
            if not ok:raise IOError(p)
        yield fr
    cap.release()

def reframing(im,width,z=1,px=.5,py=.5):
    h,w=im.shape[:2]
    height=width*16//9
    assert w*16==h*9, (w,h)
    if z>1.00001:
        # Inverse sampling keeps the optical centre stable between subpixel crop changes.
        s=w/width/z
        M=np.array([[s,0,w*(1-1/z)*px],[0,s,h*(1-1/z)*py]],np.float64)
        return cv.warpAffine(im,M,(width,height),flags=cv.INTER_CUBIC|cv.WARP_INVERSE_MAP,borderMode=cv.BORDER_REPLICATE)
    return cv.resize(im,(width,height),interpolation=cv.INTER_AREA if width<w else cv.INTER_CUBIC)

def frame_grade(f,part,t,clip,elapsed,dur,width,version):
    u=elapsed/max(dur-1/FPS,.01)
    if clip=='reflection':
        morning=part=='morning'
        z=1+.38*(1-ease(u) if morning else ease(u))
        f=reframing(f,width,z,.485,.25)
        if morning:
            bright=ease(u*3)
            f=cv.convertScaleAbs(f,alpha=1.14+.12*bright,beta=12+22*bright)
    elif clip=='joy':
        f=reframing(f,width,1.12,.5,.41)
    elif clip=='seasons' and t>17:
        f=reframing(f,width,1.54+.12*ease(u),.5,.26)
    elif clip=='wish' and t<6:
        f=reframing(f,width,1.12-.12*ease(u),.4,.18)
    elif clip=='seasons' and version!='v001':
        f=reframing(f,width,1.24,.5,.19)
    else:
        f=reframing(f,width)
    return inscribe(f,part,t,version)

def encode(base,part,version,width):
    out=base/'Renders'/version
    out.mkdir(parents=True,exist_ok=True)
    final=out/f'{part}-picture.mp4'
    assert not final.exists(),final
    height=width*16//9
    cmd=['ffmpeg','-nostdin','-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-s',f'{width}x{height}','-r','24','-i','pipe:0',
         '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
         '-an','-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','17','-b:v','0','-g','24','-bf','2',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(final)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    details=[]
    start=0
    wall=time.monotonic()
    try:
        for end,clip,lo,hi in timeline(part,version):
            source=base/'Source/v001'/clip/'source.mp4'
            count=round(FPS*end)-round(FPS*start)
            for i,f in enumerate(rawframes(source,lo,hi,count)):
                t=start+i/FPS
                frame=frame_grade(f,part,t,clip,i/FPS,end-start,width,version)
                proc.stdin.write(memoryview(frame))
            details.append(dict(start=start,end=end,clip=clip,srcStart=lo,srcEnd=hi,frames=count))
            print(part,clip,end,round(time.monotonic()-wall,1),flush=True)
            start=end
    finally:
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError('encode failed')
    record=dict(edition=version,part=part,width=width,height=height,frames=round(start*FPS),fps=FPS,cuts=details,
                titles=[dict(begin=a,end=b,display=s,box4k=title(s,720,part=='morning' or a<1)[-1]) for a,b,s in pages(part,version)])
    (out/f'{part}-cut.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('base',type=Path)
    parser.add_argument('version')
    parser.add_argument('part',choices=list(CUTS))
    parser.add_argument('width',type=int,choices=[720,1080,2160])
    args=parser.parse_args()
    encode(args.base,args.part,args.version,args.width)
