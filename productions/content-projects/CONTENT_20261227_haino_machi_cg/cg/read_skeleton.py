"""Project the moving Blender skeleton to the same landmarks as the offline pose data."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from read_performance import person
from mathutils import Vector as V
import bpy,numpy as np

def measure(n,edition):
    p=BUILD/edition/f'{n:02d}.blend'
    out=CACHE/'cast'/f'joints_{n:02d}_{edition}.npz'
    if out.exists():
        assert np.load(out)['uid']==sha(p)
        return
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=bpy.context.scene;cam=s.camera
    face=s.objects['Expression | '+person(n)]
    head=face.parent;body=head.parent;r=body.parent
    rig=next(o for o in r.children if o.type=='ARMATURE')
    poses=[];film=[];mats=[];heads=[];camworld=[];roots=[];bodies=[]
    for f in range(1,s.frame_end+1):
        s.frame_set(f)
        T=np.diag([1.,-1.,-1.,1.])@np.array(cam.matrix_world.inverted())
        lens=720.*cam.data.lens/cam.data.sensor_height
        center=np.array([202.5-720.*cam.data.shift_x,360.+720.*cam.data.shift_y])
        pts=np.zeros((33,3))
        h=np.asarray(face.matrix_world)
        for j,k in enumerate((1,362,386,263,133,159,33,454,234,291,61)):
            pts[j]=face.matrix_world@face.data.vertices[k].co
        for i,c in enumerate('LR'):
            for j,part,k in [(11,'Upper arm','head'),(13,'Upper arm','tail'),
                             (23,'Thigh','head'),(25,'Thigh','tail')]:
                bone=rig.pose.bones[part+'.'+c]
                pts[j+i]=rig.matrix_world@getattr(bone,k)
            wrist=next(o for o in r.children if o.name.startswith(c+' • wrist'))
            foot=next(o for o in r.children if o.name.startswith(c+' • instep'))
            # Forearm and shin use the proximal rest origin. The wrist and
            # foot anchors give their exact endpoints in the posed rig.
            pts[15+i]=wrist.matrix_world.translation
            pts[27+i]=foot.matrix_world.translation
            for j,part in [(17,'Little'),(19,'Index'),(21,'Thumb')]:
                ob=next(o for o in wrist.children_recursive if o.name.startswith(part+' • 3'))
                pts[j+i]=ob.matrix_world@V((0,-.014,0))
            pts[29+i]=foot.matrix_world@V((0.,.042,-.063))
            pts[31+i]=foot.matrix_world@V((0.,-.134,-.065))
        poses.append(pts);mats.append(T);film.append([*center,lens]);heads.append(h)
        roots.append(np.asarray(r.matrix_world));bodies.append(np.asarray(body.matrix_world))
        camworld.append(np.asarray(cam.matrix_world))
    poses=np.asarray(poses);mats=np.asarray(mats);film=np.asarray(film)
    p1=poses@mats[:,:3,:3].transpose(0,2,1)+mats[:,None,:3,3]
    screen=film[:,None,:2]+film[:,None,2:]*p1[:,:,:2]/p1[:,:,2:]
    print('JOINTS',n,edition,rig.name,np.rint(screen[0,[11,12,15,16,25,26,27,28]]).ravel(),flush=True)
    np.savez_compressed(out,screen=screen,film=film,T=mats,P=poses,head=heads,body=bodies,root=roots,cam=camworld,uid=sha(p))
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,tag=arg.split(':')[:2]
        measure(int(n),tag)
