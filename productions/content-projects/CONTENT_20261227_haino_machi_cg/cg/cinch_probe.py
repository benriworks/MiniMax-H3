"""C25. Inspect evaluated finger surfaces against release hardware and carrying straps."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wire_probe import *
from collections import defaultdict
def read(tag,step=1,end=54):
    path=BUILD/tag/'25.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    o=s.objects
    from read_straps import measure_curves
    measure_curves(s,dg)
    groups=[]
    coarse={}
    for j,c in enumerate('RL'):
        k=('right','left')[j]
        def parts(base):return [v for v in o[base].children if v.type=='MESH' and not v.hide_render]
        groups+=[('clip'+c,parts('Sternum clip • '+('socket','tongue')[j])),
                 ('tape'+c,[o['Waistband • '+c]]),
                 ('pad'+c,[o['Load bearing pad • '+c]]),
                 ('ring'+c,parts('D-ring • '+k)),
                 ('tab'+c,[o['Adjustment • '+c]]),
                 ('leg'+c,[o['Leg tape • '+c],*parts('D-ring • '+k+'.001')])]
    def geom(a):
        if a not in coarse:
            polys=[tuple(f.vertices) for f in a.evaluated_get(dg).data.polygons]
            coarse[a]=polys
        return samples(a,dg,Matrix.Identity(4)),coarse[a]
    def bounds(x):return x.min(0),x.max(0)
    hand=[o['Glove and fingertip • '+c] for c in 'RL']
    detail=defaultdict(list);out=[]
    for f in range(1,end+1,step):
        s.frame_set(f)
        geos={u:geom(u) for _,obs in groups for u in obs}
        allpts={k:np.concatenate([geos[u][0] for u in v]) for k,v in groups}
        for j,c in enumerate('RL'):
            g=hand[j]
            x,ps=geom(g)
            t=BVHTree.FromPolygons(x,ps)
            gl,gh=bounds(x)
            values=[]
            for which,objs in groups:
                pts=allpts[which]
                lower,higher=bounds(pts)
                gap=max(float((lower-gh).max()),float((gl-higher).max()))
                n=0;near=999.
                if gap<9.:
                    for ob in objs:
                        q,polys=geos[ob]
                        lo,hi=bounds(q)
                        if (lo>gh+9.).any() or (gl>hi+9.).any():continue
                        hit=t.overlap(BVHTree.FromPolygons(q,polys))
                        n+=len(hit)
                    pos=pts[((pts>gl-9)&(pts<gh+9)).all(1)]
                    for p in pos:
                        pt,unit,index,dist=t.find_nearest(p)
                        d=(V(p)-pt).dot(unit) if n else dist
                        near=min(near,d)
                if n:detail[c+'-'+which].append([f,n,round(near,3)])
                values.extend([n,near])
            out.append([f,j,*values])
            if f in {1,10,13,16,19,22,25,27,29,32,35,38,40}:
                print('grip',f,c,*[name+' '+str(n)+'/'+str(round(v,2)) for (name,_),n,v in zip(groups,values[::2],values[1::2]) if n or v<9],flush=True)
    root=ROOT/'qa'/'contact'
    head='frame,side,'+','.join(name+'_faces,'+name+'_mm' for name,_ in groups)
    np.savetxt(root/f'clasp-{tag}-{step}-{end}.csv',out,header=head,delimiter=',',fmt='%.5f')
    jput(root/f'clasp-{tag}-{step}-{end}.json',dict(hits=detail,source=sha(path)))
    for k,records in detail.items():
        print(k,len(records),records[0],max(records,key=lambda a:a[1]),records[-1])
    print('GRIP',tag,len(out)//2,'frames',sum(len(a) for a in detail.values()),'contacts')
if __name__=='__main__':read(sys.argv[-3],int(sys.argv[-2]),int(sys.argv[-1]))
