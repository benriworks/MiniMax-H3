"""Capture the pre-subdivision pullover in the coordinate frame of its bones."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from hand_probe import arrays

def read(n,tag):
    src=BUILD/tag/f'{n}.blend'
    file=DATA/f'shirt_{n}_{tag}.npz'
    if file.exists():
        if np.load(file)['prior']!=sha(src):raise ValueError(file)
        return
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=bpy.context.scene;s.frame_set(1);o=s.objects['Sweatshirt']
    p=arrays(o)
    assert not o.data.shape_keys
    assert p.shape==(28*48,3)
    body=[]
    for f in range(1,121):
        s.frame_set(f)
        body.append(np.array(o.matrix_world))
    print('JERSEY',n,np.array(body).shape,p.shape,'heights',np.rint(p.reshape(28,48,3)[:,:,2].mean(1)*1000.).astype(int))
    np.savez(file,prior=sha(src),rows=p.reshape(28,48,3),body=body)
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,tag=arg.split(':')
        read(int(n),tag)
