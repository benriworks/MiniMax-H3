"""Reduce the deformed sweater to a set of contact sections. Read-only."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import numpy as np,bpy
from switch_probe import samples

def sections(n,tag):
    file=BUILD/tag/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    body=s.objects['Expression | nagi'].parent.parent
    g=[s.objects[f'Fleece • folds {k}'] for k in [-1,1]]
    for o in g:
        for m in o.modifiers:
            if m.type=='SUBSURF':m.show_viewport=False
    dg.update()
    controls=[];ranges=[];extra=[]
    for f in range(1,121):
        s.frame_set(f)
        h=body.matrix_world.inverted()
        sections=np.stack([samples(o,dg,h).reshape(-1,48,3)*.001 for o in g])
        center=sections.mean(2)
        r=np.linalg.norm(sections-center[:,:,None],axis=-1)
        controls.append(center)
        ranges.append(np.percentile(r,98,axis=2))
        extra.append(sections[:,::2,::2])
        if f%40==0:print('Advection',f,flush=True)
    folder=CACHE/'cast'
    target=folder/f'wear_{n:02d}_{tag}.npz'
    assert not target.exists()
    np.savez_compressed(target,controls=controls,radius=ranges,samples=np.array(extra,'f'),source=sha(file))
    print('Wear',np.shape(controls),flush=True)
if __name__=='__main__':
    for x in sys.argv[sys.argv.index('--')+1:]:
        n,tag=x.split(':')
        sections(int(n),tag)
