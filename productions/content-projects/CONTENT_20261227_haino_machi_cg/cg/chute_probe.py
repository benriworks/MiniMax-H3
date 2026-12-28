"""C25. Check clearances between the released container, wearer and supply of silk."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
from mathutils import Matrix,Vector as V
from mathutils.bvhtree import BVHTree
import bpy,numpy as np
def review(tag,step):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'25.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();d=jget(SOURCE/'wire.json')
    body=[s.objects[n] for n in ['Sweatshirt','Hood • pull back','Kangaroo pocket','Expression | nagi']]
    for c in 'LR':
        body+=[s.objects[x+' • '+c] for x in ['Sleeve','Cargo trousers']]
        body.extend(o for o in s.objects[c+' • instep'].children_recursive if o.type=='MESH')
    if 'Pullover • shaped back' in s.objects:
        body=[o for o in body if not o.hide_render]
        body+=[s.objects[x] for x in ('Pullover • shaped back','Hood • slack and returned','Cowl • double ply','Performance • skin')]
        body+=[s.objects['Fleece • folds '+str(side)] for side in (1,-1)]
    joined='Trousers • joined seat' in s.objects
    if joined:
        from read_straps import measure_curves
        measure_curves(s,dg)
        body.append(s.objects['Trousers • joined seat'])
    bag=s.objects['Released container']
    straps=[o for o in s.objects if o.name.startswith(('Load bearing','Waistband','Leg tape','Adjustment • ','Canopy • padded case','Deflated canopy'))]
    for ob in s.objects:
        if ob.parent and ob.parent.name.startswith(('D-ring •','Sternum clip •')) and ob.type=='MESH':straps.append(ob)
    a=[];hits={}
    for f in range(1,121 if joined else 91,step):
        s.frame_set(f);cache={};boxes={};trees={}
        def vertices(o):
            if o not in cache:
                co=samples(o,dg,Matrix.Identity(4))
                cache[o]=co
                boxes[o]=co.min(axis=0),co.max(axis=0)
            return cache[o]
        def tree(o):
            if o not in trees:
                v=vertices(o)
                ev=o.evaluated_get(dg)
                if o.name.startswith('Deflated canopy'):
                    trees[o]=BVHTree.FromObject(o,dg)
                else:trees[o]=BVHTree.FromPolygons(v,[tuple(p.vertices) for p in ev.data.polygons])
            return trees[o]
        for ob in body:vertices(ob)
        for o in straps:
            co=vertices(o);lo,hi=boxes[o]
            for ob in body:
                l,h=boxes[ob]
                if np.any(l>hi) or np.any(h<lo):continue
                if o.name.startswith('Deflated canopy'):
                    # Deflated canopy is an unparented world-space mesh.
                    if o not in trees:trees[o]=BVHTree.FromObject(o,dg)
                    k=(ob,1)
                    if k not in trees:
                        trees[k]=BVHTree.FromPolygons(.001*vertices(ob),[tuple(p.vertices) for p in ob.evaluated_get(dg).data.polygons])
                    hit=trees[o].overlap(trees[k])
                else:hit=tree(o).overlap(tree(ob))
                if hit:
                    faces=o.evaluated_get(dg).data.polygons
                    inds=[faces[i].vertices[0] for i,j in hit]
                    pt=V(co[inds].mean(axis=0)*.001)
                    h=d['pose'][f-1]
                    from mathutils import Euler
                    q=Euler(np.radians(h[4:7])).to_quaternion()
                    rel=q.inverted()@(pt-V(h[:3]))
                    hits.setdefault(o.name+' x '+ob.name,[]).append([f,len(hit),*np.round(rel,3).tolist()])
        gap=[]
        for side,r in zip('LR',[1,-1]):
            if joined:
                hand=s.objects['Glove and fingertip • '+side]
                palm=np.asarray(hand.matrix_world@V((.0,-.071,-.029)))
            else:
                d1=d['glove'+str(r)][f-1]
                palm=np.array(d1[6:9])+np.array(d1[9:18]).reshape(3,3)@[.0,-.071,-.029]
            gap.append(min(np.linalg.norm(vertices(s.objects[name+' • '+side])-palm*1000,axis=1).min() for name in ('Load bearing pad','Waistband')))
        packmin=vertices(s.objects['Canopy • padded case'])[:,2].min()
        a.append([f,packmin,min(boxes[o][0][2] for o in straps),*gap,bag.location.z])
    for k,v in hits.items():print(k,len(v),v[0],max(v,key=lambda x:x[1]),v[-1][0])
    key='pack' if joined else 'chute'
    jput(ROOT/'qa'/'parapet'/f'{key}-{tag}-{step}.json',dict(rows=a,hits=hits,scene=sha(BUILD/tag/'25.blend')))
    print('Min pack / lower tape',np.round(np.array(a)[:,1:3].min(axis=0),3),'classes',len(hits))
if __name__=='__main__':review(sys.argv[-2],int(sys.argv[-1]))
