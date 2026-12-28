"""Look for lower throat vertices peeking through the front of the hoodie."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage import *
from mathutils.bvhtree import BVHTree

def inspect(tag,step):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'22.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
    throat=s.objects['Mastoid and throat']
    textile=[s.objects['Sweatshirt'],s.objects['Crossed hood • fleece']]
    if 'Inside the collar • inset' in s.objects:textile.append(s.objects['Inside the collar • inset'])
    data=[]
    for frame in sorted(set([1,59,102,108,119,120])|set(range(1,121,step))):
        s.frame_set(frame)
        x=throat.evaluated_get(d)
        camera=x.matrix_world.inverted()@s.camera.matrix_world.translation
        v=np.empty((len(x.data.vertices),3),'f')
        x.data.vertices.foreach_get('co',v.ravel())
        v=v[(abs(v[:,0])<.051)&(v[:,1]<-.044)&(v[:,2]<.462)&(v[:,2]>.418)]
        assert len(v)>12
        trees=[]
        for o in textile:
            assert not o.hide_render
            ob=o.evaluated_get(d)
            cp=ob.matrix_world.inverted()@x.matrix_world
            trees.append((BVHTree.FromObject(o,d),cp@camera,cp))
        bad=0
        for p in v:
            for tree,eye,trans in trees:
                ray=trans@V(p)-eye
                if tree.ray_cast(eye,ray,ray.length-.00007)[0] is not None:break
            else:bad+=1
        data.append([frame,len(v),bad])
        if frame in (1,59,119):print('NECK',tag,data[-1],flush=True)
    print('OCCLUSION',tag,len(data),'total',np.sum(data,0)[1:],'peak exposed',max(x[2] for x in data),flush=True)
    np.savetxt(ROOT/'qa'/'contact'/f'underlap-{tag}-{step}.csv',data,delimiter=',',header='frame,tested,visible',fmt='%d')
if __name__=='__main__':inspect(sys.argv[-2],int(sys.argv[-1]))
