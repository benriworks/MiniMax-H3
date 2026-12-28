"""Measure the angular projection of the free pad on the left glove."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hand_probe import region,arrays
from cvplayer import *

def capture(tag):
    source=BUILD/tag/'32.blend'
    file=CACHE/f'cast/raised_palm_32_{tag}.npz'
    if file.exists():raise FileExistsError(file)
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();cam=s.camera
    prop=s.objects['Prop • rifle'];ob=s.objects['Glove and fingertip • L']
    tags=region(ob);index=np.flatnonzero(tags==4).reshape(-1,12)
    co=np.empty((120,len(tags),3),'f')
    transforms=[];views=[]
    for i,b in enumerate(ob.data.shape_keys.key_blocks):
        s.frame_set(i+1)
        b.data.foreach_get('co',co[i].ravel())
        transforms.append(np.array(prop.matrix_world.inverted()@ob.matrix_world))
        views.append(np.array(cam.calc_matrix_camera(dg,x=1080,y=1920)@cam.matrix_world.inverted()@prop.matrix_world))
    v=1000.*transform(np.asarray(transforms),co)
    x=v[:,index]
    print(tag,'thumb',index.shape,'variation in the prop frame',np.abs(x-x[:1]).max())
    np.savez_compressed(file,scene=sha(source),hand=co,index=index,transform=transforms,view=views,thumb=x)
if __name__=='__main__':
    for tag in sys.argv[sys.argv.index('--')+1:]:capture(tag)
