"""Select a few stills per camera for multi-view skin textures. No video textures.
Only the face rectangle of the selected stills is made available to the material.
"""
from reconstruction import *
import subprocess, hashlib
def plates(n,forehead=False,turn=False):
    track=np.load(OUT/f'wrap_{n:02d}.npz')
    uv=track['uv']
    actual=np.flatnonzero(track['valid'])
    assert len(actual)
    root=ACTOR/('turn' if turn else 'forehead' if forehead else 'pigment')/f'{n:02d}'
    root.mkdir(parents=True,exist_ok=True)
    sources=[]
    bank={9:[6,15,47,64,101,119],13:[21,42,60,75,111]} if turn else SKIN
    for frame in bank[n]:
        f=int(actual[np.argmin(abs(actual-(frame-1)))])
        a=uv[f,:468]
        x0,y0=np.maximum(0,np.int32(a.min(0)-14)//2*2)
        if forehead:y0=max(0,y0-148)
        x1,y1=np.minimum((1080,1920),np.int32(a.max(0)+15)//2*2)
        x,y,w,h=map(int,(x0,y0,x1-x0,y1-y0))
        assert w>8 and h>8,(n,f,w,h)
        out=root/f'pigment-{f+1:04}-{x}-{y}-{w}-{h}.png'
        if not out.is_file():
            subprocess.run(['ffmpeg','-v','error','-nostdin','-threads','2','-ss',f'{(limits(n)[0]+f)/24:.9f}',
                            '-i',str(MASTER),'-frames:v','1','-filter_threads','2','-vf',
                            f'crop={w}:{h}:{x}:{y},scale=in_color_matrix=bt709:out_range=full',
                            '-compression_level','6','-update','1','-n',str(out)],check=True)
        img=cv.imread(str(out));assert img.shape[:2]==(h,w)
        sources.append(dict(shot=n,frame=f+1,x=x,y=y,width=w,height=h,path=out.relative_to(ACTOR).as_posix(),
                            sha256=sha(out),bytes=out.stat().st_size))
    record=root/'selected.json'
    if record.exists():assert jget(record)==sources
    else:jput(record,sources)
    print(n,'swatches',len(sources),'bytes',sum(s['bytes'] for s in sources),flush=True)
if __name__=='__main__':
    for spec in sys.argv[1:]:
        n,_,label=spec.partition(':')
        plates(int(n),label=='forehead',label=='turn')
