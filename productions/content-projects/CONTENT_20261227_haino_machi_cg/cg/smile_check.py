"""C28. Independently test the reloaded smile at evaluated resolution."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from junction_probe import *

def check(tag,step):
    path=BUILD/tag/'28.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    skin=s.objects['Performance • skin']
    enamel=next(o for o in s.objects if not o.hide_render and o.name.startswith('Enamel • arc'))
    oral=s.objects['Oral cavity']
    assert skin.parent==enamel.parent==oral.parent
    print('MOUTH',enamel.name,len(enamel.data.vertices),len(enamel.data.polygons),
          len(enamel.data.shape_keys.key_blocks),enamel.data.shape_keys.use_relative)
    a=skin.data.attributes.new(name='Outside',type='INT',domain='FACE')
    a.data.foreach_set('value',np.int32(np.arange(len(a.data))<852*4))
    skin.data.update()
    dg=bpy.context.evaluated_depsgraph_get()
    polys={};rows=[]
    for f in range(1,121,step):
        s.frame_set(f)
        groups=[]
        for j,o in enumerate((skin,enamel,oral)):
            ev=o.evaluated_get(dg)
            if j not in polys:polys[j]=faces(ev.data,'Outside' if not j else None)
            v=data(ev.data,np.array(ev.matrix_local))*1000
            assert np.isfinite(v).all()
            groups.append(tree(v,polys[j]))
        hits=[len(groups[j].overlap(groups[1])) for j in (0,2)]
        tr=polys[1]
        own=[(q,r) for q,r in groups[1].overlap(groups[1])
             if q<r and set(tr[q]).isdisjoint(tr[r])]
        rows.append([f,*hits,len(own)])
        if f in (1,60,120):print('mouth sample',rows[-1],flush=True)
    result=np.array(rows)
    p=QC/'smock'/('smile-'+tag+'-'+str(step)+'.csv')
    p.parent.mkdir(parents=True,exist_ok=True)
    np.savetxt(p,result,delimiter=',',fmt='%d',header='frame,face_enamel,back_enamel,enamel')
    print('MOUTH',tag,len(result),np.count_nonzero(result[:,1:],axis=0),result[:,1:].max(axis=0),flush=True)
if __name__=='__main__':check(sys.argv[-2],int(sys.argv[-1]))
