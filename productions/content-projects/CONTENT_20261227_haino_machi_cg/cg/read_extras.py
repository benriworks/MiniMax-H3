"""Track each fully modelled background rig and its face in C18."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from read_performance import *

def order():
    faces=[o for o in bpy.data.collections['The infected'].all_objects if o.name.startswith('Expression | sick')]
    bpy.context.scene.frame_set(1)
    faces.sort(key=lambda o:o.matrix_world.translation.x)
    assert len(faces)==4
    return faces

def scan_crowd():
    tag='r60g'
    path=BUILD/tag/'18.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    people=order();lens=[];H=[];mesh=[];basis=[]
    for obj in people:
        v=np.empty(len(obj.data.vertices)*3,np.float32)
        obj.data.vertices.foreach_get('co',v);basis.append(v.reshape(-1,3))
    cam=scene.camera
    for f in range(1,121):
        scene.frame_set(f)
        lens.append(1920*cam.data.lens/cam.data.sensor_height)
        assert abs(cam.data.shift_x)+abs(cam.data.shift_y)<1e-5
        current=[];view=[]
        for j,obj in enumerate(people):
            view.append(np.diag([1.,-1.,-1.,1.])@np.array(cam.matrix_world.inverted()@obj.matrix_world))
            full=basis[j].copy()
            x=np.empty(full.size,np.float32)
            for slot in list(obj.data.shape_keys.key_blocks)[1:]:
                if slot.value:
                    slot.data.foreach_get('co',x);full+=slot.value*(x.reshape(-1,3)-basis[j])
            current.append(full)
        H.append(view);mesh.append(current)
    np.savez_compressed(CACHE/'cast'/'extras_view18.npz',lens=lens,H=H,mesh=mesh,basis=basis,
           uid=sha(path),code=tag,order=[o.name for o in people])
    print('Four rigs •',np.asarray(mesh).shape,'lens',lens[0],flush=True)

if __name__=='__main__':scan_crowd()
