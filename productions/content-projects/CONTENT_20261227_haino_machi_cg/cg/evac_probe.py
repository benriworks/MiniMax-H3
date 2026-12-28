"""Open C21. Measure real boot positions, supported steps, door clearance and the family gesture."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import bpy,numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from switch_probe import samples
from evac_motion import surface
from evac import DOOR
def check(tag,step=1):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'21.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;cam=s.camera;dg=bpy.context.evaluated_depsgraph_get()
    ref=jget(SOURCE/'evac.json')
    goals=np.array(ref['heads'])
    take=[(181,18),(63,65),(42,90),(220,120),(248,120),(241,120)]
    people=[s.objects.get('Boarding • '+str(i)) for i,_ in take]
    people=[p for p in people if p]
    inv=Matrix.Identity(4)
    def uv(p):
        a=world_to_camera_view(s,cam,p)
        return np.array([799*a.x,799*(1920*(1-a.y)-234)/1080])
    def models(root,prefix,type1='MESH'):
        return [o for o in root.children_recursive if o.name.startswith(prefix) and o.type==type1]
    def toes(root):return [k for k in models(root,'Loafer')]
    def head(root):return models(root,'Head','EMPTY')[0]
    def wrist(root,side):return models(root,side+' • wrist','EMPTY')[0]
    shoes=[toes(o) for o in people]
    heads=[head(o) for o in people]
    palms=[wrist(people[1],'R'),wrist(people[2],'L')]
    door=[o for o in s.objects if o.name.startswith(('Coach • landing','Enamel • lower','Seat','Cantrail','Roof bows','Side glass')) and o.type=='MESH']
    def collider(obj):
        mo=obj.evaluated_get(dg)
        me=mo.to_mesh()
        b=BVHTree.FromPolygons([mo.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
        mo.to_mesh_clear()
        return b
    trees={o:collider(o) for o in door}
    print('bus',len(trees),'performers',len(people),flush=True)
    rows=[];inter={};logs=[];centres=[];footz=[]
    tv=[(i,g) for i,p in enumerate(people[:3]) for g in p.children_recursive
        if g.type in ('MESH','CURVE') and not g.hide_render and not g.name.startswith(('Chin','Laces','Eyes','Ear'))]
    for f in range(1,121,step):
        s.frame_set(f)
        h=np.array([uv(o.matrix_world@Vector((0,-.024,.049))) for o in heads])
        e=np.linalg.norm(h-goals[f-1,:len(h)],axis=1)*(405/799)
        u=[p.matrix_world@Vector((0,-.07,0)) for p in palms]
        d=(u[1]-u[0]).length
        z=[];L=[]
        for pair in shoes:
            wh=[]
            for o in pair:
                b=samples(o,dg,inv)*.001
                z0=surface(b[:,0])
                wh.append(np.min(b[:,2]-z0))
                L.append(tuple(b.mean(axis=0)))
            z.append(min(wh))
        footz.append(z)
        rows.append([f,d,*z,*e,*h.flatten(),*np.array(L).flatten()])
        centres.append(h)
        if step>0:
            for i,g in tv:
                ob=g.evaluated_get(dg)
                x0=min((ob.matrix_world@Vector(p)).x for p in ob.bound_box)
                if x0>3.02:continue
                if max((ob.matrix_world@Vector(p)).x for p in ob.bound_box)<1.469:continue
                tree=collider(g)
                for o,other in trees.items():
                    if tree.overlap(other):
                        k=str((take[i][0],g.name.split('.')[0],o.name.split('.')[0]))
                        inter.setdefault(k,[]).append(f)
    a=np.array(rows);z=np.array(footz)*1e3
    print('lowest/highest planted sole mm',np.min(z,axis=0).round(2),np.max(z,axis=0).round(2))
    for j,(i,end) in enumerate(take[:len(people)]):
        e=a[a[:,0]<=end,2+len(people)+j]
        print('actor',i,'visible head drift 405 mean/95/max',np.round([e.mean(),*np.percentile(e,[95,100])],2))
    print('family distance 1..78',np.percentile(a[a[:,0]<=78,1]*1e3,[1,50,100]).round(2))
    print('intersections',len(inter))
    for k,v in sorted(inter.items()):print(k,[v[0],v[-1],len(set(v))])
    np.savetxt(ROOT/'qa'/'parapet'/('evac-%s-%d.csv'%(tag,step)),a,delimiter=',',fmt='%.7g')
    jput(ROOT/'qa'/'parapet'/('entrance-%s-%d.json'%(tag,step)),inter)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:];check(a[0],int(a[1]) if len(a)>1 else 1)
