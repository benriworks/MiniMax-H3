"""Verify the fall in the saved Blender scene. Re-evaluate the shoe geometry."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples,world_to_camera_view
from cloth_probe import colliders
from mathutils import Vector as V
import bpy,numpy as np

def inspect(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'11.blend'),load_ui=False,use_scripts=False)
    sc=bpy.context.scene;S=sc.objects
    shoes=[[o for o in S[n+' • instep'].children if o.type=='MESH'] for n in ['R','L']]
    face=S['Face • nagi']
    sole=S['Top cap']
    dims=np.asarray(sole.dimensions)*500.
    inv=sole.matrix_world.inverted()
    dg=bpy.context.evaluated_depsgraph_get()
    def image(o,p=(0,0,0)):
        x,y,z=world_to_camera_view(sc,sc.camera,o.matrix_world@V(p))
        return np.array([270*x,480*(1-y)])
    overlaps={};rows=[]
    for f in range(1,121):
        sc.frame_set(f)
        row=[f,*image(face,(0,-.076,.046)),*image(sole,tuple(dims*np.array([1,-1,1])/1000.))]
        for i,group in enumerate(shoes):
            xyz=np.concatenate([samples(o,dg,inv) for o in group])
            d=np.abs(xyz)-dims
            distance=np.minimum(np.max(d,axis=1),0.)+np.linalg.norm(np.maximum(d,0.),axis=1)
            side=('R','L')[i]
            ankle=S[side+' • instep']
            row.extend([distance.min(),*image(ankle),*image(S[side+' • wrist'])])
            if f<=19 and any(colliders(o,dg).overlap(colliders(sole,dg)) for o in group):
                overlaps.setdefault('sole-'+side,[]).append(f)
            sleeve=colliders(S['Sleeve • '+side],dg)
            for n in ['Canopy • padded case','Cargo trousers • '+side]:
                if sleeve.overlap(colliders(S[n],dg)):overlaps.setdefault((side,n),[]).append(f)
        rows.append(row)
    m=np.array(rows)
    np.savetxt(ROOT/'qa/parapet'/('flight-'+tag+'.csv'),m,delimiter=',',fmt='%.4f',header='frame,ex,ey,edgeX,edgeY,Rgap,Rax,Ray,Rwx,Rwy,Lgap,Lax,Lay,Lwx,Lwy')
    print('Contact period, both shoes (mm)',m[:6,[5,10]].min(),m[:6,[5,10]].max())
    print('Minimum clearance after takeoff (mm)',m[6:,[5,10]].min())
    print('Intersections',overlaps)
if __name__=='__main__':inspect(sys.argv[-1])
