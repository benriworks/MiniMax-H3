"""C04. Read the visible jacket, knuckles, pocket and both leg surfaces in chest space."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hand_probe import *
from junction_probe import faces,data

def shapes(ob):
    keys=ob.data.shape_keys.key_blocks
    assert len(keys)==120
    xyz=np.empty((120,len(ob.data.vertices)*3),'f')
    for f,k in enumerate(keys):
        k.data.foreach_get('co',xyz[f])
    return xyz.reshape(120,-1,3)

def extract():
    src=BUILD/'grip14'/'04.blend'
    out=DATA/'bend04_grip14.npz'
    if out.exists():raise FileExistsError(out)
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    shirt=s.objects['Raglan • fleece']
    hand=[s.objects['Glove and fingertip • '+i] for i in 'RL']
    pants=[s.objects['Cargo trousers • '+i] for i in 'RL']
    pocket=s.objects['Relay pocket']
    result={'source':sha(src),'coat':shapes(shirt),
            'hands':np.array([shapes(o) for o in hand]).swapaxes(0,1),
            'groups':np.array([region(o) for o in hand]),
            'pocket':data(pocket.evaluated_get(dg).data,np.array(shirt.matrix_world.inverted()@pocket.matrix_world))}
    wrists=[];trans=[];leg=[]
    for f in range(1,121):
        s.frame_set(f)
        inverse=shirt.matrix_world.inverted()
        assert np.allclose(np.array(shirt.matrix_local),np.eye(4),atol=.00001)
        trans.append(np.array(shirt.matrix_world))
        wrists.append([np.array(inverse@o.matrix_world) for o in hand])
        if f<=60:
            row=[]
            for j,o in enumerate(pants):
                ev=o.evaluated_get(dg)
                if f==1:
                    result['leg_faces_'+str(j)]=faces(ev.data)
                row.append(data(ev.data,np.array(inverse@ev.matrix_world)).astype('f'))
            leg.append(row)
        if f==1:
            for o in [shirt,*hand,*pants,pocket]:
                print(o.name,o.parent.name,'base',len(o.data.vertices),'final',len(o.evaluated_get(dg).data.vertices),flush=True)
            print('torso',np.array(inverse@pocket.matrix_world))
    result.update(wrist=np.array(wrists),world=np.array(trans),leg=np.array(leg))
    assert np.isfinite(result['coat']).all()
    np.savez_compressed(out,**result)
    print(out.name,[(k,b.shape) for k,b in result.items() if hasattr(b,'shape')],flush=True)
if __name__=='__main__':extract()
