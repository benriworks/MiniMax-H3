"""C09. Samples from evaluated meshes, strap anchors and knee after file round trip."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cloth_probe import *
from functools import lru_cache

def examine(tag,step=1):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'09.blend'),load_ui=False,use_scripts=False)
    scene=bpy.context.scene;S=scene.objects
    actor=S['Motion • nagi'];pack=S['Pack • canopy']
    wheels=[o for o in S if o.name.startswith('Condenser') and o.type=='EMPTY' and o.location.y<1.5]
    walls=[o for w in wheels for o in w.children if o.type=='MESH' and o.name.startswith(('AC','Heat exchanger','Condenser grille','Mount','Wiring','Fan guard','Cover','Faceplate'))]
    case=[o for o in pack.children if o.type=='MESH']
    cloth=[S[n] for n in ['Sleeve • L','Sleeve • R','Sweatshirt','Cargo trousers • R','Cargo trousers • L','Neck']]
    lids=[o for o in S['Face • nagi'].children if o.type=='MESH' and len(o.data.vertices)>432]
    lids=sorted(lids,key=lambda x:len(x.data.vertices))[:4]
    print('HEAD',[(o.name,len(o.data.vertices)) for o in lids])
    shoes=[[o for o in S[n+' • instep'].children if o.type=='MESH'] for n in ['R','L']]
    hands=[[o for o in S[n+' • wrist'].children_recursive if o.type=='MESH'] for n in ['R','L']]
    straps=[S[n] for n in ['Shoulder webbing • R','Shoulder webbing • L','Chest strap • R','Chest strap • L']]
    dg=bpy.context.evaluated_depsgraph_get()
    rowlist=[];overlaps={}
    ident=Matrix.Identity(4)
    ref=jget(SOURCE/'sling.json')
    for f in range(1,121,step):
        scene.frame_set(f)
        @lru_cache(None)
        def pts(obj):return samples(obj,dg,ident)
        @lru_cache(None)
        def bounds(o):
            g=o.evaluated_get(dg);m=np.asarray(g.matrix_world)
            p=np.asarray(g.bound_box)@m[:3,:3].T+m[:3,3]
            return p.min(axis=0),p.max(axis=0)
        @lru_cache(None)
        def tree(o):return colliders(o,dg)
        def intersect(item,items,label):
            a,b=bounds(item)
            for other in items:
                l,h=bounds(other)
                if min(h-a)<0 or min(b-l)<0:continue
                if not tree(item).overlap(tree(other)):continue
                key=label+' '+other.name.split('.')[0]
                if label=='case':key+=' '+item.name.split('.')[0]
                overlaps.setdefault(key,set()).add(f)
        for obj in cloth+lids+hands[0]+hands[1]+[o for o in case if o.name.startswith(('Canopy','Cover','Reserve'))]:
            intersect(obj,walls,'AC '+obj.name)
        hull=next(o for o in case if o.name.startswith('Canopy'))
        for obj in [hull]+[o for o in case if o.name.startswith(('Cover','Reinforced back','Reserve'))]:
            intersect(obj,cloth+lids+hands[0]+hands[1],'case')
        for o in straps+cloth[:2]+hands[0]+hands[1]:intersect(o,lids,o.name)
        for o in straps[:2]:intersect(o,cloth[:3],o.name)
        for o in cloth[:2]:intersect(o,cloth[3:5],o.name)
        btn=S['Sternum clip • socket'];plug=S['Sternum clip • tongue']
        sep=(plug.matrix_world.translation-btn.matrix_world.translation).length*1000
        report=[f,*(min(pts(o)[:,2].min() for o in parts) for parts in shoes),pts(cloth[3])[:,2].min(),
               min(pts(o)[:,2].min() for o in case),sep]
        for j,strip in enumerate(straps[:2]):
            hold=np.asarray(ref['frames'][f-1]['arms'][j]['hold'])*1000
            report.append(np.linalg.norm(pts(strip)-hold,axis=1).min())
        rowlist.append(report)
    d=ROOT/'qa'/'parapet'/('sling-'+tag)
    a=np.array(rowlist)
    np.savetxt(d.with_suffix('.csv'),a,delimiter=',',fmt='%.4f',header='frame,soleR,soleL,knee,pack,latch,webbingR,webbingL')
    print('Soles, knee, case, latch separation and distance from palm to ribbon/mm')
    for x in (a.min(0),a.max(0),a.argmin(0)*step+1,a.argmax(0)*step+1):print(x.round(2))
    print('Loop contact',a[:42//step,6:].max(0).round(1))
    for k,v in overlaps.items():print(k,min(v),max(v),len(v))
    jput(d.with_suffix('.json'),{k:sorted(v) for k,v in overlaps.items()})

if __name__=='__main__':examine(sys.argv[-2],int(sys.argv[-1]))
