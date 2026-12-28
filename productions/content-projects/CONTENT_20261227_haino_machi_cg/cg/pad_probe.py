"""Verify the outer glove, its edge at the wrist and the free thumb separately."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reverse_probe import *
from hand_probe import region,arrays
def probe(tag,step):
    file=BUILD/tag/'32.blend'
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();o=s.objects
    grip=o['Prop • rifle']
    pad=o['Glove • gathered palm']
    hand=o['Glove and fingertip • L']
    assert pad.parent==hand
    others={'prop':Part([p for p in grip.children if p.type=='MESH' and not p.name.startswith(('Volume','Amber','Incandescent'))]),
            'palm R':Part([o['Glove and fingertip • R']]),'cuff R':Part([o['Elastic • sleeve']]),
            'sweater':Part([o['Sweatshirt']]),'thigh':Part([o['Cargo trousers • L']]),
            'mask':Part(o['Close-fitting shell'].children_recursive)}
    patch=Part([pad])
    rows=[]
    for f in range(1,121,step):
        s.frame_set(f)
        patch.reset();patch.positions(dg)
        delta=np.array(grip.matrix_world.inverted()@pad.matrix_world)
        if f==1:
            base=delta.copy()
            tree=BVHTree.FromPolygons(patch.x,patch.triangles,all_triangles=True)
            hits=[(u,v) for u,v in tree.overlap(tree) if u<v and set(patch.triangles[u]).isdisjoint(patch.triangles[v])]
            print('PAD',len(patch.x),'triangles',len(patch.triangles),'self',len(hits),flush=True)
            if hits:print('check',hits[:2])
            ctrl=hand.evaluated_get(dg)
            tri=ctrl.data.polygons
            nail=np.unique([v for p in tri if p.material_index in [3,4] for v in p.vertices])
            labels=region(ctrl)
            nail=nail[labels[nail]==4]
            assert len(nail)>24
        row=[f]
        for name,r in others.items():
            r.reset()
            found=overlap(patch,r,dg)
            row.append(0 if not found else found[0])
            if found and f in (1,41,120):print(name,found[0],found[1].round(1))
        ctrl=hand.evaluated_get(dg)
        # A nail must remain outside the stitched cloth. The inner face of
        # the panel deliberately passes through the cotton to form a seam.
        q=hand.matrix_world
        xyz=arrays(ctrl)[nail]@np.array(q)[:3,:3].T+np.array(q)[:3,3]
        tree=BVHTree.FromPolygons(patch.x,patch.triangles,all_triangles=True)
        distance=min(tree.find_nearest(v)[3] for v in xyz*1000)
        row.extend([len(hits),distance,np.abs(delta-base).max()])
        rows.append(row)
    target=ROOT/'qa/contact'/f'pad-{tag}-{step}.csv'
    np.savetxt(target,rows,delimiter=',',fmt='%.7f',header='frame,'+','.join(others)+',self,nail_mm,delta')
    print('RESULT',len(rows),'peak pairs',np.max(rows,axis=0)[1:-2].astype(int),
          'nail',round(float(np.min(rows,axis=0)[-2]),3),'relative movement',float(np.max(rows,axis=0)[-1]))
if __name__=='__main__':
    tag,step=sys.argv[sys.argv.index('--')+1:]
    probe(tag,int(step))
