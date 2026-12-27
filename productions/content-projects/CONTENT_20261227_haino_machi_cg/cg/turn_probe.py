"""Examine the two gloves, rib cuffs and chin in the turning close-up."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reverse_probe import Part,overlap
from config import *
import numpy as np
import bpy

def scan(tag,step):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'07.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    o=s.objects
    dg=bpy.context.evaluated_depsgraph_get()
    cloth=Part([o['Sweatshirt • turn'],o['Far shoulder • indigo']])
    head=Part([o['Performance • skin']])
    hood=Part([q for q in o if q.name.startswith(('Hood • folded double layer','Fleece • rolled edge'))])
    hands=[Part([o['Glove and fingertip • '+side]]) for side in 'RL']
    cuffs=[Part([q]) for q in sorted([p for p in o if p.name.startswith('Cuff • tubular rib')],key=lambda ob:ob.parent.name)]
    arms=[Part([o['Sleeve • '+side]]) for side in 'RL']
    assert len(cuffs)==2
    parts={'hood':hood,'coat':cloth,'face':head}
    for j,side in enumerate('RL'):
        parts['hand'+side]=hands[j]
        parts['cuff'+side]=cuffs[j]
        parts['arm'+side]=arms[j]
    pairs=[('handR','handL'),('handR','cuffL'),('handL','cuffR'),('cuffR','cuffL'),
           ('handL','armR'),('handR','armL'),('handR','coat'),('handL','coat'),
           ('face','hood'),('face','coat')]
    results=[]
    for f in range(1,s.frame_end+1,step):
        s.frame_set(f)
        for p in parts.values():p.reset()
        counts=[(overlap(parts[x],parts[y],dg) or [0])[0] for x,y in pairs]
        tree=hands[1].tree(dg)
        vertices=hands[0].x
        closest=min(tree.find_nearest(pt)[-1] for pt in vertices[::4])
        results.append([f,*counts,closest])
        if f in (1,31,61,91,120):print('TEST',f,counts,'nearest quarter sample',round(closest,3),flush=True)
    u=np.asarray(results)
    for i,(x,y) in enumerate(pairs,1):
        touched=u[u[:,i]>0,0]
        if len(touched):print('HITS',x,y,len(touched),'range',touched[0],touched[-1],flush=True)
    print('Contact sample mm F1-55',np.round(np.percentile(u[u[:,0]<=55,-1],[0,50,100]),3),'all min',round(float(u[:,-1].min()),3))
    np.savetxt(ROOT/'qa'/'contact'/f'costume-{tag}-{step}.csv',u,delimiter=',',fmt='%.6f',
               header=','.join(['frame',*(x+'-'+y for x,y in pairs),'sample_nearest_mm']))

if __name__=='__main__':
    scan(sys.argv[-2],int(sys.argv[-1]))
