"""C21. Identify secondary collisions between bags and adjacent passengers."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import numpy as np
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from switch_probe import samples
def check(tag,step):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'21.blend'),load_ui=False,use_scripts=False)
    scene=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    roots={int(o.name.split(' • ')[1]):o for o in scene.objects if o.name.startswith(('Boarding • ','Line • ','Escort • ')) and o.type=='EMPTY' and o.parent is None}
    ids=sorted(roots)
    print('People',len(ids),ids,flush=True)
    groups={i:[o for o in roots[i].children_recursive if o.type in ('MESH','CURVE') and not o.hide_render] for i in ids}
    boots={i:[o for o in groups[i] if o.name.startswith(('Loafer','Sole','White midsole','Toe box'))] for i in ids}
    print('boots',[(i,[o.name for o in boots[i]]) for i in ids[:5]],flush=True)
    if any(not boots[k] for k in range(4)):
        print('shoes',[o.name for o in groups[0] if 'boot' in o.name.lower() or 'sole' in o.name.lower()])
    across={}
    planted=[];near=[]
    for f in range(1,121,step):
        scene.frame_set(f)
        rootpos=np.array([roots[i].matrix_world.translation[:] for i in ids])
        d=np.linalg.norm(rootpos[None,:,:2]-rootpos[:,None,:2],axis=2)+np.eye(len(ids))*50
        groups0={};trees={}
        for i in ids:
            if boots[i]:
                p=[samples(o,dg,Matrix.Identity(4))[:,2].min() for o in boots[i]]
                planted.append([f,i,min(p)])
        def ranges(i):
            if i not in groups0:
                m=groups[i]
                a=np.array([o.evaluated_get(dg).bound_box[:] for o in m])
                t=np.array([o.evaluated_get(dg).matrix_world for o in m])
                low=a.min(axis=1);high=a.max(axis=1)
                mid=(low+high)*.5
                r=(high-low)*.5
                center=(t[:,:3,:3]@mid[...,None]).squeeze(-1)+t[:,:3,3]
                width=(np.abs(t[:,:3,:3])@r[...,None]).squeeze(-1)
                groups0[i]=center,width
            return groups0[i]
        def bounds(o):
            if o not in trees:
                t=o.evaluated_get(dg)
                m=t.to_mesh()
                trees[o]=BVHTree.FromPolygons([t.matrix_world@p.co for p in m.vertices],[tuple(face.vertices) for face in m.polygons])
                t.to_mesh_clear()
            return trees[o]
        for u,v in zip(*np.nonzero(np.triu(d<1.135,k=1))):
            i=ids[u];j=ids[v];near.append([f,i,j,d[u,v]])
            a,w=ranges(i);b,h=ranges(j)
            pairs=(np.abs(a[:,None]-b[None])<w[:,None]+h[None]).all(axis=2)
            for k,l in zip(*np.nonzero(pairs)):
                p,q=groups[i][k],groups[j][l]
                if not bounds(p).overlap(bounds(q)):continue
                a1,b1=(o.name.split('.')[0] for o in (p,q))
                if (i,j)==(42,63) and a1.startswith(('Digit','Thenar','Palm')) and b1.startswith(('Digit','Thenar','Palm')):continue
                across.setdefault(f'{i} {j}  {a1} × {b1}',[]).append(f)
    print('neighbours',sorted(near,key=lambda a:a[3])[:1])
    p=np.array(planted)
    for i in [0,1,2,3,307,309]:
        a=p[p[:,1]==i,2]
        if len(a):print('ground',i,np.round(np.percentile(a,[0,50,100]),2))
    print('collision classes',len(across))
    for k,v in sorted(across.items()):print(k,(v[0],v[-1],len(set(v))))
    jput(ROOT/'qa'/'parapet'/f'queue-{tag}-{step}.json',dict(shoes=planted,near=near,overlap=across))
if __name__=='__main__':check(sys.argv[-2],int(sys.argv[-1]))
