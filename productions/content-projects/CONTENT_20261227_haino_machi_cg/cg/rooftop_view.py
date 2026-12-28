"""Survey the true rays and section assignments of the roof shots.

Cached coefficients live beside the other per-shot analyses, outside Git.
"""
from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reel import *
import numpy as np

EARLY={1:'r45e',2:'fold8',3:'rise8'}
DIR=CACHE/'rooftop'
def inspect_band(s):
    for j,side in enumerate('RL'):
        ob=s.objects['Stretched rib • '+str(j*2-1)]
        names=[m.name for m in ob.data.materials]
        p=np.array([x.material_index for x in ob.data.polygons])
        n=191
        assert len(p)==17*n and len(ob.data.vertices)==18*n
        print('Band',side,names,p.reshape(-1,n).sum(1).tolist(),flush=True)
        for prefix in ['Fleece • folds '+str(j*2-1),'Glove and fingertip • '+side]:
            obj=s.objects[prefix]
            print(prefix,len(obj.data.vertices),[(o.name,o.type) for o in obj.modifiers])
    for m in s.objects['POV rig'].children_recursive:
        if not m.hide_render and m.type in ('MESH','CURVE') and any(v in m.name.lower() for v in ('glove','arm','sleeve','rib','wrist','elbow','cuff')):
            print(m.name,m.parent.name,flush=True)

def view(n,tag):
    import bpy
    from mathutils import Vector as V
    path=BUILD/tag/f'{n:02d}.blend'
    harm=sha(path)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    cfg=s.view_settings
    assert s.frame_start==1 and s.frame_end==120
    assert s.render.resolution_percentage==100
    print('DISPLAY',n,cfg.view_transform,cfg.look,cfg.exposure,cfg.gamma,flush=True)
    tree=s.world.node_tree
    shader=next(q for q in tree.nodes if q.type=='BACKGROUND')
    mix=shader.inputs[0].links[0].from_node
    print(mix.name,mix.type,list(mix.inputs[1].default_value),shader.inputs[1].default_value,flush=True)
    samples=[]
    for f in range(1,121):
        s.frame_set(f)
        ob=s.camera
        if f==1:print('camera',ob.name,ob.data.lens,ob.data.sensor_fit,ob.data.type,ob.data.dof.use_dof)
        assert ob.data.type=='PERSP'
        pts=sorted(ob.data.view_frame(scene=s),key=lambda v:(-v.y,v.x))
        # Planar ray = TL + x*(TR-TL) + y*(BL-TL), y increasing downwards.
        v=np.array([tuple(ob.matrix_world.to_quaternion()@p) for p in pts],float)
        data=np.stack([v[0],v[1]-v[0],v[2]-v[0]])
        assert np.linalg.norm(v[-1]-data.sum(0))<1e-5
        samples.append(data)
        if f in (1,50,87,120):
            print('xyz',f,np.round(v[0]/np.linalg.norm(v[0]),3),np.round(v[1]/np.linalg.norm(v[1]),3),flush=True)
    DIR.mkdir(exist_ok=True,parents=True)
    f=DIR/f'camera-{n}-{tag}.npz'
    if not f.exists():np.savez_compressed(f,rays=samples,source=harm,exposure=cfg.exposure,look=cfg.look)
    good=np.load(f)
    assert np.allclose(good['rays'],samples) and good['source']==harm
    if n==2:inspect_band(s)

if __name__=='__main__':
    for x in sys.argv[sys.argv.index('--')+1:]:
        n,*opt=x.split(':')
        view(int(n),opt[0] if opt else EARLY[int(n)])
