"""Render from edit.json; each scene gets a private, immutable intermediate file."""
import time
from concurrent.futures import ProcessPoolExecutor
from art import *
def cut(task):
    r,folder=task
    k0=r['first']
    samples=read_voice(HOME/r['voice_path'])
    path=folder/f"cut-{r['idx']:02}.mp4"
    cmd=['ffmpeg','-nostdin','-v','error','-n','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','24','-i','pipe:0','-an',
        '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
        '-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','vbr','-cq','18','-b:v','0','-maxrate','8500k','-bufsize','14M','-g','48','-bf','2','-video_track_timescale','24000',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        try:
            for k in range(k0,r['last']):
                offset=round((k/FPS-r['start'])*SR)
                area=samples[max(0,offset-300):max(0,offset+1100)]
                v=float(np.mean(area**2)**.5) if len(area) else 0.
                level=0 if v<.009 else min(1,.20+v*7.)
                frame=draw(r,k,level)
                enc.stdin.write(frame.tobytes())
        finally:enc.stdin.close()
        if enc.wait():raise RuntimeError(path)
    return path.name
def encode(version):
    meta=load(HERE/'edit.json')
    folder=REN/version
    folder.mkdir(exist_ok=False)
    start=time.monotonic()
    with ProcessPoolExecutor(max_workers=3) as pool:
        items=[]
        for f in pool.map(cut,[(r,folder) for r in meta['turns']]):
            print(f,round(time.monotonic()-start),flush=True)
            items.append("file '"+f+"'")
    (folder/'order.txt').write_text('\n'.join(items)+'\n',encoding='ascii')
    subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-f','concat','-safe','1','-i',str(folder/'order.txt'),'-i',str(AUD/'master/mix.wav'),
        '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-metadata','title=ChatGPTとClaude Codeの進化 2026年の12選',str(folder/(NAME+'.mp4'))],check=True)
if __name__=='__main__':encode(sys.argv[1])
