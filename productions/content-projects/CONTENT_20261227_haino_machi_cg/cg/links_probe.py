"""Remeasure the parachute couplings and the rendered hair after opening the scene."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trail_probe import Part
from canopy_links import *

def study(tag):
    path=BUILD/tag/'12.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();objs=s.objects
    cells,lines,risers=all_parts(s)
    wire=Part(lines);supports=Part(risers+[o for o in objs if o.name.startswith(('Riser connector','Soft shackle'))])
    canopy=Part(cells)
    bridge=Part([o for o in objs if o.name.startswith(('Shoulder fastening','Slider • cloth','Slider grommet'))])
    hair=Part([o for o in objs if o.name.startswith(('Breeze • loose fibres','Bob •','Hair • underside'))])
    pins=[(o['canopy_cell'],o['barycentric_vertices'][:],o['barycentric_weights'][:]) for o in lines]
    print('Ties',len(pins),'cells',len(cells),'hair',len(hair.objects),flush=True)
    start=lambda o:o.matrix_world@V((0.,0.,-.5))
    tip=lambda o:o.matrix_world@V((0.,0.,.5))
    output=[];hits={}
    for f in range(45,121):
        s.frame_set(f)
        for component in [wire,supports,canopy,hair,bridge]:component.reset()
        ties=reading(cells,pins,dg)
        separation=[(hit-tip(o)).length*1000 for hit,o in zip(ties,lines)]
        gap=[]
        for j,side in enumerate('RL'):
            bar=objs['Riser connector • '+side]
            gap.extend([(start(bar)-tip(risers[2*j])).length*1000,(tip(bar)-tip(risers[2*j+1])).length*1000])
        anchors=[objs['Soft shackle • '+side].matrix_world.translation for side in 'RL']
        branches=[min((start(o)-pt).length*1000 for pt in anchors) for o in lines[:-2]]
        handles=[]
        if f>=69:
            for j,side in enumerate('RL'):
                grip=objs['Steering • '+side]
                hit=grip.matrix_world@V((0.,0.,.076*(1-2*j)))
                handles.append((start(lines[-2+j])-hit).length*1000)
        for name,part in [('lines',wire),('risers',supports),('cells',canopy),('connector',bridge)]:
            hit=part.overlap(hair,dg)
            if hit:hits.setdefault(name,[]).append((f,hit[0]))
        output.append([f,max(separation),max(gap),max(branches),max(handles,default=0.)])
        if f in (45,50,70,90,120):print('CONTACT',np.round(output[-1],6),flush=True)
    np.savetxt(ROOT/'qa/contact'/f'wing-{tag}.csv',output,fmt='%.7f',delimiter=',',
               header='frame,max_uf_mm,riser_mm,branch_mm,steer_mm')
    print('Endpoint max mm',len(output),np.round(np.max(output,axis=0)[1:],6),flush=True)
    for k,v in hits.items():print('Hits',k,len(v),v[:4],v[-4:],flush=True)

if __name__=='__main__':study(sys.argv[-1])
