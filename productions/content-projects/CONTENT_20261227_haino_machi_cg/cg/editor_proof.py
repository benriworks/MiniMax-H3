"""Stage preview corrections and compare fresh renders of old and new archives.

Both archives have the same relationship to the FX directory. The selected
images are tiny deterministic render tests, not evidence of full-film quality.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from delivery_scene import *
from preview_visibility import drift
import numpy as np

def trial(p,c,times,folder):
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=configured(c)
    configure(s,108,2,'cpu')
    s.cycles.use_denoising=False
    s.render.use_persistent_data=True
    s.cycles.seed=1001
    s.render.resolution_y=192
    s.render.use_overwrite=False
    keep=[]
    for f in times:
        fpath=folder/(p.parent.name+f'_{f:03d}.png')
        if fpath.is_file():raise FileExistsError(fpath)
        s.frame_set(f)
        s.render.filepath=str(fpath)
        bpy.ops.render.render(scene=s.name,write_still=True)
        img=bpy.data.images.load(str(fpath),check_existing=False)
        assert tuple(img.size)==(108,192)
        data=np.empty(108*192*4,np.float32);img.pixels.foreach_get(data)
        assert np.isfinite(data).all()
        keep.append(data.reshape(-1,4)[:,:3].copy())
        bpy.data.images.remove(img)
    return np.array(keep)

def process(c,label):
    name=stamp(c)
    old=directory(False)/(name+'.blend')
    out=PROJ/('Camera_'+label);out.mkdir(exist_ok=True)
    fresh=out/old.name
    qa=QC/'portable'/label/c.code;qa.mkdir(exist_ok=True,parents=True)
    b=jget(QC/'portable'/('C'+c.ident+'.json'))
    assert sha(old)==b['destination_sha256']
    assert b['source_sha256']==sha(c.scene) and c.checked(True)
    check=jget(QC/'portable/editor1'/f'{c.code}.json')
    assert check['sha']==b['destination_sha256'] and check['items']
    report=qa/'proof.json'
    if report.exists():
        assert jget(report)['new']==sha(fresh)
        return
    expected=pack(c,fresh,False) if not fresh.exists() else None
    new=validate(c,fresh,expected,False)
    assert new['visibility_repairs']==len(check['items'])
    for k in ('objects','mesh_count','cameras','key_blocks','armatures','packed','volumes','frames','external','source_sha256'):
        assert new[k]==b[k],(name,k,new[k],b[k])
    frames={2:[46,47],31:[1,47,112],7:[101],22:[67],35:[73],21:[60]}.get(c.n,[c.length//2])
    x=trial(old,c,frames,qa)
    y=trial(fresh,c,frames,qa)
    diff=np.abs(x-y)
    details=dict(shot=c.n,before=sha(old),new=sha(fresh),count=new['visibility_repairs'],
                 frames=frames,width=108,height=192,identical=np.array_equal(x,y),
                 difference=float(diff.mean()),peak=float(diff.max()),checked=new)
    print('RGB',c.ident,frames,details['identical'],details['difference'],details['peak'],flush=True)
    if not np.array_equal(x,y):raise ValueError('Recheck differences')
    jput(report,details)
if __name__=='__main__':
    label,shots=sys.argv[sys.argv.index('--')+1:]
    assert label.isalnum()
    for n in map(int,shots.split(',')):process(CUTS[n],label)
