"""Geometry and grip diagnostics on an independently reopened storage-room shot."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reverse_probe import Part,overlap
from config import *
import numpy as np
import bpy

def run(tag,step):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'22.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    o=s.objects
    named=lambda p:[z for z in o if z.name.startswith(p) and not z.hide_render]
    groups={}
    device=named('Phone |')[0]
    groups['case']=Part(device.children_recursive)
    groups['head']=Part(named('Performance • skin'))
    groups['cuffs']=Part(named(('Folded • ribbed cuff','Seam • cuff','Cotton sleeve •')))
    groups['hood']=Part(named('Crossed hood •'))
    for c in 'RL':
        for key,name in [('knee','Cargo trousers • '),('arm','Sleeve • '),('palm','Hand • ')]:
            groups[key+c]=Part([o[name+c]])
    pairs=[('palmR','palmL'),('case','head'),('case','hood'),('case','cuffs'),('kneeR','kneeL')]
    for c in 'RL':
        pairs.extend([('case','knee'+c),('palm'+c,'case'),('palm'+c,'kneeR'),('palm'+c,'kneeL'),
                      ('cuffs','knee'+c),('arm'+c,'knee'+c),('arm'+c,'case'),('palm'+c,'head')])
    rows=[]
    frames=sorted(set(range(1,100,step))|set(range(99,121)))
    for f in frames:
        s.frame_set(f)
        for g in groups.values():g.reset()
        counts=[]
        for a,b in pairs:
            h=overlap(groups[a],groups[b],dg)
            counts.append(h[0] if h else 0)
        rows.append([f,*counts])
        if f in (1,102,108,112,120):print('FRAME',f,[(a,b,t) for (a,b),t in zip(pairs,counts) if t],flush=True)
    table=np.array(rows)
    for j,(a,b) in enumerate(pairs,1):
        q=table[table[:,j]>0,0]
        if len(q):print('OVERLAP',a,b,len(q),'from',q[0],'to',q[-1],'worst',max(table[:,j]),flush=True)
    print('TESTED',len(frames),'frames',len(pairs),'pairs',flush=True)
    np.savetxt(ROOT/'qa'/'contact'/f'shelter-{tag}-{step}.csv',table,delimiter=',',fmt='%d',header='frame,'+','.join(a+'-'+b for a,b in pairs))
if __name__=='__main__':run(sys.argv[-2],int(sys.argv[-1]))
