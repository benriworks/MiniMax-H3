"""C04 glove to trouser and hood contact, measured on the deformed mesh after reopening."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
import bpy,numpy as np
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree

def colliders(o,dg):
    u=o.evaluated_get(dg)
    g=u.data
    v=samples(o,dg,Matrix.Identity(4))
    g.calc_loop_triangles()
    f=np.empty(len(g.loop_triangles)*3,dtype='i')
    g.loop_triangles.foreach_get('vertices',f)
    return BVHTree.FromPolygons(v,f.reshape(-1,3),all_triangles=True)
def hand_parts(wrist):
    ids=[next(h for h in wrist.children if h.name.startswith(t+' • 1')) for t in ('Index','Middle','Ring','Little','Thumb')]
    groups=[[p for p in digit.children_recursive if p.type=='MESH'] for digit in ids]
    groups.append([p for p in wrist.children if p.type=='MESH'])
    return groups

def signed_contact(proxy,cloud,direction):
    ray=direction.normalized()
    depth=ray*220
    delta=1000.
    for p in cloud:
        hit=proxy.ray_cast(V(p)-depth,ray,510)
        if hit[0] is not None:delta=min(delta,hit[-1]-220)
    return delta

def main(tag,inc=1):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'04.blend'),load_ui=False,use_scripts=False)
    sc=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    root=sc.objects['Motion • nagi']
    hood=sc.objects['Hood | stitched']
    cast=sc.objects['Face • nagi']
    hands=[hand_parts(sc.objects[s+' • wrist']) for s in 'RL']
    legs=[sc.objects['Cargo trousers • '+s] for s in 'RL']
    results=[]
    for f in range(1,83,inc):
        sc.frame_set(f)
        tr=root.matrix_world.to_quaternion()
        for side,groups in enumerate(hands):
            if f>76 or (side and f>62):continue
            direction=V((0,1,0)) if f<44 or side else V((.69,1,-min(.96,max(0.,(f-55)/12))))
            if f<=43 or side:
                ref=legs[side]
            else:ref=hood
            proxy=colliders(ref,dg)
            row=[f,side]
            for objects in groups:
                cloud=np.concatenate([samples(o,dg,Matrix.Identity(4)) for o in objects])
                row.append(signed_contact(proxy,cloud[::2 if inc>1 else 1],tr@direction))
            row.append(min(row[2:]));results.append(row)
            if f in (1,15,24,32,37,39,41,43,45,47,49,51,53,56,59,61,63,65,67,69,71,73,75):
                print(f,side,np.array(row[2:]).round(2),flush=True)
    src=ROOT/'qa/parapet'
    np.savetxt(src/f'press-{tag}-{inc}.csv',np.array(results),fmt='%.4f',delimiter=',',header='frame,L,index,middle,ring,little,thumb,palm,min_mm')



def collisions(tag,first=43,last=120,step=1):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'04.blend'),load_ui=False,use_scripts=False)
    sc=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    hood=sc.objects['Hood | stitched']
    face=sc.objects['Expression | nagi']
    hand=sc.objects['R • wrist']
    groups=hand_parts(hand)
    rec=[]
    for f in range(first,last+1,step):
        sc.frame_set(f)
        hood0=colliders(hood,dg)
        head=colliders(face,dg)
        row=[f];touch=0
        for group in groups:
            s=0
            for o in group:
                tree=colliders(o,dg)
                s+=len(tree.overlap(hood0))
                touch+=len(tree.overlap(head))
            row.append(s)
        row+=[touch,len(hood0.overlap(head))]
        rec.append(row)
    src=ROOT/'qa/parapet'
    a=np.array(rec)
    np.savetxt(src/f'cloth-{tag}-{step}.csv',a,fmt='%d',delimiter=',',header='frame,index,middle,ring,little,thumb,palm,to_face,hood_face')
    print('collisions','index middle ring little thumb palm / face hoodhead')
    print('peaks',a[:,1:].max(axis=0),'times',a[a[:,1:].argmax(axis=0),0])
    print('contact frames',a[a[:,1:].sum(axis=1)>0,0],flush=True)

if __name__=='__main__':
    if '--collisions' in sys.argv:collisions(sys.argv[-2],step=int(sys.argv[-1]))
    else:main(sys.argv[-2],int(sys.argv[-1]))
