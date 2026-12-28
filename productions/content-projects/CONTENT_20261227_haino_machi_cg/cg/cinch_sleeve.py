"""Swing the elbow about a pinned hand. Check the tapes against both sleeves."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wire_probe import *
from read_straps import measure_curves
def review(tag,begin,end,step):
    path=BUILD/tag/'25.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    measure_curves(s,dg)
    o=s.objects
    rig=o['Rig • articulated cloth']
    from collections import defaultdict
    detail=defaultdict(list)
    polygons={}
    def verts(a):return samples(a,dg,Matrix.Identity(4))
    def poly(a):
        if a not in polygons:
            polygons[a]=[tuple(v.vertices) for v in a.evaluated_get(dg).data.polygons]
        return polygons[a]
    variants=[0,3,-3,6,-6,10,-10,15,-15,22,-22]
    for f in range(begin,end+1,step):
        s.frame_set(f)
        for j,c in enumerate('RL'):
            arm=o['Fleece • folds '+str(2*j-1)]
            parts=[o[p+' • '+c] for p in ['Load bearing pad','Waistband','Adjustment','Leg tape']]
            for k in ['Sternum clip • '+('socket','tongue')[j],'D-ring • '+('right','left')[j]]:
                parts.extend([u for u in o[k].children if u.type=='MESH'])
            fabric=verts(arm)
            l,h=fabric.min(0),fabric.max(0)
            possible={}
            for u in parts:
                p=verts(u)
                if (p.min(0)-h>36).any() or (p.max(0)-l<-36).any():continue
                possible[u]=BVHTree.FromPolygons(p,poly(u))
            if not possible:continue
            pivot=np.array(rig.matrix_world@rig.pose.bones['Upper arm.'+c].head)*1000
            joint=np.array(o[c+' • wrist'].matrix_world.translation)*1000
            axis=V(joint-pivot).normalized()
            r=[]
            for k in variants:
                q=fabric if k==0 else (fabric-pivot)@np.asarray(Matrix.Rotation(np.deg2rad(k),3,axis)).T+pivot
                tree=BVHTree.FromPolygons(q,poly(arm))
                hits={u.name:len(t.overlap(tree)) for u,t in possible.items()}
                r.append(sum(hits.values()))
                if not k:
                    if r[0]==0:break
                    for u,count in hits.items():
                        if count:detail[c+' × '+u].append([f,count])
                    print(c,f,'hits',[(u,count) for u,count in hits.items() if count],flush=True)
            if r[0]:print('swing',c,f,*[str(k)+'/'+str(v) for k,v in zip(variants,r)],flush=True)
    print('SLEEVES',tag,len(detail),'groups',sum(len(a) for a in detail.values()),flush=True)
    jput(ROOT/'qa'/'contact'/f'sleeve-{tag}-{begin}-{end}-{step}.json',dict(source=sha(path),hits=detail))
if __name__=='__main__':review(sys.argv[-4],*map(int,sys.argv[-3:]))
