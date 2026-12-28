"""Check fingertips, chair, controller, raised switch hand and elbow gathers."""
from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from switch_probe import *
from mathutils.bvhtree import BVHTree
from mathutils import Matrix

def check(n,tag,step=1,sub=False):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n:02}.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    def group(prefix):
        return [o for o in s.objects if o.name.startswith(prefix) and not o.hide_render and o.type=='MESH']
    ob={'R':group('Cotton • bent sleeve R'),'L':group('Cotton • bent sleeve L'),
        'hand':group(('Hand • black latex R','Gauntlet • continuous')),
        'baffle':group(('Bellows','Baffle','Plug','Outlet','Guard','Radial grille'))}
    pairs=[('R','R'),('L','L'),('hand','baffle'),('R','baffle'),('L','baffle')]
    if n==30:
        ob.update(free=group('Hand • black latex L'),desk=group('Metal panel'),
                  lever=group(('Pendant','Backing','Top plate','Bezel','Signal red','Metal end plate')),
                  chair=group(('Arm rest','Seat back')),trousers=group('Cargo trousers'),
                  tails=group(('Hem over thighs','Coat • moving skirt')),left=group('Rubber gauntlet.001'),
                  right=group('Rubber gauntlet'))
        pairs+= [('free',x) for x in ['tails','trousers','chair','L']]
        pairs+= [('hand',x) for x in ['tails','trousers','chair','R','desk','lever']]
        if group('Coat • moving skirt'):
            pairs+=[('tails','trousers'),('right','trousers'),('left','trousers')]
        ob['right']=[s.objects['Rubber gauntlet']]
        pairs+= [('left','chair'),('right','chair'),('right','desk'),('left','tails'),('R','desk'),('L','chair'),('R','chair')]
    else:
        ob.update(deck=group(('Push switch','Switch bezel','Instrument deck')))
        pairs+=[('R','deck'),('L','deck'),('hand','deck')]
    print(n,[(k,len(b)) for k,b in ob.items()],flush=True)
    for key,objs in ob.items():
        assert objs,key
        if not sub:
            for o in objs:
                for m in o.modifiers:
                    if m.type=='SUBSURF':m.show_viewport=False
    dg=bpy.context.evaluated_depsgraph_get()
    face={};bad=collections.Counter();mx=collections.Counter()
    fs=sorted(set([*range(1,121,step),1,44,57,64,70,76,80,86,87,91,98,106,112,120]))
    def tree(key):
        if key in trees:return trees[key]
        verts=[];polys=[];count=0
        for o in ob[key]:
            g=o.evaluated_get(dg)
            v=samples(o,dg,Matrix.Identity(4))
            if o.name not in face:
                face[o.name]=[tuple(p.vertices) for p in g.data.polygons]
            p=face[o.name]
            verts.append(v)
            polys.extend([tuple(i+count for i in q) for q in p] if count else p)
            count+=len(v)
        co=np.concatenate(verts,0)
        trees[key]=BVHTree.FromPolygons(co,polys),polys,co
        return trees[key]
    for f in fs:
        s.frame_set(int(f))
        trees={}
        for (u,v) in pairs:
            b,p,x=tree(u);c,q,y=tree(v)
            hits=b.overlap(c)
            if u==v:hits=[(i,j) for i,j in hits if i<j and set(p[i]).isdisjoint(p[j])]
            if not hits:continue
            k=(u,v)
            if bad[k]<1:
                i,j=hits[0]
                print('FIRST',k,f,i,j,'points',x[list(p[i])].mean(0).round(1),y[list(q[j])].mean(0).round(1),flush=True)
            bad[k]+=1;mx[k]=max(mx[k],len(hits))
    print('CROSSES',n,len(pairs),len(fs),'frames',dict(bad),'max faces',dict(mx),flush=True)
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,v,step,sub=arg.split(':')
        check(int(n),v,int(step),bool(int(sub)))
