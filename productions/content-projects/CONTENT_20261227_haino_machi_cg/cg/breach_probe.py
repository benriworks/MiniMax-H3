"""Inspect swing, oblique move, actual mesh contacts and camera-space head marks in C5–C6."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples,world_to_camera_view
from cloth_probe import colliders
from mathutils import Vector as V,Matrix
import bpy,numpy as np
from functools import lru_cache

def inspect(n,tag,step=1):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n:02}.blend'),load_ui=False,use_scripts=False)
    sc=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    men=sorted([x for x in sc.objects if x.name.startswith('Motion • soldier')],key=lambda o:o.name)
    assert len(men)==2
    groups=[]
    for a in men:
        face=next(x for x in a.children_recursive if x.name.startswith('Helmet • contour'))
        prop=next(x for x in a.children if x.name.startswith('Prop • rifle'))
        shoes=[x for x in a.children if x.name.startswith(('R • instep','L • instep'))]
        mesh=[x for x in a.children_recursive if x.type=='MESH' and not x.hide_render]
        groups.append((a,face,prop,shoes,mesh))
    door=sc.objects['Stairwell door'];hinge=door.parent
    walls=[o for o in sc.objects if o.name.startswith(('Door frame','Landing wall','Cast parapet','Folded metal','Light jamb'))]
    ident=Matrix.Identity(4)
    def screen(obj,p):
        x,y,z=world_to_camera_view(sc,sc.camera,obj.matrix_world@V(p))
        return [270*x,480*(1-y)]
    def inside(a,b):return (a[1]>=b[0]).all() and (b[1]>=a[0]).all()
    rows=[];bad={}
    for f in range(1,121,step):
        sc.frame_set(f)
        @lru_cache(None)
        def bounds(o):
            g=o.evaluated_get(dg)
            m=np.asarray(g.matrix_world)
            pts=np.asarray(g.bound_box)@m[:3,:3].T+m[:3,3]
            return pts.min(axis=0),pts.max(axis=0)
        @lru_cache(None)
        def tree(o):return colliders(o,dg)
        row=[f,round(np.degrees(hinge.rotation_euler.z),3),*screen(hinge,((1.032 if n==5 else -.978),0,2.121))]
        for i,(a,face,prop,shoes,mesh) in enumerate(groups):
            row+=screen(face,(0.,-.051,.066))
            row+=screen(prop,(0.,-.647,.054))
            for foot in shoes:
                row.append(min(samples(v,dg,ident)[:,2].min() for v in foot.children_recursive if v.type=='MESH')-(340 if n==5 else 0))
            for wall in [door]+walls:
                if n==5:
                    # Broad phase cull in the direction of travel.
                    if abs(a.matrix_world.translation.x-10.36)>2.11:continue
                    if wall==door and min(bounds(wall)[0][:2]-a.matrix_world.translation[:2])>1.27:continue
                else:
                    centre=np.asarray(a.matrix_world.translation)[:2]
                    box0,box1=bounds(wall)
                    if np.any((centre-1.2)>box1[:2]) or np.any((centre+1.2)<box0[:2]):continue
                for o in mesh:
                    if not inside(bounds(wall),bounds(o)):continue
                    if len(tree(wall).overlap(tree(o))):bad.setdefault((i,wall.name,o.name),[]).append(f)
        rows.append(row)
    target=ROOT/'qa'/'parapet'/f'threshold-{n}-{tag}.csv'
    a=np.array(rows)
    np.savetxt(target,a,delimiter=',',fmt='%.4f',header='frame,hinge,edgeX,edgeY,x1,y1,px1,py1,soleL,soleR,x2,y2,px2,py2,soleL,soleR')
    print('Screen points [door edge, helmet, prop, helmet, prop]')
    print(a[::max(1,20//step),:][:,[0,2,4,5,6,7,10,11,12,13]].round(1))
    print('Soles min,max',a[:,[8,9,14,15]].min(axis=0).round(2),a[:,[8,9,14,15]].max(axis=0).round(2))
    print('Blocked parts',len(bad))
    for k,v in list(bad.items())[:24]:print(k,min(v),max(v),len(v))
    jput(target.with_suffix('.json'),[dict(actor=k[0],wall=k[1],mesh=k[2],frames=v) for k,v in bad.items()])

if __name__=='__main__':
    tag,step,nums=sys.argv[-3:]
    for n in map(int,nums.split(',')):inspect(n,tag,int(step))
