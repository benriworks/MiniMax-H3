"""Measure the finished grip change in the camera gate after reopening a saved shot."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hand_probe import region,arrays
from config import *
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

def read(tag):
    path=BUILD/tag/'35.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    objects=[s.objects['Glove and fingertip • '+side] for side in 'RL']
    phone=next(q for q in s.objects if q.name.startswith('Phone |'))
    # Last loop on the control cage terminates in a rounded cap after
    # subdivision. Use the closest evaluated point in the same digit.
    ids=[[np.flatnonzero(region(o)==j)[-12:] for j in range(5)] for o in objects]
    for j,o in enumerate(objects):
        caps={frozenset(p.vertices[:]) for p in o.data.polygons if len(p.vertices)==12}
        assert all(frozenset(loop) in caps for loop in ids[j])
    groups=[region(o.evaluated_get(dg)) for o in objects]
    coords=[];actual=[]
    def pixel(v):
        u=world_to_camera_view(s,s.camera,v)
        assert u.z>0
        return u.x*405.,720.*(1.-u.y)
    for f in range(1,s.frame_end+1):
        s.frame_set(f)
        pts=[];positions=[]
        for j,obj in enumerate(objects):
            fine=obj.evaluated_get(dg)
            v=arrays(fine)
            coarse=np.empty(3*len(obj.data.vertices),np.float32)
            obj.data.shape_keys.key_blocks[f-1].data.foreach_get('co',coarse)
            coarse=coarse.reshape(-1,3)
            for digit in ([4,0,1] if not j else [0,4]):
                tip=coarse[ids[j][digit]].mean(axis=0)
                patch=v[groups[j]==digit]
                closest=patch[np.argmin(((patch-tip)**2).sum(axis=1))]
                positions.append(fine.matrix_world@Vector(closest))
                pts.append(pixel(positions[-1]))
        for x in [-.0365,.0365]:
            pts.append(pixel(phone.matrix_world@Vector((x,-.004,.07485))))
        pts.append(pixel(objects[0].matrix_world.translation))
        actual.append([np.asarray(o.matrix_world) for o in (phone,*objects)])
        coords.append(pts)
    s.frame_set(1)
    target=CACHE/'cast'/('transfer_read_'+tag+'.npz')
    np.savez_compressed(target,screen=np.array(coords),pose=np.array(actual),project=sha(path))
    print('Post-save measurement',len(coords),'frames',len(coords[0]),'anchors')
if __name__=='__main__':read(sys.argv[sys.argv.index('--')+1])
