"""Select points on a 405 x 720 camera preview. Report the visible mesh in Blender."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from mathutils import Vector
import bpy
def inspect(n,tag,f,points):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n:02}.blend'),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    for o in sc.objects:
        if o.hide_render or o.name.startswith("Volume •") or o.type=="VOLUME":o.hide_set(True)
    sc.frame_set(f)
    cam=sc.camera;dg=bpy.context.evaluated_depsgraph_get()
    a,b,c,d=cam.data.view_frame(scene=sc)
    start=cam.matrix_world.translation
    for x,y in points:
        targ=a.lerp(d,1-x/405).lerp(b.lerp(c,1-x/405),y/720)
        ray=(cam.matrix_world@targ-start).normalized()
        ok,p,n,i,o,m=sc.ray_cast(dg,start,ray)
        if ok:
            co=m.inverted()@p
            print('POINT',x,y,o.name,'xyz',*[round(k*1000,2) for k in co])
if __name__=='__main__':
    n,tag,f,*points=sys.argv[sys.argv.index('--')+1:]
    inspect(int(n),tag,int(f),[map(float,p.split(',')) for p in points])
