"""Project the actual lid openings and mesh vertices through the chosen camera."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *

def read(tag,n=35):
    src=BUILD/tag/f'{n}.blend'
    path=DATA/f'eyelid_{n}_{tag}.npz'
    if path.exists():
        assert np.load(path)['scene']==sha(src)
        return
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();cam=s.camera
    o=s.objects['Performance • skin']
    pts=np.zeros((120,len(o.data.vertices),3),'f')
    for j,b in enumerate(o.data.shape_keys.key_blocks):
        b.data.foreach_get('co',pts[j].ravel())
    tr=[]
    for f in range(1,121):
        s.frame_set(f)
        C=np.asarray(cam.calc_matrix_camera(dg,x=1080,y=1920)@cam.matrix_world.inverted()@o.matrix_world)
        tr.append(C)
    tr=np.array(tr)
    u=pts@tr[:,:3,:3].transpose(0,2,1)+tr[:,None,:3,3]
    # Use the true homogeneous row, even when the camera clip distances change.
    w=np.sum(pts*tr[:,None,3,:3],axis=-1,keepdims=True)+tr[:,None,3,3:4]
    uv=np.array([540.,960.])+u[:,:,:2]/w*np.array([540.,-960.])
    gaps=np.stack([norm(uv[:,v]-uv[:,b]) for v,b in EYES],1)
    print('SHUT',np.flatnonzero(gaps.max((1,2))<1.)+1,np.max(gaps[25:46],axis=(0,2)).round(2))
    print('IRIS',uv[35,EYES[0][0]].round(1))
    print('LASH',[(o.name,len(o.data.vertices),len(o.data.shape_keys.key_blocks)) for o in s.objects if o.name.startswith('Eyelashes')])
    np.savez_compressed(path,scene=sha(src),points=pts,uv=uv,camera=tr,gap=gaps)
if __name__=='__main__':
    for job in sys.argv[sys.argv.index('--')+1:]:
        cut,_,name=job.partition(':')
        read(name or cut,int(cut) if name else 35)
