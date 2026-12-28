"""Extract the relaxed arm, fingers and forward surface of the trousers, C13."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hand_probe import arrays,region
from cvplayer import *

def read(tag):
    src=BUILD/tag/'13.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    body=s.objects['Sweatshirt'].parent
    arm=s.objects['Glove and fingertip • L']
    belt=next(o for o in body.parent.children if o.name.startswith('Cargo trousers • L'))
    vi=region(arm)
    for o in (belt,arm):
        for m in o.modifiers:
            if m.type=='SUBSURF':m.show_viewport=False
    dg=bpy.context.evaluated_depsgraph_get()
    hand=[];pants=[];matrix=[];rig=[]
    for f in range(1,121):
        s.frame_set(f)
        h=body.matrix_world.inverted()
        a=arm.evaluated_get(dg);b=belt.evaluated_get(dg)
        matrix.append(np.array(h@a.matrix_world))
        rig.append(np.array(body.parent.matrix_world.inverted()@body.matrix_world))
        hand.append(arrays(a))
        T=np.array(h@b.matrix_world)
        pants.append(arrays(b)@T[:3,:3].T+T[:3,3])
    out=DATA/f'swing_13_{tag}.npz'
    assert not out.exists() and len(vi)==len(hand[0])
    np.savez_compressed(out,arm=hand,groups=vi,pose=matrix,pants=np.float32(pants),rig=rig,hash=sha(src))
    print('Written',out.name,np.shape(hand),np.shape(pants))
if __name__=='__main__':read(sys.argv[-1])
