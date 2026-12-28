"""Read the projected cloth at the knee before contact in shot 2."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from neckline import readco

def read(tag):
    path=BUILD/tag/'02.blend'
    dst=DATA/('knee02_'+tag+'.npz')
    if dst.exists():raise FileExistsError(dst)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    root=s.objects['POV rig']
    rig=next(p for p in root.children if p.type=='ARMATURE')
    camera=s.camera
    cloth=[]
    knees=[];shoes=[];cam=[]
    for f in range(1,53):
        s.frame_set(f)
        cam.append(np.array(camera.calc_matrix_camera(dg,x=1080,y=1920)@camera.matrix_world.inverted()@root.matrix_world))
        inv=root.matrix_world.inverted()
        up=[]
        pants=[];soles=[]
        for side in 'RL':
            q=rig.pose.bones['Thigh.'+side]
            up.append([list(q.head),list(q.tail)])
            o=s.objects['Cargo trousers • '+side].evaluated_get(dg)
            M=np.asarray(inv@o.matrix_world)
            pants.append(readco(o.data.vertices)@M[:3,:3].T+M[:3,3])
            soles.append(list((inv@s.objects[side+' • instep'].matrix_world).translation))
        cloth.append(pants);knees.append(up);shoes.append(soles)
    np.savez_compressed(dst,pants=np.float32(cloth),legs=np.array(knees),boots=np.array(shoes),
          transform=np.array(cam),src=sha(path))
    print('KNEE',tag,np.shape(cloth),flush=True)

if __name__=='__main__':read(sys.argv[-1])
