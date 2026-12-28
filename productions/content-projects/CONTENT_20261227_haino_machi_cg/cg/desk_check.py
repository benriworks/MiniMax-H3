"""Inspect the cuffs and hand geometry over the presenter’s curved desk."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from cloth_probe import hand_parts,colliders
from switch_probe import samples
from mathutils import Matrix,Vector as V
from bpy_extras.object_utils import world_to_camera_view as projection
import bpy,numpy as np
def main(tag,step):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'19.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();cam=s.camera
    if s.objects.get('Glove and fingertip • R'):
        raise ValueError('This is the rebuilt cast. Use desk_probe.py and hand_probe.py on the performance meshes.')
    def uv(q):
        p=projection(s,cam,q)
        return np.array([p.x*405,(1.-p.y)*720])
    def cursor(o):return uv(o.matrix_world.translation)
    wrists=[s.objects[h+' • wrist'] for h in 'RL']
    hands=[sum(hand_parts(h),[]) for h in wrists]
    table=[o for o in s.objects if o.name.startswith(('Desk | ribbon.013','Breaking news | printed copy','Pen','Notes','Lines')) and o.type=='MESH']
    sleeves=[s.objects['Sleeve • '+h] for h in 'RL']
    target=np.loadtxt(ROOT/'qa/parapet/track-19.csv',delimiter=',')[:,1:5].reshape(-1,2,2)
    refs=jget(ROOT/'qa/parapet/track-19.json')
    pts=np.array([r['points'] for r in refs])
    aperture=np.linalg.norm(pts[:,13,:2]-pts[:,14,:2],axis=1)
    rig=s.objects['Expression | anchor']
    eyes=[s.objects['Pupil '+side] for side in 'RL']
    I=Matrix.Identity(4)
    tbl=[colliders(o,dg) for o in table]
    handsD=[]
    for h in hands:
        a=[]
        for part in h:
            obj=part.evaluated_get(dg)
            obj.data.calc_loop_triangles()
            tri=np.empty(len(obj.data.loop_triangles)*3,dtype='i')
            obj.data.loop_triangles.foreach_get('vertices',tri)
            a.append([samples(part,dg,I),tri.reshape(-1,3)])
        handsD.append(a)
    if step>1:
        print('Table',[o.name for o in table if o.name.startswith('Desk')])
        data={}
        for h,a in enumerate(handsD):
            num=0;faces=[];v=[]
            for p,ids in a:
                faces.append(ids+num);num+=len(p);v.append(p)
            data[f'v{h}']=np.concatenate(v);data[f'f{h}']=np.concatenate(faces)
            data[f'm{h}']=np.asarray(wrists[h].matrix_world)
        np.savez_compressed(ROOT/'qa/parapet'/('desk-'+tag+'.npz'),**data)
    results=[]
    for f in sorted(set([1,*range(1,121,step),120])):
        s.frame_set(f)
        a,b=[[colliders(q,dg) for q in w] for w in hands]
        meet=[(i,j) for i,u in enumerate(a) for j,v in enumerate(b) if u.overlap(v)]
        h0=np.concatenate([samples(q,dg,I) for q in hands[0]])
        h1=np.concatenate([samples(q,dg,I) for q in hands[1]])
        def gap(pos,groups):
            return min(min(u.find_nearest(V(p))[3] for u in groups) for p in pos[::5])
        near=gap(h0,b) if f==1 else near
        sleeveslow=[]
        strikes=[]
        for i,q in enumerate(sleeves):
            k=samples(q,dg,I);k=k[k[:,1]<-147]
            sleeveslow.append(k[:,2].min())
            cv=colliders(q,dg)
            for item,tr in zip(table,tbl):
                if cv.overlap(tr):strikes.append((q.name,item.name))
        for group,hand in zip([a,b],hands):
            for i,part in enumerate(group):
                for q,t in zip(table,tbl):
                    if part.overlap(t):strikes.append((hand[i].name,q.name))
        error=np.linalg.norm(np.stack([cursor(k) for k in eyes])-target[f-1],axis=1)
        blocks=rig.data.shape_keys.key_blocks
        def p(i):
            co=blocks[0].data[i].co
            return uv(rig.matrix_world@(co+sum(((k.data[i].co-co)*k.value for k in list(blocks)[1:]),V())))
        lip=np.linalg.norm(p(13)-p(14))
        results.append([f,*error,lip,aperture[f-1],*sleeveslow,h0[:,2].min(),h1[:,2].min(),len(meet),len(strikes),near])
        if f in (1,120) or (step>1 and f>95):
            print(f,'sleeves,hand Z',np.round(results[-1][5:9],2),'pairs',meet[:5],'desk',strikes[:6])
            if f==1:
                for q in sleeves:
                    k=samples(q,dg,I);k=k[k[:,1]<-147];print('cuff',k[np.argmin(k[:,2])].round(2))
    x=np.array(results)
    print('pupils px mean/max',np.round([np.mean(x[:,1:3]),np.max(x[:,1:3])],3),
          'lip gap MAE/corr',np.round([np.mean(abs(x[:,3]-x[:,4])),np.corrcoef(*x[:,3:5].T)[0,1]],4))
    print('minimum Z by group',x[:,5:9].min(axis=0).round(3),'lift',np.round(x[-1,7:9]-x[0,7:9],3))
    print('hand-table,hand-hand frames',np.sum(x[:,[10,9]]>0,axis=0),'sampled distance',round(near,3))
    np.savetxt(ROOT/'qa/parapet'/f'anchor-{tag}-{step}.csv',x,delimiter=',',fmt='%.7g')
if __name__=='__main__':main(sys.argv[-2],int(sys.argv[-1]))
