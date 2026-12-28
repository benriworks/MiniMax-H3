"""Check C15 from the reopened scene. Catch clipping when the knees buckle."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
from mathutils import Matrix,Vector as V
from bpy_extras.object_utils import world_to_camera_view
import bpy,numpy as np
def audit(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'15.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get();cam=s.camera
    root=s.objects['Motion • runner']
    hands=[s.objects[k+' • wrist'] for k in 'RL']
    face=s.objects['Expression | runner']
    clothes=[s.objects[n+' • '+k] for n in ['Cargo trousers','Sleeve'] for k in 'RL']
    boots=[s.objects[k+' • instep'] for k in 'RL']
    fruit=[s.objects['Mandarin • rolling '+str(i)] for i in range(19)]
    rad=np.array([x.children[0].scale.x for x in fruit])
    def points(o):
        return np.concatenate([samples(v,dg,Matrix.Identity(4)) for v in o.children_recursive if v.type=='MESH'])
    def xy(v):
        u=world_to_camera_view(s,cam,v)
        return [405*u.x,720*(1-u.y)]
    rows=[]
    for f in range(1,121):
        s.frame_set(f)
        fs=np.asarray([o.matrix_world.translation[:] for o in fruit])
        ds=np.linalg.norm(fs[:,None]-fs[None,:],axis=2)-rad[:,None]-rad[None,:]
        np.fill_diagonal(ds,1)
        i,j=np.unravel_index(np.argmin(ds[:8]),ds[:8].shape)
        dress=[samples(o,dg,Matrix.Identity(4)) for o in clothes+[face]]
        low=[points(o)[:,2].min() for o in hands+boots]+[v[:,2].min() for v in dress]
        l=xy(hands[1].matrix_world@V((.0,-.073,0)))
        nose=xy(face.matrix_world@face.data.vertices[1].co)
        rows.append([f,*low,*l,*nose,i,j,ds[i,j]*1000,ds.min()*1000,*(fs[:,2]-rad)*1000])
    a=np.array(rows)
    np.savetxt(ROOT/'qa'/'parapet'/f'fall15-{tag}.csv',a,fmt='%.5f',delimiter=',',
        header='frame,Rw,Lw,Rfoot,Lfoot,Rleg,Lleg,Rsleeve,Lsleeve,face,xHand,yHand,xNose,yNose,fi,fj,moving_mm,all_mm,fruit_heights')
    print('Feet hands mm',a[:,1:10].min(axis=0).round(2),'frames',a[:,1:10].argmin(axis=0)+1)
    for f in (1,39,51,61,97,109,114,120):
        print(f,a[f-1,[1,2,5,6,9,10,11,12,13]].round(2))
    print('Fruit mm',a[a[:,16].argmin(),[0,14,15,16]].round(2),'min / floor',round(a[:,17].min(),2),round(a[:,18:].min(),2))
if __name__=='__main__':audit(sys.argv[-1])
