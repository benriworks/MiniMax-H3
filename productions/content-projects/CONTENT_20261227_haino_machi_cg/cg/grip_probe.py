"""C22 and C35. Measure fingertips against the case, display, camera array and buttons.
Coordinates in millimetres in phone space. Validate after opening the saved shot.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import numpy as np,bpy

def local(obj,dg,base):
    o=obj.evaluated_get(dg)
    p=np.empty(3*len(o.data.vertices),dtype=np.float32)
    o.data.vertices.foreach_get('co',p)
    m=np.array(base@o.matrix_world)
    return (p.reshape(-1,3)@m[:3,:3].T+m[:3,3])*1000.
def sdf(p,o,h):
    d=np.abs(p-o)-h
    return np.linalg.norm(np.maximum(d,0),axis=1)+np.minimum(np.max(d,axis=1),0)
def main(tag,n=35):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n:02d}.blend'),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    phone=next(o for o in s.objects if o.name.startswith('Phone |'))
    hands=[s.objects[k+' • wrist'] for k in 'RL']
    groups=[]
    for w in hands:
        roots=[next(c for c in w.children if c.name.startswith(k+' • 1')) for k in ['Index','Middle','Ring','Little','Thumb']]
        units=[[o for o in j.children_recursive if o.type=='MESH'] for j in roots]
        units.append([o for o in w.children if o.type=='MESH' and o.name.startswith(('Palm','Thenar','Glove','Padded'))])
        groups.extend(units)
    rows=[]
    for f in range(1,s.frame_end+1):
        s.frame_set(f);base=phone.matrix_world.inverted()
        parts=[np.concatenate([local(obj,dg,base) for obj in objects]) for objects in groups]
        p=np.concatenate(parts)
        d=np.minimum(sdf(p,[0,0,0],[36.5,6.52,74.85]),sdf(p,[-17.6,-8.2,61],[14.5,3.45,7.36]))
        if n==22:
            for center,h in [([-1.3,-6.76,61],[2.31,.56,2.31]),([-36.61,0,21],[.95,1.95,7.5]),([36.61,0,27],[.95,1.95,11.5])]:
                d=np.minimum(d,sdf(p,center,h))
        if n==35:d=np.minimum(d,sdf(p,[0,-6.82,16],[8,.86,13]))
        indices=np.cumsum([0]+[len(pp) for pp in parts])
        vals=np.minimum.reduceat(d,indices[:-1]).reshape(2,-1)
        rows.append([f,*vals.ravel()])
        if f in (1,43,73,111,112,113,114,115,116,117) or d.min()<-1:
            print('f%3d'%f,vals[0].round(2),vals[1].round(2),'closest',p[d.argmin()].round(2))
    rows=np.array(rows)
    dst=ROOT/'qa/contact'/f'grip-{n}-{tag}.csv'
    dst.parent.mkdir(exist_ok=True,parents=True)
    np.savetxt(dst,rows,fmt='%.5f',delimiter=',',header='frame,'+','.join(k+'_'+digit for k in 'RL' for digit in ('index','middle','ring','little','thumb','palm')))
    print('MINS',rows[:,1:].min(axis=0).round(3))
    print('INIT',rows[0,1:].round(3),'F74',rows[73,1:].round(3))
    for j in range(2):
        x=rows[:,1+6*j:7+6*j].min(axis=1)
        print('HAND',j,x.min(),x.argmin()+1,'hold range to frame 72',x[:72].min(),x[:72].max(),'f80',x[79])
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    main(args[0],int(args[1]) if len(args)>1 else 35)
