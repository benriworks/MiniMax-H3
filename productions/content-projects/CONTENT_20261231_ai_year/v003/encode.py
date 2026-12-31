"""Assemble a pre-synced sound opening and locked 24 fps cuts; use a fresh edition for revisions."""
from concurrent.futures import ProcessPoolExecutor
import time
from visual import *
from bridges import change
def render_take(args):
    cue,folder,codec=args
    path=folder/f"cut-{cue['idx']:02}.mp4"
    if path.exists():
        cap=cv2.VideoCapture(str(path))
        assert cap.get(cv2.CAP_PROP_FRAME_COUNT)==cue['last']-cue['first']+cue['bridge']
        cap.release()
        return path
    wav=read_voice(HOME/cue['voice_path'])
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-f','rawvideo','-s','1920x1080','-pix_fmt','rgb24','-r','24','-i','pipe:0',
         '-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v',codec]
    cmd+=(['-preset','p5','-tune','hq','-rc','vbr','-cq','19','-b:v','0','-maxrate','5700k','-bufsize','10M'] if codec=='h264_nvenc' else ['-crf','18','-preset','veryfast','-threads','4'])
    cmd+=['-g','48','-bf','2','-video_track_timescale','24000',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as process:
        try:
            for frame in range(cue['first'],cue['last']):
                k=round((frame/FPS-cue['start'])*SR)
                region=wav[max(0,k-300):max(0,k+1100)]
                v=float(np.mean(region**2)**.5) if len(region) else 0.
                level=0 if v<.009 else min(1,.20+v*7.0)
                im=segment(cue,frame,level)
                process.stdin.write(im.tobytes())
            for k in range(cue['bridge']):
                process.stdin.write(change(im,cue['month']+1,k).tobytes())
        finally:process.stdin.close()
        if process.wait()!=0:raise RuntimeError(path)
    return path

def render(edition='a',codec='h264_nvenc'):
    data=load(HERE/'timeline.json')
    tmp=REN/edition
    tmp.mkdir(exist_ok=True)
    intro=REN/'opening/intro.mp4'
    assert sha(intro)=='32fd2645ed187dd36119af1c70d1d0f9b70adee99125ea4f1c38cf97872fd8f8'
    if not (tmp/'intro.mp4').exists():os.link(intro,tmp/'intro.mp4')
    start=time.monotonic()
    with ProcessPoolExecutor(max_workers=3) as executor:
        cuts=["file 'intro.mp4'\n"]
        for path in executor.map(render_take,[(c,tmp,codec) for c in data['turns']]):
            print(path.name,round(time.monotonic()-start),flush=True)
            cuts.append(f"file '{path.name}'\n")
    (tmp/'list.txt').write_text(''.join(cuts),encoding='ascii')
    subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-f','concat','-safe','1','-i',str(tmp/'list.txt'),'-i',str(AUD/'master/mix.wav'),
        '-map','0:v','-map','1:a','-c:v','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-metadata','title=ChatGPTとClaude Codeの進化 2026年版',str(tmp/(NAME+'.mp4'))],check=True)

if __name__=='__main__':render(*sys.argv[1:])
