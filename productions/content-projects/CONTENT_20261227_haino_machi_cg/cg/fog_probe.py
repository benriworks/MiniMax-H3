"""Inspect the actual volume sequence. Measure the shoes and both bags at the stop."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
from mathutils import Matrix,Vector as V
from bpy_extras.object_utils import world_to_camera_view
import bpy,numpy as np,openvdb as vdb

def volume_file(path,tag,n=14):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();cam=s.camera
    vol=[o for o in s.objects if o.type=='VOLUME']
    assert vol
    first=vol[0].data
    src=Path(bpy.path.abspath(first.filepath)).resolve().parent
    info=jget(src/'flow.json')
    assert all(o.data.is_sequence and not o.data.packed_file for o in vol)
    if n==14:
        walker=s.objects['Crowd • 228 civilian']
        feet=[v for v in walker.children if v.name.startswith('Shoes | secondary')]
        bags=[s.objects['Purchases '+str(k)] for k in [-1,1]]
    rows=[];sequences=set()
    for f in range(1,121):
        s.frame_set(f)
        ev=vol[0].evaluated_get(dg).data
        assert ev.grids.load(),f
        assert {'density','skylight'}.issubset([g.name for g in ev.grids])
        p=Path(ev.grids.frame_filepath).resolve()
        assert p.name==f'fog_{f:04d}.vdb' and p.parent==src
        meta=info['files'][f-1]
        assert p.stat().st_size==meta['bytes'] and sha(p)==meta['sha256']
        sequences.add(meta['sha256'])
        values=[f,p.stat().st_size,meta['z95_mm'],meta['volume_litres']]
        if n==14:
            for obj in feet+bags:
                model=np.concatenate([samples(v,dg,Matrix.Identity(4)) for v in obj.children_recursive if v.type=='MESH'])
                v=world_to_camera_view(s,cam,V(model[model[:,2].argmin()]*.001))
                floor=11.16 if model[:,1].mean()<2986 else 0
                values.extend([model[:,2].min()-floor,v.x*405,(1-v.y)*720])
        rows.append(values)
    a=np.array(rows)
    assert len(sequences)==120
    print('VDB frames / bytes / Z95 mm',len(sequences),int(a[:,1].sum()),a[:,2].min(),a[:,2].max())
    if n==14:
        for f in (1,31,54,71,90,112,120):print(f,'feet offset mm and projected pixel, bags mm',a[f-1,[4,5,6,7,8,9,10,13]].round(1))
        print('Low points (mm)',a[:,[4,7,10,13]].min(axis=0).round(1))
    np.savetxt(ROOT/'qa'/'parapet'/f'fog{n}-{tag}.csv',a,delimiter=',',fmt='%.5f')
if __name__=='__main__':
    n,tag=sys.argv[-1].split(':',1) if ':' in sys.argv[-1] else sys.argv[-2:]
    volume_file(BUILD/tag/f'{int(n):02}.blend',tag,int(n))
