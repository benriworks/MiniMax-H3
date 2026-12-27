"""Check the seated pose against the floor and the seated left leg in shots 33 and 34."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from switch_probe import *
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
def test(tag,n):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/('%02d.blend'%n)),load_ui=False,use_scripts=False)
    s=bpy.context.scene;root=s.objects['Motion • doctor']
    ident=Matrix.Identity(4)
    hands=[[o for o in s.objects[q+' • wrist'].children_recursive if o.name.startswith(('Digit','Thenar','Palm'))] for q in 'RL']
    shoes=[[o for o in s.objects[q+' • instep'].children_recursive if o.type=='MESH'] for q in 'RL']
    pant=s.objects['Cargo trousers • L']
    shell=[o for o in root.children_recursive if o.type=='MESH' and o.name.startswith(('Hem over','Slacks','Cargo trousers','Hip','Tunic','Wool front','Sleeve','Rubber gauntlet'))]
    lid=s.objects['Top plane'] if n==33 else None
    board=s.objects['District map • plant']
    panel=board.matrix_world@Vector((0,-.106,0))
    lines=[]
    digits=[o for o in hands[1] if o.parent.name.startswith(('Index','Ring','Middle','Little','Thumb')) and '3' in o.parent.name.split('.')[0]]
    for f in sorted(set([1,12,27,36,61,79,s.frame_end]+([95,100,105,110,115] if n==34 else []))):
        s.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        ph=samples(pant,dg,ident)
        if f==1:
            inv=root.matrix_world.inverted()
            cloth=samples(pant,dg,inv)
            tri=pant.evaluated_get(dg).data;tri.calc_loop_triangles()
            ix=np.array([x.vertices[:] for x in tri.loop_triangles])
            np.savez_compressed(SOURCE/'seat.npz',p=cloth,ix=ix)
            b=BVHTree.FromPolygons(cloth,ix,all_triangles=True)
            for y in [-115,-160,-210,-260,-300,-340]:
                print('KNEE',y,*[int(hit.z) if (hit:=b.ray_cast(Vector((x,y,480)),Vector((0,0,-1)))[0]) else None for x in range(75,321,20)])
        ev=pant.evaluated_get(dg)
        bvh=BVHTree.FromPolygons(ph,[q.vertices[:] for q in ev.data.polygons])
        left=np.concatenate([samples(o,dg,ident)[::4] for o in hands[1]])
        right=np.concatenate([samples(o,dg,ident) for o in hands[0]])
        def signed(x):
            a,b,_,d=bvh.find_nearest(x)
            return d if b.dot(Vector(x)-a)>0 else -d
        ds=[]
        for o in digits:ds.append(min(signed(p) for p in samples(o,dg,ident)[::3]))
        l=min(signed(p) for p in left)
        if f==1:
            contacts=[]
            for piece in hands[1]:
                g=samples(piece,dg,ident);idx=min(range(len(g)),key=lambda j:signed(g[j]))
                co=(s.objects['L • wrist'].matrix_world.inverted()@Vector(g[idx]*.001))*1000
                contacts.append((round(signed(g[idx]),3),piece.name,piece.parent.name,*[round(v,2) for v in co]))
            print('HAND',sorted(contacts)[:5])
        h=np.asarray([np.min(samples(o,dg,ident)[:,2]) for o in shell])
        foot=[min(samples(o,dg,ident)[:,2].min() for o in arr) for arr in shoes]
        a=samples(s.objects['Tunic'],dg,ident)[:,0].min()-panel.x*1000
        data=[f, min(h),*foot,right[:,2].min(),l,*ds,a]
        lines.append(data)
        cap=samples(s.objects['Roots'],dg,ident)[:,0].min()-panel.x*1000
        hair=samples(s.objects['Swept locks'],dg,ident)[:,0].min()-panel.x*1000
        if f in [1,27,120]:print('HEAD',f,cap,hair)
        print(f,'ground',shell[np.argmin(h)].name,*(round(q,1) for q in data[1:5]),'leg',round(l,2),'fingers',*[round(q,1) for q in ds], 'upper back',round(a,1))
    np.savetxt(ROOT/'qa/contact'/f'seat-{n}-{tag}.csv',lines,fmt='%.4f',delimiter=',',header='frame,hem,bootR,bootL,floorR,legL,index,middle,ring,little,thumb,back')
if __name__=='__main__':test(sys.argv[-2],int(sys.argv[-1]))
