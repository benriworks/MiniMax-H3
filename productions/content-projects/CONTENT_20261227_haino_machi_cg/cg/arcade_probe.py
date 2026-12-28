"""Reopen the handoff file and inspect principal plants and the carry handle."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
from mathutils import Matrix,Vector as V
from bpy_extras.object_utils import world_to_camera_view as project
from contact import spheres
import bpy,numpy as np

def audit(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'13.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();cam=s.camera
    hero=s.objects['Motion • nagi'];bag=s.objects['Navy bag | swing']
    feet=[next(a for a in hero.children if a.name.startswith(v+' • instep')) for v in 'RL']
    wrist=next(a for a in hero.children if a.name.startswith('R • wrist'))
    strap=s.objects['Long handles']
    def xy(o,p):
        c=project(s,cam,o.matrix_world@V(p));return np.array([c.x*405,(1-c.y)*720])
    rows=[];passing=[]
    visitors=[o for o in s.objects if o.name.startswith('Crowd • ')]
    for f in range(1,121):
        s.frame_set(f)
        hand=xy(wrist,(0,-.078,-.007));load=xy(bag,(0,0,0))
        h=spheres(wrist)
        core=strap.matrix_world@strap.data.splines[0].bezier_points[2].co
        fingertip=np.linalg.norm(h[:,:3]-np.array(core)*1000,axis=1)-h[:,3]
        q=[]
        for foot in feet:
            z=np.concatenate([samples(k,dg,Matrix.Identity(4)) for k in foot.children if k.type=='MESH'])
            q.extend([z[:,2].min(),*xy(foot,(0,-.104,-.078)),*foot.matrix_world.translation[:2]])
        rows.append([f,*q,*hand,*load,fingertip.min()])
        lives=np.array([v.matrix_world.translation for v in visitors])
        a,b=np.triu_indices(len(lives),k=1)
        dist=np.linalg.norm((lives[a]-lives[b])[:,:2],axis=1)
        closest=np.argmin(dist)
        passing.append([f,dist.min(),a[closest],b[closest]])
    rows=np.array(rows)
    print('Commercial street, soles min',rows[:,[1,6]].min(axis=0).round(4))
    print('Floor contact frames R/L')
    for i in (1,6):
        print([(g[0]+1,g[-1]+1) for g in np.split(np.where(rows[:,i]<1.01)[0],np.where(np.diff(np.where(rows[:,i]<1.01)[0])>1)[0]+1) if len(g)])
    pp=np.array(passing);w=pp[pp[:,1].argmin()]
    print('Closest shoppers',w[:2].round(3),*[visitors[int(i)].name for i in w[2:]])
    print('Hand to handle core (mm, union of spheres)',rows[:,15].min().round(2),rows[:,15].max().round(2))
    for f in (1,18,31,40,46,60,79,82,95,112,115,120):
        print(f,'R,L,hand,bag',rows[f-1,[2,3,7,8,11,12,13,14]].round(1))
    np.savetxt(ROOT/'qa/parapet'/f'dolly13-{tag}.csv',rows,delimiter=',',fmt='%.5f',
        header='frame,Rmm,Rx,Ry,RX,RY,Lmm,Lx,Ly,LX,LY,hand_x,hand_y,bag_x,bag_y,core_mm')
if __name__=='__main__':audit(sys.argv[-1])
