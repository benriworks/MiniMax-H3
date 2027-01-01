"""Prepare a small set of uncaptioned landscape stills from our own video sources."""
from edit import *
from PIL import Image
import singularity
def stills():
    out=FR/'article02'
    out.mkdir(exist_ok=False)
    data=[]
    for version,clip,sec,top in [(OSRC,'greet',.121,514),(SRC,'world',3.3,372),(SRC,'lab',3.69,832),(SRC,'robots',3.32,1188)]:
        p=out/(clip+'.png')
        ff('-n','-loglevel','error','-ss',sec,'-i',version/clip/'source.mp4','-vf',f'crop=1440:810:0:{top}','-frames:v',1,p)
        data.append(dict(name=p.name,source=version.name,sec=sec,crop=[0,top,1440,810],bytes=p.stat().st_size,sha256=digest(p)))
    p=out/'singularity.png'
    singularity.frame(5.08,10.51).crop((0,405,1080,1134)).save(p)
    data.append(dict(name=p.name,source='singularity.py',sec=5.08,crop=[0,405,1080,729],bytes=p.stat().st_size,sha256=digest(p)))
    save(HERE/'article-images.json',data)
if __name__=='__main__':stills()
