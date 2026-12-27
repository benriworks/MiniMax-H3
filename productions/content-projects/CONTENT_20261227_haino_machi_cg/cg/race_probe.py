"""C18. Reopen to verify contact and measure projection at the long-lens focus pull."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from cloth_probe import samples,colliders,hand_parts
from mathutils import Vector as V,Matrix
from bpy_extras.object_utils import world_to_camera_view
import bpy,numpy as np
def check(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'18.blend'),load_ui=False,use_scripts=False)
    sc=bpy.context.scene;cam=sc.camera;dg=bpy.context.evaluated_depsgraph_get()
    def uv(q):
        p=world_to_camera_view(sc,cam,q)
        return np.asarray([405.*p.x,720.*(1-p.y)])
    def one(seq,label):return next(o for o in seq if o.name.startswith(label))
    roots=[sc.objects['Motion • '+x] for x in ('sick','sick2','sick.001','sick2.001','runner')]
    body=one(roots[-1].children,'Chest')
    updated=bool(sc.get('actor_fit'))
    stem='Corneal axis • ' if updated else 'Gaze '
    eyes=[[one(k.children_recursive,stem+s) for s in 'RL'] for k in roots]
    soles=[[o for o in k.children_recursive if o.name.startswith(('White midsole','Tread'))] for k in roots]
    ref=np.asarray(jget(SOURCE/'stragglers.json')['marks'])
    a=np.loadtxt(ROOT/'qa/parapet/track-18.csv',delimiter=',')[:50]
    hands=[sum(hand_parts(one(roots[-1].children,s+' • wrist')),[]) for s in 'RL']
    jacket=[o for o in body.children if o.name.startswith(('Jacket tail','Notched lapel','Wind in the','Tunic','Hip'))]
    if updated:
        hands=[[one(roots[-1].children_recursive,'Glove and fingertip • '+s)] for s in 'RL']
        jacket=[o for o in body.children if not o.hide_render and o.type=='MESH' and
                o.name.startswith(('Jacket tail','Suit •','Strained shirtfront','Tunic','Hip','Tie •','Collar • point'))]
        face=one(body.children_recursive,'Performance • skin')
    arms=np.load(CACHE/'cast'/'elbows_18.npz')
    wrists=[one(roots[-1].children,label+' • wrist') for label in 'LR']
    W=[]
    I=Matrix.Identity(4)
    rows=[];hits=[];errors=[];h=[]
    for f in range(1,121):
        sc.frame_set(f)
        pts=np.asarray([[uv(o.matrix_world.translation if updated else o.matrix_world@V((0,-.0178,0))) for o in k] for k in eyes])
        err=np.linalg.norm(pts[:4].mean(axis=1)-ref[:,f-1,:2],axis=1);errors.append(err)
        if f<=50:
            target=a[f-1,1:5].reshape(2,2)
            h.append([f,np.linalg.norm(pts[-1].mean(axis=0)-target.mean(axis=0)),np.linalg.norm(pts[-1]-target,axis=1).mean(),
                np.linalg.norm(pts[-1,1]-pts[-1,0])/np.linalg.norm(target[1]-target[0])])
        W.append([uv(o.matrix_world.translation) for o in wrists])
        ground=np.asarray([np.min([samples(p,dg,I)[:,2].min() for p in k]) for k in soles])
        position=np.array([o.matrix_world.translation[:] for o in roots])
        d=np.linalg.norm(position[:,None,:]-position[None,:,:],axis=-1)+np.eye(5)*10
        if f<=67:
            shields=[colliders(o,dg) for o in jacket]
            if updated and f<=53:
                t=colliders(face,dg)
                for part,q in zip(jacket,shields):
                    if t.overlap(q):hits.append((f,2,face.name,part.name))
            for j,k in enumerate(hands):
                for o in k:
                    t=colliders(o,dg)
                    for part,q in zip(jacket,shields):
                        if t.overlap(q):hits.append((f,j,o.name,part.name))
        rows.append([f,*err,*ground,d.min(),cam.data.dof.focus_distance,cam.data.dof.aperture_fstop,*pts.reshape(-1)])
    p=ROOT/'qa'/'parapet';rows=np.asarray(rows);a=np.asarray(h)
    np.savetxt(p/f'running-{tag}.csv',rows,delimiter=',',fmt='%.7g')
    W=np.array(W)
    delta=np.linalg.norm(W-arms['target'],axis=2)
    jput(p/f'contact-{tag}.json',dict(hands=hits,eyes=h,wrists=W.tolist()))
    for side in range(2):
        k=arms['used'][:,side]
        d0=np.linalg.norm(arms['stage'][:,side]-arms['target'][:,side],axis=1)[k]
        print('Wrist','LR'[side],k.sum(),'mean projected error',np.mean(d0).round(3),'->',np.mean(delta[k,side]).round(3),'p95/max',np.percentile(delta[k,side],[95,100]).round(3))
    print('Motion blur',sc.render.use_motion_blur,sc.render.motion_blur_shutter,'focus',np.round(rows[[0,10,20,32,48,60,90,119],11],3))
    print('Runner 50 eye-midpoint mean p95 max (px at 405)',a[:,1].mean().round(3),np.percentile(a[:,1],[95,100]).round(3),
           'mean for both pupils',a[:,2].mean().round(3),'ratio percentiles',np.percentile(a[:,3],[0,5,50,95,100]).round(3))
    print('Others eye centre mean and max',np.mean(errors,axis=0).round(3),np.max(errors,axis=0).round(3))
    print('Foot clearance mm',rows[:,5:10].min(axis=0).round(3),rows[:,5:10].max(axis=0).round(3),'distance',rows[:,10].min().round(3))
    if updated:print('First contact pairs',hits[:8],flush=True)
    print('Hand or face contacts',len(hits),'frames',sorted({h[0] for h in hits}),'piece',sorted({h[3] for h in hits}))
if __name__=='__main__':check(sys.argv[-1])
