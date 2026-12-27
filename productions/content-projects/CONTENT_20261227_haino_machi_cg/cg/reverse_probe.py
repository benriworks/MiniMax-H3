"""Check the silhouette performance against both the floor rig and the fitted pose."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trail_probe import *

def overlap(a,b,dg):
    a.positions(dg);b.positions(dg)
    lo=np.maximum(a.box[0],b.box[0])-.0001
    hi=np.minimum(a.box[1],b.box[1])+.0001
    if np.any(lo>hi):return None
    trees=[]
    for u in (a,b):
        sel=np.ones(len(u.triangles),bool)
        for j in range(3):
            if lo[j]>u.box[0][j]+.0001:
                mask=u.x[:,j]>=lo[j]
                sel&=mask[u.triangles].any(axis=1)
            if hi[j]<u.box[1][j]-.0001:
                mask=u.x[:,j]<=hi[j]
                sel&=mask[u.triangles].any(axis=1)
        if not sel.any():return None
        ids,tri=np.unique(u.triangles[sel],return_inverse=True)
        v=u.x[ids]
        tri=tri.reshape(-1,3)
        trees.append((BVHTree.FromPolygons(v,tri,all_triangles=True),v,tri))
    aa,x,ix=trees[0];bb,_,_=trees[1]
    m=aa.overlap(bb)
    if not m:return None
    return len(m),x[ix[[u for u,w in m],0]].mean(axis=0)

def check(n,tag,ver,step=1):
    path=BUILD/tag/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    pose=np.load(CACHE/'cast'/f'back_fit_{n:02d}_{ver}.npz')
    o=s.objects
    root=o['Expression | nagi'].parent.parent.parent
    rig=next(k for k in root.children if k.type=='ARMATURE')
    hand='RL'
    wrists=[next(k for k in root.children if k.name.startswith(side+' • wrist')) for side in hand]
    comp={key:Part([o['Glove and fingertip • '+key]]) for key in hand}
    comp['chest']=Part([o['Pullover • shaped back']])
    comp['hip']=Part([ob for ob in root.children_recursive if ob.name.startswith('Hip')])
    for i,side in enumerate(hand):
        comp['leg'+side]=Part([ob for ob in root.children if ob.name.startswith('Cargo trousers • '+side)])
        comp['arm'+side]=Part([o['Fleece • folds '+str(2*i-1)]])
    pairs=[(s0,t) for s0 in 'RL' for t in ('chest','hip','legR','legL','arm'+('L' if s0=='R' else 'R'))]
    pairs+=[('arm'+c,t) for c in hand for t in ('leg'+c,'hip')]+[('R','L')]
    dg=bpy.context.evaluated_depsgraph_get()
    worst=0.;found=defaultdict(list)
    rows=[]
    for f in range(1,s.frame_end+1,step):
        s.frame_set(f)
        for v in comp.values():v.reset()
        r=np.asarray(root.matrix_world.inverted())
        positions=[]
        for j,c in enumerate(hand):
            b=rig.pose.bones['Upper arm.'+c]
            x=np.array([rig.matrix_world@b.head,rig.matrix_world@b.tail,wrists[j].matrix_world.translation])
            actual=x@r[:3,:3].T+r[:3,3]
            worst=max(worst,np.max(np.linalg.norm(actual-pose[c][f-1],axis=-1))*1000.)
            positions.append(actual[-1])
        row=[f]
        for u,v in pairs:
            val=overlap(comp[u],comp[v],dg)
            row.append(val[0] if val else 0)
            if val:
                found[(u,v)].append(f)
                if len(found[(u,v)])<=3:
                    print('OVERLAP',f,u,v,val[0],np.rint(val[1]),flush=True)
        if f in (1,41,81,120):
            print('FRAME',n,f,'errors',sum(row[1:]),'worst',round(worst,6),flush=True)
        rows.append(row)
    np.savetxt(ROOT/'qa'/'contact'/f'backview-{n}-{tag}-{step}.csv',np.asarray(rows),fmt='%d',header='frame,'+','.join(u+'-'+v for u,v in pairs),delimiter=',')
    print('FINAL',tag,n,len(rows),'frames',len(pairs),'pairs','max err',round(worst,6),flush=True)
    for (u,v),hit in found.items():
        print(u,v,len(hit),min(hit),max(hit),flush=True)
if __name__=='__main__':
    for job in sys.argv[sys.argv.index('--')+1:]:
        n,tag,pre,step=job.split(':')
        check(int(n),tag,pre,int(step))
