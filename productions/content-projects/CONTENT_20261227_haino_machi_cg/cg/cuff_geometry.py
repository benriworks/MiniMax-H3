"""Measure both moving sleeves and gloves in the forearm coordinate frame."""
from pathlib import Path
import sys,itertools
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trail_probe import Part
from reel import *
from rooftop_view import DIR
import numpy as np,bpy

def sides(s,j):
    name='RL'[j]
    code=str(2*j-1)
    hand=s.objects[name+' • wrist']
    return {'hand':s.objects['Glove and fingertip • '+name],
            'elastic':next(a for a in hand.children if a.name.startswith('Glove • elastic')),
            'edge':next(a for a in hand.children if a.name.startswith('Glove • hem')),
            'cuff':s.objects['Stretched rib • '+code],
            'sleeve':s.objects['Fleece • folds '+code]}

def inspect(n,tag,step):
    import mathutils
    path=BUILD/tag/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    report=[]
    for j in (0,1):
        group=sides(s,j)
        parts={k:Part([v]) for k,v in group.items() if not v.hide_render}
        pair=list(itertools.combinations(parts,2))
        s.frame_set(86 if n==2 else 18)
        cuff=group['cuff']
        if j==0:
            for name,o in group.items():
                if o.type!='MESH':continue
                a=np.array([v.co[:] for v in o.data.vertices])*1000
                print(name,len(a),np.round(a.min(0),2),np.round(a.max(0),2),[m.name for m in o.data.materials],flush=True)
                if name=='sleeve':
                    rings=a.reshape(-1,48,3)
                    print('Sleeve end',np.round(np.c_[rings[:,:,2].mean(1),np.linalg.norm(rings[:,:,:2],axis=2).mean(1)][-14:],1).T)
        for frame in (range(1,121,step) if step>0 else (1,44,52,86,120) if n==2 else (18,43,66,89,120)):
            s.frame_set(frame)
            matrix=np.array(s.objects['RL'[j]+' • wrist'].matrix_world.inverted())
            def local(x):return x@matrix[:3,:3].T+matrix[:3,3]*1000.
            for k,p in parts.items():
                p.reset()
                a=local(p.positions(dg))
                if frame in (86 if n==2 else 18,) and j==0:
                    print(k,'vs wrist mm',a.min(0).round(2),a.max(0).round(2),'above floor',round(p.x[:,2].min(),3),flush=True)
            row=dict(frame=frame,side=j)
            # Look for contacts between nonadjacent faces of the new return.
            # Ignore shared edges and vertices, including the lining cap.
            if 'Cuff start' in group['sleeve']:
                from mathutils.bvhtree import BVHTree
                v=parts['sleeve']
                x=local(v.x).astype(np.float64)
                t=v.triangles
                t=t[x[:,1][t].min(1)<169.]
                tree=BVHTree.FromPolygons(x,t,all_triangles=True)
                h=np.array(tree.overlap(tree),dtype=np.int32).reshape(-1,2)
                h=h[h[:,0]<h[:,1]]
                if len(h):
                    shared=(t[h[:,0],:,None]==t[h[:,1],None,:]).any((1,2))
                    h=h[~shared]
                coords=x[t[h[:,0]]].mean(1)
                row['fold-inward']=[len(h),*(list(map(float,np.round([coords[:,1].min(),coords[:,1].max()],2))) if len(h) else [])]
            for a,b in pair:
                u,v=parts[a],parts[b]
                answer=u.overlap(v,dg)
                hits=[]
                if answer:
                    hits=u.tree(dg).overlap(v.tree(dg))
                    coords=local(u.x[u.triangles[np.array(hits)[:,0]]].mean(1))
                row[a+'-'+b]=[len(hits),*(list(map(float,np.round([coords[:,1].min(),coords[:,1].max()],2))) if hits else [])]
                if hits and step<0 and a=='hand' and b=='sleeve' and frame in (86,18):
                    print('Inside',j,coords.min(0).round(1).tolist(),coords.max(0).round(1).tolist(),coords.mean(0).round(1).tolist(),flush=True)
            if j==0 and step<0:print(frame,{k:v for k,v in row.items() if isinstance(v,list) and v[0]},flush=True)
            report.append(row)
    if step>0:
        jput(DIR/f'C{n:02d}-{tag}-cuffs-{step}.json',dict(scene=sha(path),samples=report))
        for k in report[0]:
            if '-' in k:print(n,k,sum(1 for row in report if row[k][0]),'of',len(report),max(row[k][0] for row in report))
def survey(n,tag):
    fn=BUILD/tag/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(fn),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    obs=[sides(s,j) for j in range(2)]
    pieces=[g['sleeve'] for g in obs]
    axes=[]
    for o in pieces:
        assert len(o.data.vertices)==48*269
        for q in o.modifiers:
            if q.type=='SUBSURF':q.show_viewport=False
        pts=np.array([v.co[:] for v in o.data.vertices]).reshape(-1,48,3)
        sel=pts[-48:].reshape(-1,3)
        axes.append((pts,np.c_[sel,np.ones(len(sel))]))
    print('TAIL',[(i,round(np.mean(row[:,2])*1000,2),round(np.mean(np.linalg.norm(row[:,:2],axis=1))*1000,2)) for i,row in enumerate(axes[0][0]) if i%3==1 and i>=215],flush=True)
    dh=bpy.context.evaluated_depsgraph_get()
    poses=[]
    worst=0
    for f in range(1,121):
        s.frame_set(f)
        frame=[]
        for j,(o,g) in enumerate(zip(pieces,obs)):
            a=o.evaluated_get(dh)
            w=g['hand'].parent
            matrix=np.array(w.matrix_world.inverted()@a.matrix_world)
            co=np.empty((len(a.data.vertices),3),np.float32)
            a.data.vertices.foreach_get('co',co.ravel())
            src,bind=axes[j]
            v=co[-len(bind):]@matrix[:3,:3].T+matrix[:3,3]
            T=np.linalg.lstsq(bind,v,rcond=None)[0]
            worst=max(worst,np.max(np.abs(bind@T-v)))
            if f in (1,44,56,86,120) and j==0:
                cen=np.array([[0,0,h,1.] for h in (.414,.46,.49,.53)])@T
                print('FROM',n,f,'C',np.rint(cen*1000).astype(int).tolist(),'T',np.round(T[:3],2).tolist(),flush=True)
            frame.append(T)
        poses.append(frame)
    print('Map residual',worst,flush=True)
    assert worst<.00001
    path=DIR/f'wrists-{n}-{tag}.npz'
    if path.exists():
        old=np.load(path)
        assert old['source']==sha(fn) and np.allclose(poses,old['matrices'])
    else:np.savez_compressed(path,matrices=poses,source=sha(fn))

if __name__=='__main__':
    step,*items=sys.argv[sys.argv.index('--')+1:]
    for pair in items:
        i,label=pair.split(':')
        if step=='survey':survey(int(i),label)
        else:inspect(int(i),label,int(step))
