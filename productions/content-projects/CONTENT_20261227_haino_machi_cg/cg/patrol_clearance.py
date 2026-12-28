"""C06. Use evaluated mesh and converted brow curves to look for penetrations of each visor."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from patrol_probe import *
from mathutils.bvhtree import BVHTree
from collections import Counter

def tree(o,base,dg):
    obj=o.evaluated_get(dg)
    mesh=obj.to_mesh()
    try:
        q=np.asarray(base.matrix_world.inverted()@obj.matrix_world)
        xyz=np.empty((len(mesh.vertices),3),dtype='f')
        mesh.vertices.foreach_get('co',xyz.ravel())
        xyz=1000*(xyz@q[:3,:3].T+q[:3,3])
        mesh.calc_loop_triangles()
        ix=np.empty((len(mesh.loop_triangles),3),dtype='i')
        mesh.loop_triangles.foreach_get('vertices',ix.ravel())
        return BVHTree.FromPolygons(xyz,ix,all_triangles=True)
    finally:obj.to_mesh_clear()

def separate(s,dg):
    # The leading sleeve can hide the other person's elbow on screen.
    # Check world geometry separately from a screen-space overlap.
    actors=[o for o in s.objects if o.name.startswith('Motion • soldier')]
    assert len(actors)==2
    sides=[[o for o in a.children_recursive if not o.hide_render and o.type=='MESH'] for a in actors]
    def bounds(part):
        v=part.evaluated_get(dg)
        m=np.asarray(v.matrix_world)
        x=np.asarray(v.bound_box)@m[:3,:3].T+m[:3,3]
        return np.stack([x.min(0),x.max(0)])
    l,r=[np.stack([bounds(p) for p in side]) for side in sides]
    overlap=((l[:,0,None]<=r[None,:,1]) & (l[:,1,None]>=r[None,:,0])).all(axis=-1)
    hits=[]
    for i,j in zip(*np.nonzero(overlap)):
        a,b=sides[0][i],sides[1][j]
        if tree(a,a,dg).overlap(tree(b,a,dg)):hits.append(a.name+' / '+b.name)
    return hits

def inspect(tag):
    path=BUILD/tag/'06.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    assert s['version']==tag
    _,sockets=helmets(s)
    dg=bpy.context.evaluated_depsgraph_get()
    targets=[]
    for o in sockets:
        g=next(p for p in o.children if p.name.startswith('Curved shield'))
        layers=[p for p in o.children_recursive if p.name.startswith(('Orbital contour','Exposed sclera','Radial iris','Limbal ring','Pupil core','Catchlight','Brow •'))]
        assert len(layers)==9
        targets.append((o,g,layers))
    counts=Counter();tested=0
    for f in range(1,121):
        s.frame_set(f)
        counts.update(separate(s,dg))
        for obj,glass,layers in targets:
            a=tree(glass,obj,dg)
            for v in layers:
                if a.overlap(tree(v,obj,dg)):counts[v.name]+=1
                tested+=1
        if f%30==0:print('Against four shields',f,tested,dict(counts),flush=True)
    jput(SPOT/f'{tag}-checks.json',dict(scene=sha(path),pairs=tested,contacts=dict(counts)))
    assert not counts

if __name__=='__main__':inspect(sys.argv[-1])
