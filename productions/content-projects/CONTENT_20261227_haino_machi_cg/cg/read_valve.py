"""Reopen C35 and measure the working camera, face and mask in one reference frame."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from config import *
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import numpy as np

def read(tag):
    path=BUILD/tag/'35.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    obs=s.objects
    cam=s.camera
    mask=obs['Respirator']
    landmarks={}
    def add(label,obj,point):
        local=mask.matrix_world.inverted()@obj.matrix_world@Vector(point)
        landmarks[label]=local[:]
    def co(ob):
        a=np.empty((len(ob.data.vertices),3),dtype='f')
        ob.data.vertices.foreach_get('co',a.ravel())
        return a
    if tag=='griefL':
        shell=co(obs['Silicone nose']).reshape(-1,122,3)
        add('top',mask,shell[-1].mean(0))
        for i,k in enumerate(('','1')):
            ext='.001' if i else ''
            add('pin'+k,obs['Bright rivet'+ext],[0,0,0])
        add('clip',mask,co(obs['Tempered nose clip.001'])[167])
        add('latch',mask,co(obs['Slotted plate']).mean(0))
        for ix,suffix in [(1,''),(0,'.001')]:
            ob=obs['Elastic • wrap'+suffix]
            add('elastic'+str(ix),mask,co(ob).reshape(-1,25,3)[4,12])
        add('inlet',obs['Filter assembly'],[0,-.0188,0])
        add('outlet',obs['Filter assembly.001'],[0,-.0188,0])
        add('vent',mask,[0.,-.0593,.001])
        add('stripe',mask,[0.,-.0683,-.017])
        add('toe',mask,shell[0,91])
        marks=np.asarray(list(landmarks.values()))
    else:
        marks=np.asarray(mask['valve station points']).reshape(-1,3)
    p=[];mount=[];pose=[];face=[];cam0=[]
    base=mask.parent
    dg=bpy.context.evaluated_depsgraph_get()
    for f in range(1,121):
        s.frame_set(f)
        calc=cam.calc_matrix_camera(dg,x=1080,y=1920)
        clip=np.array(calc@cam.matrix_world.normalized().inverted()@mask.matrix_world)
        vp=np.array([[540,0,0,540],[0,-960,0,960],[0,0,0,1]])@clip
        v=vp[:,:3]@marks[7]+vp[:,3]
        pt=mask.matrix_world@Vector(marks[7])
        c=world_to_camera_view(s,cam,pt)
        assert np.linalg.norm(v[:2]/v[2]-np.array([1080.*c.x,1920.*(1-c.y)]))<.01
        p.append(vp)
        mount.append(np.array(mask.matrix_local))
        pose.append(np.array(base.matrix_world))
        cam0.append(np.asarray(cam.matrix_world.translation))
        if tag=='griefL':face.append(co(obs['Performance • skin'].evaluated_get(dg)))
    path0=CACHE/'cast'/f'station35_{tag}.npz'
    out=dict(camera=np.array(p),mount=mount,pose=pose,eye=cam0,marks=marks,source=sha(path))
    if tag=='griefL':
        out.update(face=face,profile=shell,
             ear=co(obs['Pinna • modelled R']),
             belt=np.stack([co(obs['Elastic • wrap'+suffix]).reshape(-1,25,3) for suffix in ('','.001','.002','.003')]))
    np.savez_compressed(path0,**out)
    print('Measured',tag,len(p),'frames',marks.shape,np.asarray(face).shape)
if __name__=='__main__':read(sys.argv[-1])
