"""Actual rigged sleeve ends against the opposite wrist and adjoining action."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from brace_probe import *

def inspect(n,tag,step):
    src=BUILD/tag/f'{n}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();o=s.objects
    pr=o['Prop • rifle']
    prop=[v for v in pr.children if v.type=='MESH' and not v.name.startswith(('Volume','Amber','Flash','Incandescent'))]
    items={'stage':Part(prop),'hoodie':Part([o['Sweatshirt']]),'hip':Part([o['Hip']]),'cheek':Part([o['Performance • skin']]),
           'seal':Part([a for a in o['Respirator'].children_recursive if category(a)==9])}
    for side,suffix,which in [('R','','-1'),('L','.001','1')]:
        cuff=o['Elastic • sleeve'+suffix]
        assert [a.type for a in cuff.modifiers]==['ARMATURE','SUBSURF']
        items['band'+side]=Part([cuff])
        items['hand'+side]=Part([o['Glove and fingertip • '+side]])
        items['leg'+side]=Part([o['Cargo trousers • '+side]])
        items['arm'+side]=Part([o['Fleece • folds '+which]])
    pairs=[('bandL','bandR')]
    for side,other in [('R','L'),('L','R')]:
        pairs+=[('band'+side,q) for q in ('stage','hip','hoodie','legL','legR','cheek','seal','hand'+other,'arm'+other)]
    hits=defaultdict(list)
    rows=[]
    import time
    t0=time.monotonic()
    for f in range(1,121,step):
        s.frame_set(f)
        for q in items.values():q.reset()
        row=[]
        for left,right in pairs:
            before=time.monotonic()
            result=overlap(items[left],items[right],dg)
            if f==1:print('pair',left,right,round(time.monotonic()-before,4),round(time.monotonic()-t0,2),flush=True)
            row.append(result[0] if result else 0)
            if result:hits[(left,right)].append((f,*result))
        bases=[]
        for k in 'RL':
            band=items['band'+k]
            v=np.asarray(o[k+' • wrist'].matrix_world.translation)
            r=np.linalg.norm(band.x-v*1000.,axis=1)
            assert r.min()<88. and r.max()<157.,(f,k,r.min(),r.max())
            bases.extend([r.min(),band.x[:,2].min()])
        rows.append([f,*row,*bases])
    print('CUFF',n,tag,len(pairs),len(rows),'min wrist, floor (mm)',np.min(rows,0)[-4:].round(3),len(hits),flush=True)
    for pair,frames in hits.items():
        f,k,m=max(frames,key=lambda v:v[1])
        print('CONTACT',pair,len(frames),frames[0][0],frames[-1][0],'peak',k,'at',f,m.round(2),flush=True)
    path=ROOT/'qa'/'contact'/f'cuff-{n}-{tag}-{step}.csv'
    np.savetxt(path,rows,fmt='%.6f',delimiter=',',header='frame,'+','.join('-'.join(q) for q in pairs)+',R_wrist,R_floor,L_wrist,L_floor')
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,tag,step=arg.split(':')
        inspect(int(n),tag,int(step))
