"""Re-open an exported .blend, render in a fresh CPU process and compare to the raw take.

Never writes in the export folder. The H.264 grade, overlays and sequencer
are checked separately. Compare at a common small scale since CPU vs GPU,
render dimensions, ray counts, adaptive sampling and denoising differ.
"""
from pathlib import Path
import sys,os,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reel import *
from portable_cache import SEQ

FRAMES_TO_CHECK=[87,42,60,70,74,65,116,38,70,62,92,72,
                 56,87,78,59,77,81,78,75,67,73,67,68,
                 76,63,76,45,48,28,90,48,48,45,74,79]
PROOFS=QC/'render-from-edit'
W,H=288,512
def paths(n):
    c=CUTS[n]
    f=FRAMES_TO_CHECK[n-1]
    assert 1<=f<=c.length
    stage=PROJ/'Shots'/f'C{c.ident}.blend'
    log=jget(QC/'portable'/f'C{c.ident}.json')
    assert log['tag']==c.tag and log['shot']==n and log['frames']==c.length
    assert log['destination_sha256']==sha(stage) and log['source_sha256']==sha(c.scene)
    spp=12 if n in SEQ else 8
    folder=PROOFS/(c.ident+'-'+log['destination_sha256'][:12]+f'-{spp}')
    return c,f,stage,folder,spp

def bake(n):
    from delivery_scene import configured,bpy
    from renderlib import still
    c,f,stage,folder,spp=paths(n)
    assert not folder.is_relative_to(DST)
    bpy.ops.wm.open_mainfile(filepath=str(stage),load_ui=False,use_scripts=False)
    scene=configured(c)
    before=sha(stage)
    scene.render.resolution_x=W
    scene.render.resolution_y=H
    scene.cycles.samples=spp
    scene.cycles.device='CPU'
    scene.cycles.denoising_use_gpu=False
    scene.render.use_persistent_data=False
    file=folder/f'{f:04d}.png'
    if file.exists():raise FileExistsError(file)
    still(scene,[f],folder)
    assert sha(stage)==before
    jput(folder/'cpu.json',dict(blender=bpy.app.version_string,scene=before,shot=n,frame=f,
                               samples=spp,render_sha256=sha(file),device=scene.cycles.device))

def examine(n,launch):
    import numpy as np,cv2 as cv
    cv.setNumThreads(2)
    c,f,stage,folder,spp=paths(n)
    assert c.checked(True)
    file=folder/f'{f:04d}.png'
    meta=folder/'cpu.json'
    folder.mkdir(parents=True,exist_ok=True)
    if launch and not meta.is_file():
        args=[BLENDER,'-b','--factory-startup','--disable-autoexec','-t','6',
              '--python-exit-code','1','-P',str(Path(__file__).resolve()),'--','bake',str(n)]
        flags=sp.BELOW_NORMAL_PRIORITY_CLASS if os.name=='nt' else 0
        print('START',c.ident,'f',f,flush=True)
        with (folder/'blender.log').open('a',encoding='utf8') as dest:
            sp.run(args,stdout=dest,stderr=sp.STDOUT,creationflags=flags,check=True)
    md=jget(meta)
    assert md['shot']==n and md['frame']==f and md['device']=='CPU' and md['samples']==spp
    assert md['render_sha256']==sha(file) and md['scene']==sha(stage)
    old=c.path(f)
    a=cv.imread(str(old));b=cv.imread(str(file))
    assert a.shape==(1920,1080,3) and b.shape==(H,W,3)
    def small(m):return cv.resize(m,(W//2,H//2),interpolation=cv.INTER_AREA)
    def luma(rgb):return cv.cvtColor(rgb,cv.COLOR_BGR2GRAY)
    a=small(a);b=small(b)
    u,v=luma(a),luma(b)
    diff=cv.absdiff(a,b)
    err=cv.absdiff(u,v)
    correlation=float(np.corrcoef(u.ravel(),v.ravel())[0,1])
    p99=float(np.percentile(err,99))
    data=dict(**md,source=sha(old),luma_mae=round(float(err.mean()),4),luma_p99=round(p99,3),
              rgb_mae=round(float(diff.mean()),4),luma_pearson=round(correlation,6),
              max_block_mae=round(float(cv.blur(err.astype('f'),(16,16)).max()),4))
    print(c.code,'Y',data['luma_mae'],'P99',data['luma_p99'],'corr',data['luma_pearson'],
          'window',data['max_block_mae'],flush=True)
    result=folder/'delta.json'
    if result.exists():assert jget(result)==data
    else:jput(result,data)
    return data

def report():
    rows=[examine(n,False) for n in CUTS]
    m=dict(render=[W,H],measure=[W//2,H//2],checks=rows)
    f=PROOFS/'results.json'
    if f.exists():assert jget(f)==m
    else:jput(f,m)
    for name,fun in [('luma_pearson',min),('luma_mae',max),('rgb_mae',max),('max_block_mae',max)]:
        chosen=fun(rows,key=lambda a:a[name])
        print(name,chosen['shot'],chosen[name])
    from match import tile
    for start in (1,13,25):
        files=[]
        for n in range(start,start+12):
            c,f,_,folder,_=paths(n)
            files.extend([c.path(f),folder/f'{f:04d}.png'])
        sheet=PROOFS/f'render-pairs-{start:02d}.jpg'
        if not sheet.exists():tile(files,sheet,w=162,h=288)
    return m
def main(args):
    if not __debug__:raise RuntimeError('Use Python with assertions enabled')
    if args==['check']:report();return
    if not args:raise ValueError('Select shot numbers or check')
    t0=time.perf_counter()
    for n in map(int,args):
        examine(n,True)
        print('ELAPSED',round(time.perf_counter()-t0,2),flush=True)
if __name__=='__main__':
    if '--' in sys.argv:
        act,arg=sys.argv[sys.argv.index('--')+1:]
        assert act=='bake'
        bake(int(arg))
    else:main(sys.argv[1:])
