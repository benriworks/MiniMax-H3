"""Read local surfaces from the fitted sleeve in seated poses."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trail_probe import *

def run(tag):
    source=BUILD/tag/'23.blend'
    out=CACHE/'cast'/f'clearance23_{tag}.npz'
    assert not out.exists()
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();o=s.objects
    chest=o['Sweatshirt'].parent
    fs=[1,54,58,60,62,64,66,68,71,74,81,89,98,108,117,120]
    parts=dict(leg=next(x for x in chest.parent.children if x.name.startswith('Cargo trousers • L')),hand=o['Glove and fingertip • L'],hood=o['Hood • pull back'],
               shirt=o['Fleece • diagonal pleats'],arm=o['Fleece • folds 1'])
    snap={'frames':np.array(fs),'sha':sha(source)}
    for f in fs:
        s.frame_set(f)
        w=np.array(chest.matrix_world.inverted())
        wrist=w@np.array(o['L • wrist'].matrix_world)
        snap[f'W{f}']=wrist
        for k,obj in parts.items():
            now=obj.evaluated_get(dg)
            co=np.empty(len(now.data.vertices)*3,np.float32)
            now.data.vertices.foreach_get('co',co)
            if k=='arm':
                # Rest coordinates for the upper part only
                weights=now.vertex_groups[0]
                ids=np.fromiter((v.index for v in now.data.vertices if any(p.group==0 and p.weight>.99 for p in v.groups)),int)
                co=co.reshape(-1,3)[ids]
            if k=='shirt':co=co.reshape(-1,3)[::4]
            T=w@np.array(now.matrix_world)
            u=co.reshape(-1,3)@T[:3,:3].T+T[:3,3]
            if k=='hand':u=(u-wrist[:3,3])@wrist[:3,:3]
            if k=='shirt':u=u[(u[:,1]<.0)&(u[:,2]>.152)]
            snap[f'{k}{f}']=u.astype('f')
        print(f,len(snap[f'arm{f}']),len(snap[f'shirt{f}']),flush=True)
    np.savez_compressed(out,**snap)
if __name__=='__main__':run(sys.argv[-1])
