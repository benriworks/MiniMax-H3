"""Extract the actual sole and independent costume bones for the slide."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from brace_shapes import volume
from hand_probe import arrays
def capture(n,tag):
    src=BUILD/tag/f'{n}.blend'
    file=DATA/f'balance_{n}_{tag}.npz'
    if file.exists():
        assert np.load(file)['uid']==sha(src)
        return
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=bpy.context.scene;s.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    o=s.objects
    rig=o['Rig • articulated cloth']
    legs=[[rig.pose.bones[q+'.'+k] for q in ['Thigh','Shin']] for k in 'LR']
    feet=[o[c+' • instep'] for c in 'LR']
    old={}
    for j,c in enumerate('LR'):
        instep=feet[j]
        load=[a for a in instep.children_recursive if a.type=='MESH' and not a.hide_render]
        old['shoe'+c]=volume(load,dg,np.asarray(instep.matrix_world.inverted()))
        leg=o['Cargo trousers • '+c];old['jeans'+c]=arrays(leg)*1000.
        assert len(old['jeans'+c])==33*24
        print('SOLE',n,c,len(load),len(old['shoe'+c]),old['shoe'+c].min(0),old['shoe'+c].max(0))
    key=[];foot=[];lens=[];close=[]
    for f in range(120):
        s.frame_set(f+1)
        assert np.allclose(np.array(rig.matrix_world),np.eye(4))
        key.append(np.array([[np.array(b.matrix) for b in chain] for chain in legs]))
        foot.append(np.array([np.array(x.matrix_world) for x in feet]))
        cam=s.camera.evaluated_get(dg)
        lens.append(np.array(cam.calc_matrix_camera(dg,x=405,y=720)@cam.matrix_world.inverted()))
        close.append([volume([o['Cargo trousers • '+c]],dg)[:,2].min() for c in 'LR'])
    k=np.stack(key)
    thigh=k[:,:,0]
    shin=k[:,:,1]
    ankle=np.stack(foot)
    a=thigh[:,:,:3,3];b=a+.402*thigh[:,:,:3,1]
    turn=shin[:,:,:3,3]+.402*shin[:,:,:3,1]
    tip=shin[:,:,:3,3]+.807*shin[:,:,:3,1]
    err=np.array([norm(turn-b),norm(tip-ankle[:,:,:3,3])])*1000.
    print('DELTA',n,err.max(axis=(1,2)),np.min(close,axis=0),flush=True)
    assert err.max()<.2
    np.savez(file,uid=sha(src),bones=k,foot=foot,lens=lens,zmin=close,**old)
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,tag=arg.split(':')
        capture(int(n),tag)
