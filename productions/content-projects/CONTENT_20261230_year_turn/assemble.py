"""Mux each solo film; join silent pictures and sample-exact PCM before making one AAC."""
from pathlib import Path
import argparse,json,subprocess
from scipy.io import wavfile
import numpy as np
import shutil
from rushes import sheet

H=Path(__file__).resolve().parent
def ff(args):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-n']+list(map(str,args)),check=True)
def assemble(base,v):
    r=base/'Renders'/v
    out=base/'Exports'/v
    out.mkdir(exist_ok=True,parents=True)
    fs=base/'Frames'/v
    fs.mkdir(exist_ok=True,parents=True)
    lst=r/'join.ffconcat'
    lst.write_text("ffconcat version 1.0\nfile night-picture.mp4\nduration 42.000\nfile morning-picture.mp4\nduration 36.000\n",encoding='ascii')
    raw=[wavfile.read(r/(name+'-mix.wav')) for name in ['night','morning']]
    assert [len(x) for hz,x in raw]==[42*48000,36*48000]
    with (r/'full-mix.wav').open('xb') as file:
        wavfile.write(file,48000,np.vstack([x for hz,x in raw]))
    for part,n in [('night',42),('morning',36),('full',78)]:
        pic=['-f','concat','-safe','1','-i',lst] if part=='full' else ['-i',r/(part+'-picture.mp4')]
        dest=out/(part+'.mp4')
        ff(pic+['-i',r/(part+'-mix.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','224k','-ar','48000','-movflags','+faststart',dest])
        print(dest.name,dest.stat().st_size,flush=True)
        if v!='v001':
            for item in ['title','description']:
                name=part+'-'+item+'.txt'
                if (out/name).exists():raise FileExistsError(out/name)
                shutil.copyfile(H/'posting'/name,out/name)
        if part=='full':
            sheet(dest,fs/'transition.jpg',width=170,times=[40.75,41.67,41.958,42,42.25,43.25,44.65,45.1])
        else:
            sheet(dest,fs/(part+'-all.jpg'),count=n*2,width=138)
            sheet(dest,fs/(part+'-caps.jpg'),width=222,times=([2,6.9,9.3,11.4,16,19,24.4,27.5,29,31,33.6,35.6,36.5,37.75,39.75,41.9] if part=='night' else [1.3,3.4,5.5,7.9,10.4,14.9,16.9,18.98,19.6,20.1,22.8,24,26.4,29.7,32.7,34.67]))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('base',type=Path)
    p.add_argument('version')
    a=p.parse_args()
    assemble(a.base,a.version)
