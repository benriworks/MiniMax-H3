"""C31/32. Evaluate sewn meshes and the relative motion of both hands in Blender."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from switch_probe import *
from mathutils import Matrix

def main(tag,n):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n:02d}.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    rig=s.objects['Rig • articulated cloth'];prop=s.objects['Prop • rifle']
    ident=Matrix.Identity(4)
    hands=[[o for o in s.objects[q+' • wrist'].children_recursive if o.name.startswith(('Digit','Thenar','Palm'))] for q in 'RL']
    shoes=[[o for o in s.objects[q+' • instep'].children_recursive if o.type=='MESH' and not o.name.startswith('Ankle')] for q in 'RL']
    cloth=[s.objects['Cargo trousers • '+q] for q in 'RL']
    boxes=[]
    for o in prop.children:
        if o.name.split('.')[0] in ['Receiver','Handguard','Grip','Magazine','Magazine floor','Rib','Buttstock','End plate','Rail']:
            hw=(np.max(np.array(o.bound_box),axis=0)-np.min(np.array(o.bound_box),axis=0))*500
            offset=np.array(o.location)*1000
            boxes.append((np.array(o.matrix_local)[:3,:3],hw,offset))
    rows=[]
    for f in range(1,121):
        s.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        inv=prop.matrix_world.inverted()
        rot=np.array(inv)[:3,:3];pos=np.array(inv)[:3,3]*1000
        a=np.concatenate([samples(o,dg,ident) for o in prop.children if o.type=='MESH'])
        data=[f,a[:,2].min()]
        for i,q in enumerate('RL'):
            b=rig.pose.bones
            kt=np.array(b['Thigh.'+q].tail)*1000
            base=np.array(b['Thigh.'+q].head)*1000
            ankle=np.array(s.objects[q+' • instep'].matrix_world.translation)*1000
            foot=np.concatenate([samples(o,dg,ident) for o in shoes[i]])
            garment=samples(cloth[i],dg,ident)
            hand=np.concatenate([samples(o,dg,ident) for o in hands[i]])
            palm=hand@rot.T+pos
            ds=[]
            for r,h,c in boxes:
                offset=np.abs((palm-c)@r)-h
                ds.append(np.min(np.linalg.norm(np.maximum(offset,0),axis=1)+np.minimum(0,np.max(offset,axis=1))))
            wrist=np.array(s.objects[q+' • wrist'].matrix_world.translation)*1000
            elbow=np.array(b['Upper arm.'+q].tail)*1000
            data.extend([np.linalg.norm(kt-base),np.linalg.norm(ankle-kt),kt[2],foot[:,2].min(),garment[:,2].min(),
                hand[:,2].min(),min(ds),np.linalg.norm(wrist-elbow),np.linalg.norm(kt-hand,axis=1).min()-62,
                np.linalg.norm(kt-a,axis=1).min()-62,*kt[:2],*elbow])
        rows.append(data)
        if f in [1,9,16,22,25,28,31,34,36,39,41,44,48,52,56,60,65,68,72,78,83,91,103,120]:
            print('%3d  ground %4.0f'%tuple(data[:2])+'  '+'    '.join(' '.join('%4.0f'%x for x in data[j:j+10]) for j in [2,17]))
    out=ROOT/'qa'/'contact';out.mkdir(parents=True,exist_ok=True)
    names='frame,prop_floor,'+','.join(f'{q}_{k}' for q in 'RL' for k in 'thigh shin knee_z sole_floor cloth_floor palm_floor palm_prop forearm knee_palm knee_prop knee_x knee_y elbow_x elbow_y elbow_z'.split())
    np.savetxt(out/(f'blocking-{n}-{tag}.csv'),rows,fmt='%.4f',delimiter=',',header=names)
    print('MINIMUM',np.round(np.array(rows).min(axis=0),2));print('MAXIMUM',np.round(np.array(rows).max(axis=0),2))
if __name__=='__main__':main(sys.argv[-2],int(sys.argv[-1]))
