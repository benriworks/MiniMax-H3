"""Obtain the control cage at the end of each contact solve, without any images."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from hand_probe import region

def read(tag):
    scene=BUILD/tag/'22.blend'
    bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    report={'source':sha(scene)}
    for side in 'RL':
        ob=s.objects['Hand • '+side]
        val=np.empty((s.frame_end,len(ob.data.vertices),3),np.float32)
        assert s.frame_end==len(ob.data.shape_keys.key_blocks)
        for i,k in enumerate(ob.data.shape_keys.key_blocks):
            k.data.foreach_get('co',val[i].ravel())
        report[side+'verts']=val
        report[side+'tags']=region(ob)
        report[side+'faces']=np.array([p.vertices[:] for p in ob.data.polygons if len(p.vertices)==4])
    out=DATA/f'controls_22_{tag}.npz'
    if out.is_file():raise FileExistsError(out)
    np.savez_compressed(out,**report)
    print('Contact controls',tag,val.shape,flush=True)

if __name__=='__main__':read(sys.argv[-1])
