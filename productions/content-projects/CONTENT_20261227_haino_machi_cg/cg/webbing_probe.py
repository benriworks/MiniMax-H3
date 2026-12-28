"""Which section of a load-bearing band is making contact?"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cloth_probe import *
from switch_probe import world_to_camera_view
def bands(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'09.blend'),load_ui=False,use_scripts=False)
    sc=bpy.context.scene;S=sc.objects
    body=S['Chest • pitch, roll, twist']
    kit=S['Pack • canopy']
    fcs=['Expression | nagi','Sleeve • R','Sleeve • L','Sweatshirt','Canopy • padded case']
    dg=bpy.context.evaluated_depsgraph_get()
    for f in (1,27,29,31,32,33,35,37,40,43,49,57,83,106,120):
        sc.frame_set(f)
        others={k:colliders(S[k],dg) for k in fcs}
        for label in ['R','L']:
            o=S['Shoulder webbing • '+label]
            sk=o.data.shape_keys
            raw=sk.key_blocks[f-1].data
            arr=np.empty(len(raw)*3,dtype='f');raw.foreach_get('co',arr)
            arr=arr.reshape(-1,14,3).mean(1)
            spacing=np.linalg.norm(np.diff(arr,axis=0),axis=1)*1000
            ctl=V(arr[0]);diff=kit.matrix_world.inverted()@ctl
            print(f,label,'TIME',sk.eval_time,'relative to pack',np.round(diff*1000).astype(int),'gap dx',round(spacing.max()),spacing.argmax())
            if label=='L' and f in (32,33,37):
                r=S['Face • nagi'].matrix_world.translation
                clip=np.linalg.norm(arr-r[:],axis=1)
                print('Path: nearest to head',np.argmin(clip))
                q=np.array([(v[0]*270,(1-v[1])*480) for v in (world_to_camera_view(sc,sc.camera,V(pt)) for pt in arr)])
                print(np.rint(q[::2]).astype(int).T)
            tree=colliders(o,dg)
            for k,ob in others.items():
                a=tree.overlap(ob)
                if k==fcs[-1] and len(a)>0:continue
                if not len(a) and k!=fcs[-1]:continue
                print(' ',k,len(a),[min(a)[0],max(a)[0]] if a else '-')
if __name__=='__main__':bands(sys.argv[-1])
