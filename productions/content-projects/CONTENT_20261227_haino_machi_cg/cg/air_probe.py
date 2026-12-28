"""Inspect both hands, release and steering lines after loading the baked take."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reverse_probe import *

def check(n,tag,step):
    p=BUILD/tag/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();o=s.objects
    groups={};hand='RL'
    for j,c in enumerate(hand):
        groups[c]=Part([o['Glove and fingertip • '+c]])
        groups['arm'+c]=Part([o['Fleece • folds '+str(2*j-1)]])
        groups['leg'+c]=Part([o['Cargo trousers • '+c]])
    groups['chest']=Part([o['Sweatshirt']])
    groups['hip']=Part([o['Hip']])
    groups['pack']=Part([o['Canopy • padded case']])
    pairs=[(c,v,1,120) for c in hand for v in ('chest','hip','pack','legR','legL','arm'+('L' if c=='R' else 'R'))]
    pairs+= [('R','L',1,120)]+[('arm'+c,v,1,120) for c in hand for v in ('leg'+c,'hip','pack')]
    if n==10 and o.get('Bridge • upper yoke') is not None:
        groups['yoke']=Part([o['Bridge • upper yoke'],o['Lumbar pads']])
        pairs+=[(a,'yoke',1,120) for a in ('R','L','armR','armL')]
        pairs+=[(a,'leg'+v,1,120) for a,v in [('armR','L'),('armL','R')]]
    measured=[]
    if n==12:
        groups['release']=Part([o['Release • finger bar']])
        groups['tape']=Part([o['Release • webbing'],o['Ripcord • keeper']])
        groups['cord']=Part([o['Release lanyard']])
        groups['lift']=Part([q for q in o if q.name.startswith('Riser')])
        for j,c in enumerate(hand):
            groups['hook'+c]=Part([o['Steering • '+c]])
            groups['wire'+c]=Part([o['Brake thread'+('' if j==0 else '.001')]])
            pairs+=[(c,d,1,48) for d in ('release','tape','cord')]
            pairs+=[(c,'hook'+c,67,120),(c,'wire'+c,69,120),(c,'lift',50,120),('arm'+c,'lift',50,120)]
            measured.append((c,'hook'+c,80,120))
        measured+=[('R','release',1,43),('R','tape',1,43)]
    rows=[];worst=defaultdict(list);dist=defaultdict(list)
    for f in range(1,s.frame_end+1,step):
        s.frame_set(f)
        row=[f]
        for part in groups.values():part.reset()
        for a,b,lo,hi in pairs:
            active=lo<=f<=hi
            hit=overlap(groups[a],groups[b],dg) if active else None
            row.append(hit[0] if hit else (0 if active else -1))
            if hit:
                worst[a,b].append((f,hit[0]))
                if len(worst[a,b])==1:print(n,f,a,b,hit[0],np.round(hit[1],2),flush=True)
        for a,b,lo,hi in measured:
            value=-1
            if lo<=f<=hi:
                palm=groups[a];clasp=groups[b]
                v=palm.positions(dg)
                clasp.positions(dg)
                t=clasp.tree(dg)
                sel=(np.maximum(v-clasp.box[1],clasp.box[0]-v)<10).all(axis=1)
                value=min((t.find_nearest(pt)[-1] for pt in v[sel]),default=10.)
                dist[a,b].append(value)
            row.append(value)
        rows.append(row)
    np.savetxt(ROOT/'qa/contact'/f'air-{n}-{tag}-{step}.csv',rows,fmt='%.4f',delimiter=',',
      header='f,'+','.join(a+'-'+b for a,b,lo,hi in pairs)+','+','.join('distance-'+a+'-'+b for a,b,lo,hi in measured))
    print('AIR',tag,n,len(rows),'frames',len(pairs),'pairs',flush=True)
    for (a,b),found in worst.items():print('overlap',a,b,len(found),found[0],found[-1],max(found,key=lambda p:p[1]),flush=True)
    for (a,b),values in dist.items():print('gap',a,b,len(values),np.round(np.percentile(values,[0,50,100]),3),flush=True)
if __name__=='__main__':
    for item in sys.argv[sys.argv.index('--')+1:]:
        n,tag,step=item.split(':')
        check(int(n),tag,int(step))
