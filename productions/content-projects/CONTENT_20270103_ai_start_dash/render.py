"""Frame-accurate 24 fps render. Pass a fresh short edition key for each export."""
from layout import *
from art import assemble
from PIL import Image
import cv2, numpy as np, subprocess as sp, wave, time, shutil
def prep(d):
    with wave.open(str(d/'dialogue.wav')) as f:
        assert f.getframerate()==48000
        data=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype('f')/32768
        rms=(data.reshape(DUR*FPS,-1)**2).mean(1)**.5
    return read(d/"timeline.json"),np.clip(rms*5,0,1)
def getctx(lines,t):
    for line in lines:
        for q in line['pages']:
            if q['start']<=t<q['end']:
                return q['text'],line['speaker']
    return None,None
def pixel_frames(d,preview=False):
    lines,rms=prep(d)
    cap=cv2.VideoCapture(str(OPEN));assert cap.get(7)==168
    tick=time.time()
    for i in range(DUR*FPS):
        t=i/FPS
        op=None
        if t<7 or 21.84<=t<27:
            if i==525:cap.set(1,29)
            ok,frame=cap.read();assert ok,i
            op=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
        txt,who=getctx(lines,t)
        if preview and i%24!=14:continue
        v=assemble(t,op,txt,who,float(rms[i]))
        assert v.mode=='RGB' and v.size==(1080,1920)
        yield i,v
        if i%240==0:print('render',i,int(time.time()-tick),flush=True)
    cap.release()
def emit(name,mix):
    d=R/name;d.mkdir(exist_ok=False)
    src=AU/mix;dest=d/'AI-Start-Dash.mp4'
    # RGB -> limited range BT.709 once at final encode.
    encoder=['-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','vbr','-cq','16','-b:v','0','-g','48']
    if os.getenv('DASH_CPU'):encoder=['-c:v','libx264','-preset','veryfast','-crf','15','-threads','5','-g','48']
    args=['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','pipe:0','-i',str(src/'master.wav'),
        '-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
        *encoder,'-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
        '-c:a','aac','-b:a','256k','-ar','48000','-metadata','title=AIでスタートダッシュ！','-movflags','+faststart',str(dest)]
    with sp.Popen(args,stdin=sp.PIPE) as pipe:
        try:
            for i,v in pixel_frames(src):
                pipe.stdin.write(v.tobytes())
        finally:
            pipe.stdin.close()
        assert pipe.wait()==0 and i==DUR*FPS-1
    shutil.copyfile(src/'captions.srt',d/'AI-Start-Dash.ja.srt')
    write(d/'edit.json',dict(mix=mix,frames=i+1,encoder=encoder))
    print(dest)
if __name__=='__main__':emit(sys.argv[1],sys.argv[2])
