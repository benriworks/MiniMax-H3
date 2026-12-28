"""Local reference for fine skin detail. Nothing from a remote service is fetched."""
from config import *
import subprocess,shutil
def still(n,f):
    target=SOURCE/f'skin-{n}-{f:04}.png'
    if not target.is_file():
        j=limits(n)[0]+f-1
        subprocess.run(['ffmpeg','-v','error','-threads','3','-ss',f'{j/24:.9f}','-i',str(MASTER),
                    '-map','0:v:0','-frames:v','1','-vf','scale=in_color_matrix=bt709:out_range=full',
                    '-compression_level','4','-n',str(target)],check=True)
    return dict(shot=n,frame=f,name=target.name,bytes=target.stat().st_size,sha256=sha(target))
if __name__=='__main__':
    jput(SOURCE/'skin.json',[still(7,34),still(9,100),still(22,1),still(29,1),still(35,1)])
