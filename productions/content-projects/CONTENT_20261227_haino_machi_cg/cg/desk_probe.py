"""Check the reader's crossed hands against each other and the news desk.

All tests are in millimetres in the saved scene, with subdivision applied.
The sleeves are open at the inside facing, where the arm goes into them.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hand_probe import *

def points(o):
    T=np.array(o.matrix_world)
    return (arrays(o)@T[:3,:3].T+T[:3,3])*1000.

def polygons(o):
    return [tuple(p.vertices) for p in o.data.polygons]

def desk(tag,step):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'19.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    paper=[]
    for o in s.objects:
        if o.name.startswith('Breaking news | printed copy'):
            T=np.array(o.matrix_world.inverted())
            paper.append((T[:3,:3].T,T[:3,3]*1e3,np.array(o.dimensions)*500.))
    assert len(paper)==4
    def error(a):
        lowest=a[:,2]-824.
        m=a[:,2]<(np.min(a[:,2])+7.1)
        if m.any():
            b=a[m]
            for R,t,h in paper:
                p=np.abs(b@R+t)
                over=(p[:,0]<h[0])&(p[:,1]<h[1])
                if over.any():
                    dz=(b@R+t)[:,2]-h[2]
                    lowest[m]=np.minimum(lowest[m],np.where(over,dz,1.e5))
        return lowest.min()
    hands=[s.objects['Glove and fingertip • '+q] for q in 'RL']
    coat=[s.objects['Navy sleeve '+q] for q in ('-1','1')]
    rows=[]
    for i in range(1,s.frame_end+1,step):
        s.frame_set(i)
        if i==1:
            faces=[polygons(o.evaluated_get(dg)) for o in hands]
        pts=[points(o.evaluated_get(dg)) for o in hands+coat]
        trees=[BVHTree.FromPolygons(x,fs) for x,fs in zip(pts,faces)]
        cross=len(trees[0].overlap(trees[1]))
        # Query nearby samples at both wrists, including the index and thumb.
        close=1.e4
        for p in pts[0][::9]:
            if p[0]<-410.:continue
            q=trees[1].find_nearest(p,min(close,2.7))
            if q[0] is not None:close=min(close,q[-1])
        rows.append([i,cross,close,*[error(p) for p in pts]])
        if i in (1,61,96,113,120):print('Desk',np.round(rows[-1],3),flush=True)
    np.savetxt(ROOT/'qa'/'contact'/f'desk-{tag}-{step}.csv',rows,fmt='%.5f',delimiter=',',
         header='f,cross,grip_mm_sampled,R_table,L_table,R_sleeve,L_sleeve')
    print('Cross',int(np.max(rows,axis=0)[1]),'min',np.min(rows,axis=0)[2:].round(5),'max',np.max(rows,axis=0)[2:].round(5))
if __name__=='__main__':
    tag,step=sys.argv[sys.argv.index('--')+1:]
    desk(tag,int(step))
