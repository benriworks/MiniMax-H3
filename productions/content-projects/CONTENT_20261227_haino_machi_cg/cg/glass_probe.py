"""Check for silver hairs crossing the polycarbonate, in lens space."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from mathutils.bvhtree import BVHTree

def check(n,tag):
    path=BUILD/tag/f'{n}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    g=s.objects['Goggles'];lens=s.objects['Wraparound lens']
    groom=s.objects['Salt & silver • fine groom']
    dg=bpy.context.evaluated_depsgraph_get()
    assert groom.parent==g.parent
    groups=[o for o in groom.children if o.type=='MESH' and not o.hide_render]
    assert len(groups)>=6
    def collect(o):
        ev=o.evaluated_get(dg)
        mat=np.asarray(lens.matrix_world.inverted()@ev.matrix_world)
        v=np.empty((len(ev.data.vertices),3),'f')
        ev.data.vertices.foreach_get('co',v.ravel())
        return 1000*(v@mat[:3,:3].T+mat[:3,3])
    triangles={}
    def tri(o):
        if o.name not in triangles:
            me=o.evaluated_get(dg).data
            polys=np.empty((len(me.loop_triangles),3),np.int32)
            me.loop_triangles.foreach_get('vertices',polys.ravel())
            triangles[o.name]=polys
        return triangles[o.name]
    rows=[];issue=set()
    for f in range(1,s.frame_end+1):
        s.frame_set(f)
        lv=collect(lens);lt=tri(lens)
        a,b=lv.min(0)-.025,lv.max(0)+.025
        tree=BVHTree.FromPolygons(lv,lt,all_triangles=True)
        total=0;count=0
        for o in groups:
            v=collect(o)
            faces=tri(o)
            # Screen out triangles entirely outside the bounds of the lens.
            candidates=faces
            for j in [1,2,0]:
                m=(v[:,j]<=b[j])[candidates].any(1)&(v[:,j]>=a[j])[candidates].any(1)
                candidates=candidates[m]
                if not len(candidates):break
            if len(candidates):
                hit=tree.overlap(BVHTree.FromPolygons(v,candidates,all_triangles=True))
                count+=len(hit)
                if len(hit) and o.name not in issue:
                    print('FIRST',n,o.name,f,len(hit),v[candidates[hit[0][1]]].mean(0).round(2),flush=True)
                    issue.add(o.name)
            total+=len(faces)
        rows.append([f,count])
        if f in (1,60,s.frame_end):print('SHIELD',n,tag,f,total,len(lt),count,flush=True)
    out=ROOT/'qa'/'contact'
    out.mkdir(exist_ok=True,parents=True)
    np.savetxt(out/f'glass-{n}-{tag}.csv',rows,fmt='%d',delimiter=',',header='frame,triangle_intersections')
    a=np.array(rows)
    print('LENS',n,tag,len(rows),'frames',np.count_nonzero(a[:,1]),'with intersections. Peak',a[:,1].max(),flush=True)
if __name__=='__main__':
    for name in sys.argv[sys.argv.index('--')+1:]:
        n,tag=name.split(':');check(int(n),tag)
