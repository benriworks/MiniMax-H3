"""Check evaluated triangles for overlap between non-adjacent sleeve and torso panels."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from junction_probe import data,faces,tree,bpy,np,BUILD,QC


def scan(tag,step,low=1,high=120,n=4):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n:02}.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    jacket=s.objects['Raglan • fleece']
    dg=bpy.context.evaluated_depsgraph_get()
    tr=None;rows=[]
    pairs=[(1,0),(2,0),(1,2)]
    for f in range(low,high+1,step):
        s.frame_set(f)
        m=jacket.evaluated_get(dg).data
        v=data(m,np.eye(4))
        if tr is None:
            tri=faces(m)
            poly=np.empty(len(m.loop_triangles),np.int32)
            m.loop_triangles.foreach_get('polygon_index',poly)
            codes=np.empty(len(m.polygons),np.int32)
            m.attributes['Panel id'].data.foreach_get('value',codes)
            tr=[tri[codes[poly]==x] for x in range(3)]
            assert all(len(t)>0 for t in tr)
        b=[tree(v,t) for t in tr]
        counts=[];centres=[]
        for x,y in pairs:
            hits=np.asarray(b[x].overlap(b[y]),int).reshape(-1,2)
            a=tr[x][hits[:,0]]
            c=tr[y][hits[:,1]]
            sel=~np.any(a[:,:,None]==c[:,None],axis=(1,2))
            counts.append(sel.sum())
            centres.extend(v[a[sel]].mean((0,1))*1000 if sel.any() else [0.]*3)
        if any(counts) or low==f or f%30==0:print('Drape',f,counts,np.round(centres,2).tolist(),flush=True)
        rows.append([f,*counts,*centres])
    result=np.array(rows)
    save=QC/'tailor'
    save.mkdir(parents=True,exist_ok=True)
    np.savetxt(save/f'{tag}-{step}-{low}-{high}.csv',result,delimiter=',',fmt='%.4f',
               header='frame,R_body,L_body,R_L,RX,RY,RZ,LX,LY,LZ,AX,AY,AZ')
    print('Evaluated',len(result),'max',result[:,1:4].max(axis=0),'frames with overlaps',
          (result[:,1:4]>0).sum(0),flush=True)
if __name__=='__main__':
    tag,*args=sys.argv[sys.argv.index('--')+1:]
    scan(tag,*map(int,args))
