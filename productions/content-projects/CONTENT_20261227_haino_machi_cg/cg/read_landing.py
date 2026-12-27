"""Record the optical rig in its own frame and create the glove rest shapes."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dexterity import sculpt
from cvplayer import *

def read(n,tag):
    source=BUILD/tag/f'{n:02d}.blend'
    out=DATA/f'landingV2_{n:02d}_{tag}.npz'
    assert not out.exists()
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    d=np.load(DATA/f'cloth_{n:02d}_{tag}.npz')
    assert sha(source)==d['sha']
    s=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    root=s.objects['POV rig'];rig=next(o for o in root.children if o.type=='ARMATURE')
    pose=rig.pose.bones
    points=[];legs=[];feet=[];support=[]
    for f in range(1,121):
        s.frame_set(f)
        a=[];b=[];s0=[];v0=[]
        for side in 'RL':
            a.append([list(pose['Upper arm.'+side].head),list(pose['Upper arm.'+side].tail)])
            b.append([list(pose['Thigh.'+side].head),list(pose['Thigh.'+side].tail)])
            boot=s.objects[side+' • instep']
            s0.append(np.array(boot.matrix_world))
            if f==1:
                allv=[]
                for q in boot.children_recursive:
                    if q.type!='MESH' or q.hide_render:continue
                    m=q.evaluated_get(dg)
                    w=np.empty(len(m.data.vertices)*3,np.float32)
                    m.data.vertices.foreach_get('co',w)
                    A=np.array(boot.matrix_world.inverted()@m.matrix_world)
                    allv.append(w.reshape(-1,3)@A[:3,:3].T+A[:3,3])
                support.append(np.concatenate(allv,axis=0))
        points.append(a)
        legs.append(b)
        feet.append(s0)
    snapshot=dict(uid=d['sha'],arms=points,legs=legs,feet=feet,soleR=support[0],soleL=support[1])
    for j,side in enumerate('RL'):
        v,faces,idx,parts=sculpt(n,2*j-1,d['bones'][:,j],True)
        snapshot['v'+side]=np.asarray(v,dtype='f')
        snapshot['label'+side]=parts
    np.savez_compressed(out,**snapshot)
    print('SAVED',n,out.name, np.round(points[0],3),flush=True)
if __name__=='__main__':
    for cut in (2,3):read(cut,'r46e')
