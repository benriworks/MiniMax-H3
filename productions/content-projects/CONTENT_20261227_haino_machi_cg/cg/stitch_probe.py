"""Measure how far along the sleeve the attached bodice and its seam meet."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reverse_probe import *

def inspect(n,tag,skip):
    path=BUILD/tag/f'{n}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    o=s.objects
    coat=Part([o['Sweatshirt']])
    sides=[Part([o['Fleece • folds '+j]]) for j in ('1','-1')]
    lines=[]
    for f in range(1,s.frame_end+1,skip):
        s.frame_set(f)
        coat.reset();coat.positions(dg)
        dress=BVHTree.FromPolygons(coat.x,coat.triangles,all_triangles=True)
        row=[f]
        for j,v in enumerate(sides):
            v.reset();v.positions(dg)
            tree=BVHTree.FromPolygons(v.x,v.triangles,all_triangles=True)
            overlap=dress.overlap(tree)
            pc=np.unique(v.triangles[np.array([k for _,k in overlap],int)])
            ring=v.x[:212*48].reshape(212,48,3)
            low=np.min([dress.find_nearest(q)[-1] for q in ring[:65:4,::6].reshape(-1,3)])
            near=(pc[pc<212*48]//48)
            row.extend([len(overlap),low,near.min() if len(near) else -1,near.max() if len(near) else -1])
        lines.append(row)
        if f in [1,31,61,91,116,120]:print('JOIN',np.round(row,3),flush=True)
    q=np.array(lines)
    print('PATCH',tag,len(q),'separated',np.sum(q[:,[1,5]]==0,0),'range',np.round([q.min(0),q.max(0)],2),flush=True)
    np.savetxt(ROOT/f'qa/contact/stitch-{n}-{tag}-{skip}.csv',q,delimiter=',',fmt='%.4f',
        header='frame,pairsL,nearestSampleMmL,firstL,lastL,pairsR,nearestSampleMmR,firstR,lastR')
if __name__=='__main__':
    for a in sys.argv[sys.argv.index('--')+1:]:
        n,tag,step=a.split(':')
        inspect(int(n),tag,int(step))
