"""C24. Check fitted sleeve seams, finger pads and garment intersections after subdivision."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from junction_probe import *

def scan(tag,step,mode='all'):
    src=BUILD/tag/'24.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    sewn='Raglan • fleece' in s.objects
    cuffs={o.parent.name[0]:o for o in s.objects if o.name.startswith('Long cuff • folded')}
    assert set(cuffs)=={'L','R'}
    dg=bpy.context.evaluated_depsgraph_get()
    pairs=[]
    for side in ('L','R'):
        pairs.append((side+'hand',side+'cuff'))
    if sewn and mode!='wrist':
        pairs.extend([('Lhand','body'),('Lhand','L'),('Rhand','body'),('Rhand','R'),
                      ('Lcuff','body'),('Rcuff','body'),('L','R'),('L','body'),('R','body'),
                      ('L','L'),('R','R'),('L','legs'),('R','legs'),('body','legs'),
                      ('L','pocket'),('R','pocket'),('body','body'),('Lhand','legs'),('Rhand','legs')])
    selected=sorted(set(range(1,121,step))|{120})
    tri={};rows=[];boxes={}
    verbose=step>1
    for f in selected:
        s.frame_set(f)
        pts={};accel={}
        base=s.objects['Chest • pitch, roll, twist'].matrix_world.inverted()
        def part(key,obs):
            vs=[];fs=[];offset=0
            for o in obs:
                assert o and o.type=='MESH' and not o.hide_render
                ev=o.evaluated_get(dg)
                a=data(ev.data,np.array(base@ev.matrix_world))*1000.
                if key not in tri:fs.append(faces(ev.data)+offset)
                vs.append(a);offset+=len(a)
            pts[key]=np.vstack(vs)
            if key not in tri:tri[key]=np.vstack(fs)
        for k,o in cuffs.items():
            part(k+'hand',[s.objects['Glove and fingertip • '+k]])
            part(k+'cuff',[o])
        if sewn and mode!='wrist':
            m=s.objects['Raglan • fleece'].evaluated_get(dg).data
            verts=data(m,np.eye(4))*1000.
            if 'body' not in tri:
                t=faces(m)
                index=np.empty(len(t),'i')
                m.loop_triangles.foreach_get('polygon_index',index)
                panels=np.empty(len(m.polygons),'i')
                m.attributes['Panel id'].data.foreach_get('value',panels)
                for i,key in enumerate(('body','R','L')):
                    tri[key]=t[panels[index]==i]
                    assert len(tri[key])
            for k in ('body','R','L'):pts[k]=verts
            part('legs',[s.objects['Cargo trousers • '+k] for k in 'LR'])
            part('pocket',[s.objects['Kangaroo pocket']])
        def get(k):
            if k not in accel:accel[k]=tree(pts[k],tri[k])
            return accel[k]
        row=[f];note=[]
        for a,b in pairs:
            hit=np.asarray(get(a).overlap(get(b)),int).reshape(-1,2)
            if a==b:hit=hit[hit[:,0]<hit[:,1]]
            kind=a+'_'+b
            if len(hit) and pts[a] is pts[b]:
                v,w=tri[a][hit[:,0]],tri[b][hit[:,1]]
                hit=hit[~np.any(v[:,:,None]==w[:,None,:],axis=(1,2))]
            row.append(len(hit))
            if len(hit):
                data0=pts[a][tri[a][hit[:,0]]].mean(axis=1)
                if b.endswith('cuff'):
                    T=np.asarray(cuffs[b[0]].parent.matrix_world.inverted()@base.inverted())
                    data0=data0@T[:3,:3].T+1000*T[:3,3]
                bounds=np.r_[data0.min(0),data0.max(0)]
                boxes.setdefault(kind,[]).append(bounds)
                note.append((kind,len(hit)))
        if verbose or f in (1,40,80,120):print('Drape',f,note,flush=True)
        rows.append(row)
    matrix=np.array(rows)
    result={}
    for h,(k,l) in enumerate(pairs,1):
        key=k+'_'+l
        record=result[key]=dict(hits=int((matrix[:,h]>0).sum()),max=int(matrix[:,h].max()))
        if record['max']:
            box=np.stack(boxes[key])
            record['range']=np.r_[box[:,:3].min(0),box[:,3:].max(0)].round(2).tolist()
            print('OVERLAP',key,record,flush=True)
    d=QC/'tailor'
    name='horizon-'+tag+'-'+mode+'-'+str(step)
    d.mkdir(exist_ok=True,parents=True)
    jput(d/(name+'.json'),dict(scene=sha(src),tag=tag,frames=selected,tests=result))
    np.savetxt(d/(name+'.csv'),matrix,fmt='%i',delimiter=',',header='frame,'+','.join(result))
    print('DONE',tag,len(pairs),len(rows),'nonzero',len(boxes),flush=True)
if __name__=='__main__':
    name,stride,*opt=sys.argv[sys.argv.index('--')+1:]
    scan(name,int(stride),*opt)
