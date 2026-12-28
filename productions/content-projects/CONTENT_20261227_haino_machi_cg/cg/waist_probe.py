"""C25. Measure hem crossings on evaluated meshes in chest space, in mm."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wire_probe import *
def run(tag,first=1,last=120):
    path=BUILD/tag/'25.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    shell=s.objects['Pullover • shaped back']
    panels={'hem':shell,'patch':s.objects['Kangaroo pocket']}
    leg={'R':s.objects['Cargo trousers • R'],'L':s.objects['Cargo trousers • L'],'hips':s.objects['Hip']}
    joined=s.objects.get('Trousers • joined seat')
    if joined:leg={'joined':joined}
    polys={};nodes={}
    def surface(o,inv):
        r=samples(o,dg,inv)
        if o not in polys:
            mesh=o.evaluated_get(dg).data
            polys[o]=[tuple(p.vertices) for p in mesh.polygons]
            nodes[o]=[set(p) for p in polys[o]]
        return BVHTree.FromPolygons(r,polys[o]),r
    rows={};folds={}
    for frame in range(first,last+1):
        s.frame_set(frame)
        inv=shell.matrix_world.inverted()
        if frame==first or joined:
            cloth={k:surface(p,inv) for k,p in panels.items()}
        if frame==first:reference={k:v.copy() for k,(_,v) in cloth.items()}
        for label,obj in leg.items():
            tree,points=surface(obj,inv)
            if label!='hips':
                inside=[(i,j) for i,j in tree.overlap(tree) if i<j and nodes[obj][i].isdisjoint(nodes[obj][j])]
                if inside:
                    use=np.array(sorted(set.union(*(nodes[obj][i]|nodes[obj][j] for i,j in inside))))
                    folds.setdefault(label,[]).append([frame,len(inside),*points[use].mean(0).round(2).tolist()])
            for key,(panel,verts) in cloth.items():
                pairs=tree.overlap(panel)
                if not pairs:continue
                # Use the first sampled height of each touched shirt polygon as a
                # conservative bound. This is not the exact depth of clipping.
                use=set.union(*(nodes[panels[key]][j] for _,j in pairs))
                v=verts[list(use)]
                z=reference[key][list(use),2]
                rows.setdefault(key+'-'+label,[]).append([frame,len(pairs),round(float(z.max()),2),*v.mean(0).round(2).tolist()])
        if frame%30==0:print('HEM',frame,flush=True)
    for k,v in rows.items():
        print('HEM',k,len(v),'max',max(v,key=lambda a:a[2]),'above -25 mm',sum(a[2]>-25 for a in v),flush=True)
    for k,v in folds.items():
        print('FOLDS',k,len(v),max(v,key=lambda a:a[1]),flush=True)
    jput(ROOT/'qa'/'contact'/f'waist-{tag}-{first}-{last}.json',
         dict(source=sha(path),start=first,end=last,crossings=rows,nonAdjacent=folds))
if __name__=='__main__':
    tag,*args=sys.argv[sys.argv.index('--')+1:]
    run(tag,*map(int,args))
