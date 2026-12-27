"""Penetration of the connected hand, controller, table and seated leg."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pendant_probe import *
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
from collections import Counter
def check(tag,n,step):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n:02d}.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    a,b=[s.objects['Hand • black latex '+side] for side in 'RL']
    prop=s.objects.get('Control pendant')
    if n==30:
        desk=s.objects['Metal panel']
        size=np.array([max(p.co[i] for p in desk.data.vertices)-min(p.co[i] for p in desk.data.vertices) for i in range(3)])*500
    else:
        leg=next(o for o in b.parent.parent.children if o.name.startswith('Cargo trousers • L'))
    rows=[];hits=Counter();poly=[];key=[];zones=[]
    for f in sorted({1,9,51,62,73,s.frame_end,*range(1,s.frame_end+1,step)}):
        s.frame_set(f)
        cross=[]
        for j,o in enumerate([a,b]):
            g=o.evaluated_get(dg)
            if f==1:
                poly.append([tuple(p.vertices) for p in o.data.polygons])
                idx=np.empty(len(poly[j]),np.int32);o.data.attributes['Zone'].data.foreach_get('value',idx)
                key.append(idx)
                reg=np.empty(len(g.data.vertices),np.float32);g.data.attributes['Anatomical region'].data.foreach_get('value',reg)
                zones.append(np.rint(reg).astype(np.int32))
            pts=np.empty(len(o.data.vertices)*3,np.float32)
            ob=o.evaluated_get(dg)
            # Reconstruct relative shape keys excluding subdivision.
            o.data.shape_keys.key_blocks[0].data.foreach_get('co',pts)
            q=np.empty_like(pts)
            basis=pts.copy()
            for k in o.data.shape_keys.key_blocks[1:]:
                if abs(k.value)<1.e-7:continue
                k.data.foreach_get('co',q)
                pts+=(q-basis)*k.value
            tree=BVHTree.FromPolygons(pts.reshape(-1,3)*1000,poly[j]);count=0
            for i,l in tree.overlap(tree):
                if i>=l or not set(poly[j][i]).isdisjoint(poly[j][l]):continue
                z=(j,*sorted([int(key[j][i]),int(key[j][l])]))
                if not hits[z]:print('FIRST',f,z,poly[j][i],poly[j][l])
                count+=1;hits[z]+=1
            cross.append(count)
        if n==30:
            hand=samples(a,dg,prop.matrix_world.inverted())
            gap=obb(hand,[-.17,0.,1.],[38.705,67.5,15.5])
            nearest=np.full(6,np.inf);np.minimum.at(nearest,zones[0],gap)
            button=(np.linalg.norm((hand-[0,-27,24])/[17,17,9],axis=1)-1).min()*9
            display=obb(samples(a,dg,desk.matrix_world.inverted()),[0,0,0],size).min()
            rows.append([f,*cross,*nearest,button,display])
        else:
            right=samples(a,dg,Matrix.Identity(4))
            left=samples(b,dg,Matrix.Identity(4))
            mesh=leg.evaluated_get(dg).data
            surface=BVHTree.FromPolygons(samples(leg,dg,Matrix.Identity(4)),[tuple(p.vertices) for p in mesh.polygons])
            nearest=np.full(6,np.inf)
            for z,x in zip(zones[1][::3],left[::3]):
                pt,nr,_,dist=surface.find_nearest(x)
                sd=dist if nr.dot(Vector(x)-pt)>0 else -dist
                nearest[z]=min(nearest[z],sd)
            rows.append([f,*cross,*nearest,right[:,2].min(),right[:,2].max()])
        if f in (1,51,62,s.frame_end):print('GRASP',n,np.round(rows[-1],3),flush=True)
    print('MIN',n,np.min(rows,axis=0).round(4),'cross',hits,flush=True)
    out=ROOT/'qa'/'contact';out.mkdir(parents=True,exist_ok=True)
    np.savetxt(out/f'black-{tag}-{n:02d}-{step}.csv',rows,fmt='%.5f',delimiter=',',header='frame,within_R,within_L,index,middle,ring,little,thumb,palm,'+('button,desk' if n==30 else 'floor,max'))
if __name__=='__main__':
    for spec in sys.argv[sys.argv.index('--')+1:]:
        tag,n,step=spec.split(':');check(tag,int(n),int(step))
