"""One cut list for production, editing, comparison, inspection and packaging."""
from config import *
from dataclasses import dataclass
import subprocess as sp
import math
FPS=24
TOTAL=4296
PLAN='''1:eve04:34 2:eve06:39 3:eve06:36 4:bias06:50 5:ebb3:44 6:amber06:42
7:turn9:54 8:roofF:44 9:cinch15:48 10:wind06:49 11:leap7:47 12:view10:46
13:knit14:48 14:r56i:38 15:r57e:39 16:step5:40 17:r59d:39 18:runman10:46
19:wire02:46 20:r62e:40 21:r63h:44 22:press10:54 23:rain6:48 24:harbor06:48
25:woven02:44 26:resin06:44 27:tilt6:46 28:mica03:54 29:signal6:54 30:satin06:54
31:stand13:54 32:ember05:54 33:oil10:54 34:oil10:54 35:weep5:54 36:gilt09:54'''
JOB='v01'
EDIT=CACHE/'edit'/JOB
QC=ROOT/'qa'/JOB
MOVIES=DST/'01_MOVIE'
PROJ=DST/'02_BLENDER'
RECORDS=DST/'03_GUIDE'
POST=DST/'04_YOUTUBE'
BLOG=DST/'05_ARTICLE'
CG=MOVIES/f'Hai-no-Machi_3DCG_{JOB}.mp4'
AB=MOVIES/f'Hai-no-Machi_COMPARISON_{JOB}.mp4'
TRACK='74fe449c1a4ce805b30bea119d9099839a29b1aa282f132af57f531ee2758444'
SOURCE_SHA='4f63b370dffa574c6bfcbc0b45c35124c1334be92809b4734fe22ba5506f806f'
BANDS={19:(414,1080),20:(546,820),21:(234,1450)}
AT={13:('3日前',60.3),25:('現在',120.3)}
GFX={**{n:ORIG/f'work/step1-news-parts/3-{n-12}-caption.png' for n in BANDS},
     **{n:ORIG/f'work/step2-titles-titles/title-{i}.png' for i,n in enumerate(AT)}}
@dataclass(frozen=True)
class Cut:
    n:int
    tag:str
    spp:int
    @property
    def code(self):return f'{self.n:02d}'
    @property
    def start(self):return limits(self.n)[0]
    @property
    def stop(self):return limits(self.n)[1]
    @property
    def length(self):return self.stop-self.start
    @property
    def name(self):return labels[self.n-1]
    @property
    def scene(self):return BUILD/self.tag/(self.code+'.blend')
    @property
    def preview(self):return DAILY/self.tag/self.code
    @property
    def frames(self):return FRAMES/self.tag/self.code
    @property
    def slate(self):return self.frames/'render.json'
    @property
    def ident(self):return f'{self.code}_{self.tag}'
    def checked(self,checkhash=False):
        if not self.slate.exists():return False
        b=jget(self.slate)
        if not b.get('status')=='checked':return False
        assert b['frames']==self.length and not b['missing'],self
        d=b['requested']['device']
        assert d in ('cpu','gpu') and b['requested']==dict(revision=self.tag,shot=self.n,width=1080,spp=self.spp,device=d,shutter=0),self
        if checkhash:assert b['project_sha']==sha(self.scene),self
        return True
    def path(self,frame=None,preview=False):
        return (self.preview if preview else self.frames)/(f'{frame:04d}.png' if frame else '%04d.png')
    def samples(self,k=3,preview=False):
        frames=sorted(int(x.stem) for x in (self.preview if preview else self.frames).glob('????.png'))
        if not frames:raise FileNotFoundError(self.preview if preview else self.frames)
        return [frames[round(i*(len(frames)-1)/(k-1))] for i in range(k)]
CUTS={int(n):Cut(int(n),r,int(k)) for n,r,k in (j.split(':') for j in PLAN.split())}
assert list(CUTS)==list(range(1,37)) and sum(c.length for c in CUTS.values())==TOTAL
def run(*args,**kw):
    return sp.run([str(s) for s in args],check=True,**kw)
def ff(*args,**kw):
    return run('ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-threads','3','-filter_threads','3','-filter_complex_threads','3',*args,**kw)
def inspect(p,full=False):
    cmd=['ffprobe','-v','error','-show_streams','-show_format','-of','json']
    if full:cmd+=['-count_frames']
    return json.loads(run(*cmd,p,stdout=sp.PIPE).stdout)
def audio_sha(path):
    return ff('-i',path,'-map','0:a:0','-c:a','copy','-f','hash','-hash','SHA256','-',stdout=sp.PIPE).stdout.decode().split('=')[-1].strip()
def tc(frame):
    s,f=divmod(frame,FPS)
    return f'{s//60:02d}:{s%60:02d}:{f:02d}'
def inventory():
    for c in CUTS.values():
        n=len(list(c.frames.glob('????.png')))
        print(c.code,c.tag,c.name,c.scene.is_file(),n,'ok' if c.checked() else '...')
if __name__=='__main__':inventory()
