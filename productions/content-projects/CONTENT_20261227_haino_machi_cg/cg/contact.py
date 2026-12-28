"""Shots 22 and 35 | audit in world units. Approximate phalanges by tapered swept spheres, phone by OBB.
No simulation at playback. Use in headless Blender, after saving and before rendering.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import numpy as np
import bpy
from mathutils import Vector

def spheres(wrist):
    pts=[]
    def pt(o,v,r):
        u=o.matrix_world@Vector(v)
        pts.append((*list(u*1000),r))
    for i,label in enumerate(('Index','Middle','Ring','Little','Thumb')):
        lengths=[.075,.083,.078,.063,.078];widths=[.010,.01,.0095,.0086,.0114]
        root=wrist
        for j,r in enumerate([.39,.32,.29] if i==4 else [.465,.286,.249]):
            key=label+' • '+str(j+1)
            root=next(c for c in root.children if c.name.startswith(key))
            for step in np.linspace(0,.982,4):
                pt(root,(0,-step*lengths[i]*r,0),widths[i]*(.98-.12*step-.076*j)*884)
    # Finger webbing across the width of the palm.
    for k in range(4):
        for s in np.linspace(-1,1,4):pt(wrist,(s*(.016+.003*k),-.016-.0176*k,.001),15.31-.81*k)
    return np.array(pts)

def overlaps(a,b):
    d=a[:,None,:3]-b[None,:,:3]
    length=np.linalg.norm(d,axis=2)
    limit=a[:,None,3]+b[None,:,3]
    return length-limit

def clearances(points,case):
    matrix=np.array(case.matrix_world.inverted())
    local=points[:,:3]@matrix[:3,:3].T+matrix[:3,3]*1000
    d=np.abs(local)-[36.5,6.52,74.8]
    return np.linalg.norm(np.maximum(0,d),axis=1)+np.minimum(np.max(d,axis=1),0)-points[:,3]

def main(tag,n=22):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n:02}.blend'),load_ui=False,use_scripts=False)
    if n==35:tag='memory-'+tag
    s=bpy.context.scene
    phone=next(o for o in s.objects if o.name.startswith('Phone |'))
    hands=[s.objects[k+' • wrist'] for k in 'RL']
    co=[];rows=[]
    for f in range(1,121):
        s.frame_set(f)
        a,b=[spheres(hand) for hand in hands]
        d=overlaps(a,b)
        e=np.unravel_index(np.argmin(d),d.shape)
        p,q=[clearances(ha,phone) for ha in (a,b)]
        co.append([a,b]);rows.append([f,d.min(),e[0],e[1],p.min(),p.argmin(),q.min(),q.argmin()])
        if f in (1,25,60,94) or f>=98:
            print('MEASURE',f,'between %6.1f at %2d %2d'%tuple(rows[-1][1:4]),'phone %5.1f (%2d) %5.1f (%2d)'%tuple(rows[-1][4:]))
    out=ROOT/'qa'/'contact';out.mkdir(parents=True,exist_ok=True)
    np.savetxt(out/(tag+'.csv'),rows,fmt='%.3f',delimiter=',',header='frame,between_mm,R,L,phone_R_mm,R,phone_L_mm,L')
    np.save(out/(tag+'.npy'),co)
if __name__=='__main__':
    arg=sys.argv[sys.argv.index('--')+1:]
    main(arg[0],int(arg[1]) if len(arg)>1 else 22)
