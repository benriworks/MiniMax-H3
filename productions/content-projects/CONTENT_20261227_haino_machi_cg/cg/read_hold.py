"""C24. Skin and trouser surfaces in the trunk frame, for offsetting the wrist."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from read_drape24 import OUT
from junction_probe import *

def read():
    src=BUILD/'mist04'/'24.blend'
    out=OUT/'hold.npz'
    if out.is_file():
        assert np.load(out)['scene']==sha(src)
        return
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    body=s.objects['Raglan • fleece']
    w=s.objects['L • wrist']
    hand=s.objects['Glove and fingertip • L']
    leg=s.objects['Cargo trousers • L']
    cuff=s.objects['Long cuff • folded']
    for q in [leg,cuff,hand,s.objects['Hood • slack and returned']]:
        coords=data(q.data,np.eye(4))
        print(q.name,q.parent.name,len(coords),'keys',len(q.data.shape_keys.key_blocks) if q.data.shape_keys else 0,
            'min max',np.round(1000*coords.min(0)),np.round(1000*coords.max(0)),flush=True)
    def coords(a,relative):
        o=a.evaluated_get(dg)
        return data(o.data,np.array(relative@o.matrix_world))
    wrists=[];pants=[];hands=[]
    for f in range(1,121):
        s.frame_set(f)
        inv=body.matrix_world.inverted()
        wc=inv@w.matrix_world
        wrists.append(np.array(wc))
        skin=coords(hand,w.matrix_world.inverted())
        trouser=coords(leg,inv)
        # Reuse corresponding vertices over all frames, including the web
        # between the fingers. The full meshes are tested in horizon_probe.
        if f==1:
            m=hand.evaluated_get(dg).data
            a=np.empty(len(skin),'f')
            m.attributes['Anatomical region'].data.foreach_get('value',a)
            cover=coords(cuff,w.matrix_world.inverted())
            print('Bounds mm',np.round(np.array([cover.min(0),cover.max(0),trouser.min(0),trouser.max(0)])*1000))
            for i in range(-6,5):
                z=skin[abs(a-i)<.4]
                if len(z):print('Range',i,len(z),np.round(z.min(0)*1000,1),np.round(z.max(0)*1000,1))
            ids=np.where(skin[:,1]<.006)[0][::6]
            t=faces(leg.evaluated_get(dg).data)
        if f in (1,51,120):print('Hold',f,skin.shape,trouser.shape,flush=True)
        hands.append(skin[ids])
        pants.append(trouser)
    pants=np.array(pants,'f')
    keep=(pants[:,:,2].max(0)>-.29)&(pants[:,:,0].max(0)>.039)
    triangles=t[np.all(keep[t],axis=1)]
    triangles=(np.cumsum(keep)-1)[triangles]
    np.savez_compressed(out,scene=sha(src),glove=np.array(hands,'f'),digits=a[ids],
        wrist=np.array(wrists,'f'),leg=pants[:,keep],triangles=triangles,cuff=cover[::3])
if __name__=='__main__':read()
