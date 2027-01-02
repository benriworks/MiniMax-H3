"""v002. Change only the title graphic and MP4 title, retaining the AAC stream."""
from render import pixel_frames
from layout import *
from art import intro
from itertools import islice
from PIL import Image
import subprocess as sp, cv2, json, shutil
TITLE="2027年はAIでスタートダッシュ！"
FULL="【ChatGPT・Claude】"+TITLE+"最初の作品を作る5つのステップ"
old=OUT/"AI-Start-Dash.mp4"
def ff(*args):
    sp.run(['ffmpeg','-v','error','-nostdin','-n',*map(str,args)],check=True)
def frames():
    cap=cv2.VideoCapture(str(OPEN))
    for i in range(168):
        ok,b=cap.read(); assert ok
        yield intro(Image.fromarray(cv2.cvtColor(b,cv2.COLOR_BGR2RGB)),i/FPS,lead="2027年はAIで")
    cap.release()
    # Re-render the first second of the dialogue from source to the 8 s IDR.
    for _,im in islice(pixel_frames(AU/'mix04'),168,192):yield im
def info(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def audio_hash(p):
    return sp.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a','-c:a','copy','-f','hash','-hash','sha256','-']).decode().strip()
def body_hash(p):
    return sp.check_output(['ffmpeg','-v','error','-xerror','-ss','8','-i',str(p),'-map','0:v','-an','-f','hash','-hash','sha256','-']).decode().strip()
def update(cut):
    assert digest(old)=='9df499b1a1a886d55cecd7a65e94cab5022fe8fb158bf22479f89a0a27d0e01f'
    assert (OUT/'YouTube-title.txt').read_text(encoding='utf-8-sig')==FULL
    d=MEDIA/'Renders/v002'/cut; d.mkdir(parents=True,exist_ok=False)
    dest=d/old.name
    args=['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','pipe:0',
          '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
          *read(R/'cut01/edit.json')['encoder'],'-color_range','tv','-colorspace','bt709','-color_trc','bt709',
          '-color_primaries','bt709','-an',str(d/'first.mp4')]
    with sp.Popen(args,stdin=sp.PIPE) as proc:
        for im in frames():proc.stdin.write(im.tobytes())
        proc.stdin.close()
        assert proc.wait()==0
    ff('-ss','8','-i',old,'-map','0:v','-an','-c:v','copy',d/'rest.mp4')
    (d/'join.txt').write_text("file 'first.mp4'\nduration 8.0\nfile 'rest.mp4'\n",encoding='ascii')
    ff('-f','concat','-safe','1','-i',d/'join.txt','-i',old,'-map','0:v:0','-map','1:a:0','-c','copy',
       '-metadata','title='+TITLE,'-movflags','+faststart',dest)
    q=info(dest)
    v,a=q['streams']
    assert q['format']['tags']['title']==TITLE
    print(v['nb_frames'],v['duration'],a['duration'],v['r_frame_rate'],flush=True)
    assert [v['width'],v['height'],v['nb_frames'],v['r_frame_rate']]==[1080,1920,'1416','24/1']
    assert max(abs(float(s['duration'])-59) for s in (v,a))<.01
    aud=audio_hash(old)
    assert aud==audio_hash(dest)
    body=body_hash(old)
    assert body==body_hash(dest)
    ff('-xerror','-i',dest,'-f','null','-')
    checks=dict(video_title=TITLE,upload_title=FULL,seconds=59,frames=1416,width=W,height=H,
                source=digest(old),aac_identical=aud,decoded_after_8s_identical=body,
                intro_source=digest(OPEN),output=digest(dest),bytes=dest.stat().st_size)
    print(checks,flush=True)
    write(d/'check.json',checks)
    out=MEDIA/'Exports/v002'; out.mkdir(exist_ok=False)
    for file in [dest,OUT/'YouTube-title.txt',OUT/'YouTube-description.txt',OUT/'AI-Start-Dash.ja.srt',OUT/'AI-Start-Dash-thumbnail.jpg']:
        shutil.copyfile(file,out/file.name)
        assert digest(file)==digest(out/file.name)
if __name__=='__main__':update(sys.argv[1])
