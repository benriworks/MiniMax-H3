"""Measure the near sleeve at six fixed heights against the C24 camera.

The garment has separate tags for the two arms and the torso. Project the
actual subdivided triangles to exclude bright folds and the distant plant.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from junction_probe import *
OUT=CACHE/'cast'/'drape24'
Y=np.array([743,782,851,943,1043,1130])
def project(m,p):
    q=p@m[:3,:3].T+m[:3,3]
    return (q[...,:2]/(p@m[3,:3]+m[3,3])[...,None])*[540,-960]+[540,960]

def limits(uv,edges):
    a=uv[edges[:,0]]
    d=uv[edges[:,1]]-a
    out=[]
    for y in Y:
        chosen=(a[:,1]<y)!=(a[:,1]+d[:,1]<y)
        p=a[chosen];v=d[chosen]
        xx=p[:,0]+(y-p[:,1])*v[:,0]/v[:,1]
        if not len(xx):print('Outside',y,uv.min(0),uv.max(0),flush=True)
        out.append([min(xx),max(xx)] if len(xx) else [np.nan,np.nan])
    return out

def read(tag):
    src=BUILD/tag/'24.blend'
    target=OUT/(tag+'.npz')
    OUT.mkdir(exist_ok=True,parents=True)
    if target.exists():
        assert np.load(target)['scene']==sha(src)
        return
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    arm=s.objects['Fleece • folds 1'] if tag=='sideI' else s.objects['Raglan • fleece']
    assert not arm.hide_render
    if arm.modifiers[-1].type=='SUBSURF':
        arm.modifiers[-1].levels=arm.modifiers[-1].render_levels
    dg=bpy.context.evaluated_depsgraph_get()
    rows=[];cameras=[]
    for f in range(1,121):
        s.frame_set(f)
        cam=s.camera.evaluated_get(dg)
        obj=arm.evaluated_get(dg)
        m=obj.data
        if f==1:
            t=faces(m)
            if tag!='sideI':
                a=np.zeros(len(t),np.int32)
                m.loop_triangles.foreach_get('polygon_index',a)
                panel=np.zeros(len(m.polygons),np.int32)
                m.attributes['Panel id'].data.foreach_get('value',panel)
                t=t[panel[a]==2]
            e=np.concatenate((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]))
            select,flat=np.unique(e,return_inverse=True)
            edges=np.unique(np.sort(flat.reshape(-1,2),axis=1),axis=0)
            print('Drape',tag,'triangles',len(t),'edges',len(edges),flush=True)
        co=data(m,np.eye(4))[select]
        P=cam.calc_matrix_camera(dg,x=1080,y=1920)@cam.matrix_world.normalized().inverted()@obj.matrix_world
        cameras.append(np.asarray(P))
        uv=project(cameras[-1],co)
        if f==1:
            from mathutils import Vector
            q=world_to_camera_view(s,cam,obj.matrix_world@Vector(co[0]))
            assert np.linalg.norm(uv[0]-[q.x*1080,1920-q.y*1920])<.01
        row=limits(uv,edges)
        rows.append(row)
        if f in (1,33,75,108,120):print(f,np.round(np.array(row)[:,0],1),flush=True)
    assert np.isfinite(np.array(rows)[:,3:]).all()
    np.savez_compressed(target,edge=np.array(rows),camera=np.array(cameras),y=Y,scene=sha(src))
if __name__=='__main__':
    for tag in sys.argv[sys.argv.index('--')+1:]:read(tag)
