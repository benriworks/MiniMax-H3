"""Prepare private 4K playback copies under the file transfer ceiling, reusing the AAC."""
from pathlib import Path
import subprocess,sys,hashlib,json
def audio_hash(f):
    return subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-map','0:a','-c:a','copy','-f','hash','-']).decode().strip()

def main(base):
    out=base/'Exports/v002'
    p=out/'screening'
    p.mkdir(exist_ok=True)
    for part,rate in [('night',17300),('morning',20000),('full',9300)]:
        master=out/f'{part}.mp4'
        copy=p/f'{part}-4k.mp4'
        if not copy.exists():
            subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-i',str(master),
                 '-map','0:v','-map','0:a','-c:v','h264_nvenc','-preset','p6','-tune','hq','-rc','vbr','-multipass','fullres',
                 '-b:v',f'{rate}k','-maxrate',f'{int(rate*1.07)}k','-bufsize',f'{rate}k',
                 '-rc-lookahead','24','-spatial-aq','1','-aq-strength','7','-bf','3','-g','48',
                 '-c:a','copy','-movflags','+faststart',str(copy)],check=True)
        assert audio_hash(master)==audio_hash(copy)
        print(part,copy.stat().st_size,flush=True)
        assert copy.stat().st_size<100*1024**2

if __name__=='__main__':main(Path(sys.argv[1]))
