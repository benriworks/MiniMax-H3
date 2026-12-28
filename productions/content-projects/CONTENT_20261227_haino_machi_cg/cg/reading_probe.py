"""Measure actual C22 finger positions in the reopened camera, frame by frame.
Check cuff and arm separately. These errors are relative to the calibrated
fit targets (including estimates in occlusion), not an identity metric.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hand_probe import *

def check(tag,flow,step=1):
    path=BUILD/tag/'22.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    d=bpy.context.evaluated_depsgraph_get()
    cast=CACHE/'cast'
    take=np.load(cast/f'strain_{flow}.npz')
    assert s['hand_trajectory']==sha(cast/f'strain_{flow}.npz')
    obs=[s.objects['Hand • '+name] for name in 'RL']
    labels=[region(o) for o in obs]
    rings=np.array([[np.flatnonzero(g==k).reshape(38,12) for k in range(4)] for g in labels])
    indices=[0,11,22,37]
    targets=take['goal']
    before=take['previous']
    report=[]
    records=[]
    h=np.load(cast/'cradle_pivot2.npz')
    for f in range(0,120,step):
        s.frame_set(f+1)
        cam=s.camera.evaluated_get(d)
        transform0=np.array(cam.calc_matrix_camera(d,x=1080,y=1920)@cam.matrix_world.inverted())
        handset=next(o for o in s.objects if o.name.startswith('Phone |'))
        K=np.asarray(handset.matrix_world)
        row=[];dev=0.
        for j,o in enumerate(obs):
            k=o.data.shape_keys.key_blocks[f]
            p=np.empty((len(k.data),3),'f')
            k.data.foreach_get('co',p.ravel())
            # Project the centre of the actual end ring. The pre-subdivision
            # surface labels let us use the same point before and after.
            a=p[rings[j][:,indices]].mean(2)
            lens=transform0@np.asarray(o.matrix_world)
            def project(x):
                y=x@lens[:,:3].T+lens[:,3]
                return (.5+y[...,:2]/y[...,3:]*np.array([.5,-.5]))*[405.,720.]
            coords=project(a)
            row.append(coords)
            neutral=project(h['RL'[j]][f][rings[j][:,indices]].mean(2))
            dev=max(dev,float(norm(neutral-before[f,j]).max()))
        delta=np.linalg.norm(targets[f]-np.stack(row,0),axis=-1)
        records.append(row)
        report.append([f+1,dev,np.max(np.abs(K-h['pose'][f,0])),*delta.ravel()])
    dst=ROOT/'qa'/'contact'/f'finger-fit-{tag}-{step}.csv'
    actors=[side+name+'_'+joint for side in 'RL' for name in ['index','middle','ring','pinky'] for joint in ['base','pip','dip','tip']]
    np.savetxt(dst,report,delimiter=',',fmt='%.7f',header='frame,baseline_px,phone_matrix,'+','.join(actors))
    print('Baseline camera check',np.max(report,axis=0)[:3],flush=True)
    goal=targets[::step]
    for name,value in [('before',before[::step]),('after',np.array(records))]:
        z=np.linalg.norm(value-goal,axis=-1)*1080./405.
        for joint,idx in [('mcp',0),('tip',3),('all',slice(None))]:
            print(tag,name,joint,'median/p95 1080',np.percentile(z[...,idx],[50,95]).round(3),flush=True)
    assert np.max(report,axis=0)[1]<.125
    assert np.max(report,axis=0)[2]<.0001
if __name__=='__main__':
    arg=sys.argv[sys.argv.index('--')+1:]
    check(*arg[:2],int(arg[2]) if len(arg)>=3 else 1)
