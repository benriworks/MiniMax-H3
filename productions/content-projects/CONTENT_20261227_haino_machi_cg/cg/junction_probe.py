"""Evaluated neck / face intersections and optical apertures in the saved shot.

The crown, ear, neck insert, oral cavity and auxiliary surfaces are excluded
from the tested facial field. Some outer junctions are hidden under the jaw.
Measure projection against separate features in the encoded film as well.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reel import *
from mathutils.bvhtree import BVHTree
import numpy as np
import bpy
from bpy_extras.object_utils import world_to_camera_view

def data(m,M):
    a=np.empty(len(m.vertices)*3,np.float32)
    m.vertices.foreach_get('co',a)
    return a.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def faces(m,select=None):
    m.calc_loop_triangles()
    tr=np.empty(3*len(m.loop_triangles),np.int32)
    m.loop_triangles.foreach_get('vertices',tr);tr=tr.reshape(-1,3)
    if select is None:return tr
    poly=np.empty(len(m.loop_triangles),np.int32)
    m.loop_triangles.foreach_get('polygon_index',poly)
    mask=m.attributes[select]
    a=np.empty(len(mask.data),np.int32)
    mask.data.foreach_get('value',a)
    return tr[a[poly]>0]
def tree(v,tr):return BVHTree.FromPolygons(v,tr,all_triangles=True)
def scan(spec):
    n,tag,step=spec.split(':')
    n=int(n);step=int(step)
    p=BUILD/tag/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    obj=next(o for o in s.objects if o.name.startswith('Performance • skin') and not o.hide_render)
    sk=obj.parent
    neck=next((o for o in s.objects if o.name.startswith(('Mastoid and throat','Neck • sternomastoid')) and not o.hide_render),None)
    # Mark source triangles on this in-memory copy. Never save diagnostics over a scene.
    a=obj.data.attributes.new(name='Inspection region',type='INT',domain='FACE')
    a.data.foreach_set('value',np.int32(np.arange(len(obj.data.polygons))<852*4))
    obj.data.update()
    dg=bpy.context.evaluated_depsgraph_get()
    face_tri=neck_tri=None
    coords=[];detected=[];index=[];samples=[]
    ids=[13,14,61,291,78,308,33,133,159,145,263,362,386,374,1,152,0,17,168,10,234,454,70,300,107,336]
    # Evaluate the (pre-subdivision) actual shape blend using the same basis,
    # animated weights and camera, with any parent transforms included.
    keys=obj.data.shape_keys.key_blocks
    base=np.asarray([keys[0].data[i].co[:] for i in ids],dtype='f')
    deltas=np.array([[k.data[i].co[:] for i in ids]for k in list(keys)[1:]],dtype='f')-base[None]
    from mathutils import Vector
    for f in sorted(set(range(1,s.frame_end+1,step))|{s.frame_end}):
        s.frame_set(f)
        M=np.asarray(obj.matrix_world)
        co=base+np.einsum('a,abc->bc',np.asarray([k.value for k in list(keys)[1:]]),deltas)
        kp=co@M[:3,:3].T+M[:3,3]
        cam=s.camera.data
        frm=np.array([v[:] for v in cam.view_frame(scene=s)])
        uv=np.asarray(s.camera.matrix_world.inverted())
        x=kp@uv[:3,:3].T+uv[:3,3]
        sc=x[:,:2]*(frm[0,2]/x[:,2:])
        pix=(sc-frm[:,:2].min(0))/np.ptp(frm[:,:2],axis=0)*[1080.,-1920.]+[0.,1920.]
        if f in (1,s.frame_end):
            control=np.array([world_to_camera_view(s,s.camera,Vector(y))[:2] for y in kp])
            assert np.max(abs(pix-control*[1080.,-1920.]-[0.,1920.]))<.02
        coords.append(pix);index.append(f)
        if not neck:continue
        geo=obj.evaluated_get(dg).data;skin=neck.evaluated_get(dg).data
        if face_tri is None:
            face_tri=faces(geo,'Inspection region')
            neck_tri=faces(skin)
            assert len(face_tri)>3408
            print('Junction',n,tag,len(face_tri),len(neck_tri),flush=True)
        v=data(geo,np.eye(4))*1000.
        t=data(skin,np.asarray(obj.matrix_world.inverted()@neck.matrix_world))*1000.
        pairs=tree(v,face_tri).overlap(tree(t,neck_tri))
        if not pairs:continue
        points=v[face_tri[np.array(pairs)[:,0]]].mean(1)
        low=points.min(0);high=points.max(0)
        detected.append([int(f),int(len(pairs)),*low.tolist(),*high.tolist()])
        if len(samples)<2 or f in [50,85,98,102,120]:
            print('CONTACT',f,len(points),'range mm',low.round(1),high.round(1),flush=True)
            samples.append(f)
    dst=QC/'face';dst.mkdir(exist_ok=True,parents=True)
    suffix=f'{n:02}_{tag}_{step}'
    np.savez_compressed(dst/f'{suffix}.npz',ids=ids,coords=coords,frames=index,sha=sha(p))
    jput(dst/f'{suffix}.json',dict(shot=n,version=tag,source=sha(p),field='852 face triangles before tessellation',
           frames=len(index),neck=neck.name if neck else None,contacts=detected))
    print('CONTACT FRAMES',n,tag,len(detected),'of',len(index),'max_z',round(max(r[-1] for r in detected),2) if detected else None,flush=True)
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:scan(arg)
