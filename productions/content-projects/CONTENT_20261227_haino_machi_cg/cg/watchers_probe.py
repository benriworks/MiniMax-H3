"""Measure feet, head motion and the four light curves in the reopened alley."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector,Matrix
import numpy as np,bpy
def check(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'17.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;cam=s.camera;dg=bpy.context.evaluated_depsgraph_get()
    refs=jget(SOURCE/'watchers.json')
    people=[s.objects['Crowd • '+str(i+20)+' sick'] for i in range(10)]
    loc=[next(k for k in o.children_recursive if k.name.startswith('Head') and k.type=='EMPTY') for o in people]
    soles=[[k for k in o.children_recursive if k.name.startswith('Loafer') and k.type=='MESH'] for o in people]
    assert all(len(b)==2 for b in soles)
    lights=[s.objects['Glass taper '+str(j+1)] for j in range(4)]
    lamps=[next(n for n in bpy.data.materials['Lantern power '+str(j)].node_tree.nodes if n.type=='BSDF_PRINCIPLED') for j in range(4)]
    def uv(p):
        a=world_to_camera_view(s,cam,p)
        return np.array([405*a.x,720*(1-a.y)])
    print('centres of light',np.array([uv(o.matrix_world.translation) for o in lights]).round(2))
    I=Matrix.Identity(4)
    data=[]
    for f in range(1,121):
        s.frame_set(f)
        pwr=np.array([n.inputs['Emission Strength'].default_value for n in lamps])
        diff=np.abs(pwr-(12.089*np.array(refs['lighting'][f-1])+.004))
        h=np.array([uv(k.matrix_world@Vector((0,-.026,.046))) for k in loc])
        delta=np.linalg.norm(h-np.array(refs['heads'][f-1]),axis=1)
        pts=np.array([k.matrix_world.translation[:] for k in people])
        gap=np.linalg.norm(pts[:,None]-pts[None,:],axis=2)+np.eye(10)*10
        feet=np.array([[samples(k,dg,I)[:,2].min() for k in g] for g in soles])
        data.append([f,diff.max(),gap.min(),feet.min(),feet.min(axis=1).max(),*delta,*h.ravel(),*pwr])
    a=np.array(data)
    print('power largest error',a[:,1].max(),'root distance',a[:,2].min().round(3),
        'stance low/high mm',a[:,3].min().round(3),a[:,4].max().round(3))
    print('heads mean/95%/max (405-wide)',np.percentile(a[:,5:15],[50,95,100]).round(3),a[:,5:15].mean().round(3))
    for i in range(4):
        print(i,'onset of final dark',np.where(a[:,-4+i]>=.879)[0].max()+2)
    np.savetxt(ROOT/'qa'/'parapet'/f'watchers-{tag}.csv',a,delimiter=',',fmt='%.7g')
if __name__=='__main__':check(sys.argv[-1])
