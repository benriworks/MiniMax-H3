"""Turnover contact after reopening. All evaluated surfaces, metres in Blender.

Check rendered handset parts, left and right grips, sleeve fabric, mask outer
surface and upper sweater during handoff. Ignore intentional sewn interfaces.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trail_probe import *

def probe(tag,step=3):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'35.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();obs=s.objects
    phone=next(o for o in obs if o.name.startswith('Phone |'))
    mask=next(o for o in obs if o.name.startswith('Respirator'))
    body=obs['Fleece • gathered chest'].parent
    groups={'phone':Part(phone.children_recursive),'mask':Part(mask.children_recursive),
            'blouse':Part([obs['Fleece • gathered chest']]),'neck':Part([obs['Mastoid and throat']]),
            'edge':Part([o for o in obs if o.name.startswith('Worn hood • folded')])}
    for j,v in enumerate('RL'):
        groups[v]=Part([obs['Glove and fingertip • '+v]]+[o for o in obs if o.get('embroidered')==v])
        groups['arm'+v]=Part([obs['Sleeve • '+v]])
        groups['cuff'+v]=Part([obs['Cuff • tubular rib'+('.001' if j else '')]])
    pairs=[]
    for part in ['phone','R','L','armR','armL','cuffR','cuffL']:
        pairs.extend((part,target) for target in ['mask','edge','neck'])
    pairs.extend((p,'blouse') for p in ['phone','R','L','cuffL','cuffR'])
    pairs.extend((p,'phone') for p in ['R','L','armR','armL','cuffR','cuffL'])
    pairs.extend([('armR','armL'),('R','armL'),('L','armR'),('mask','edge'),('R','L')])
    print('PROBE',tag,'n',len(pairs),'parts',[(k,len(q.objects)) for k,q in groups.items()],flush=True)
    hit=defaultdict(list);contact=[]
    frames=sorted(set(range(1,121,int(step)))|{1,44,46,49,53,57,58,59,60,61,64,65,66,68,72,74,75,76,77,78,80,82,86,90,120})
    for frame in frames:
        s.frame_set(frame)
        for g in groups.values():g.reset()
        for p,t in pairs:
            result=groups[p].overlap(groups[t],dg)
            if not result:continue
            n,v=result
            k=p+'-'+t
            if not hit[k]:print('FIRST',frame,k,n,flush=True)
            hit[k].append(frame)
            xyz=body.matrix_world.inverted()@Vector(v*.001)
            contact.append((frame,p,t,n,*np.round(np.array(xyz)*1e3,3)))
    print('STATS',len(frames),{k:[min(f),max(f),len(f)] for k,f in hit.items()},flush=True)
    path=ROOT/'qa'/'contact'/f'transfer-35-{tag}-{step}.csv'
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf8') as stream:
        stream.write('frame,a,b,triangles,x_mm,y_mm,z_mm\n')
        for record in contact:stream.write(','.join(map(str,record))+'\n')
if __name__=='__main__':probe(*sys.argv[sys.argv.index('--')+1:])
