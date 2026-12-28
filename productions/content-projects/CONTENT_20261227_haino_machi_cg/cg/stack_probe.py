"""C24. Compare head, hand and chimney against three independently marked paths."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
from mathutils import Matrix,Vector as V
from bpy_extras.object_utils import world_to_camera_view
from mathutils.bvhtree import BVHTree
import bpy,numpy as np

def review(tag,step):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'24.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    plan=jget(SOURCE/'pillar.json')
    face=s.objects['Face • nagi'];wrist=s.objects['L • wrist']
    def pieces(o):
        return [v for v in o.children_recursive if v.type=='MESH' and not v.hide_render]
    feet=[pieces(s.objects[side+' • instep']) for side in 'LR']
    grip=[pieces(s.objects[side+' • wrist']) for side in 'LR']
    trousers=[s.objects['Cargo trousers • '+side] for side in 'LR']
    hood=[s.objects['Pooled hood'],s.objects['Neck rib']]
    skull=s.objects['Expression | nagi']
    hits={};rows=[]
    def project(p):
        q=world_to_camera_view(s,s.camera,V(p))
        return np.array([540*q.x,960*(1-q.y)])
    for f in range(1,121,step):
        s.frame_set(f)
        cache={};trees={}
        def get(o):
            if o not in cache:cache[o]=samples(o,dg,Matrix.Identity(4))
            return cache[o]
        def tree(o):
            if o not in trees:
                a=o.evaluated_get(dg)
                trees[o]=BVHTree.FromPolygons(get(o),[tuple(p.vertices) for p in a.data.polygons])
            return trees[o]
        def check(group1,group2,name):
            for a in group1:
                va=get(a);lo=va.min(axis=0);hi=va.max(axis=0)
                for b in group2:
                    vb=get(b)
                    if np.any(hi<vb.min(axis=0)) or np.any(lo>vb.max(axis=0)):continue
                    ix=tree(a).overlap(tree(b))
                    if ix:
                        hits.setdefault(name+' '+a.name+' × '+b.name,[]).append([f,len(ix)])
        check(feet[0],feet[1],'shoe')
        for h in grip:check(h,[*trousers,s.objects['Sweatshirt']],'hand')
        if step>=1:
            for t in trousers:
                body=s.objects['Sweatshirt'];a=body.evaluated_get(dg)
                ix=tree(t).overlap(tree(body))
                seen=[j for i,j in ix if a.data.polygons[j].center.z>-.045]
                if seen:hits.setdefault('hem '+t.name,[]).append([f,len(seen),max(round(a.data.polygons[j].center.z*1000,2) for j in seen)])
        check(hood,[skull],'face')
        soles=[min(get(o)[:,2].min() for o in shoe)-.5 for shoe in feet]
        row=plan['keys'][f-1]
        head=project(face.matrix_world@V((0,.009,.065)))
        hand=project(wrist.matrix_world@V((0,-.071,-.017)))
        smoke=project((-2.461,71.861,1.851))
        measured=np.r_[hand,head,smoke]
        delta=np.linalg.norm((measured-row[7:13]).reshape(3,2),axis=1)
        if f in (1,36,59,79,101,120):print(f,'at width 540',measured.round(2),'errors',delta.round(2))
        rows.append([f,*soles,*delta,*measured])
    a=np.array(rows)
    print('lowest soles mm',a[:,1:3].min(axis=0))
    print('mean/p95/max hand head smoke errors width 405',np.r_[a[:,3:6].mean(axis=0,keepdims=True),np.percentile(a[:,3:6],[95,100],axis=0)].round(3)*.75)
    for k,v in hits.items():print('hit',k,v[0],v[-1],len(v))
    print('classes',len(hits))
    jput(ROOT/'qa'/'parapet'/f'pillar-{tag}-{step}.json',dict(rows=rows,hits=hits))
if __name__=='__main__':review(sys.argv[-2],int(sys.argv[-1]))
