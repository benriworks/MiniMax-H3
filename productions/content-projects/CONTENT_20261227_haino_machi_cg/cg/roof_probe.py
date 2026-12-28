"""Reopen a close-up, verify the eye controls in camera space and check the hand envelopes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from contact import spheres,overlaps
from bpy_extras.object_utils import world_to_camera_view as project
import bpy,numpy as np
from mathutils import Vector
def main(tag,n=7):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n:02d}.blend'),load_ui=False,use_scripts=False)
    sc=bpy.context.scene;cam=sc.camera
    def xy(p):
        v=project(sc,cam,p);return np.array([405.*v.x,720.*(1-v.y)])
    eyes=[sc.objects['Pupil '+s] for s in 'RL']
    wrist=[sc.objects[s+' • wrist'] for s in 'RL']
    src=ROOT/'qa/parapet'
    landmarks={int(q['frame']):np.array(q['points']) for q in jget(src/f'track-{n}.json')}
    face=sc.objects['Expression | nagi']
    track=[];contact=[];miss=[]
    for f in range(1,sc.frame_end+1):
        sc.frame_set(f)
        delta=overlaps(*[spheres(o) for o in wrist])
        ab=np.unravel_index(np.argmin(delta),delta.shape)
        contact.append([f,delta.min(),*ab])
        obs=landmarks.get(f)
        if obs is None:miss.append(f);continue
        center=np.array([xy(g.matrix_world.translation) for g in eyes])
        err=center-obs[[468,473],:2]
        offset=np.linalg.norm(err,axis=1)
        kk=face.data.shape_keys.key_blocks
        def p(i):
            q=kk[0].data[i].co
            return xy(face.matrix_world@(q+sum(((k.data[i].co-q)*k.value for k in list(kk)[1:]),Vector())))
        lips=np.linalg.norm(p(14)-p(13))
        gap=np.linalg.norm(obs[13,:2]-obs[14,:2])
        ctr=xy(face.matrix_world.translation)
        track.append([f,*center.ravel(),*err.ravel(),*offset,lips,gap,*ctr,kk['Blink'].value])
    arr=np.array(track);touch=np.array(contact)
    for f in [1,21,34,47,61,82,92,103,118]:
        r=arr[arr[:,0]==f]
        if not len(r):continue
        print(f,'eyes',r[0,1:5].round(1),'dxdy',r[0,5:9].round(1),'lips',r[0,11:13].round(1))
    print('MEASURED',len(arr),'eyes mean/median/max',np.round([np.mean(arr[:,9:11]),np.median(arr[:,9:11]),np.max(arr[:,9:11])],3))
    print('Between hands (mm, envelope)',touch[touch[:,1].argmin()].round(3))
    np.savetxt(src/f'face{n}-{tag}.csv',arr,fmt='%.6f',delimiter=',',header='frame,xr,yr,xl,yl,dxr,dyr,dxl,dyl,err_r,err_l,lips,orig_lips,head_x,head_y,blink')
    np.savetxt(src/f'grip{n}-{tag}.csv',touch,fmt='%.6f',delimiter=',',header='frame,min_mm,index_r,index_l')
if __name__=='__main__':main(*[sys.argv[-2],int(sys.argv[-1])])
