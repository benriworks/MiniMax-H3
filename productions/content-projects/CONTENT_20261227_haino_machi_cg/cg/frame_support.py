"""Read a fitted face shield and its actor as stationary obstacles during a hand pose refit."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from brace_shapes import *

def capture(tag):
    path=BUILD/tag/'32.blend'
    out=DATA/f'return_hull_{tag}.npz'
    if out.exists():raise FileExistsError(out)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;s.frame_set(1)
    o=s.objects;dg=bpy.context.evaluated_depsgraph_get()
    m=o['Close-fitting shell']
    shell=[a for a in m.children_recursive if category(a)==9 and not a.hide_render]
    cover=volume(shell,dg,np.asarray(m.matrix_world.inverted()))
    print('PLATE',len(shell),cover.shape,cover.min(0),cover.max(0),flush=True)
    head=[];skin=[];J=[]
    for f in range(1,121):
        s.frame_set(f)
        head.append(np.array(m.matrix_world))
        skin.append(volume([o['Performance • skin']],dg))
        J.append(np.array(s.camera.matrix_world))
    other=volume(shell,dg,np.asarray(m.matrix_world.inverted()))
    diff=norm(other-cover)
    print('SLIP',np.percentile(diff,[50,95,100]),flush=True)
    assert np.max(diff)<.11
    np.savez_compressed(out,mask=cover,head=head,skin=skin,lens=J,scene=sha(path))
    print('SAVED',out.name,flush=True)

if __name__=='__main__':
    capture(sys.argv[sys.argv.index('--')+1])
