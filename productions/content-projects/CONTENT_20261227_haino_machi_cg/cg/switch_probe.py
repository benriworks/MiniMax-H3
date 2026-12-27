"""Shot 28. Inspect the actual subdivided finger pads against the moving switch."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import bpy,numpy as np

def samples(p,dg,inv):
    ev=p.evaluated_get(dg)
    a=np.empty(len(ev.data.vertices)*3,dtype=np.float32)
    ev.data.vertices.foreach_get('co',a)
    T=np.asarray(inv@ev.matrix_world,dtype=np.float64)
    return (a.reshape(-1,3)@T[:3,:3].T+T[:3,3])*1000
def main(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'28.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    button=s.objects['Push switch'];deck=button.parent
    wrist=s.objects['R • wrist']
    groups=[o for o in wrist.children_recursive if not o.hide_render and o.name.startswith(('Digit','Gauntlet • continuous'))]
    opposite=[o for o in s.objects['L • wrist'].children_recursive if o.name.startswith('Digit')]
    index=next((o for o in groups if o.parent.name.startswith('Index • 3')),None)
    shell=s.objects.get('Gauntlet • continuous')
    ref=np.asarray(jget(SOURCE/'switch.json')['measurements'])
    lens=s.objects['Goggles'];expression=s.objects.get('Performance • skin') or s.objects['Expression | doctor']
    mask=s.objects['Respirator • lanyard']
    def project(p):
        uvw=world_to_camera_view(s,s.camera,p)
        return np.array([405*uvw.x,720*(1-uvw.y)])
    centres=[];projections=[]
    rows=[]
    for f in range(1,121):
        s.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        inv=deck.matrix_world.inverted()
        ctr=np.array(button.location[:])*1000
        dims=np.array([.5*(max(v.co[i] for v in button.data.vertices)-min(v.co[i] for v in button.data.vertices))*1000 for i in range(3)])
        cx,cy,cz=ctr
        top=cz+dims[2]
        hand=np.concatenate([samples(o,dg,inv) for o in groups])
        left=np.concatenate([samples(o,dg,inv) for o in opposite])
        if shell:
            glove=samples(shell,dg,inv)
            loc=s.objects['Index • 3'].matrix_world@Vector((0,-.01867,0))
            tip=glove[np.linalg.norm(glove-np.asarray(inv@loc)*1000,axis=1)<19]
        else:tip=samples(index,dg,inv)
        c=tip[tip[:,2].argmin()]
        led=hand[(hand[:,1]>-6.5)&(hand[:,1]<68.5)]
        mind=(led[:,2].min()-12) if len(led) else 999
        off=np.abs(tip-ctr)-dims
        dist=(np.linalg.norm(np.maximum(off,0),axis=1)+np.minimum(0,np.max(off,axis=1))).min()
        proj=world_to_camera_view(s,s.camera,deck.matrix_world@Vector((cx/1000,cy/1000,top/1000)))
        data=[f,dist,*(c-ctr)[:2],c[2]-top,mind,hand[:,2].min(),405*proj.x,720*(1-proj.y)]
        points=expression.evaluated_get(dg).data.vertices
        mouth=expression.matrix_world@((points[13].co+points[14].co)*.5)
        uvl=project(lens.matrix_world@Vector((0,-.021,0)))
        uvm=project(mouth)
        uvr=project(mask.matrix_world@Vector((0,-.016,0)))
        uvk=project(deck.matrix_world@Vector((.061,-.042,.025)))
        uvt=project(deck.matrix_world@Vector(c*.001))
        uvd=project(deck.matrix_world@Vector((0,.031,.012)))
        uvw=project(wrist.matrix_world.translation)
        centres.append([*uvl,*uvm,*uvr,*uvk,uvd[1],*uvt,*uvw])
        projections.append([float(np.linalg.norm(v-ref[f-1,2*i:2*i+2])) for i,v in enumerate([uvl,uvm,uvr,uvk])])
        all_pts=np.concatenate([left,hand]);indicator=all_pts[(all_pts[:,1]>-6.5)&(all_pts[:,1]<68.5)]
        closest=indicator[:,2].min()-12 if len(indicator) else 999
        rows.append([*data,left[:,2].min(),closest])
        if f in [1,56,63,68,71,75,80,82,84,85,86,87,89,91,92,94,96,99,111,120]:
            print('SW %3d  %6.2f  xyz(%+5.1f %+5.1f %+5.1f) lit %5.1f desk %5.1f  px (%3d %3d)'%tuple(data))
    out=ROOT/'qa'/'contact';out.mkdir(parents=True,exist_ok=True)
    np.savetxt(out/('switch-'+tag+'.csv'),rows,fmt='%.4f',delimiter=',',header='frame,pad_to_key_mm,dx,dy,dz,led,deck,x405,y720,left,both_led')
    np.savetxt(out/('centres-'+tag+'.csv'),centres,fmt='%.4f',delimiter=',',header='lensX,lensY,lipX,lipY,maskX,maskY,switchX,switchY,lampY,tipX,tipY,wristX,wristY')
    print('Lenses mouth mask switch, pixel residuals at 405 median,max',np.percentile(projections,[50,100],axis=0).round(3))
    print('MINIMUM',np.round(np.array(rows).min(axis=0),4))
if __name__=='__main__':main(sys.argv[-1])
