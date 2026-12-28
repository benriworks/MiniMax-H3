"""Inspect the edited and fully subdivided C30 glove and moving sleeve joint."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from switch_probe import *
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
from collections import Counter

def check(tag,step):
    source=BUILD/tag/'30.blend'
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    hand=s.objects['Hand • black latex R']
    arm=s.objects['Rubber gauntlet']
    assert not hand.hide_render and not arm.hide_render
    assert hand.modifiers['Silhouette'].levels==hand.modifiers['Silhouette'].render_levels==2
    assert s['version']==tag
    poly={};bins=Counter();rows=[]
    def geometry(o):
        m=o.evaluated_get(dg).data
        if o.name not in poly:
            poly[o.name]=[tuple(p.vertices) for p in m.polygons]
        fs=poly[o.name]
        points=samples(o,dg,arm.matrix_world.inverted())
        return points,fs,BVHTree.FromPolygons(points,fs)
    for f in sorted(set([*range(1,121,step),1,9,32,41,47,49,50,51,52,53,60,75,90,110,120])):
        s.frame_set(f)
        p,fs,tree=geometry(hand)
        q,faces,rim=geometry(arm)
        if f==1:
            mat=hand.evaluated_get(dg).data
            zones=np.empty(len(fs),np.int32)
            mat.attributes['Zone'].data.foreach_get('value',zones)
            print('WRAP',len(p),len(fs),len(faces),flush=True)
        cnt=0
        for i,j in tree.overlap(tree):
            if i>=j or not set(fs[i]).isdisjoint(fs[j]):continue
            k=tuple(sorted([int(zones[y]) for y in (i,j)]))
            if not bins[k]:
                print('FIRST',f,k,i,j,p[list(fs[i])].mean(0).round(2),flush=True)
            bins[k]+=1;cnt+=1
        # Joining the two fabrics is deliberate at the seam. Require
        # continuity without a second overlap on the forearm or wrist.
        pairs=tree.overlap(rim)
        if pairs:
            v=p[np.unique(np.array([fs[i] for i,_ in pairs]).ravel())]
            z0,z1=v[:,2].min(),v[:,2].max()
            b=np.floor(np.arctan2(v[:,1],v[:,0])*18./np.pi).astype(int)%36
            around=len(np.unique(b))
        else:
            z0=z1=around=0
        rows.append([f,cnt,len(pairs),z0,z1,around])
        if f in (1,41,52,75,110,120):print('FOLD',np.round(rows[-1],2),flush=True)
    print('CLOSURE',len(rows),dict(bins),np.min(rows,0).round(2),np.max(rows,0).round(2),flush=True)
    out=ROOT/'qa/contact'/f'bead-{tag}-{step}.csv'
    np.savetxt(out,rows,delimiter=',',fmt='%.4f',header='frame,self,joining_pairs,z_min_mm,z_max_mm,sectors_10deg')
if __name__=='__main__':
    target,step=sys.argv[sys.argv.index('--')+1:]
    check(target,int(step))
