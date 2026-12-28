"""Undivided hand self-contact before binding the pose in Blender."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict

def inspect(names):
    src=BUILD/'chemE'/'30.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    o=bpy.context.scene.objects['Hand • black latex R']
    faces=[tuple(p.vertices) for p in o.data.polygons]
    sets=[set(v) for v in faces]
    tag=np.empty(len(faces),np.int32)
    o.data.attributes['Zone'].data.foreach_get('value',tag)
    ids=np.empty(len(o.data.vertices),'f')
    o.data.attributes['Anatomical region'].data.foreach_get('value',ids)
    numbers=np.int32(ids)
    rings=np.zeros(len(numbers),'i')
    for k in range(6):
        key=np.flatnonzero(numbers==k)
        rings[key]=np.arange(len(key))//(12 if k<5 else 36)
    if names==['topology']:
        path=CACHE/'cast'/'glove_topology.npz'
        if path.exists():raise FileExistsError(path)
        quads=[list(p)+[p[-1]]*(4-len(p)) for p in faces if len(p)<=4]
        large=[list(p) for p in faces if len(p)>4]
        print('GLOVE',len(ids),len(faces),len(quads),Counter(map(len,large)))
        for p in large:quads.extend([[p[0],p[j],p[j+1],p[j+1]] for j in range(1,len(p)-1)])
        np.savez_compressed(path,source=sha(src),quads=np.int32(quads),rings=rings,zone=numbers)
        return
    for name in names:
        data=np.load(CACHE/'cast'/f'glove_{name}.npz')
        bad=defaultdict(list)
        total=Counter()
        keep=[]
        for f,v in enumerate(data['hand'],1):
            tree=BVHTree.FromPolygons(v*1000.,faces)
            hits=[(i,j) for i,j in tree.overlap(tree) if i<j and sets[i].isdisjoint(sets[j])]
            count=Counter()
            for i,j in hits:
                a,b=sorted([i,j],key=lambda k:tag[k])
                k=(int(tag[a]),int(tag[b]))
                ra,rb=(int(rings[faces[h][-1]]) for h in [a,b])
                bad[k].append((f,ra,rb))
                count[k]+=1
                keep.append((f,a,b,*k,ra,rb))
            total[f]=len(hits)
            if f in (1,41,51,61,76,85,89,91,97,120):print('GRIP',f,len(hits),dict(count))
        print('Total',name,sum(total.values()),'at',sum(c>0 for c in total.values()),'frames')
        for k,v in bad.items():
            print('PAIR',k,len(v),'time/rings',np.min(v,axis=0),np.max(v,axis=0))
        np.savetxt(ROOT/'qa'/'contact'/f'box-{name}.csv',np.int32(keep).reshape(-1,7),delimiter=',',fmt='%d',header='frame,i,j,part1,part2,row1,row2')
if __name__=='__main__':inspect(sys.argv[sys.argv.index('--')+1:])
