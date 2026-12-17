"""Export H.264 video and 48-kHz AAC. Existing review cuts are read-only."""
from base import HERE,OUT,data,write,record
from inputs import music
from edit import FPS,plan,public
from art import frame,AUDIT
from sound import mix,loudness
from PIL import Image
from pathlib import Path
import numpy as np
import subprocess,sys,math,time,tempfile

def preview(ed,ts):
    shots=[]
    for t in ts:
        for j,c in enumerate(t["caps"]):
            n=round((c["start"]+c["end"])*FPS/2)
            pic=frame(t,n,ed)
            if not j or t["key"] in ["flow","jit","disk","end","jithead","share","confirm","remi"]:
                shots.append(pic.resize((420,236)))
    im=Image.new("RGB",(420*4,math.ceil(len(shots)/4)*236))
    for i,pic in enumerate(shots):im.paste(pic,(i%4*420,i//4*236))
    im.save(OUT/(ed+"-story.jpg"),quality=92)
    print(ed,len(shots),len(AUDIT),flush=True)

def render(ed,tl,ts):
    dest=OUT/ed
    assert not dest.exists(),dest
    stage=Path(tempfile.mkdtemp(dir=OUT,prefix="export-"+ed+"-"))
    wav,summary=mix(tl,stage,revision=ed!="v01",**music())
    write(stage/"sound.json",summary)
    mp4=stage/f"php-december-{ed}.mp4"
    cmd=["ffmpeg","-nostdin","-loglevel","error","-n","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-framerate","24","-i","-",
         "-i",str(wav),"-map","0:v","-map","1:a","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
         "-c:v","h264_nvenc","-preset","p5","-tune","hq","-rc","vbr","-cq","17","-b:v","0","-g","48",
         "-colorspace","bt709","-color_trc","bt709","-color_primaries","bt709",
         "-c:a","aac","-ar","48000","-b:a","192k","-movflags","+faststart",str(mp4)]
    clock=time.monotonic()
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for t in ts:
            print(t["key"],t["first"],round(time.monotonic()-clock,2),flush=True)
            for n in range(t["first"],t["last"]):
                im=frame(t,n,ed)
                proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError("encode failed")
    write(stage/"timeline.json",public(tl))
    write(stage/"text.json",list(AUDIT.values()))
    stage.rename(dest)
    print(record(dest/mp4.name),flush=True)
if __name__=="__main__":
    ed=sys.argv[1]
    tl,ts=plan(ed)
    preview(ed,ts)
    if "--render" in sys.argv:render(ed,tl,ts)
