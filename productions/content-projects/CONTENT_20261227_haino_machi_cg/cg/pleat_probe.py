"""Distinguish the sewn seat from unwanted contact on the trouser panels."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reverse_probe import *
def check(n,tag,what):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n}.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();o=s.objects
    slots=[Part([o['Cargo trousers • '+c]]) for c in 'LR']
    front=Part([o['Sweatshirt']])
    if what.isnumeric():index=list(range(1,121,int(what)))
    else:index=list(map(int,what.split(',')))
    hits=defaultdict(list)
    z=[]
    for f in index:
        s.frame_set(f)
        front.reset();front.positions(dg)
        trees=[];row=[f]
        for j,u in enumerate(slots):
            u.reset();u.positions(dg)
            label='LR'[j]
            if f==index[0]:
                v=o['Cargo trousers • '+label].evaluated_get(dg).data
                ids=np.empty(len(v.vertices),'f')
                v.attributes['Distance from hip'].data.foreach_get('value',ids)
                z.append(ids*1000.)
            tr=BVHTree.FromPolygons(u.x,u.triangles,all_triangles=True)
            trees.append(tr)
            a=[(l,r) for l,r in tr.overlap(tr) if l<r]
            if a:
                e=np.array(a)
                keep=~(u.triangles[e[:,0],:,None]==u.triangles[e[:,1],None,:]).any(axis=(1,2))
                e=e[keep];count=len(e)
                if count:
                    w=z[j][u.triangles[e]]
                    hits['self'+label].append((f,count,w.min(),w.max()))
            else:count=0
            row+=[count]
            # Report how far from the seat the sweatshirt and pants cross.
            if j==0:shirt=BVHTree.FromPolygons(front.x,front.triangles,all_triangles=True)
            cross=np.array(tr.overlap(shirt))
            end=0.
            if len(cross):
                level=z[j][u.triangles[cross[:,0]]]
                end=level.max()
                if end>252.:hits['lap'+label].append((f,len(level),level.min(),end))
            row+=[round(end,2)]
        both=np.array(trees[0].overlap(trees[1]))
        ends=[]
        for j,u in enumerate(slots):
            if len(both):
                w=z[j][u.triangles[both[:,j]]]
                ends.append(round(w.max(),2))
                if w.max()>149.:hits['legs'+'LR'[j]].append((f,len(w),w.min(),w.max()))
            else:ends.append(0.)
        row.extend(ends)
        if len(index)<27 or f%12==1:print('SEAMS',n,*row,flush=True)
    print('SUMMARY',n,tag,len(index),len(hits),flush=True)
    for key,v in hits.items():
        q=np.array(v)
        print('ISSUE',key,len(q),q[:,0].min(),q[:,0].max(),'peak',q[:,1].max(),'mm',q[:,2].min(),q[:,3].max(),flush=True)
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,tag,what=arg.split(':')
        check(int(n),tag,what)
