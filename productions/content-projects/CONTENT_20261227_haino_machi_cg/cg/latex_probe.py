"""Check the sculpted scientist's glove on the shot 28 time line."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from switch_probe import *
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
from collections import Counter

def check(tag,step=1,sub=False):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'28.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    o=s.objects['Gauntlet • continuous']
    ctr=Counter()
    vec=[]
    for frame in sorted(set([*range(1,s.frame_end+1,step),53,62,73,82,87,89,98,120])):
        s.frame_set(frame)
        if sub:
            mm=o.evaluated_get(dg).data
            pos=samples(o,dg,Matrix.Identity(4))
        else:
            mm=o.data
            pos=np.empty(len(mm.vertices)*3,np.float32)
            mm.shape_keys.key_blocks[frame-1].data.foreach_get('co',pos)
            pos=pos.reshape(-1,3)*1000.
        if frame==1:
            labels=np.empty(len(mm.polygons),np.int32)
            mm.attributes['Zone'].data.foreach_get('value',labels)
            poly=[tuple(p.vertices) for p in mm.polygons]
            print('surface',len(pos),len(poly),flush=True)
        tree=BVHTree.FromPolygons(pos,poly)
        hits=tree.overlap(tree)
        counts=Counter()
        for i,j in hits:
            if i>=j or not set(poly[i]).isdisjoint(poly[j]):continue
            k=tuple(sorted([int(labels[i]),int(labels[j])]))
            counts[k]+=1
            if not ctr[k]:print('FIRST',frame,k,poly[i],poly[j],pos[list(poly[i])].mean(0).round(3),flush=True)
            ctr[k]+=1
        deck=0
        if sub:
            for p in s.objects:
                if p.hide_render or p.type!='MESH' or not p.name.startswith(('Push switch','Instrument deck','Switch bezel')):continue
                surf=BVHTree.FromPolygons(samples(p,dg,Matrix.Identity(4)),[tuple(q.vertices) for q in p.evaluated_get(dg).data.polygons])
                deck+=len(tree.overlap(surf))
        vec.append([frame,sum(counts.values()),deck])
        if frame in (1,53,62,87,120):print('GLOVE',frame,counts,'deck',deck,flush=True)
    print('ALL',len(vec),'counts',ctr,'peak',np.amax(vec,0),flush=True)
    folder=ROOT/'qa'/'contact'
    np.savetxt(folder/f'glove-{tag}-{int(sub)}-{step}.csv',vec,delimiter=',',fmt='%i',header='f,inside,deck')
if __name__=='__main__':
    tag,step,sub=sys.argv[sys.argv.index('--')+1:]
    check(tag,int(step),bool(int(sub)))
