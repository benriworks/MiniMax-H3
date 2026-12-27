"""Measure the control surface of the moving hood, before subdivision."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import bpy,numpy as np
def prepare(tag):
    path=BUILD/tag/'04.blend'
    target=CACHE/'cast'/f'hood_04_{tag}.npz'
    if target.exists():
        assert np.load(target)['sha']==sha(path)
        return
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    hood=s.objects['Hood | stitched'];body=hood.parent
    for m in hood.modifiers:m.show_viewport=False
    out=[];bodyx=[]
    for f in range(1,s.frame_end+1):
        s.frame_set(f)
        o=hood.evaluated_get(dg)
        geom=o.data
        p=np.empty(len(geom.vertices)*3,dtype=np.float32)
        geom.vertices.foreach_get('co',p)
        out.append(p.reshape(-1,3));bodyx.append(np.array(hood.matrix_world))
    print(hood.name,body.name,len(out),len(out[0]),flush=True)
    assert len(out[0])==84*28+84*8*2+41*8*3
    np.savez_compressed(target,shell=out,body=bodyx,sha=sha(path))
if __name__=='__main__':prepare(sys.argv[-1])
