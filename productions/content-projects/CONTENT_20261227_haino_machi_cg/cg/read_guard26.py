"""C26. Project the closed eye, auricle, rivet and clasp of the fallen sentry."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from read_drape24 import project
from junction_probe import *
OUT=CACHE/'cast'/'sentry26'
def read(tag):
    src=BUILD/tag/'26.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    head=s.objects['Face • runner']
    mask=s.objects['Dislodged respirator']
    eye=s.objects['Expression | runner']
    ear=next(p for p in head.children if not p.hide_render and p.name.startswith(('Pinna.001','Pinna • modelled L')))
    stud=s.objects['Helmet stud.002']
    clip=next(p for p in head.children if not p.hide_render and p.name.startswith(('Clip.001','Buckle • slider')))
    def point(o):return np.asarray((head.matrix_world.inverted()@o.matrix_world).translation)
    v=data(eye.evaluated_get(dg).data,np.asarray(head.matrix_world.inverted()@eye.matrix_world))
    e=data(ear.evaluated_get(dg).data,np.asarray(head.matrix_world.inverted()@ear.matrix_world))
    p=np.array([v[[386,385,387,374,380,373]].mean(0),e.mean(0),point(stud),point(clip)])
    head0=np.array(head.matrix_world)
    cams=[];uv=[]
    for i in range(1,121):
        s.frame_set(i)
        assert np.allclose(head.matrix_world,head0,atol=2e-6)
        cam=s.camera
        P=cam.calc_matrix_camera(dg,x=1080,y=1920)@cam.matrix_world.normalized().inverted()
        cams.append(np.asarray(P))
        uv.append(project(cams[-1]@head0,p))
    uv=np.array(uv)
    print(tag,'points (mm)',np.round(p*1000,2),flush=True)
    print('Head',head0.round(4),'Mask',np.round(mask.matrix_world,3))
    print('Pixels at frames 1, 60, 120',uv[[0,59,-1]].round(1),flush=True)
    info=dict(head=head0,camera=cams,points=p,pixels=uv,mask=np.array(mask.matrix_world),scene=sha(src))
    OUT.mkdir(exist_ok=True,parents=True)
    path=OUT/(tag+'.npz')
    if path.exists():
        with np.load(path) as prev:
            for k,v in info.items():assert np.array_equal(prev[k],v),k
    else:np.savez_compressed(path,**info)
if __name__=='__main__':read(sys.argv[-1])
