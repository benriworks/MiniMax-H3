"""Validate cage candidates before adding them to the powered shot."""
from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dexterity import offset_surface,transform,cyc,CACHE,ROOT
import numpy as np
from mathutils.bvhtree import BVHTree

def check(tags,step):
    folder=CACHE/'cast'
    q=dict(np.load(folder/'controls_22_vfx14.npz'))
    h=dict(np.load(folder/'cradle_pivot2.npz'))
    ph=h['pose'][:,0]
    rel=np.linalg.inv(ph)[:,None]@h['pose'][:,1:]
    groups=[];faces=[];ring=[]
    for side in 'RL':
        p=q[side+'tags']
        groups.append(p)
        index=np.zeros(len(p),int)
        for k in range(6):
            ix=np.flatnonzero(p==k)
            index[ix]=np.arange(len(ix))//(36 if k==5 else 12)
        ring.append(index)
        faces.append([tuple(a) for a in q[side+'faces'].tolist()])
    for tag in tags:
        if tag=='prior':v=np.stack([h['R'],h['L']],1)
        else:v=np.load(folder/f'strain_{tag}.npz')['skin']
        meshes=[];peaks=[]
        for j in range(2):
            new,delta=offset_surface(v[:,j],rel[:,j],22,groups[j],staged=True)
            meshes.append(transform(rel[:,j],new))
            peaks.append(np.percentile(delta*1000.,[99.9,100]))
        counts=collections.Counter()
        rings=collections.Counter()
        rows=[]
        ids=sorted(set(range(0,120,step))|set(range(98,120,1 if step<6 else 3))|{119})
        for f in ids:
            trees=[BVHTree.FromPolygons(p[f].tolist(),faces[j]) for j,p in enumerate(meshes)]
            row=[f+1]
            for j,t in enumerate(trees):
                k=0;g=groups[j];r=ring[j];part=faces[j]
                for a,b in t.overlap(t):
                    if a>=b or not set(part[a]).isdisjoint(part[b]):continue
                    i,l=part[a][0],part[b][0]
                    counts[(j,int(g[i]),int(g[l]))]+=1
                    rings[(j,int(g[i]),int(g[l]),int(r[i]),int(r[l]))]+=1
                    k+=1
                row.append(k)
            row.append(len(trees[0].overlap(trees[1])))
            rows.append(row)
        print('POSE',tag,'offset',np.round(peaks,3).tolist(),'worst',np.max(rows,axis=0),flush=True)
        print('AFFECTED',tag,'n',np.count_nonzero(np.asarray(rows)[:,1:],axis=0),'pairs',counts.most_common(9),'rings',rings.most_common(6),flush=True)
        np.savetxt(ROOT/'qa'/'contact'/f'pressure-{tag}-{step}.csv',rows,delimiter=',',fmt='%d',header='f,selfR,selfL,other')
if __name__=='__main__':check(sys.argv[sys.argv.index('--')+1:-1],int(sys.argv[-1]))
