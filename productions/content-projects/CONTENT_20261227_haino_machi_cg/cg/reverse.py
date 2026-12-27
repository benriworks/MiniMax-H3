"""Back-facing performance at the rooftop and pressure door."""
from pathlib import Path
from types import SimpleNamespace
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from pullback import arm_rig
from dexterity import tailor
from windcoat import cloth,collar,marl,pulled_back
from sleeve_drape import overarm
from nape import settle

def describe(n,source):
    p=BUILD/source/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    Set.shot=n;Set.group=s.collection;Set.N=s.frame_end
    s.frame_set(1)
    head=s.objects['Expression | '+person(n)].parent
    a=SimpleNamespace(s=s,n=n,doctor=n==27,N=s.frame_end,skull=head,head=head,age=np.arange(1,s.frame_end+1),
                   gain=2.**-s.view_settings.exposure,input=source,data={'sha':sha(p)})
    d=dict(np.load(DATA/f'cloth_{n:02d}_{source}.npz'))
    assert d['sha']==a.data['sha']
    return a,d
def finish(a,tag,spp):
    s=a.s
    s['underlying_scene']=a.input
    s['version']=tag
    s.frame_set(1)
    configure(s,1080,spp,'cpu')
    save(s,BUILD/tag/f'{a.n:02d}.blend')
def swing(a,d,pre):
    body=a.head.parent
    root=body.parent
    pose=np.load(DATA/f'back_fit_{a.n:02d}_{pre}.npz')
    assert pose['uid']==d['sha']
    keypose(body,pose['chest'])
    keypose(a.head,pose['head'])
    rig=arm_rig(root)
    for j,side in enumerate('RL'):
        w=next(o for o in root.children if o.name.startswith(side+' • wrist'))
        keypose(w,pose['wrist'][:,j])
        s=(-1,1)[j]
        for f,(p,e,q) in enumerate(pose[side],1):
            rig.pose(f,'arm',s,p,q,(.36*s,1,-.41),e)
        from anatomy import fingers_along
        if a.n==5 and j==0:
            # The elbow swings slightly out as the wrist recoils below the
            # frame edge. Place the thumb on the same side as the chest.
            for f in a.age:
                pull=ease(f,69,83)*ease(f,115,89)
                put(w,int(f),rot=fingers_along((.037,-.272-.416*pull,-1.),(-1.,-.137,-.051)))
        if a.n==36:
            # Relax the hooked fingertips and soften the thumb saddle.
            from mathutils import Euler
            rot=[(-2.,1.4,-1.),(-3,2,-2.4),(-3,2,-3.4),(-5,2,-4.4),(-11.,-3.9,-7.9)]
            # Remove the hook by bringing the palm round as she swings her
            # arm. Lateral spacing is inherited from the deprojected wrist.
            for f in a.age:
                m=pose['wrist'][f-1,j]
                dy=-m[1,1]/.882
                q=fingers_along((.021*s,.837*dy,-1.),(s,.161+.081*dy,-.021))
                put(w,int(f),rot=q)
            for k,angles in enumerate(rot):
                for u,x in enumerate(angles):
                    q=d['bones'][:,j,k,u,:3,:3]
                    z=(s*[2.72,.097,-1.88,-4.17,10.51][k] if u==0 else .0)
                    q[:]=q@np.array(Euler((R(x),.0,R(z))).to_matrix())
    d['hands']=d['root'][:,None]@pose['wrist']
    a.s.frame_set(1)

def newback(a,d):
    body=a.head.parent
    for o in list(body.children):
        if o.name.startswith(('Cowl','Gathered waist','Collar seam','Shoulder stitch','Bottom band','Slide knot')):
            hide(o)
    color=marl(a)
    shell=cloth(a,body,color)
    if a.n==5:
        collar(a,body,color)
        for q in body.children:
            if q.name.startswith(('Cowl • double ply','Cowl • folded throat')):
                q.scale=(.87,.867,.897)
                q.location.z=.018
        # Light along the short exposed nape.
        old=next(o for o in body.children if o.name.startswith('Neck'))
        hide(old)
        m=mat('At the nape','b27b65',.612,.033,glow=.053,grain=.146,scale=267,bump=.000217)
        lathe('Nape • uncovered',[(.396,.054,.036),(.443,.070,.066),(.485,.061,.058),
            (.513,.054,.054),(.545,.052,.055),(.616,.058,.056),(.658,.048,.046)],m,body,soft=2,n=52)
    from back_drape import unrolled,ease_back,herringbone
    unrolled(a,body,color)
    overarm(a,body,color[0])
    ease_back(a,body)
    if a.n==36:
        herringbone(a)
        for ob in a.s.objects:
            if ob.type=='MESH' and ob.name.startswith('Dusty courtyard'):
                # Avoid a tiny dark bolt dead centre above her head.
                index=next((i for i,m in enumerate(ob.data.materials) if m.name.startswith('Chalk wall')),None)
                if index is None:continue
                for p in ob.data.polygons:
                    if abs(p.center.x)<.052 and abs(p.center.z-2.239)<.029:
                        p.material_index=index
    tailor(a,d)
    settle(a)
    a.s.frame_set(1)
    if a.n==5:
        # Keep the observer just outside the focus plane of the door.
        a.s.camera.data.dof.aperture_fstop=3.82
        a.s.camera.data.dof.aperture_blades=8

def make(spec):
    n,tag,pre,spp=spec.split(':')
    n=int(n)
    a,d=describe(n,{5:'r49g',36:'r43h'}[n])
    with group('Silhouette • shoulder to heel'):
        swing(a,d,pre)
        newback(a,d)
    finish(a,tag,int(spp))
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        make(arg)
