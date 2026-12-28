"""Inspect both legs after the camera fit and make sure the floor is supporting the actor."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reverse_probe import *
def audit(n,tag,what):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n}.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();o=s.objects
    prop=o['Prop • rifle']
    items=[v for v in prop.children_recursive if v.type=='MESH' and not v.name.startswith(('Volume','Amber','Flash','Incandescent'))]
    slots={'prop':Part(items),'chest':Part([o['Sweatshirt']]),'hip':Part([o['Hip']])}
    for j,c in enumerate('LR'):
        slots[c]=Part([o['Cargo trousers • '+c]])
        slots['shoe'+c]=Part([x for x in o[c+' • instep'].children_recursive if x.type=='MESH'])
        slots['palm'+c]=Part([o['Glove and fingertip • '+c]])
        slots['sleeve'+c]=Part([o['Fleece • folds '+str(1-j*2)]])
    pairs=[('L','R'),('shoeL','shoeR'),('shoeL','R'),('shoeR','L')]
    for c in 'LR':
        pairs.extend([('shoe'+c,a) for a in ('prop','chest','hip','palmL','palmR','sleeveL','sleeveR')])
        pairs.extend([(c,a) for a in ('prop','palmL','palmR','sleeveL','sleeveR')])
        # Hip seams are joined in the bind pose. Report intersections
        # between the knee and the sweatshirt separately.
    hits=defaultdict(list);records=[]
    if what.isnumeric():index=list(range(1,121,int(what)))
    else:index=list(map(int,what.split(',')))
    rig=o['Rig • articulated cloth']
    for f in index:
        s.frame_set(f)
        for v in slots.values():v.reset()
        z0=[]
        for name in ('L','R','shoeL','shoeR'):
            z0.append(slots[name].positions(dg)[:,2].min())
        row=[f,*z0]
        for a,b in pairs:
            ha=overlap(slots[a],slots[b],dg)
            row.append(ha[0] if ha else 0)
            if ha:hits[(a,b)].append((f,*ha))
        for side in 'LR':
            thigh=rig.pose.bones['Thigh.'+side]
            shin=rig.pose.bones['Shin.'+side]
            pivot=rig.matrix_world@thigh.tail
            leg=slots[side]
            active=leg.x
            select=np.linalg.norm(active-np.array(pivot)*1000.,axis=1)<142.2
            tri0=leg.triangles
            leg.triangles=tri0[select[tri0].any(1)]
            ha=overlap(leg,slots['chest'],dg)
            if ha:hits[('knee'+side,'chest')].append((f,*ha))
            leg.triangles=tri0
            row.append(ha[0] if ha else 0)
        records.append(row)
        if f in (1,14,36,43,45,59,72,84,120):
            print('FLOOR',n,f,np.round(z0,2),sum(row[5:]),flush=True)
    print('LOWEST',n,np.min(records,0)[:5].round(4),'hits',len(hits),flush=True)
    for k,found in hits.items():
        a=max(found,key=lambda p:p[1])
        print('OVERLAP',n,*k,'frames',len(found),found[0][0],found[-1][0],'peak',*a[:2],a[2].round(2),flush=True)
    names=['f','zL','zR','shoeL','shoeR']+[a+'-'+b for a,b in pairs]+['kneeL-chest','kneeR-chest']
    path=ROOT/'qa'/'contact'/f'knees-{n}-{tag}-{what if what.isnumeric() else "sample"}.csv'
    np.savetxt(path,np.array(records),fmt='%.5f',delimiter=',',header=','.join(names))
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,tag,what=arg.split(':')
        audit(int(n),tag,what)
