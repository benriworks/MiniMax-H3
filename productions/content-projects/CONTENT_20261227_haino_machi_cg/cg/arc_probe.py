"""Verify the exposed brass prop, blink and mask alignment in saved C32 files."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reverse_probe import *
def inspect(tag):
    path=BUILD/tag/'32.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();o=s.objects
    first=next(f for f in range(1,24) if not (s.frame_set(f) or o['Shell'].hide_render))
    obj=o['Spent casing']
    metal=Part(obj.children)
    pr=o['Prop • rifle']
    parts={'prop':Part([q for q in pr.children_recursive if not q.name.startswith(('Volume','Amber','Flash','Incandescent'))]),
           'sweater':Part([o['Sweatshirt']]),'mask':Part([o['Mould • twin valves']]),
           'hands':Part([o['Glove and fingertip • '+k] for k in 'RL']),
           'sleeve':Part([o[f'Fleece • folds {k}'] for k in [-1,1]]),
           'pants':Part([o['Cargo trousers • '+k] for k in 'RL']),
           'cuff':Part([q for q in o if q.name.startswith('Elastic • sleeve')
                   and not q.hide_render and q.type=='MESH'])}
    parts['foot']=Part([q for k in 'RL' for q in o[k+' • instep'].children_recursive])
    rows=[]
    for f in range(first,121):
        s.frame_set(f);metal.reset();metal.positions(dg)
        c=world_to_camera_view(s,s.camera,obj.matrix_world.translation)
        row=[f,1080*c.x,1920*(1.-c.y),metal.x[:,2].min()]
        for p in parts.values():
            p.reset()
            hit=overlap(metal,p,dg)
            row.append(hit[0] if hit else 0)
        rows.append(row)
    rows=np.asarray(rows)
    ref=np.load(CACHE/'cast/spark_32.npz')['track']
    ix,j,k=np.intersect1d(rows[:,0],ref[:,0],return_indices=True)
    err=np.linalg.norm(rows[j,1:3]-ref[k,1:3],axis=1)
    assert .0<=rows[:,3].min()<1.0
    print('SPARK',tag,'first',first,'visible',len(rows),'paired',len(ix),'median p95 max',np.percentile(err,[50,95,100]).round(2),'floor mm',round(rows[:,3].min(),4))
    both=err[ix>=9]
    print('SAME FRAME RANGE',len(both),np.percentile(both,[50,95,100]).round(2))
    for j,key in enumerate(parts):
        ids=rows[rows[:,4+j]>0,0].astype(int)
        if len(ids):print('HIT',key,len(ids),ids[:20])
    print('Pairs',len(parts),'overlaps',int((rows[:,4:]!=0).sum()))
    np.savetxt(ROOT/'qa/contact'/f'spark-32-{tag}.csv',rows,delimiter=',',fmt='%.5f',header='frame,x,y,zmm,'+','.join(parts))
    actual=np.load(CACHE/f'cast/eyelid_32_{tag}.npz')
    target=np.load(CACHE/'cast/lucas_32.npz')
    assert actual['scene']==sha(path)
    for subset in [[33,263,6],[33,263,133,362]]:
        d=actual['uv'][:,subset]-target['uv'][:,subset]
        print('HEAD',subset,'centroid',np.percentile(np.linalg.norm(d.mean(1),axis=1),[50,95,100]).round(2),
              'individual',np.percentile(np.linalg.norm(d,axis=2),[50,95,100]).round(2))
    print('BLINK',np.flatnonzero(actual['gap'].max((1,2))<1)+1)
if __name__=='__main__':
    for tag in sys.argv[sys.argv.index('--')+1:]:inspect(tag)
