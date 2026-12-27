"""C10. Check deformed soles against the cap and roof. Coordinates are mm."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples,world_to_camera_view
from cloth_probe import colliders
from mathutils import Vector as V,Matrix
import bpy,numpy as np
def inspect(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'10.blend'),load_ui=False,use_scripts=False)
    sc=bpy.context.scene;S=sc.objects
    shoes=[[o for o in S[n+' • instep'].children if o.type=='MESH'] for n in ['R','L']]
    face=S.get('Continuity • from 11') or S['Face • nagi']
    sole=S['Footing • zinc']
    dims=np.asarray(sole.dimensions)*500.
    inv=sole.matrix_world.inverted()
    dg=bpy.context.evaluated_depsgraph_get();ident=Matrix.Identity(4)
    grit=[o for o in S if o.name.startswith('Glowing grit')];assert len(grit)==74
    data=jget(SOURCE/'stride.json');rows=[]
    def image(o,p):
        x,y,z=world_to_camera_view(sc,sc.camera,o.matrix_world@V(p))
        return np.array([270*x,480*(1-y)])
    overlaps={}
    for f in range(1,121):
        sc.frame_set(f)
        targets=np.asarray(data['reference'][f-1])
        assert max(max(v.scale) for v in grit)<.0041
        pe=image(face,(0,-.076,.046))-targets[0]
        row=[f,*pe]
        for i,group in enumerate(shoes):
            sole_pos=np.concatenate([samples(o,dg,inv) for o in group])
            d=np.abs(sole_pos)-dims
            clearance=np.minimum(np.max(d,axis=1),0.)+np.linalg.norm(np.maximum(d,0.),axis=1)
            z=(sole_pos[:,2]+sole.location.z*1000.).min()
            ankle=S[('R','L')[i]+' • instep']
            p=image(ankle,(0,0,0))-targets[6+2*i]
            row.extend([z,clearance.min(),*p])
        for side in ('R','L'):
            a=S.get('Fleece • folds '+('1' if side=='L' else '-1')) or S['Sleeve • '+side]
            b=colliders(a,dg)
            for other in ['Canopy • padded case','Cargo trousers • '+side]:
                if b.overlap(colliders(S[other],dg)):overlaps.setdefault((side,other),[]).append(f)
        rows.append(row)
    m=np.array(rows)
    np.savetxt(ROOT/'qa/parapet'/('step-'+tag+'.csv'),m,delimiter=',',fmt='%.4f',header='frame,ex,ey,R0,RL,dx0,dy0,L0,LL,dx1,dy1')
    for k in (3,4,7,8):print('min',k,m[:,k].min(),m[:,k].argmin()+1)
    print('Planted',np.percentile(m[13:63,3],[0,50,100]),np.percentile(m[76:,8],[0,50,100]))
    for k in (1,5,9):
        print(k,'Screen error at width 270, mean, worst',np.linalg.norm(m[:,k:k+2],axis=1).mean(),np.linalg.norm(m[:,k:k+2],axis=1).max())
    for k,v in overlaps.items():print(k,min(v),max(v),len(v))
if __name__=='__main__':inspect(sys.argv[-1])
