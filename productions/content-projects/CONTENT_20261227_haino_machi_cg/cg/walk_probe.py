"""Validate the perspective and planted feet in the false surrender shot."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
from mathutils import Matrix,Vector as V
from bpy_extras.object_utils import world_to_camera_view as project
import bpy,numpy as np

def audit(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'08.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    ref=jget(SOURCE/'surrender.json')['tracked']
    hero=s.objects['Motion • nagi']
    face=s.objects['Expression | nagi']
    prop=s.objects['Prop • rifle'];cam=s.camera
    feet=[next(a for a in hero.children if a.name.startswith(v+' • instep')) for v in 'RL']
    wrist=[next(a for a in hero.children if a.name.startswith(v+' • wrist')) for v in 'RL']
    chest=s.objects['Chest • pitch, roll, twist.001']
    def xy(o,p):
        c=project(s,cam,o.matrix_world@V(p));return np.array([c.x*405,(1-c.y)*720])
    rows=[]
    for f in range(1,121):
        s.frame_set(f)
        marks=np.array([xy(face,face.data.vertices[1].co),*[xy(k,(0,-.058,0)) for k in wrist]])
        delta=marks-np.array(ref[f-1][:3])
        leg=[]
        for i,b in enumerate(feet):
            g=np.concatenate([samples(k,dg,Matrix.Identity(4)) for k in b.children_recursive if k.type=='MESH'])
            near=g[:,2].min()
            d=(b.matrix_world.translation-hero.matrix_world@V(((1 if i else -1)*.079,0,chest.location.z))).length
            leg.extend((near,d,*xy(b,(0,-.086,-.066))))
        pt=xy(prop,(0,-.646,.052))
        rows.append((f,*delta.ravel(),*leg,*pt))
    rows=np.asarray(rows)
    print('R,L soles min',rows[:,[7,11]].min(axis=0).round(3),'leg max',rows[:,[8,12]].max(axis=0).round(4))
    err=np.linalg.norm(rows[:,1:7].reshape(-1,3,2),axis=2)
    print('nose, gloves mean / peak deviation, 405×720',err.mean(axis=0).round(3),err.max(axis=0).round(3))
    print('offsets x y • face hands feet')
    for f in (1,15,29,44,64,86,109,120):print(f,rows[f-1,[1,2,3,4,5,6,7,9,10,11,13,14]].round(2))
    print('Foreground tip x y',rows[:,15:].min(axis=0).round(2),rows[:,15:].max(axis=0).round(2))
    np.savetxt(ROOT/'qa'/'parapet'/f'walk8-{tag}.csv',rows,delimiter=',',fmt='%.4f',
        header='frame,dx,dy,Rdx,Rdy,Ldx,Ldy,Rz,Rreach,Rx,Ry,Lz,Lreach,Lx,Ly,px,py')
if __name__=='__main__':audit(sys.argv[-1])
