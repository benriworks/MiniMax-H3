"""Measure seated contact on the saved pose, including the actual fingers, boots and sleeves."""
from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from switch_probe import *
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

def check(n,tag,step,sub=False):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n}.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;root=s.objects['Motion • doctor']
    def find(prefix):
        return [o for o in root.children_recursive if o.name.startswith(prefix) and not o.hide_render and o.type=='MESH']
    groups={
        'R':find('Cotton • bent sleeve R'),'L':find('Cotton • bent sleeve L'),
        'left':find('Hand • black latex L'),'right':find('Hand • black latex R'),
        'thighL':find('Cargo trousers • L'),'thighR':find('Cargo trousers • R'),
        'gauntletL':[s.objects['Rubber gauntlet.001']],
        'gauntletR':[s.objects['Rubber gauntlet']],
        'hem':find('Coat • resting front'),'vent':find('Coat • far hip'),
        'waist':find('Knitted hem'),'hip':find('Sitting • slacks')}
    for side in 'RL':
        foot=s.objects[side+' • instep']
        groups['boot'+side]=[o for o in foot.children_recursive if o.type=='MESH' and not o.hide_render]
    if not sub:
        for k in ('R','L','gauntletR','gauntletL'):
            for o in groups[k]:
                for m in o.modifiers:
                    if m.type=='SUBSURF':m.show_viewport=False
    print(n,tag,[(k,len(v)) for k,v in groups.items()],flush=True)
    assert all(groups.values())
    pairs=[('R','R'),('L','L'),('R','right'),('L','left'),('R','thighR'),('L','thighL'),
           ('left','thighL'),('left','thighR'),('right','thighR'),('right','hem'),('left','vent'),
           ('right','bootR'),('bootR','bootL'),('thighL','thighR'),('left','waist'),('left','hip')]
    dg=bpy.context.evaluated_depsgraph_get()
    faces={};bad=collections.Counter();peak=collections.Counter()
    frames=sorted(set(range(1,s.frame_end+1,step))|{1,24,42,56,68,82,93,s.frame_end}|({98,103,106,112} if n==34 else set()))
    distances=[];topology={}
    for f in frames:
        s.frame_set(f)
        meshes={k:[(o,samples(o,dg,Matrix.Identity(4))) for o in obs] for k,obs in groups.items()}
        low=[min(p[:,2].min() for o,p in meshes[k]) for k in groups]
        distances.append([f,*low])
        trees={}
        def tree(k):
            if k not in trees:
                v=np.concatenate([p for _,p in meshes[k]])
                if k not in topology:
                    polys=[];offset=0
                    for o,p in meshes[k]:
                        ev=o.evaluated_get(dg).data
                        polys.extend([tuple(f.vertices) for f in ev.polygons] if not offset else [tuple(i+offset for i in f.vertices) for f in ev.polygons])
                        offset+=len(p)
                    topology[k]=(polys,offset)
                polys,count=topology[k]
                assert count==len(v)
                trees[k]=BVHTree.FromPolygons(v,polys),polys,v
            return trees[k]
        if f in (1,46,96,120):print('Geometry',n,f,[(k,sum(len(p) for o,p in meshes[k])) for k in ('R','L','left','right')],flush=True)
        for u,v in pairs:
            a,fa,pa=tree(u);b,fb,pb=tree(v)
            hits=a.overlap(b)
            if u==v:hits=[(i,j) for i,j in hits if i<j and set(fa[i]).isdisjoint(fa[j])]
            if hits:
                if not bad[u,v]:
                    i,j=hits[0];print('FIRST',u,v,f,i,j,pa[list(fa[i])].mean(0).round(1),pb[list(fb[j])].mean(0).round(1),flush=True)
                bad[u,v]+=1;peak[u,v]=max(peak[u,v],len(hits))
    print('INTERSECTIONS',len(frames),dict(bad),'peak',dict(peak),flush=True)
    print('LOW',list(groups),np.min(distances,0)[1:].round(2),flush=True)
    out=ROOT/'qa'/'contact'
    np.savetxt(out/f'bench{n}-{tag}-{step}-{int(sub)}.csv',distances,header='f,'+','.join(groups),delimiter=',',fmt='%.5f')
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,v,k,sub=arg.split(':');check(int(n),v,int(k),bool(int(sub)))
