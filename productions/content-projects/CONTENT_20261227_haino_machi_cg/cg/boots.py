"""Read the actual last and tread meshes used by the runner."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from anatomy import *
from switch_probe import samples
Set.start(18)
shoes=[Shoe(s,None,'soldier') for s in [-1,1]]
dg=bpy.context.evaluated_depsgraph_get()
dg.update()
data={str(o.s):np.concatenate([samples(u,dg,Matrix.Identity(4)) for u in o.root.children if u.type=='MESH']) for o in shoes}
np.savez_compressed(SOURCE/'boots.npz',**data)
for k,a in data.items():print(k,a.min(axis=0),a.max(axis=0))
