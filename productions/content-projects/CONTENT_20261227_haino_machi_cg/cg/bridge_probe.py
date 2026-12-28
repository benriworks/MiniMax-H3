"""Re-open C20 and check trajectories, swept car spacing, lamp animation and feet."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import bpy,numpy as np
def check(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'20.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;cam=s.camera
    refs=jget(SOURCE/'crossing.json');expected=np.array(refs['anchors'])
    members=[o for o in s.objects if 'lamp_y' in o]
    leaders=sorted([o for o in members if 'flow' in o],key=lambda o:o['flow'])
    assert len(leaders)==4
    lamps=[next(n for n in bpy.data.materials['Beacon '+str(i)].node_tree.nodes if n.type=='BSDF_PRINCIPLED') for i in range(6)]
    guards=[s.objects['Sentinel • '+str(1+i)] for i in range(8)]
    def uv(p):
        a=world_to_camera_view(s,cam,p)
        return np.array([870*a.x,870*(1-a.y)*1920/1080-546*870/1080])
    def lamp(o):return o.matrix_world@Vector((0,o['lamp_y'],o['lamp_z']))
    # Conservative horizontal envelopes for all vehicles, including mirrors.
    sizes=np.array([[1.511,3.996] if ob.name.startswith('Lorry') else [1.055,2.157] for ob in members])
    p=np.array([o.scale[:] for o in members])
    r=np.array([o.rotation_euler.z for o in members]);cs=np.abs(np.cos(r));sn=np.abs(np.sin(r))
    sizes=sizes*p[:,:2]
    bound=sizes*cs[:,None]+sizes[:,::-1]*sn[:,None]
    clear=bound[None]+bound[:,None]
    reference=np.array([(22,342),(117,343),(252,345),(429,357),(609,344),(755,347),(907,344),(453,323)])
    data=[];locs=[];gaps=[];helmets=[];wheel=[];light=[]
    for f in range(1,121):
        s.frame_set(f)
        a=np.array([uv(lamp(o)) for o in leaders])
        data.append(np.linalg.norm(a-expected[:4,f-1,:2],axis=1))
        locs.append(np.array([lamp(o)[:2] for o in leaders]))
        c=np.array([o.location[:2] for o in members])
        gap=np.abs(c[:,None]-c[None,:])-clear
        gaps.append(np.max(gap,axis=2)+np.eye(len(c))*500)
        angles=[next(k for k in o.children if k.name.startswith('Paired wheels')).rotation_euler.x for o in leaders]
        wheel.append(np.array(angles)*[.532*.797,.532*.797,.329*.996,.329*.996])
        helmets.append(np.array([uv(o.matrix_world@Vector((0,-.011,.07))) for o in guards]))
        v=np.array([x.inputs['Emission Strength'].default_value for x in lamps])
        light.append(np.abs(v-(.101+1.628*np.array(refs['brightness'][f-1])**1.69)))
    g=np.array(gaps)
    i,j,k=np.unravel_index(g.argmin(),g.shape)
    track=np.array(data)*405/870;path=np.array(locs)
    print('blockade',len(members),'min projected separation bounds m',g.min().round(4),i+1,members[j].name,members[k].name)
    print('front approach and slip mm',np.round(path[0,:,1]-path[-1,:,1],4),np.max(np.abs(path[0,:,1]-path[:,:,1]-wheel))*1000)
    print('lamp centre mean / max on 405',track.mean(axis=0).round(4),track.max(axis=0).round(4))
    print('beacon 6x120 max deviation',np.max(light))
    print('helmet start vs manual',np.round(np.array(helmets[0])-reference,2).ravel())
    print('helmet fixed mean / max 405',np.percentile(np.linalg.norm(np.array(helmets)[:,1:]-reference[1:],axis=2)*405/870,[50,100]).round(2))
    np.savetxt(ROOT/'qa'/'parapet'/f'bridge-{tag}.csv',np.c_[np.arange(1,121),path.reshape(120,-1),track,light,wheel],delimiter=',',fmt='%.7g')
if __name__=='__main__':check(sys.argv[-1])
