"""C35, retake the final profile from griefL without changing the eyes or handoff."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from breathing import casing,bridge,filters
from brass import web
from counterlight import principal

def compensate(s,m,points):
    d=np.load(DATA/'station35_griefL.npz')
    weight=np.load(DATA/'valve_ref35.npz')
    assert weight['mount']==d['source']==sha(BUILD/'griefL'/'35.blend')
    vp=d['camera']
    goal=weight['target']
    def proj(p):
        a=vp[:,:,:3]@p.T+vp[:,:,3:4]
        return np.swapaxes(a[:,:2]/a[:,2:3],1,2)
    p=proj(points)
    def jac(j):
        h=np.eye(3)[j%3]
        return proj(points+.001*h if j<3 else points@np.array(Matrix.Rotation(.018,3,V(h))).T)-p
    A=np.stack([jac(j) for j in range(6)],axis=-1).reshape(120,-1,6)
    B=(goal-p).reshape(120,-1,1)
    w=(.49+.51*weight['strength'])*np.array([1.66,1.,.92,.88,1.22,.72,.68,1.52,1.13,.96,.66,1.37])
    At=A.transpose(0,2,1)*np.repeat(w,2,axis=1)[:,None]
    solution=np.linalg.solve(At@A+np.diag([4.7,22.,5.5,9.,17.,12.]),At@B)[:,:,0]
    f=np.arange(120)
    blur=np.exp(-.5*np.square((f[:,None]-f)/2.279))
    u=blur@solution/blur.sum(1,keepdims=True)
    for j,(baseline,values) in enumerate(zip(d['mount'],u)):
        delta=values[:3]*.001
        turns=values[3:]*.018
        m0=Matrix(baseline)
        pos=m0@V(delta)
        rot=Quaternion((0,1,0),R(-.5))@Quaternion(V(turns).normalized(),float(norm(turns)))
        put(m,j+1,pos,rot)
    m['valve station points']=points.ravel().tolist()
    m['measured respirator']=sha(DATA/'valve_ref35.npz')
    print('Mould, mm', (points*1000).round(2),flush=True)
    print('Travel, mm and deg',np.percentile(u*np.array([1.,1.,1.,1.0313,1.0313,1.0313]),[0,100],axis=0).round(3),flush=True)
    s.frame_set(1)

def take(tag):
    path=BUILD/'griefL'/'35.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    s.frame_set(1);Set.N=120;Set.shot=35;Set.group=s.collection
    m=s.objects['Respirator']
    for old in list(m.children_recursive):
        old.hide_render=True
        old.hide_viewport=True
    with group('The last look • respirator'):
        points=np.zeros((12,3))
        front=casing(m,points)
        bridge(m,points,front)
        filters(s,m,points)
        web(m,points)
        compensate(s,m,points)
    with group('The last look • yoke'):
        from last_fold import collar,collarbone,texture,wisps,fleece_finish
        collar(s)
        collarbone(s)
        texture(s)
        wisps(s)
        fleece_finish(s)
    s['version']=tag
    configure(s,1080,54,'cpu')
    save(s,BUILD/tag/'35.blend')

if __name__=='__main__':take(sys.argv[-1])
