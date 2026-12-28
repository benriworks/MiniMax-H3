"""Record the cut geometry of the release for directional contact fitting."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wire_probe import *
def measure_curves(s,dg):
    # Temporary triangulable proxies for the curved D-ring edges. This is
    # performed on an isolated reader and is never saved in the character.
    for o in list(s.objects):
        if not (o.type=='CURVE' and o.parent and o.parent.name.startswith('D-ring • ')):continue
        m=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)
        assert len(m.polygons)>0
        q=bpy.data.objects.new('Evaluated edge '+o.name,m)
        s.collection.objects.link(q)
        q.parent=o.parent
        q.matrix_parent_inverse=o.matrix_parent_inverse.copy()
        q.matrix_basis=o.matrix_basis.copy()
    bpy.context.view_layer.update()
def tag_geometry(tag):
    path=BUILD/tag/'25.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    o=s.objects
    measure_curves(s,dg)
    solid={}
    for j,c in enumerate('RL'):
        def children(k):
            result=[m for m in o[k].children if m.type=='MESH' and not m.hide_render]
            assert result
            return result
        solid[c+'pad']=[o['Load bearing pad • '+c]]
        solid[c+'tab']=[o['Adjustment • '+c]]
        solid[c+'ring']=children('D-ring • '+('right','left')[j])
        solid[c+'clip']=children('Sternum clip • '+('socket','tongue')[j])
        solid[c+'belt']=[o['Waistband • '+c]]
        solid[c+'hand']=[o['Glove and fingertip • '+c]]
    top={}
    for n in solid:
        def data(u):
            g=u.evaluated_get(dg).data
            t=np.empty(3*len(g.loop_triangles),np.int32)
            g.loop_triangles.foreach_get('vertices',t)
            assert t.size
            return len(g.vertices),t.reshape(-1,3)
        pts=[];total=0
        for u in solid[n]:
            count,tri=data(u)
            pts.append(tri+total);total+=count
        top[n+'_tri']=np.concatenate(pts)
    for key,obs in solid.items():
        if key.endswith('hand'):continue
        assert all(k.type=='MESH' for k in obs)
    out={k:[] for k in solid}
    for i in range(1,42):
        s.frame_set(i)
        for n,obs in solid.items():
            # Hands in their own coordinates, dressings in world.
            inv=obs[0].matrix_world.inverted() if n.endswith('hand') else Matrix.Identity(4)
            v=np.concatenate([samples(u,dg,inv) for u in obs]).astype(np.float32)
            assert top[n+'_tri'].max()<len(v)
            out[n].append(v)
        if i%10==0:print('straps',i,flush=True)
    dest=CACHE/'cast'/f'straps_all_{tag}.npz'
    if dest.exists():raise FileExistsError(dest)
    for k in out:out[k]=np.stack(out[k])
    np.savez_compressed(dest,source=sha(path),**top,**out)
    print('Straps',dest.name,dest.stat().st_size)
if __name__=='__main__':tag_geometry(sys.argv[-1])
