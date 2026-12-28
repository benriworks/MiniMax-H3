"""Controller relative to desk and hand. Object coordinates, in mm."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from switch_probe import *

def obb(p,center,half):
    d=np.abs(p-center)-half
    return np.linalg.norm(np.maximum(0,d),axis=1)+np.minimum(0,d.max(axis=1))

def probe(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'30.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    prop=s.objects['Control pendant'];table=s.objects['Metal panel']
    wrist=s.objects['R • wrist']
    fingers=[[o for o in wrist.children_recursive if o.name.startswith('Digit') and o.parent.name.startswith(n)] for n in ['Index','Middle','Ring','Little','Thumb']]
    fingers.append([o for o in wrist.children_recursive if o.name.startswith(('Thenar','Palm'))])
    shape=np.array([[(max(v.co[i] for v in table.data.vertices)-min(v.co[i] for v in table.data.vertices))*500. for i in range(3)]])
    out=ROOT/'qa'/'contact';out.mkdir(parents=True,exist_ok=True)
    results=[]
    for f in range(1,121):
        s.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        inv=prop.matrix_world.inverted();desk=table.matrix_world.inverted()
        allp=[np.concatenate([samples(o,dg,inv) for o in group]) for group in fingers]
        hand=np.concatenate(allp)
        vert=np.concatenate([samples(o,dg,desk) for o in prop.children if o.type=='MESH'])
        case=[obb(p,[-.17,0,1],[38.705,67.5,15.5]).min() for p in allp]
        btn=(np.linalg.norm((hand-[0,-27,24])/[17,17,9],axis=1)-1).min()*9
        reach=obb(vert,[0,0,0],shape).min()
        t=np.array(desk@prop.matrix_world,dtype=np.float64)
        h=obb(hand@t[:3,:3].T+t[:3,3]*1000,[0,0,0],shape).min()
        results.append([f,*case,btn,reach,h])
        if f%6==1 or f==120:print('GRIP',f,' '.join('%5.2f'%v for v in results[-1][1:]))
    print('MIN',np.min(results,axis=0).round(3))
    np.savetxt(out/('pendant-'+tag+'.csv'),results,fmt='%.4f',delimiter=',',header='frame,index,middle,ring,little,thumb,palm,button,case_desk,hand_desk')
if __name__=='__main__':probe(sys.argv[-1])
