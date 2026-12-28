"""C11. Project the sculpted skull, costume and camera before measuring wind."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *

def collect(tag):
    source=BUILD/tag/'11.blend'
    target=DATA/f'flight_{tag}.npz'
    if target.exists():raise FileExistsError(target)
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    cam=s.camera
    dg=bpy.context.evaluated_depsgraph_get()
    o=s.objects
    m=o['Reconstructed skull • OpenCV']
    chest=o['Sweatshirt'].parent
    data=dict(head=[],chest=[],camera=[],projection=[],hand=[],pack=[],neck=[],arms=[],skirt=[])
    for f in range(1,121):
        s.frame_set(f)
        lens=cam.calc_matrix_camera(dg,x=1080,y=1920)
        world=cam.matrix_world.inverted()
        h=lens@world
        data['head'].append(np.array(m.matrix_world))
        data['camera'].append(np.array(cam.matrix_world))
        data['projection'].append(np.array(h))
        data['chest'].append(np.array(chest.matrix_world))
        data['hand'].append([np.array(o[k+' • wrist'].matrix_world) for k in 'RL'])
        data['pack'].append(np.array(o['Pack • canopy'].matrix_world))
        data['neck'].append(np.array(o['Neck'].matrix_world))
        xy=[]
        for part in ('Fleece • folds -1','Fleece • folds 1','Sweatshirt'):
            obj=o[part].evaluated_get(dg)
            me=obj.data
            n=len(me.vertices)
            v=np.empty(n*3,dtype='f')
            me.vertices.foreach_get('co',v)
            p=v.reshape(-1,3)
            T=np.array(h@obj.matrix_world)
            uvw=p@T[:,:3].T+T[:,3]
            coords=uvw[:,:2]/uvw[:,3:]*[540.,-960.]+[540.,960.]
            xy.append(coords[::10].astype('f'))
            if f==1:print(part,n,len(coords[::10]),np.round(p.min(0),3),np.round(p.max(0),3))
        data['arms'].append(xy[:2])
        data['skirt'].append(xy[-1])
    np.savez_compressed(target,scene=sha(source),**data)
    print('Saved',target.name)
if __name__=='__main__':collect(sys.argv[-1])
