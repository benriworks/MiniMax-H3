"""Inspect control cage self-contact before building the storage-room scene."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dexterity import *
from mathutils.bvhtree import BVHTree

def inspect(label):
    source=np.load(DATA/'controls_22_vfx14.npz')
    pose0=np.load(DATA/f'cradle_{label}.npz')
    pose=pose0['pose']
    seq=np.r_[0,21,25,54,71,75,87,91,95:120]
    out=[]
    for side in 'RL':
        tags=source[side+'tags']
        poly=source[side+'faces'].tolist()
        local=np.linalg.inv(pose[:,0])@pose[:,1+'RL'.index(side)]
        vertices=pose0[side]
        x,_=offset_surface(vertices,local,22,tags,staged=True)
        found={}
        trees=[]
        for i in seq:
            tree=BVHTree.FromPolygons(x[i]*1e3,poly)
            trees.append(BVHTree.FromPolygons(transform(local[i:i+1],x[i:i+1])[0]*1.e3,poly))
            for k,j in tree.overlap(tree):
                if j>=k or not set(poly[j]).isdisjoint(poly[k]):continue
                a,b=poly[j],poly[k]
                key=(int(tags[a[0]]),int(tags[b[0]]))
                found.setdefault(key,[]).append((i+1,a[0],b[0]))
        for key,v in found.items():
            print(side,key,len(v),'range',np.min(v,0),np.max(v,0),'start',v[:2],'end',v[-2:],flush=True)
        out.append(trees)
    hits=[(int(seq[j]+1),len(a.overlap(b))) for j,(a,b) in enumerate(zip(*out)) if a.overlap(b)]
    print('Sampled',len(seq),'cross',hits,flush=True)

if __name__=='__main__':inspect(sys.argv[-1])
