"""Extract world-space controls for the harness and arcade satchel.
Include only the reusable, unoccluded hand surfaces of the new take."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import bpy,numpy as np
from mathutils import Matrix
from trail_probe import Part
from hand_probe import region

def measure(n,tag):
    path=BUILD/tag/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    o=s.objects
    controls={};parts={}
    def part(k,*v):parts[k]=Part(v)
    body=o['Expression | nagi'].parent.parent
    for j,c in enumerate('RL'):
        g=o['Glove and fingertip • '+c]
        controls['w'+c]=g.parent
        part('p'+c,g)
        if n==9:
            for l,title in [('b','Shoulder webbing • '),('k','Chest strap • '),('t','Loose webbing • ')]:
                part(l+c,o[title+c])
            for l,title in [('m','D-ring • '+['right','left'][j]),('h','Sternum clip • '+['socket','tongue'][j])]:
                controls[l+c]=o[title]
                part(l+c+'_v',*o[title].children_recursive)
        if n==13:
            part('b'+c,o['Long handles'+('' if j==0 else '.001')])
    part('skin',o['Performance • skin'])
    part('front',o['Sweatshirt'])
    if n==13:
        part('collar',o['Crossed hood • fleece'])
        part('pad',o['Shoulder pad'])
        controls['bag']=o['Navy bag | swing']
    else:part('collar',o['Hood • shoulder load'])
    controls.update(body=body,root=body.parent,head=o['Reconstructed skull • OpenCV'])
    record={}
    basis={};once=set()
    for f in range(1,s.frame_end+1):
        s.frame_set(f)
        def remember(key,x):
            if key not in record:record[key]=[]
            record[key].append(x)
        for name,ob in controls.items():
            remember(name,np.array(ob.matrix_world))
        for label,g in parts.items():
            if label in once:continue
            if label[0]=='p' and label!='pad':
                ob=g.objects[0]
                shape=ob.data.shape_keys.key_blocks[f-1]
                v=np.empty(len(shape.data)*3,np.float32)
                shape.data.foreach_get('co',v)
                remember(label,v.reshape(-1,3))
                if f==1:
                    polys=[tuple(p.vertices) for p in ob.data.polygons]
                    basis[label+'_ix']=np.int32([(p[0],p[k-1],p[k]) for p in polys for k in range(2,len(p))])
                    basis[label+'_id']=region(ob)
                continue
            if n==9 and label[0] in ('b','k','t') and len(label)==2:
                ob=g.objects[0]
                # Original harness stores absolute keys, including rest at f1.
                v=np.empty(len(ob.data.vertices)*3,np.float32)
                shape=ob.data.shape_keys.key_blocks[f-1]
                shape.data.foreach_get('co',v)
                M=np.asarray(ob.matrix_world)
                remember(label,v.reshape(-1,14,3)@M[:3,:3].T+M[:3,3])
                continue
            if n==13 and label in ('bR','bL'):
                ev=g.objects[0].evaluated_get(dg)
                ps=ev.data.splines[0].bezier_points
                remember(label,np.array([[p.co[:],p.handle_left[:],p.handle_right[:]] for p in ps]))
                continue
            g.reset()
            v=g.positions(dg)*.001
            if f==1:basis[label+'_ix']=g.triangles
            fixed=label in ('front','pad','collar') or label.endswith('_v')
            if fixed:
                m=np.linalg.inv(np.array(body.matrix_world if label in ('front','pad','collar') else controls[label[:2]].matrix_world))
                basis[label]=(v@m[:3,:3].T+m[:3,3]).astype('f')
                once.add(label)
            else:
                remember(label,v.astype('f'))
        if f%60==0:print(n,f,flush=True)
    record.update(basis)
    record['sha']=sha(path)
    out=CACHE/'cast'/f'trail_{n:02d}_{tag}.npz'
    assert not out.exists()
    np.savez_compressed(out,**record)
    print(n,len(record),out.stat().st_size)
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,tag=arg.split(':')
        measure(int(n),tag)
