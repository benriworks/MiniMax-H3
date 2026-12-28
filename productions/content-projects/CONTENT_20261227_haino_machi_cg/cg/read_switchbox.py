"""Measure the rigid end plate, wrist frames and all parts of the grip."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *

def snapshot(tag):
    dst=CACHE/'cast'/f'controller_{tag}.npz'
    if dst.exists():raise FileExistsError(dst)
    path=BUILD/tag/'30.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    root=s.objects['Motion • doctor']
    keys=['Control pendant','R • wrist','Rubber gauntlet','L • wrist','Rubber gauntlet.001',
          'Chest • pitch, roll, twist']
    objects=[s.objects[k] for k in keys]
    assert all(o.parent==root for o in objects)
    lens=[];actors=[];world=[];hand=[];desk=[]
    h=s.objects['Hand • black latex R']
    tags=np.empty(len(h.data.vertices),'f')
    h.data.attributes['Anatomical region'].data.foreach_get('value',tags)
    assert len(h.data.shape_keys.key_blocks)==120
    for f in range(1,121):
        s.frame_set(f)
        cam=s.camera.evaluated_get(dg)
        mat=cam.calc_matrix_camera(dg,x=1080,y=1920)@cam.matrix_world.inverted()@root.matrix_world
        lens.append(np.float64(mat));world.append(np.float64(root.matrix_world))
        actors.append(np.stack([np.float64(o.matrix_basis) for o in objects]))
        k=h.data.shape_keys.key_blocks[f-1]
        v=np.empty((len(h.data.vertices),3),'f')
        k.data.foreach_get('co',v.ravel())
        hand.append(v)
        table=s.objects['Metal panel']
        desk.append(np.float64(table.matrix_world.inverted()@root.matrix_world))
    ext=np.ptp(np.array([v.co[:] for v in table.data.vertices]),0)*.5
    pts=np.array([[v.co[:] for v in s.objects['Coat • forepart'+key].data.vertices] for key in ('','.001')])
    hem=np.array([[v.co[:] for v in s.objects['Hem over thighs'+key].data.vertices] for key in ('','.001')])
    np.savez_compressed(dst,scene=sha(path),keys=keys,frames=actors,world=world,hand=hand,zone=tags.astype(int),
        table=desk,size=ext,projection=lens,panels=pts,hem=hem)
    print('SNAPSHOT',dst.name,dst.stat().st_size,flush=True)
if __name__=='__main__':snapshot(sys.argv[-1])
