"""C04, check the saved jacket against the trousers, pocket and each sleeve against itself."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from junction_probe import *
from mathutils.bvhtree import BVHTree

def check(tag,frames):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'04.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    sweater=s.objects['Raglan • fleece']
    pairs=[('right','legs'),('left','legs'),('right','pocket'),('left','pocket'),('body','legs'),
           ('pocket','legs'),('right','body'),('left','body'),('right','right'),('left','left')]
    tr={};rows=[];bounds=[];failed={}
    for f in frames:
        s.frame_set(f)
        U=sweater.matrix_world.inverted()
        m=sweater.evaluated_get(dg).data
        x=data(m,np.eye(4))
        coef={}
        if not tr:
            panels=np.empty(len(m.polygons),'i');m.attributes['Panel id'].data.foreach_get('value',panels)
            face=faces(m)
            index=np.empty(len(face),'i');m.loop_triangles.foreach_get('polygon_index',index)
            for j,key in enumerate(('body','right','left')):tr[key]=face[panels[index]==j]
        p={k:x for k in ('right','left','body')}
        for key,names in [('legs',['Cargo trousers • R','Cargo trousers • L']),('pocket',['Relay pocket'])]:
            pts=[];fs=[];i=0
            for name in names:
                ob=s.objects[name].evaluated_get(dg)
                a=data(ob.data,np.asarray(U@ob.matrix_world))
                pts.append(a)
                if key not in tr:fs.append(faces(ob.data)+i)
                i+=len(a)
            p[key]=np.concatenate(pts)
            if key not in tr:tr[key]=np.concatenate(fs)
        def bvh(k):
            if k not in coef:coef[k]=tree(p[k],tr[k])
            return coef[k]
        result=[]
        for a,b in pairs:
            hit=np.asarray(bvh(a).overlap(bvh(b)),int).reshape(-1,2)
            if len(hit) and (a==b or b=='body'):
                if a==b:hit=hit[hit[:,0]<hit[:,1]]
                aa,bb=tr[a][hit[:,0]],tr[b][hit[:,1]]
                hit=hit[~np.any(aa[:,:,None]==bb[:,None],axis=(1,2))]
            result.append(len(hit))
            if len(hit):
                c=p[a][tr[a][hit[:,0]]].mean(1)
                mn,mx=c.min(0)*1000,c.max(0)*1000
                bounds.append([f,pairs.index((a,b)),len(hit),*mn,*mx])
                old=failed.get((a,b))
                if not old or len(hit)>old[0]:failed[a,b]=(len(hit),f,np.rint(mn).astype(int).tolist(),np.rint(mx).astype(int).tolist())
        rows.append([f,*result])
        if len(frames)<=16 or f==1 or f%15==0:print('F',f,result,flush=True)
    rec=QC/'tailor'
    label=tag+f'-{len(rows)}'
    np.savetxt(rec/('motion-'+label+'.csv'),np.asarray(rows),fmt='%d',delimiter=',',header='f,'+','.join(a+'_'+b for a,b in pairs))
    np.savetxt(rec/('bbox-'+label+'.csv'),np.asarray(bounds),fmt='%.4f',delimiter=',',header='f,pair,n,x,y,z,X,Y,Z')
    print('Maximums',failed,flush=True)
if __name__=='__main__':
    tag,fs=sys.argv[sys.argv.index('--')+1:]
    check(tag,list(range(1,121)) if fs=='all' else list(map(int,fs.split(','))))
