"""Sample a pair of the actual shoes before solving the kneel choreography."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from anatomy import *
from switch_probe import samples
Set.start(31)
shoes=[Shoe(s,None,'sneaker') for s in [-1,1]]
dg=bpy.context.evaluated_depsgraph_get()
dg.update()
np.savez_compressed(SOURCE/'soles.npz',**{str(o.s):np.concatenate([samples(u,dg,Matrix.Identity(4)) for u in o.root.children if u.type=='MESH']) for o in shoes})
