"""Check visible outer facial surface, tongue, enamel and cavity in the saved C19."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from junction_probe import *
def check(tag):
    path=BUILD/tag/'19.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    skin=s.objects['Performance • skin']
    enamel=s.objects['Enamel • arc']
    tongue=s.objects['Speech • tongue']
    back=s.objects['Oral cavity']
    assert len(set(x.parent for x in [skin,enamel,tongue,back]))==1
    # The closure behind the lips may connect to the inside of the head.
    # Only count intersections with the outward triangular face region.
    attr=skin.data.attributes.new(name='Outward',type='INT',domain='FACE')
    attr.data.foreach_set('value',np.int32(np.arange(len(skin.data.polygons))<852*4))
    dg=bpy.context.evaluated_depsgraph_get()
    cases=[(0,1),(0,2),(1,2),(1,3),(2,3)]
    rows=[];polys={}
    for f in range(1,121):
        s.frame_set(f)
        groups=[]
        for j,o in enumerate((skin,enamel,tongue,back)):
            ev=o.evaluated_get(dg)
            if j not in polys:
                polys[j]=faces(ev.data,'Outward' if not j else None)
            v=data(ev.data,np.array(ev.matrix_local))*1000
            assert np.isfinite(v).all()
            groups.append(tree(v,polys[j]))
        rows.append([f,*[len(groups[a].overlap(groups[b])) for a,b in cases]])
    result=np.array(rows)
    p=QC/'announcer'/('oral-'+tag+'.csv')
    np.savetxt(p,result,delimiter=',',fmt='%d',header='frame,face_enamel,face_tongue,enamel_tongue,enamel_rear,tongue_rear')
    print('Mouth',tag,'frames with overlap',np.count_nonzero(result[:,1:],axis=0),'max',result[:,1:].max(0))
    print('Pairs by f',result[np.any(result[:,1:]>0,axis=1)][:8].tolist())
if __name__=='__main__':check(sys.argv[-1])
