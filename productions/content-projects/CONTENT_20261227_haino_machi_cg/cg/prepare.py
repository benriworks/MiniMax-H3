"""Verify reference clip mapping. Extract reference frames for visual review only."""
from config import *
from subprocess import run,check_output
import zipfile,struct
def ff(*args):
    return run(['ffmpeg','-v','error','-nostdin','-n',*map(str,args)],check=True)
def prepare():
    assert sha(MASTER)=='4f63b370dffa574c6bfcbc0b45c35124c1334be92809b4734fe22ba5506f806f'
    cuts=jget(MEDIA/'review/full-180s-v06-raw/render.json')['cuts']
    assert len(cuts)==36
    shots=[]
    for i,c in enumerate(cuts,1):
        a,b=limits(i)
        path=MEDIA/c['path']
        assert sha(path)==c['sha256']
        shots.append(dict(n=i,name=labels[i-1],start=a,stop=b,length=b-a,
                    source_in=24 if i==33 else 0,bytes=path.stat().st_size,**c))
    assert sum(x['length'] for x in shots)==4296
    jput(SOURCE/'mapping.json',dict(reference=MASTER.name,sha256=sha(MASTER),bytes=MASTER.stat().st_size,
         fps=24,frames=4296,cuts=shots))
    if not (SOURCE/'master.m4a').exists():
        ff('-i',MASTER,'-map','0:a:0','-c:a','copy',SOURCE/'master.m4a')
    if not (REF/'reel01.jpg').exists():
        ff('-i',MASTER,'-vf','fps=2,scale=144:256:flags=lanczos,tile=10x4:padding=2:margin=2:color=black','-q:v','2','-an',REF/'reel%02d.jpg')
    if not (REF/'anchor.png').exists():
        ff('-ss',90,'-i',MASTER,'-frames:v',1,'-update',1,REF/'anchor.png')
    if not (SOURCE/'voice.wav').exists():
        ff('-i',MASTER,'-map','0:a:0','-ac',1,'-ar',24000,'-t','179',SOURCE/'voice.wav')
    motions={}
    for name in ['TrioStride_20261219/Review/StrideJump_VRMA.zip','TrioGaitB_20261221/Review/Gait_VRMA.zip']:
        with zipfile.ZipFile(ASSETS/'artifacts'/name) as z:
            assert z.testzip() is None
            for f in z.namelist():
                if not f.startswith("Midnight/") or not f.endswith('.vrma'):continue
                b=z.read(f); sz=struct.unpack_from('<I',b,12)[0]; obj=json.loads(b[20:20+sz])
                raw=b[28+sz:]
                def read(idx):
                    ac=obj['accessors'][idx]; v=obj['bufferViews'][ac['bufferView']]
                    assert ac['componentType']==5126
                    count={'SCALAR':1,'VEC3':3,'VEC4':4}[ac['type']]
                    stride=v.get('byteStride',count*4)
                    offset=v.get('byteOffset',0)+ac.get('byteOffset',0)
                    return [list(struct.unpack_from('<'+'f'*count,raw,offset+i*stride)) for i in range(ac['count'])]
                anim=obj['animations'][0]
                bones={v['node']:k for k,v in obj['extensions']['VRMC_vrm_animation']['humanoid']['humanBones'].items()}
                take={}
                for c in anim['channels']:
                    tt=c['target']; s=anim['samplers'][c['sampler']]
                    if tt['node'] not in bones: continue
                    take[bones[tt['node']]+'.'+tt['path']]=dict(t=[a[0] for a in read(s['input'])],data=read(s['output']))
                motions[Path(f).stem]=take
            if 'gait-motion.LICENSE.txt' in z.namelist():
                (SOURCE/'gait-motion.LICENSE.txt').write_bytes(z.read('gait-motion.LICENSE.txt'))
    jput(SOURCE/'motion.json',motions)
    print('source integrity verified',len(shots),list(motions.keys()))
if __name__=='__main__': prepare()
