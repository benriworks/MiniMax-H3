"""The lens and two upper limbs for the last two takes in the hall."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
def record(n,tag):
    p=BUILD/tag/f'{n:02d}.blend'
    out=CACHE/'cast'/f'brace_{n:02d}_{tag}.npz'
    if out.exists():raise FileExistsError(out)
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    obs=s.objects;pr=obs['Prop • rifle']
    parts=['Opening','Rear notch','Magazine floor','Front post','Handguard','Grip','End plate','Buttstock']
    rig=obs['Rig • articulated cloth']
    k=obs['Reconstructed skull • OpenCV']
    for o in [pr,obs['L • wrist'],obs['R • wrist'],obs['L • instep'],obs['Glove and fingertip • L'],
               obs['Fleece • folds 1'],obs['Sweatshirt'],obs['Burst'] if n==32 else obs['Opening']]:
        print('ANCHOR',o.name,'parent',o.parent.name if o.parent else None,o.rotation_mode,flush=True)
    for b in ['Upper arm.L','Forearm.L']:
        a=rig.pose.bones[b];print('ARM',a.name,'parent',a.parent.name if a.parent else None,a.rotation_mode,a.bone.length,a.scale[:],a.location[:])
    print('COSTUME',[(o.name,len(o.data.vertices)) for o in k.children if o.type=='MESH' and not o.hide_render and o.name.startswith(('Swept','Layered','Wind','Fringe','Groom'))])
    lift=[];skin=[];equipment=[];arms=[];anchors=[];lens=[];fingers=[]
    for f in range(1,121):
        s.frame_set(f)
        cam=s.camera.evaluated_get(dg)
        mat=np.array(cam.calc_matrix_camera(dg,x=405,y=720)@cam.matrix_world.inverted())
        lens.append(mat)
        zs=[];ws=[];hands=[]
        for c in 'LR':
            upper,lower=[rig.pose.bones[v+'.'+c] for v in ['Upper arm','Forearm']]
            zs.append([rig.matrix_world@upper.matrix,rig.matrix_world@lower.matrix])
            ws.append(obs[c+' • wrist'].matrix_world.copy())
            m=obs['Glove and fingertip • '+c]
            mv=np.empty((len(m.data.vertices),3),'f')
            m.data.vertices.foreach_get('co',mv.ravel())
            model=np.asarray(m.matrix_world)
            hands.append(mv@model[:3,:3].T+model[:3,3])
        arms.append(np.array(zs));anchors.append(np.array(ws));fingers.append(hands)
        lift.append(np.array(pr.matrix_world))
        skin.append(np.array(k.matrix_world))
        equipment.append(np.array([obs[u].matrix_world.translation[:] for u in parts]))
        if f in (1,55,75,120):
            points=equipment[-1]@mat[:,:3].T+mat[:,3]
            uv=np.round(points[:,:2]/points[:,3:]*[202.5,-360]+[202.5,360]).astype(int)
            print('SCREEN',n,f,uv.ravel(),flush=True)
    np.savez_compressed(out,scene=sha(p),prop=lift,items=equipment,arms=arms,lens=lens,wrist=anchors,
                        grip=np.asarray(fingers,'f'),head=skin,objects=parts)
    print('SAVED',out.name,sha(out),flush=True)
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,tag=arg.split(':')
        record(int(n),tag)
