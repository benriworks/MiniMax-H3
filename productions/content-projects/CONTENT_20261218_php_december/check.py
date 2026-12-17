"""Full decode and audio measurements. Check the actual MP4 at every subtitle page."""
import cv2,math,json,sys,subprocess,platform
from base import OUT,HERE,ROOT,write,record,data,digest
from PIL import Image,ImageDraw,__version__ as pillow
from sound import loudness
from edit import plan,FPS,public
from art import frame,FONT,SHOTS
from voice import verified
import numpy as np
import importlib.metadata as md

def check(ed):
    dest=OUT/ed
    film=dest/f"php-december-{ed}.mp4"
    tl,ts=plan(ed)
    assert public(tl)==data(dest/"timeline.json")
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(film)]))
    v,a=probe["streams"]
    assert (v["width"],v["height"],v["r_frame_rate"],v["codec_name"],v["pix_fmt"])==(1920,1080,"24/1","h264","yuv420p")
    assert a["codec_name"]=="aac" and a["channels"]==2 and int(a["sample_rate"])==48000
    assert abs(float(a["duration"])-float(v["duration"]))<.08
    assert int(v["nb_frames"])==tl["frames"]
    subprocess.run(["ffmpeg","-v","error","-xerror","-nostdin","-i",str(film),"-map","0","-f","null","-"],check=True)
    audio=loudness(film)
    lufs,peak=float(audio["input_i"]),float(audio["input_tp"])
    print("mix",lufs,peak,flush=True)
    assert -18<=lufs<=-14 and peak<=-1
    targets={}; captions=[]; c_end=0; srt=[]
    def stamp(t):
        tot=round(t*1000)
        return f"00:{tot//60000:02}:{tot//1000%60:02},{tot%1000:03}"
    for t in ts:
        for c in t["caps"]:
            assert c["start"]>=c_end-.001 and c["end"]>c["start"] and c["text"].count("\n")<=1
            c_end=c["end"]
            n=round((c["start"]+c_end)*FPS/2)
            targets[n]=t
            captions.append(n)
            srt.append(f'{len(srt)+1}\n{stamp(c["start"])} --> {stamp(c_end)}\n{c["text"]}')
        for n in [t["first"],t["last"]-1]:targets[n]=t
    (dest/f"php-december-{ed}.srt").write_text("\n\n".join(srt)+"\n",encoding="utf8")
    cap=cv2.VideoCapture(str(film))
    out=dest/"review";out.mkdir(exist_ok=True)
    sheet=Image.new("RGB",(4*382,math.ceil(len(captions)/4)*235),"#090f21")
    draw=ImageDraw.Draw(sheet)
    err=[];n=0
    while cap.grab():
        if n in targets:
            ok,bgr=cap.retrieve()
            assert ok
            img=Image.fromarray(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB))
            t=targets[n]
            expect=frame(t,n,ed)
            small=img.resize((480,270),Image.Resampling.BILINEAR)
            goal=expect.resize((480,270),Image.Resampling.BILINEAR)
            delta=cv2.absdiff(np.asarray(small),np.asarray(goal))
            err.append([n,round(delta.mean(),3),round(delta[226:].mean(),3)])
            assert err[-1][1]<4 and err[-1][2]<4,(n,err[-1])
            if n in captions:
                i=captions.index(n);x=i%4*382;y=i//4*235
                sheet.paste(img.resize((382,215)),(x,y))
                draw.text((x+5,y+216),f"{n/24:06.2f}s   {t['key']}   {n}","white")
                img.save(out/f"{n:04}-{t['key']}.jpg",quality=94)
        n+=1
    cap.release()
    assert len(err)==len(targets) and n==tl["frames"]
    sheet.save(out/"sample.jpg",quality=90)
    write(out/"frame-errors.json",err)
    takes=[record(verified(t["key"])) for t in ts]
    info=dict(edition=ed,video=record(film),captions=record(dest/f"php-december-{ed}.srt"),
        timeline=record(dest/"timeline.json"),duration=round(n/FPS,5),frames=n,pixels=[1920,1080],fps=24,
        audio=dict(format="AAC stereo 48000",audio_seconds=float(a["duration"]),integrated_lufs=lufs,dbtp=peak),
        angle="H.264 High, yuv420p, BT.709",caption_pages=len(captions),subtitle_and_cut_samples=len(err),
        decoded_full=True,max_480x270_mean_abs_rgb_error=max(x[1] for x in err),timings="source PCM + editorial holds",
        min_caption_seconds=round(min(c["end"]-c["start"] for t in ts for c in t["caps"]),3),
        takes=takes,counts_by_chapter=[len(c["turns"]) for c in tl["chapters"]],
        font=record(FONT,ROOT),music=data(dest/"sound.json"),userApproved=False,published=False,human_listen="pending",
        python=platform.python_version(),ffmpeg=subprocess.check_output(["ffmpeg","-version"]).decode().splitlines()[0],
        versions={n:md.version(n) for n in ("Pillow","numpy","budoux","playwright","markdown-it-py")},cv2=cv2.__version__)
    write(HERE/("qc-"+ed+".json"),info)
    print("validated",n,len(captions),len(err),info["min_caption_seconds"],info["video"],flush=True)
if __name__=="__main__":check(sys.argv[1])
