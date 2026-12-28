"""Reread the fitted binding, posed legs and gloves. Test the rendered surfaces."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hand_probe import *
from switch_probe import samples
def probe(tag,step,low=1,hi=120):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'04.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    obs=np.load(DATA/'pull_04.npz')['obs']
    names=['Glove and fingertip • R','Glove and fingertip • L','Hood • fitted','Hood • turned edge',
       'Performance • skin','Cargo trousers • R','Cargo trousers • L','Fleece • folds -1','Fleece • folds 1',
       'Sweatshirt','Crossed hood • fleece','Pocket facing']
    if 'Relay pocket' in s.objects:
        names[9]='Pullover • shaped back'
        names[11]='Relay pocket'
    fused='Raglan • fleece' in s.objects
    if fused:
        for j in (7,8,9):names[j]='Raglan • fleece'
    facing='Hood • facing under throat' in s.objects
    if facing:names.append('Hood • facing under throat')
    parts=[s.objects[n] for n in names]
    pairs=[(0,2),(0,3),(0,4),(2,4),(3,4),(0,5),(1,6),(0,9),(1,9),(0,10),(7,2),(7,3),(7,4),(0,11),(1,11)]
    if fused:pairs.extend([(8,2),(8,3),(8,4)])
    if facing:pairs.extend([(0,12),(1,12)])
    contacts=[(0,3),(0,2),(0,5),(1,6)]
    u=s.objects['R • wrist'];v=s.objects['Motion • nagi'];rig=next(o for o in v.children if o.type=='ARMATURE')
    panel_idx={};poly={};result=[];errors={};peaks={}
    from bpy_extras.object_utils import world_to_camera_view
    def uv(x):
        pt=world_to_camera_view(s,s.camera,Vector(x))
        return np.array([pt.x*405,(1-pt.y)*720])
    from mathutils import Vector
    for f in range(low,hi+1,step):
        s.frame_set(f);coords={};trees={};bounds={}
        def points(i):
            if i not in coords:
                if fused and i in (7,8):p=points(9)
                else:p=samples(parts[i],dg,Matrix.Identity(4))
                coords[i]=p
                portion=p[panel_idx[i]] if i in panel_idx else p
                bounds[i]=portion.min(0),portion.max(0)
            return coords[i]
        def tree(i):
            if i not in trees:
                p=points(i)
                if i not in poly:
                    data=parts[i].evaluated_get(dg).data
                    data.calc_loop_triangles()
                    ix=np.empty(3*len(data.loop_triangles),np.int32)
                    data.loop_triangles.foreach_get('vertices',ix)
                    poly[i]=ix.reshape(-1,3)
                    if fused and i in (7,8,9):
                        panel=data.attributes['Panel id']
                        codes=np.empty(len(panel.data),np.int32)
                        face_idx=np.empty(len(data.loop_triangles),np.int32)
                        panel.data.foreach_get('value',codes)
                        data.loop_triangles.foreach_get('polygon_index',face_idx)
                        poly[i]=poly[i][codes[face_idx]=={7:1,8:2,9:0}[i]]
                        assert len(poly[i])>0
                        panel_idx[i]=np.unique(poly[i].ravel())
                trees[i]=BVHTree.FromPolygons(p,poly[i],all_triangles=True)
            return trees[i]
        flags=[];gaps=[]
        for i,j in pairs:
            if not fused and ((f<40 and (j in (2,3,4) and i!=2 and i!=3)) or (f>58 and j in (5,6))):
                flags.append(0);continue
            p=points(i);q=points(j)
            x,y=bounds[i];a,b=bounds[j]
            if np.any(x>b) or np.any(y<a):flags.append(0);continue
            hit=tree(i).overlap(tree(j));flags.append(len(hit))
            if len(hit):
                errors.setdefault((i,j),[]).append(f)
                if (i,j) not in peaks or peaks[i,j][0]<len(hit):
                    v0=p[poly[i][[k for k,l in hit],0]]
                    peaks[i,j]=len(hit),f,v0.mean(0).round(1).tolist()
        for i,j in contacts:
            if (j in (2,3) and f<46) or (j in (5,6) and f>54):
                gaps.append(999.);continue
            p=points(i)
            t=tree(j)
            sel=np.arange(0,len(p),37)
            def near(k):
                d=t.find_nearest(p[k],80.)
                return d[-1] if d and d[-1] is not None else 99.
            g=np.array([near(k) for k in sel])
            gap=g.min()
            if gap<8.:
                ij=sel[np.argsort(g)[:8]]
                idx=np.unique(np.clip(ij[:,None]+np.arange(-36,37),0,len(p)-1))
                gap=min(map(near,idx))
            gaps.append(gap)
        wrist=uv(u.matrix_world.translation)
        elbow=uv(rig.matrix_world@rig.pose.bones['Upper arm.R'].tail)
        result.append([f,*flags,*gaps,*wrist,*elbow,norm(wrist-obs[f-1,0]),norm(elbow-obs[f-1,2])])
        if f%20==0 or f==low:print('FRAME',f,flags,np.round(gaps,2),flush=True)
    print('Label',names,flush=True)
    for k,v in errors.items():
        print(k,'occur',len(v),v[0],v[-1],peaks[k],flush=True)
    a=np.array(result)
    np.savetxt(ROOT/'qa'/'contact'/f'hood-{tag}-{step}-{low}.csv',a,fmt='%.4f',delimiter=',',
              header='f,'+','.join('cross%d-%d'%q for q in pairs)+','+','.join('mm%d-%d'%q for q in contacts)+
                    ',wristX,wristY,elbowX,elbowY,errW,errE')
    mask=(a[:,0]>=51)&(a[:,0]<=76)
    if mask.any():
        print('hood clearance',np.round(np.minimum(a[mask,-10],a[mask,-9]),2),flush=True)
    mask=(a[:,0]>=44)&(a[:,0]<=101)
    if mask.any():print('wrist elbow err',np.round(a[mask,-2:].mean(0),2))
if __name__=='__main__':
    tag,*args=sys.argv[sys.argv.index('--')+1:]
    probe(tag,*map(int,args))
