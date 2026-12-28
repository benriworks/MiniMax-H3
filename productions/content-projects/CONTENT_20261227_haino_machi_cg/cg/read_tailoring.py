"""Read the animated drape guides from a posed, authoring-only sleeve pair."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *

def read(tag):
    n=4
    src=BUILD/tag/'04.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    chest=s.objects['Pullover • shaped back']
    rig=chest.parent
    layers=[s.objects['Fleece • folds '+str(i)] for i in (-1,1)]
    for o in layers:
        assert o.modifiers[-1].type=='SUBSURF'
        o.modifiers[-1].show_viewport=False
    dg=bpy.context.evaluated_depsgraph_get()
    def mesh0(obs):
        m=obs.data
        co=np.empty(3*len(m.vertices),dtype='f')
        m.vertices.foreach_get('co',co)
        return co.reshape(-1,3)
    sleeve=[]
    for f in range(1,121):
        s.frame_set(f)
        row=[]
        for o in layers:
            ev=o.evaluated_get(dg)
            pose=np.asarray(rig.matrix_world.inverted()@ev.matrix_world)
            co=mesh0(ev)
            row.append((co@pose[:3,:3].T+pose[:3,3]).reshape(-1,48,3))
        sleeve.append(row)
    q=np.asarray(sleeve,dtype='f')
    base=mesh0(chest).reshape(-1,144,3)
    bind=mesh0(layers[0]).reshape(-1,48,3)
    tags=np.array([p.material_index for p in layers[0].data.polygons][:-2]).reshape(-1,48)
    target=DATA/f'cloth_take04_{tag}.npz'
    if target.exists():raise FileExistsError(target)
    np.savez_compressed(target,base=base,arm=q,bind=bind,tags=tags,sha=sha(src),tag=tag)
    print('saved',target.name,base.shape,q.shape,bind.shape,tags.shape)
if __name__=='__main__':read(sys.argv[-1])
