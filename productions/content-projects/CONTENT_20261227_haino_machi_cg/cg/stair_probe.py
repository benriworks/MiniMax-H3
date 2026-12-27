"""Measure the rail, shoe-to-step clearance, and envelope of the swinging duffle."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
import bpy,numpy as np
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

def check(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'16.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    d=jget(SOURCE/'stairs.json');s1=jget(SOURCE/'climb.json')
    w,t,h,l=d['width'],d['going'],d['rise'],d['rail']+.0575
    u=s1['offset']-w*.5
    y0=13*t;D0=14*h
    a=np.arctan(h/t);ca,sa=np.cos(a),np.sin(a)
    def level(p):
        x,y,z=p.T*.001
        no=np.floor((y+t*.5)/t)
        second=np.floor((y0+.137-y)/.274)
        plane=np.where(x>=u-.012,h*(1.+no),D0+h*(1.+second))
        plane[y>=y0+t*.5]=D0
        return 1000*(z-plane)
    def bar(p):
        x,y,z=p.T*.001
        A=np.absolute(x-u)-.0205
        B=np.absolute((z-l-h*.5)*ca-sa*y)-.0265
        C=np.absolute((y-y0*.5)*ca+(z-l-7*h)*sa)-np.hypot(14*t,14*h)*.5-.026
        v=np.array([A,B,C]).T*1000
        return np.linalg.norm(np.maximum(v,0),axis=1)+np.minimum(0,v.max(axis=1))
    I=Matrix.Identity(4)
    def geom(o):
        return np.concatenate([samples(child,dg,I) for child in o.children_recursive if child.type=='MESH' and not child.hide_render])
    def xy(v):
        t=world_to_camera_view(s,s.camera,v)
        return np.array([405*t.x,720*(1-t.y)])
    shoes=[s.objects[k+' • instep'] for k in 'RL']
    pupils=[s.objects.get('Corneal axis • '+k) or s.objects['Pupil '+k] for k in 'RL']
    wrist=s.objects['L • wrist']
    sleeve=s.objects.get('Fleece • folds 1') or s.objects['Sleeve • L']
    bag=s.objects['Navy bag | swing']
    head=s.objects['Expression | nagi']
    hood=s.objects['Hood • pull back']
    right=s.objects['R • wrist']
    from mathutils.bvhtree import BVHTree
    face=s.objects.get('Performance • skin')
    palm=s.objects.get('Glove and fingertip • R')
    def surface(o):
        q=o.evaluated_get(dg)
        return BVHTree.FromPolygons(samples(o,dg,I),[tuple(p.vertices) for p in q.data.polygons])
    cuff=s.objects.get('Turned cuff • heel of hand')
    contacts=[]
    data=[]
    for f in range(1,121):
        s.frame_set(f)
        feet=[geom(o) for o in shoes]
        hand=geom(wrist)
        points=geom(bag)
        cloak=samples(hood,dg,I)
        row=[f,*[level(j).min() for j in feet],bar(hand).min(),bar(samples(sleeve,dg,I)).min(),
           1068.-points[:,0].max(),bar(points).min(),bar(cloak).min(),bar(geom(right)).min(),
           *[v for e in pupils for v in xy(e.matrix_world.translation)],
           *xy(wrist.matrix_world@Vector((0,-.07,0))),*xy(bag.matrix_world.translation),
           *xy(s.objects['Chest • pitch, roll, twist'].matrix_world.translation),
           *[v for o in shoes for v in xy(o.matrix_world.translation)]]
        if palm and f<=31:
            box=surface(palm)
            counts=[len(box.overlap(surface(item))) for item in (face,hood)]
            if cuff:
                fabric=surface(cuff)
                counts.extend([len(fabric.overlap(surface(item))) for item in (face,hood)])
            contacts.append([f,*counts])
        data.append(row)
    a=np.asarray(data)
    if contacts:
        print('Cheek, hood versus hand and optional cuff',[q for q in contacts if any(q[1:])])
        np.savetxt(ROOT/'qa'/'parapet'/f'breath-{tag}.csv',np.array(contacts),delimiter=',',fmt='%d')
    print('Low (mm) R/L boot, left hand, sleeve, bag wall, bag rail, hood rail, right hand')
    print(a[:,1:9].min(axis=0).round(2),'at',a[:,1:9].argmin(axis=0)+1)
    print('rail during ascent mm',np.percentile(a[:83,3],[0,50,100]).round(3))
    print('first pose eyes, left hand, duffle, hips, two ankles',a[0,9:].round(1))
    print('bag hits wall',a[a[:,5]<0,0].astype(int))
    print('sleeve hits handrail',a[a[:,4]<0,0].astype(int))
    np.savetxt(ROOT/'qa'/'parapet'/f'stair-{tag}.csv',a,delimiter=',',fmt='%.5f')
if __name__=='__main__':check(sys.argv[-1])
