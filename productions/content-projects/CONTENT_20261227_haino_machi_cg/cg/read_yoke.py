"""C24. Record relative transforms of the two wrists, and the trouser volume at the hem."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from junction_probe import *

def collect():
    base=BUILD/'gale01'/'24.blend'
    folder=CACHE/'cast'/'look_back02'
    path=folder/'clearance.npz'
    if path.exists():
        assert np.load(path)['src']==sha(base)
        return
    bpy.ops.wm.open_mainfile(filepath=str(base),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    chest=s.objects['Pullover • shaped back'].parent
    dg=bpy.context.evaluated_depsgraph_get()
    bones=[s.objects[side+' • wrist'] for side in 'RL']
    pants=[s.objects['Cargo trousers • '+side] for side in 'RL']
    T=[];items=[]
    for f in range(1,121):
        s.frame_set(f)
        inv=chest.matrix_world.inverted()
        T.append([np.array(inv@o.matrix_world) for o in bones])
        legs=[]
        for o in pants:
            ev=o.evaluated_get(dg)
            legs.append(data(ev.data,np.array(inv@ev.matrix_world)))
        items.append(np.concatenate(legs))
    A=np.array(items,'f')
    mask=A[:,:,2].max(0)>-.124
    print('Read',A.shape,np.count_nonzero(mask),np.array(T).shape)
    assert np.isfinite(A).all()
    np.savez_compressed(path,src=sha(base),pants=A[:,mask],wrist=np.array(T))
if __name__=='__main__':collect()
