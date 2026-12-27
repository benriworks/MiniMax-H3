"""Evaluate the deployed wing, line routing and wall clearance in the saved take."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples,world_to_camera_view
from cloth_probe import colliders
from mathutils import Vector as V,Matrix
import bpy,numpy as np

def inspect(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'12.blend'),load_ui=False,use_scripts=False)
    sc=bpy.context.scene;S=sc.objects
    shoes=[o for side in 'LR' for o in S[side+' • instep'].children if o.type=='MESH']
    cells=[o for o in S if o.name.startswith('Cell ')]
    lines=[o for o in S if o.name.startswith('Line • ')]
    risers=[o for o in S if o.name.startswith('Riser')]
    print(len(cells),'cells',len(lines),'lines',len(risers),'risers',flush=True)
    assert len(cells)==15 and len(lines)==32
    dg=bpy.context.evaluated_depsgraph_get()
    wall=S['West elevation'];inv=wall.matrix_world.inverted()
    values=[]
    hits={}
    def image(o,p=(0,0,0)):
        x,y,z=world_to_camera_view(sc,sc.camera,o.matrix_world@V(p))
        return np.array([270*x,480*(1-y)])
    def check(label,f):
        hits.setdefault(label,[]).append(f)
    for f in range(1,121):
        sc.frame_set(f)
        # x=.042 is the furthest return over the cladding.
        def clearance(geo):
            return (min(samples(o,dg,inv)[:,0].min() for o in geo)-42.)*wall.scale.x
        row=[f,clearance(shoes),clearance(cells)]
        for side in 'LR':
            row.extend(image(S[side+' • instep']))
            row.extend(image(S[side+' • wrist']))
        row.extend(image(S['Face • nagi'],(0,0,.061)))
        row.extend(image(S['Ram-air canopy • 15 cells']))
        row.append(S['Red toggle'].scale.x)
        values.append(row)
        if f>=45:
            targets=[colliders(S[key],dg) for key in ['Expression | nagi','Groom foundation']+(['Hair • underside'] if 'Hair • underside' in S else [])]
            for name,items in [('risers',risers),('lines',lines),('cells',cells if f<60 else [])]:
                for o in items:
                    b=colliders(o,dg)
                    if any(g.overlap(b) for g in targets):
                        check(name,f);break
            if f>=50:
                for side in 'LR':
                    sleeve=colliders(S.get('Fleece • folds '+('1' if side=='L' else '-1')) or S['Sleeve • '+side],dg)
                    if sleeve.overlap(colliders(S['Canopy • padded case'],dg)):check(side+' sleeve-pack',f)
    a=np.array(values)
    np.savetxt(ROOT/'qa/parapet'/('deploy-'+tag+'.csv'),a,delimiter=',',fmt='%.6f',
               header='f,footToWall,wingToWall,laX,laY,lwX,lwY,raX,raY,rwX,rwY,headX,headY,wingX,wingY,toggle')
    print('Min gap to plane (mm) feet/wing',a[:,1:3].min(0),'at',a[:,1:3].argmin(0)+1)
    print('Intersections',hits)
    for f in (1,21,45,47,56,75,120):
        print(f,a[f-1,[5,6,9,10,11,12,13,14]].round().astype(int))
if __name__=='__main__':inspect(sys.argv[-1])
