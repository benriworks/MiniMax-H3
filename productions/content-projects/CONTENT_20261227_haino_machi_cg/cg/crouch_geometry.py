"""Capture the evaluated soles and the raised cowl from the character rig."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
from actor import *
def extract():
    Set.start(23)
    a=Actor(wind=.271,hood=True)
    a.hood.root.scale=(1.,.986,.978)
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    mesh=next(o for o in a.hood.root.children if o.name.startswith('Hood •'))
    cloud=np.array([p.co[:] for p in mesh.data.vertices])*np.array(mesh.parent.scale)
    shoes=[]
    for side in (1,-1):
        k=a.shoes[side].root
        v=np.vstack([samples(o,dg,k.matrix_world.inverted()) for o in k.children_recursive if o.type=='MESH'])
        shoes.append(v*.001)
    np.savez(SOURCE/'posture.npz',cowl=cloud,L=shoes[0],R=shoes[1])
if __name__=='__main__':extract()
