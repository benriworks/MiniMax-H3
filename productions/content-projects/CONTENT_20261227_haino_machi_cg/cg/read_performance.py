"""Extract the existing 3-D actor coordinate frames for a new constrained facial solve."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import bpy
import numpy as np
def person(n):
    return 'doctor' if n in (27,28,30,33,34) else 'runner' if n==18 else 'anchor' if n==19 else 'nagi'
def scan(n,edition):
    path=BUILD/edition/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    name=person(n)
    face=s.objects['Expression | '+name]
    head=face.parent
    print('Primary',head.name,face.name,'View',s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,flush=True)
    print('Mounted',sorted(set(q.name.split('.')[0] for q in head.children)),flush=True)

    cam=s.camera;trans=[];raw=[];center=[];loc=[]
    coords=np.empty(3*len(face.data.vertices),np.float32)
    face.data.vertices.foreach_get('co',coords)
    basis=coords.reshape(-1,3).copy()
    obs=[o for o in head.children_recursive if o.type=='MESH' and not o.hide_render]
    for f in range(1,s.frame_end+1):
        s.frame_set(f)
        assert cam.data.sensor_fit=='VERTICAL'
        center.append([540-1920*cam.data.shift_x,960+1920*cam.data.shift_y])
        tx=np.diag([1.,-1.,-1.,1.])@np.asarray(cam.matrix_world.inverted()@face.matrix_world)
        trans.append(tx)
        loc.append(1920*cam.data.lens/cam.data.sensor_height)
        frame=basis.copy()
        for key in list(face.data.shape_keys.key_blocks)[1:]:
            if key.value==0:continue
            key.data.foreach_get('co',coords)
            frame+=key.value*(coords.reshape(-1,3)-basis)
        raw.append(frame.copy())
    out=CACHE/'cast';out.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(out/f'view_{n:02d}_{edition}.npz',trans=trans,lens=loc,basis=basis,mesh=raw,center=center,name=name,
                 uid=sha(path),code=edition,exposure=s.view_settings.exposure)
    print('VIEW',n,edition,'complete',len(raw),flush=True)
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,tag=arg.split(':')[:2];scan(int(n),tag)
