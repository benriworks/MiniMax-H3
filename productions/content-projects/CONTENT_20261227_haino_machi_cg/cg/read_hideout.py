"""Record sleeve and face projections for the phone glow in the storage room."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage import *

def build(tag):
    base=BUILD/tag/'22.blend'
    bpy.ops.wm.open_mainfile(filepath=str(base),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    assert scene.frame_end==120 and scene.render.resolution_x==1080
    obs=scene.objects
    dg=bpy.context.evaluated_depsgraph_get()
    muscles=[obs['Sleeve • '+side] for side in 'RL']
    head=obs['Performance • skin']
    for body in [*muscles,head]:
        for mod in body.modifiers:
            if mod.type in ('SUBSURF','DISPLACE','SHRINKWRAP'):mod.show_viewport=False
    def read(o,lens):
        parts=o.evaluated_get(dg)
        v=np.empty((len(parts.data.vertices),3),dtype=np.float32)
        parts.data.vertices.foreach_get('co',v.ravel())
        m=lens@np.asarray(parts.matrix_world)
        p=v@m[:,:3].T+m[:,3]
        p[:,:2]/=p[:,3:]
        p[:,0]=(1+p[:,0])*540.
        p[:,1]=(1-p[:,1])*960.
        return p[:,[0,1,3]].astype('f')
    cloth=[];face=[];view=[]
    for f in range(1,121):
        scene.frame_set(f)
        cam=scene.camera.evaluated_get(dg)
        lens=np.array(cam.calc_matrix_camera(dg,x=1080,y=1920)@cam.matrix_world.inverted())
        cloth.append([read(body,lens) for body in muscles])
        face.append(read(head,lens)[:468])
        view.append(lens@np.asarray(head.matrix_world))
    out=CACHE/'cast'/f'hideout22_{tag}.npz'
    if out.exists():raise FileExistsError(out)
    obs=np.load(CACHE/'cast'/'wrap_22.npz')
    d=np.linalg.norm(obs['newproj']-np.array(face)[:,:,:2],axis=-1)
    print('Screen residual against camera solve',np.percentile(d,[50,85,99]),flush=True)
    np.savez_compressed(out,face=face,cloth=cloth,view=view,scene=sha(base))
    print(tag,out.name,sha(out),len(cloth),np.shape(cloth),flush=True)
if __name__=='__main__':build(sys.argv[-1])
