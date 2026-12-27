"""C23. Survey the actual evaluated actor, escorts, street and the tower."""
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
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'23.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    plan=jget(SOURCE/'search.json')
    hood=s.objects['Hood • pull back'];hero=s.objects['Motion • nagi']
    upper=[o for o in hero.children_recursive if o.type=='MESH' and not o.hide_render]
    equipment=[s.objects['Cap'],s.objects['Kerb'],s.objects['Base'],s.objects['Cistern']]
    equipment.extend([o for o in s.objects if o.name.startswith(('Plinth','Strap','Outlet','Bend','Ferrule'))])
    heads=[];feet=[]
    groups=[]
    for j in range(11):
        a=s.objects['Detail • '+str(j)]
        heads.append(next(o for o in a.children_recursive if o.type=='EMPTY' and o.name.startswith('Helmet and mask' if j>=7 else 'Head')))
        m=[o for o in a.children_recursive if o.type=='MESH' and not o.hide_render]
        groups.append(m);feet.append([o for o in m if o.name.startswith('Loafer')])
    groups.extend([upper,equipment])
    legs=[o for o in upper if o.name.startswith('Cargo trousers')]
    assert len(legs)==2
    rig=next(o for o in hero.children if o.type=='ARMATURE')
    hits={};rows=[];leg_h=[];joins=[]
    def uv(x):return np.array([x.x*540,(1-x.y)*960])
    def project(p):return uv(world_to_camera_view(s,s.camera,V(p)))
    for f in range(1,121,step):
        s.frame_set(f)
        samples0={}
        def get(o):
            if o not in samples0:samples0[o]=samples(o,dg,Matrix.Identity(4))
            return samples0[o]
        soles=[]
        for side in 'LR':
            boot=s.objects[side+' • instep']
            p=np.vstack([get(o) for o in boot.children_recursive if o.type=='MESH'])
            soles.append(p[:,2].min())
        leg_h.append([get(o)[:,2].min() for o in legs])
        h=get(hood)
        c=(h.min(axis=0)+h.max(axis=0))*.0005
        uvh=project(c)
        e=np.linalg.norm(np.array([project(o.matrix_world@V((0,-.074,.036))) for o in heads])-plan['marks'][f-1],axis=1)
        fg=np.array([min(get(o)[:,2].min() for o in pair) for pair in feet])-plan['street']*1000
        if f in (1,31,46,52,57,61,68,79,91,105,120):
            print(f,'hood',uvh.round(2),'intended',plan['hood'][f-1],'error',e.round(1),flush=True)
        rows.append([f,*soles,fg.min(),fg.max(),*uvh,*plan['hood'][f-1],*e])
        boxes=[];trees={}
        for objs in groups:
            low=[];high=[]
            for o in objs:
                a=o.evaluated_get(dg);t=np.array(a.matrix_world)
                xyz=np.asarray(a.bound_box)@t[:3,:3].T+t[:3,3]
                low.append(xyz.min(axis=0));high.append(xyz.max(axis=0))
            boxes.append((np.array(low),np.array(high)))
        def tree(o):
            if o not in trees:
                a=o.evaluated_get(dg)
                m=a.to_mesh()
                v=[(a.matrix_world@p.co)*1000 for p in m.vertices]
                trees[o]=BVHTree.FromPolygons(v,[tuple(p.vertices) for p in m.polygons])
                a.to_mesh_clear()
            return trees[o]
        # Both trouser panels run up into the same seat. Record its overlap
        # explicitly and isolate any intersections in the mobile leg portions.
        seam=tree(legs[0]).overlap(tree(legs[1]))
        if seam:
            h=rig.matrix_world@((rig.pose.bones['Thigh.R'].head+rig.pose.bones['Thigh.L'].head)*.5)
            overlap=[]
            for j,o in enumerate(legs):
                m=o.evaluated_get(dg).data
                overlap.extend([(o.matrix_world@m.polygons[q[j]].center-h).length for q in seam])
            joins.append([f,len(seam),max(overlap)])
            if max(overlap)>.146:hits.setdefault('trousers outside seat',[]).append(f)
        for i in range(12):
            for j in range(i+1,11 if i!=11 else 13):
                lo,hi=boxes[i];lo2,hi2=boxes[j]
                overlap=((lo[:,None]<hi2[None]) & (hi[:,None]>lo2[None])).all(axis=2)
                for u,v in zip(*np.nonzero(overlap)):
                    a,b=groups[i][u],groups[j][v]
                    if tree(a).overlap(tree(b)):
                        hits.setdefault(str((i,a.name,j,b.name)),[]).append(f)
    a=np.array(rows)
    print('lowest trousers incl knee mm',np.array(leg_h).min(axis=0))
    print('min/max sole height mm',np.vstack([a[:,1:5].min(axis=0),a[:,1:5].max(axis=0)]).round(3))
    print('hood error, street-head errors at 405',np.percentile(np.linalg.norm(a[:,5:7]-a[:,7:9],axis=1)*.75,[50,95,100]).round(2),
         np.percentile(a[:,9:]*.75,[50,95,100]).round(2))
    print('street means 405',(a[:,9:].mean(axis=0)*.75).round(2))
    for k,v in hits.items():print('hit',k,v[0],v[-1],len(v))
    if joins:print('seat radius (max m)',max(v[2] for v in joins))
    print('classes',len(hits))
    jput(ROOT/'qa'/'parapet'/f'watch-{tag}-{step}.json',dict(data=rows,overlap=hits,legs=leg_h,seat=joins))
if __name__=='__main__':review(sys.argv[-2],int(sys.argv[-1]))
