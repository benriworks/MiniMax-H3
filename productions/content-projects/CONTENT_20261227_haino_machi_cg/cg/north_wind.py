"""Rebuild the 23 original C24 wind and collar elements from their saved geometry.

Scene r65h is a local negative and is never modified. The current C24 can also
be rendered or edited directly, without this intermediate construction library.
"""
from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage import *
REF=BUILD/'r65h'/'24.blend'
ARCHIVE='0f10566698a2b9b05644ea4a2fa66a2281a8c64d21f5dba104d7bf21e308eb1a'
LIB=CACHE/'cast'/'rigs'/'north_wind_r65h.blend'
META=LIB.with_suffix('.json')
BASE=('Gathered collar','Hood • pull back','Rolled hood seam')
PARTS=['Neck rib','Pooled hood']+[a+suffix for a in ('Fold binding','Rolled neckline','Seam','Topstitch • raglan') for suffix in ('','.001')]
PARTS+=['Squall • locks'+(f'.{j:03d}' if j else '') for j in range(13)]

def extract():
    if LIB.exists() or META.exists():raise FileExistsError(LIB)
    assert sha(REF)==ARCHIVE
    bpy.ops.wm.open_mainfile(filepath=str(REF),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(1)
    d={'scene':ARCHIVE,'items':{},'visibility':{}}
    for k in BASE:
        m=s.objects[k]
        d['visibility'][k]=[m.hide_render,m.hide_viewport,m.hide_get()]
    selected=set()
    for k in PARTS:
        m=s.objects[k]
        assert m.parent and m.parent.name in ('Chest • pitch, roll, twist','Face • nagi')
        d['items'][k]={'parent':m.parent.name,'mats':[slot.name for slot in m.material_slots]}
        m.parent=None
        selected.add(m)
    LIB.parent.mkdir(exist_ok=True,parents=True)
    bpy.data.libraries.write(str(LIB),selected,path_remap='NONE',fake_user=False,compress=True)
    d['library']=sha(LIB)
    jput(META,d)
    print('C24 extracted',len(selected),d['library'],LIB.stat().st_size)

def dress(a):
    if Set.shot!=24:raise ValueError('C24 only')
    src=jget(META)
    assert src['scene']==ARCHIVE and sha(LIB)==src['library']
    assert not any(k in Set.scene.objects for k in PARTS)
    assert a.face.name=='Face • nagi'
    for name,vis in src['visibility'].items():
        ob=Set.scene.objects[name]
        ob.hide_render,ob.hide_viewport=vis[:2]
        if vis[2]:ob.hide_set(True)
    with bpy.data.libraries.load(str(LIB),link=False) as (avail,request):
        assert set(avail.objects)==set(PARTS)
        request.objects=PARTS.copy()
    for ob in request.objects:
        dat=src['items'][ob.name]
        Set.group.objects.link(ob)
        ob.parent=Set.scene.objects[dat['parent']]
        for slot,k in zip(ob.material_slots,dat['mats'],strict=True):
            if slot.name!=k:slot.material=bpy.data.materials[k]
        assert ob.library is None

def signature(s):
    objs=[s.objects[k] for k in PARTS]
    dg=bpy.context.evaluated_depsgraph_get()
    hashes=[];nv=0
    for frame in range(1,121):
        s.frame_set(frame)
        h=hashlib.sha256()
        for original in objs:
            obj=original.evaluated_get(dg)
            assert obj.parent is not None and not obj.hide_render and obj.library is None
            h.update(str((obj.name,obj.parent.name,[m.name for m in obj.material_slots])).encode())
            h.update(np.asarray(obj.matrix_world,dtype='<f4').tobytes())
            mesh=obj.to_mesh()
            try:
                v=np.empty(len(mesh.vertices)*3,dtype='<f4')
                mesh.vertices.foreach_get('co',v)
                h.update(v.tobytes())
                nv+=len(mesh.vertices)
            finally:obj.to_mesh_clear()
        hashes.append(h.hexdigest())
    return hashes,nv

def test():
    from film import make
    assert sha(REF)==ARCHIVE
    bpy.ops.wm.open_mainfile(filepath=str(REF),load_ui=False,use_scripts=False)
    a=signature(bpy.context.scene)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=make(24)
    b=signature(s)
    compare=[k+1 for k,(u,v) in enumerate(zip(a[0],b[0])) if u!=v]
    print('Rebuild',len(s.objects),'objects',b[1],'vertex samples. Mismatched frames',len(compare),compare[:10],flush=True)
    assert not compare and a[1]==b[1] and len(s.objects)==1091
    jput(ROOT/'qa'/'v01'/'rebuild_24.json',dict(original=ARCHIVE,library=sha(LIB),parts=PARTS,
         vertices=b[1],hashes=b[0],scope='Reconstructed r65h clothing and hair subset, evaluated on frames 1..120.'))
if __name__=='__main__':{'extract':extract,'check':test}[sys.argv[-1]]()
