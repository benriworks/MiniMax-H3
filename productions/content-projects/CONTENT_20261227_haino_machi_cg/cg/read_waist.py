"""Collect the upper contour of bent thighs under an articulated sweatshirt."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
import bpy,numpy as np

def read(n,tag):
    path=BUILD/tag/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    body=s.objects['Expression | nagi'].parent.parent
    legs=sorted([q for q in body.parent.children if q.name.startswith('Cargo trousers')],key=lambda q:q.name)
    shirt=next(ob for ob in body.children if ob.name.startswith('Sweatshirt'))
    raw=np.array([v.co[:] for v in shirt.data.vertices]).reshape(-1,48,3)
    assert not shirt.data.shape_keys
    data={};sets=[];maps=[]
    rig=next(o for o in body.parent.children if o.type=='ARMATURE')
    legs=legs[::-1]
    assert len(legs)==2 and legs[0].vertex_groups[0].name=='Thigh.R'
    data['pattern']=np.array([[v.co[:] for v in ob.data.vertices] for ob in legs])
    for f in range(1,s.frame_end+1):
        s.frame_set(f)
        mat=body.matrix_world.inverted()
        m=mat@rig.matrix_world
        maps.append([np.asarray(m@rig.pose.bones['Thigh.'+k].matrix@rig.data.bones['Thigh.'+k].matrix_local.inverted()) for k in 'RL'])
        q=[]
        for k,ob in enumerate(legs):
            ev=ob.evaluated_get(dg)
            d=ev.data
            if f==1:
                d.calc_loop_triangles()
                ix=np.empty(len(d.loop_triangles)*3,np.int32)
                d.loop_triangles.foreach_get('vertices',ix)
                data['tri'+str(k)]=ix.reshape(-1,3)
            x=samples(ob,dg,mat)*.001
            q.append(x)
        sets.append(q)
        if f%30==0:print('Hem',n,f,flush=True)
    data.update(legs=np.array(sets,dtype='f'),shirt=raw,mat=np.array(maps),uid=sha(path))
    out=CACHE/'cast'/f'waist_{n:02d}_{tag}.npz'
    assert not out.exists()
    np.savez_compressed(out,**data)
    print(n,out.stat().st_size,flush=True)

if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,tag=arg.split(':')
        read(int(n),tag)
