"""Record the camera and independent fittings of the two consecutive action shots."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import bpy,numpy as np
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view

def capture(n,tag):
    path=BUILD/tag/f'{n:02d}.blend'
    file=CACHE/'cast'/f'rim_{n:02d}_{tag}.npz'
    assert not file.exists()
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    o=s.objects;cam=s.camera
    m=o.get('Close-fitting shell') or o['Respirator']
    def xyz(a,q):
        return np.array(m.matrix_world.inverted()@a.matrix_world@V(q))
    if 'Mould landmarks' in m:
        p=np.array(m['Mould landmarks']).reshape(-1,3)
        # Check actual mesh coordinates and transforms at the stored stations.
        fitted=o['Mould • twin valves']
        shell=np.array([xyz(fitted,v.co) for v in fitted.data.vertices]).reshape(-1,164,3)
        bar=o['Press-formed nose clip']
        rail=np.array([xyz(bar,v.co) for v in bar.data.vertices]).reshape(-1,11,3)[:,5]
        near=o['Filter • removable cup.001'];far=o['Filter • removable cup']
        clamp=o['Slotted clasp • return.001']
        q=np.array([xyz(clamp,v.co) for v in clamp.data.vertices])
        mark=np.stack([shell[-1].mean(0),rail[len(rail)//2],rail[-1],rail[0],
                       p[4],xyz(near,[0.,0.,0.]),p[6],shell[0].mean(0),xyz(far,[0.,0.,0.])])
        assert np.max(np.abs(mark-p))<.000004
        assert np.min(np.linalg.norm(q-p[4],axis=-1))<.0053
        assert np.min(np.linalg.norm(shell-p[6],axis=-1))<.0027
        assert all(ob.parent==m and ob.animation_data is None and not ob.hide_render for ob in (clamp,fitted,bar,near,far))
        p=mark
    else:
        shell=np.array([v.co[:] for v in o['Silicone nose'].data.vertices]).reshape(-1,122,3)
        bar=o['Metal bridge']
        rail=np.array([xyz(bar,v.co) for v in bar.data.vertices]).reshape(-1,4,3).mean(1)
        p=np.stack([shell[-1].mean(0),rail[19],rail[-1],rail[0],
             xyz(o['Harness clip.001'],[0,-.004,0]),xyz(o['Filter assembly.001'],[0,-.0188,0]),
             xyz(o['Recess'],[0.,0.,0.]),shell[0].mean(0),xyz(o['Filter assembly'],[0,-.0188,0])])
    print('C',n,tag,'Shape in mm',np.round(p*1000.,2))
    vp=[];mount=[];origin=[];eyes=[]
    for f in range(1,121):
        s.frame_set(f)
        camframe=cam.calc_matrix_camera(dg,x=1080,y=1920)@cam.matrix_world.normalized().inverted()
        P=np.array(camframe@m.matrix_world)
        clip=np.array([[540,0,0,540],[0,-960,0,960],[0,0,0,1]])@P
        a=clip[:,:3]@p[5]+clip[:,3]
        uv=world_to_camera_view(s,cam,m.matrix_world@V(p[5]))
        assert np.linalg.norm(a[:2]/a[2]-[1080.*uv.x,1920.*(1.-uv.y)])<.004
        vp.append(clip)
        mount.append(np.array(m.matrix_local))
        origin.append(np.array(m.matrix_world.inverted()@cam.matrix_world.translation))
        eyes.append(np.array([xyz(o['Sclera and cornea • '+k],[0,0,0]) for k in 'RL']))
    np.savez_compressed(file,vp=vp,p=p,pose=mount,eye=origin,orbits=eyes,source=sha(path),mask=m.name)
    print('Coverage',n,tag,len(vp),'frames',np.percentile(np.asarray(origin),[0,100],axis=0).round(2))
if __name__=='__main__':
    for job in sys.argv[sys.argv.index('--')+1:]:
        n,tag=job.split(':')
        capture(int(n),tag)
