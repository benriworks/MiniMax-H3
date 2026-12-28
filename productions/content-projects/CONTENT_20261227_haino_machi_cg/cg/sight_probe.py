"""Cast rays into the evaluated prop from each projected eyelid and the cornea."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reverse_probe import *
def probe(tag):
    source=BUILD/tag/'32.blend'
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    q=np.load(CACHE/f'cast/eyelid_32_{tag}.npz')
    assert q['scene']==sha(source)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();ob=s.objects
    prop=Part([o for o in ob['Prop • rifle'].children_recursive if not o.name.startswith(('Volume','Amber','Flash','Incandescent'))])
    rows=[];hide=np.max(q['gap'],axis=(1,2))<1.
    for f in range(1,121):
        s.frame_set(f);prop.reset();prop.positions(dg)
        cam=s.camera
        eye=np.asarray(cam.matrix_world.translation)*1000.
        tree=BVHTree.FromPolygons(prop.x,prop.triangles,all_triangles=True)
        row=[f,1-int(hide[f-1])]
        for side in ('R','L'):
            ball=ob['Sclera and cornea • '+side]
            mesh=ball.evaluated_get(dg)
            # Evaluated vertices are the actual visible aperture, including
            # the change in vertical opening at the start of the reaction.
            xyz=np.empty((len(mesh.data.vertices),3),'f')
            mesh.data.vertices.foreach_get('co',xyz.ravel())
            h=np.array(mesh.matrix_world)
            xyz=(xyz@h[:3,:3].T+h[:3,3])*1000.
            def trace(x):
                v=Vector(x-eye)
                return int(tree.ray_cast(Vector(eye),v.normalized(),v.length)[0] is not None)
            hits=sum(trace(v) for v in xyz)
            row.extend([trace(xyz.mean(0)),int(hits),len(xyz)])
        rows.append(row)
    a=np.array(rows);b=a[a[:,1]>0]
    print('VISIBILITY',tag,'open',len(b),'first/last',b[0].tolist(),b[-1].tolist(),flush=True)
    for i,j in enumerate((2,5)):
        count=np.flatnonzero(b[:,j+1])
        print('COVERAGE',tag,'RL'[i],len(count),int(b[:,j].sum()),int(b[:,j+1].max()),b[count[::max(1,len(count)//8)],0].tolist(),flush=True)
    np.savetxt(ROOT/f'qa/contact/sight-32-{tag}.csv',a,fmt='%d',delimiter=',',header='frame,open,centerR,hitsR,pointsR,centerL,hitsL,pointsL')
if __name__=='__main__':
    for tag in sys.argv[sys.argv.index('--')+1:]:probe(tag)
