"""Check the staged handling against the evaluated prop and the floor, per pose."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hand_probe import *
def probe(tag,n,step):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n:02d}.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
    prop=s.objects['Prop • rifle']
    colliders=[o for o in prop.children_recursive if o.type=='MESH' and not o.name.startswith(('Flash','Incandescent','Amber'))]
    def posed(o,base):
        q=o.evaluated_get(d)
        T=np.array(base@q.matrix_world)
        v=arrays(q)
        return (v@T[:3,:3].T+T[:3,3])*1000
    s.frame_set(1)
    basis=prop.matrix_world.inverted()
    hands=[s.objects['Glove and fingertip • '+k] for k in 'RL']
    shoes=[next(o for o in hands[0].parent.parent.children if o.name.startswith(k+' • instep')) for k in 'RL']
    parts=['Toe box','White midsole','Tread','Lugs','Rubber ankle','Heel tab']
    floor=[q for sk in shoes for q in sk.children_recursive if q.type=='MESH' and q.name.startswith(tuple(parts))]
    vert=[];poly=[];names=[]
    for o in colliders:
        points=posed(o,basis);k=len(vert);vert.extend(points)
        polys=o.evaluated_get(d).data.polygons
        poly.extend([tuple(k+i for i in p.vertices) for p in polys])
        names.extend([o.name]*len(polys))
    surf=BVHTree.FromPolygons(vert,poly)
    coll=collections.Counter()
    fp=[[tuple(p.vertices) for p in o.evaluated_get(d).data.polygons] for o in hands]
    tags=[region(q.evaluated_get(d)) for q in hands]
    out=[];seen=set()
    for f in range(1,s.frame_end+1,step):
        s.frame_set(f)
        row=[f]
        for j,o in enumerate(hands):
            Q=o.evaluated_get(d);g=posed(o,prop.matrix_world.inverted())
            T=BVHTree.FromPolygons(g,fp[j])
            crosses=T.overlap(surf)
            for face,part in crosses:coll[(j,int(tags[j][fp[j][face][0]]),names[part])]+=1
            row.extend([len(crosses),(g@np.array(prop.matrix_world)[2,:3]+1000.*prop.matrix_world[2][3]).min()])
            if f==1:
                vv=arrays(o);tf=[tuple(p.vertices) for p in o.data.polygons]
                tree=BVHTree.FromPolygons(vv,tf)
                for k,l in tree.overlap(tree):
                    if k<l and set(tf[k]).isdisjoint(tf[l]):print('FOLD',j,k,l,tf[k],tf[l])
        row.extend([min(posed(o,Matrix.Identity(4))[:,2].min() for o in floor if o.parent==shoe) for shoe in shoes])
        row.append((np.asarray(vert)@np.array(prop.matrix_world)[2,:3]+1000*prop.matrix_world[2][3]).min())
        if f in (1,7,14,23,31,48,51,59,61,71,83,111,120):print('CHECK',n,np.round(row,2),flush=True)
        out.append(row)
    print('PEAK',n,np.min(out,0).round(3),np.max(out,0).round(3),flush=True)
    print('OVERLAP',n,coll.most_common(20),flush=True)
    p=ROOT/'qa'/'contact'/f'prop-{n}-{tag}-{step}.csv'
    np.savetxt(p,np.asarray(out),delimiter=',',fmt='%.5f',header='frame,crossR,zR,crossL,zL,right shoe,left shoe,prop')
if __name__=='__main__':
    for spec in sys.argv[sys.argv.index('--')+1:]:
        n,tag,step=spec.split(':')
        probe(tag,int(n),int(step))
