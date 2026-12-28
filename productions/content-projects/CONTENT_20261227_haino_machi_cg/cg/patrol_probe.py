"""C06. Project the four mount centres. Test visibility with opaque surfaces and both eyelids."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
import numpy as np,bpy
SPOT=CACHE/'cast'/'crosslight01'
def helmets(s):
    men=sorted([o for o in s.objects if o.name.startswith('Helmet • contour')],key=lambda v:v.name)
    assert len(men)==2
    sockets=[o for actor in men for o in sorted([a for a in actor.children_recursive if a.name.startswith('Lens and socket')],key=lambda a:a.parent.location.x)]
    assert len(sockets)==4
    return men,sockets
def screen(s,p):
    x,y,z=world_to_camera_view(s,s.camera,p)
    return np.array([x*1080,1920*(1-y)])
def centres(s,sockets):
    return np.array([screen(s,o.matrix_world@V((0,-.0167,0))) for o in sockets])
def verify(tag):
    path=BUILD/tag/'06.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    men,sockets=helmets(s)
    dg=bpy.context.evaluated_depsgraph_get()
    out=SPOT/f'{tag}-project.npz'
    if out.exists():raise FileExistsError(out)
    rims=[];seen=[];obstructions={}
    for f in range(1,121):
        s.frame_set(f);rims.append(centres(s,sockets))
        hits=[]
        for j,o in enumerate(sockets):
            cam=s.camera.matrix_world.translation.copy()
            target=next(p for p in o.children_recursive if p.name.startswith(('Dark iris','Pupil core')))
            x=target.matrix_world.translation
            d=(x-cam).normalized()
            origin=cam
            for i in range(8):
                ok,loc,normal,ix,obj,mat=s.ray_cast(dg,origin,d,distance=(x-origin).length+.0001)
                if not ok or not obj.name.startswith(('Safety glass','Curved shield')):break
                origin=loc+d*.00005
            good=ok and obj.name.startswith(('Dark iris','Pupil core','Catchlight','Radial iris','Eye glint'))
            if not good:obstructions.setdefault((j,obj.name if ok else 'No hit'),[]).append(f)
            hits.append(good)
        seen.append(hits)
        if f%40==0:print('Through glass',f,np.sum(seen,axis=0),flush=True)
    r=np.array(rims);ref=np.load(SPOT/'rims.npz')['centres']
    for k,fs in obstructions.items():print('Interposed',k,len(fs),(min(fs),max(fs)))
    np.savez_compressed(out,rims=r,seen=np.array(seen),scene=sha(path))
    print('Mean displacement',np.linalg.norm(r-ref,axis=2).mean().round(3),'Pupil centres visible',np.sum(seen,axis=0))
    print('Projected at f1, 63, 120',r[[0,62,119]].round(1).tolist())
if __name__=='__main__':verify(sys.argv[-1])
