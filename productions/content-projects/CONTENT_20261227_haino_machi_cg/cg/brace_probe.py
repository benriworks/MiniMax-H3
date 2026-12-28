"""Check the visible supporting hand, forearms, visor, face and knees against each other."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reverse_probe import *
from plant_masks import group as category
def check_one(n,tag,step=1):
    path=BUILD/tag/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();o=s.objects
    root=o['Motion • nagi'];pr=o['Prop • rifle']
    prop=[v for v in pr.children if v.type=='MESH' and not v.name.startswith(('Volume','Amber','Flash','Incandescent'))]
    a={'tool':Part(prop),'face':Part([o['Performance • skin']]),
       'mask':Part([x for x in root.children_recursive if category(x)==9 and x not in prop]),
       'coat':Part([o['Sweatshirt']]),'hip':Part([o['Hip']])}
    for i,k in enumerate('RL'):
        a[k]=Part([o['Glove and fingertip • '+k]])
        a['leg'+k]=Part([o['Cargo trousers • '+k]])
        a['arm'+k]=Part([o['Fleece • folds '+str(i*2-1)]])
    pairs=[('tool',key) for key in a if key not in ('tool',)]
    pairs+= [(k,i) for k in ('R','L','armR','armL') for i in ('hip','legR','legL','face','mask')]
    pairs+= [('L','armR'),('armL','R'),('L','coat'),('R','coat'),('armR','armL')]
    rows=[];hits=defaultdict(list)
    for f in range(1,121,step):
        s.frame_set(f)
        for v in a.values():v.reset()
        row=[f]
        for k,h in pairs:
            r=overlap(a[k],a[h],dg)
            row.append(r[0] if r else 0)
            if r:hits[(k,h)].append((f,r))
        rows.append(row)
        if f in (1,25,55,73,97,120):print('TEST',n,f,sum(row[1:]),flush=True)
    folder=ROOT/'qa'/'contact'
    np.savetxt(folder/f'brace-{n}-{tag}-{step}.csv',np.asarray(rows),delimiter=',',fmt='%d',header='frame,'+','.join(x+'-'+y for x,y in pairs))
    print('COVER',tag,n,len(rows),len(pairs),len(hits),flush=True)
    for (k,h),l in hits.items():
        f,r=max(l,key=lambda x:x[1][0])
        print(k,h,len(l),'from',l[0][0],'to',l[-1][0],'max',f,r[0],'at',r[1].round(1),flush=True)
if __name__=='__main__':
    for item in sys.argv[sys.argv.index('--')+1:]:
        n,tag,step=item.split(':')
        check_one(int(n),tag,int(step))
