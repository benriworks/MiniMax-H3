"""Check the two Append-based head rigs against the production shots, in Blender."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from delivery_scene import *
import numpy as np

def sample(c,path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=in_scene(c)
    dg=bpy.context.evaluated_depsgraph_get()
    rig=next(o for o in s.objects if o.name.startswith('Continuity • from'))
    obs=sorted([rig,*rig.children_recursive],key=lambda q:q.name)
    names=[o.name for o in obs]
    materials=[[m.name for m in o.data.materials if m] if o.type in ('CURVE','MESH') else [] for o in obs]
    samples=[];mats=[];totals=[]
    for f in range(1,c.length+1):
        s.frame_set(f)
        pose=[];verts=[];sizes=[]
        for o in obs:
            ob=o.evaluated_get(dg)
            pose.append(np.array(ob.matrix_world))
            if ob.type not in ('MESH','CURVE'):continue
            g=ob.data if ob.type=='MESH' else ob.to_mesh()
            n=len(g.vertices);sizes.append(n)
            if n:
                a=np.empty((n,3),np.float32)
                g.vertices.foreach_get('co',a.ravel())
                step=max(1,(n+79)//80)
                verts.append(a[::step].copy())
            if ob.type!='MESH':ob.to_mesh_clear()
        samples.append(np.concatenate(verts))
        mats.append(np.array(pose))
        totals.append(sizes)
        if f%30==0:print('EVALUATED',path.name,f,len(obs),sum(sizes),len(samples[-1]),flush=True)
    return names,materials,totals,samples,np.array(mats)

def check(n,test=False):
    c=CUTS[n]
    dest=directory(test)/(stamp(c)+'.blend')
    if not dest.exists():raise FileNotFoundError(dest)
    a=sample(c,c.scene)
    b=sample(c,dest)
    assert a[:3]==b[:3]
    p=[float(np.max(np.abs(x-y))) for x,y in zip(a[3],b[3])]
    mat_delta=float(np.max(np.abs(a[4]-b[4])))
    assert np.isfinite(p).all() and max(p)<.000002 and mat_delta<.000002
    s=configured(c)
    provenance=confirm_head(c,s)
    assert s['base_sha256']==sha(c.scene)
    report=dict(shot=n,source=sha(c.scene),output=sha(dest),frames=c.length,objects=len(a[0]),
         evaluated_vertex_count=sum(map(sum,a[2])),sampled_vertices=sum(map(len,a[3])),
         max_vertex_difference_m=max(p),max_matrix_component_difference=mat_delta,
         **provenance)
    store=QC/('portable-tests' if test else 'portable')
    jput(store/(stamp(c)+'_rig.json'),report)
    print('MATCHED PROFILE',n,report['frames'],report['sampled_vertices'],max(p),mat_delta,flush=True)
if __name__=='__main__':
    for n in sys.argv[sys.argv.index('--')+1:]:
        if n.isnumeric():check(int(n),'--test' in sys.argv)
