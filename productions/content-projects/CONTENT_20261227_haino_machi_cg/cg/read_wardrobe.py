"""Pose and glove controls in the production rig. No rendering or scene writes."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from read_performance import person
import bpy,numpy as np
NAMES=['Index','Middle','Ring','Little','Thumb']
def controls(w):
    chains=[]
    for finger in NAMES:
        par=w;chain=[]
        for j in (1,2,3):
            ob=next(o for o in par.children if o.name.startswith(f'{finger} • {j}'))
            chain.append(ob);par=ob
        chains.append(chain)
    return chains
def measure(n,tag,role=None):
    p=BUILD/tag/f'{n:02d}.blend'
    ending='_'+role if role else ''
    path=CACHE/'cast'/f'cloth_{n:02d}_{tag}{ending}.npz'
    if path.exists():
        assert np.load(path)['sha']==sha(p)
        return
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=bpy.context.scene;cam=s.camera
    if n in (2,3):
        # The first-person rig holds only wrists, lower limbs and shoes.
        root=body=head=s.objects['POV rig']
    else:
        head=s.objects['Expression | '+(role or person(n))].parent
        body=head.parent
        root=body.parent
    phone=next((o for o in s.objects if o.name.startswith('Phone |')),None)
    wrists=[next(o for o in root.children if o.name.startswith(c+' • wrist')) for c in 'RL']
    digits=[controls(w) for w in wrists]
    items=dict(root=root,body=body,head=head)
    if phone:items['phone']=phone
    mats={k:[] for k in items};data=[]
    film=[];wr=[];basis=[]
    for f in range(1,s.frame_end+1):
        s.frame_set(f)
        for k,obj in items.items():
            mats[k].append(np.asarray(obj.matrix_world))
        data.append(np.asarray([[[q.matrix_basis[:] for q in r] for r in h] for h in digits],float))
        wr.append(np.asarray([w.matrix_world[:] for w in wrists],float))
        lens=720.*cam.data.lens/cam.data.sensor_height
        film.append([202.5-720*cam.data.shift_x,360+720*cam.data.shift_y,lens])
        basis.append(np.diag([1,-1,-1,1])@np.asarray(cam.matrix_world.inverted()))
    print('CONTROLS',n,len(basis),root.name,*items.keys(),flush=True)
    np.savez_compressed(path,**mats,hands=wr,bones=data,film=film,camera=basis,sha=sha(p))
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,tag,*role=arg.split(':');measure(int(n),tag,*role)
