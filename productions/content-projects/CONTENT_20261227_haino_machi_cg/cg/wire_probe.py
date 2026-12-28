"""C25. Inspect actual shoes, sleeves, gloves, face, gate posts and drooping mesh."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
from mathutils import Matrix,Vector as V
from bpy_extras.object_utils import world_to_camera_view
from mathutils.bvhtree import BVHTree
import bpy,numpy as np
def review(tag,step=1):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'25.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    d=jget(SOURCE/'wire.json')
    face=s.objects['Face • nagi'];hero=s.objects['Motion • nagi']
    def meshes(o):
        return [a for a in o.children_recursive if a.type=='MESH' and not a.hide_render]
    body=meshes(hero)
    feet=[meshes(s.objects[side+' • instep']) for side in 'LR']
    hands=[meshes(s.objects[side+' • wrist']) for side in 'LR']
    sleeves=[s.objects['Sleeve • '+side] for side in 'LR']
    trousers=[s.objects['Cargo trousers • '+side] for side in 'LR']
    chest=[s.objects[x] for x in ('Sweatshirt','Hood • pull back','Kangaroo pocket')]
    skull=[s.objects['Expression | nagi']]
    if 'Pullover • shaped back' in s.objects:
        sleeves=[s.objects['Fleece • folds '+str(side)] for side in (1,-1)]
        chest=[s.objects[x] for x in ('Pullover • shaped back','Hood • slack and returned','Kangaroo pocket','Cowl • double ply')]
        skull=[s.objects['Performance • skin']]
    if 'Trousers • joined seat' in s.objects:
        trousers=[s.objects['Trousers • joined seat']]
    panels=[o for o in s.objects if o.type=='MESH' and o.name.startswith('Maille •')]
    rows=[];hits={};history={}
    opposite_panels=None
    def uv(p):
        a=world_to_camera_view(s,s.camera,V(p))
        return np.array([405*a.x,720*(1-a.y)])
    def save(label,*info):
        hits.setdefault(label,[]).append([f,*info])
    for f in range(1,121,step):
        s.frame_set(f)
        cache={};trees={};boxes={}
        def get(o):
            if o not in cache:cache[o]=samples(o,dg,Matrix.Identity(4))
            return cache[o]
        def bound(o):
            if o not in boxes:
                p=get(o)
                boxes[o]=p.min(axis=0),p.max(axis=0)
            return boxes[o]
        def tree(o):
            if o not in trees:
                a=o.evaluated_get(dg)
                trees[o]=BVHTree.FromPolygons(get(o),[tuple(p.vertices) for p in a.data.polygons])
            return trees[o]
        def check(A,B,what):
            for a in A:
                l,h=bound(a)
                for b in B:
                    l2,h2=bound(b)
                    if np.any(l>h2) or np.any(h<l2):continue
                    hit=tree(a).overlap(tree(b))
                    if hit:save(what+' '+a.name+' × '+b.name,len(hit))
        for o in body:bound(o)
        for g in range(2):
            opp=1-g
            check(hands[g],chest+trousers+[sleeves[opp],*skull],'palm')
            check([sleeves[g]],trousers+skull,'sleeve')
            if len(trousers)==2:
                check(feet[g],[trousers[opp]],'boot')
            else:
                # Feet are L,R. The opposite trouser panels are R=0,L=1.
                joined=trousers[0]
                if opposite_panels is None:
                    m=joined.evaluated_get(dg).data
                    sides=np.empty(len(m.polygons),dtype='i4')
                    m.attributes['Tailor panel'].data.foreach_get('value',sides)
                    assert set(sides)=={0,1}
                    opposite_panels=[[],[]]
                    for p,i in zip(m.polygons,sides):
                        opposite_panels[i].append(tuple(p.vertices))
                    assert len(opposite_panels[0])==len(opposite_panels[1])
                leg=BVHTree.FromPolygons(get(joined),opposite_panels[g])
                for piece in feet[g]:
                    hit=leg.overlap(tree(piece))
                    if hit:save('boot opposite panel '+piece.name,len(hit))
        check(hands[0],hands[1],'two hands')
        check([sleeves[0]],[sleeves[1]],'sleeves')
        check(feet[0],feet[1],'shoes')
        if 49<=f<=114:
            # Mesh panels touching the post are separate from the outer continuation.
            check(body,panels,'net')
        # Envelope of the uprights checked against the complete evaluated point cloud.
        closest=[];gloves=[]
        if f>=44 and f<=114:
            for o in body:
                lo,hi=bound(o)
                if lo[0]>.0+244 or hi[0]<-244:continue
                q=get(o)
                r=np.minimum(np.hypot(q[:,0],q[:,1]),np.hypot(q[:,0],q[:,1]-673.))-19.5
                if r.min()<-.001:
                    save('pole '+o.name,round(float(r.min()),3),np.round(q[r.argmin()],2).tolist())
                if o not in hands[0] and o not in hands[1]:
                    closest.append(r.min())
        for hand in hands:
            cloud=np.concatenate([get(o) for o in hand])
            radius=np.hypot(cloud[:,0],cloud[:,1])-19.5
            gloves.append(radius.min())
        soles=[min(bound(o)[0][2] for o in shoe) for shoe in feet]
        head=uv(face.matrix_world@V((0,.003,.052)))
        target=d['target'][f-1][:2]
        post=uv((0,0,1.654))
        rows.append([f,*soles,*gloves,min(closest,default=999),*head,*target,*post])
    a=np.array(rows)
    for low,high,col in [(63,91,3),(67,70,4)]:
        mask=(a[:,0]>=low)&(a[:,0]<=high)
        if mask.any():print('grip',low,high,a[mask,col].min(),a[mask,col].max())
    print('min sole glove body (mm)',a[:,1:6].min(axis=0).round(3))
    print('head centre errors (px)',np.percentile(np.linalg.norm(a[:,6:8]-a[:,8:10],axis=1),[50,95,100]).round(2))
    for k,v in hits.items():print(k,v[0][0],v[-1][0],len(v),min(x[1] for x in v),max(x[1] for x in v))
    print('classes',len(hits))
    jput(ROOT/'qa'/'parapet'/f'wire-{tag}-{step}.json',dict(rows=rows,hits=hits))
if __name__=='__main__':review(sys.argv[-2],int(sys.argv[-1]))
