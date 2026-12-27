"""Basis for a constrained phone grasp. Run before cv_handoff.py."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dexterity import *
d=dict(np.load(next(DATA.glob('cloth_35_*.npz'))))
vs=[];regions=[]
for j,s in enumerate((-1,1)):
    ids=[0,34,42,50,57]
    v,fs,ms,tags=sculpt(35,s,d['bones'][ids,j],True)
    vs.append(v)
    regions.append(tags)
np.savez_compressed(DATA/'glove_probe35.npz',p=vs,tag=regions,index=ids)
