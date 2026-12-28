"""Identify which visible triangles belong to Nagi in shots 26, 31 and 32.
Hardware-independent CPU raster for fit diagnostics in a 405 x 720 proxy.
This survey omits transparency, mist, secondary rays and motion blur.
"""
import ctypes,tempfile
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import numpy as np
import bpy
from collections import Counter

def group(o):
    if o.get('Ash grey seal'):return 9
    name=o.name
    if name.startswith(('Performance •','Pinna','Mastoid','Neck')):return 1
    if name.startswith(('Brow and temples','Supercilium','Eyelash','Sclera','Tear','Lower glint','Tarsal')):return 2
    if name.startswith(('Sweatshirt','Hood','Pullov','Cowl','Gathered','Crossed','Rolled hood','Turned hood','Relay pocket',
                         'Loose cord','Hip','Cord','Overlocked','Lockstitched','Stitch','Woven tag')):return 3
    if name.startswith(('Fleece','Elastic • sleeve','Sleeve •')):return 4
    if name.startswith(('Turned-up','Elastic • arm','Cuff')):return 5
    if name.startswith(('Lug','Eyelet','Ankle','Quarter','Toe','Lace','Tread','Flat lace','Heel','White midsole','Pull loop',
                         'Sole','Rolled collar','Tongue','Bow','Stitch • sole','Leather','Breather')):return 6
    if name.startswith(('Cargo trouser','Elastic • leg','Trouser')):return 7
    if name.startswith(('Glove','Hand •')):return 8
    if name.startswith(('Brushed nickel','Elastic strap','Face seal','Filter','Screen','Tapered cartridge','Mask','Clip','Moulding','Slot',
            'Seal','Band clasp','Binding','Edge of strap','Embossed breathing','Honeycomb','Valve','Harness','Retainer','Strap clamp',
            'Metal bridge','Raised vent','Recess','Rivet','Silicone nose','Steel detail')):return 9
    if name.startswith(('Fringe •','Groom foundation','Swept crown','Layered taper','Stray hair','Wind strands',
                         'Damp hairs','Locks','Temple locks')):return 10
    return 11

def engine():
    ptr=ctypes.c_void_p
    i=ctypes.c_int
    cpp=Path(__file__).with_name('silhouette.cpp')
    dll=Path(tempfile.gettempdir())/'silhouette'/sha(cpp)[:12]/'silhouette.dll'
    paint=ctypes.CDLL(str(dll)).paint
    paint.argtypes=[i,i,ptr,ptr,ptr,i,i,ptr,i,ptr]
    paint.restype=None
    return paint

def layers(s,dg,paint,chosen,W=405,H=720):
    cam=s.camera.evaluated_get(dg)
    mat=cam.calc_matrix_camera(dg,x=1080,y=1920)@cam.matrix_world.inverted()
    depth=np.zeros((H,W),'f')
    labels=np.zeros((H,W),np.uint8)
    for o,group_id in chosen:
        g=o.evaluated_get(dg)
        curve=g.type=='CURVE'
        try:
            m=g.to_mesh() if curve else g.data
            if m is None or not m.vertices or not m.polygons:continue
            lens=np.asarray(mat@g.matrix_world,order='C',dtype='f')
            v=np.empty((len(m.vertices),3),'f')
            m.vertices.foreach_get('co',v.ravel())
            idx=np.empty((len(m.loop_triangles),3),np.int32)
            m.loop_triangles.foreach_get('vertices',idx.ravel())
            paint(W,H,depth.ctypes.data,labels.ctypes.data,lens.ctypes.data,group_id,len(v),v.ctypes.data,len(idx),idx.ctypes.data)
        finally:
            if curve:g.to_mesh_clear()
    return labels,depth

def capture(n,tag,test=False):
    p=BUILD/tag/f'{n:02d}.blend'
    out=CACHE/'cast'/f'plant_id_{n:02d}_{tag}.npz'
    if test:out=out.with_stem(out.stem+'_test')
    if out.exists():raise FileExistsError(out)
    paint=engine()
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    root=s.objects['Motion • nagi']
    chosen=[(o,group(o)) for o in root.children_recursive if o.type in ('MESH','CURVE') and not o.hide_render and o.visible_camera]
    if n==26:
        chosen.extend((o,12) for o in s.objects['Motion • soldier'].children_recursive
               if o.type in ('MESH','CURVE') and not o.hide_render and o.visible_camera)
    print('SUBJECTS',n,len(chosen),Counter(k for o,k in chosen),flush=True)
    W,H=405,720
    masks=[]
    fs=sorted(set(range(1,121,8))|{16,40,59,83,100,119,120})
    if test:
        fs=sorted(int(c.stem) for c in (DAILY/tag/f'{n:02d}').glob('????.png'))
        if not fs:raise FileNotFoundError(tag)
    for f in fs:
        s.frame_set(f)
        labels,_=layers(s,dg,paint,chosen,W,H)
        if f in [1,59,120]:print('FRONT',n,f,np.bincount(labels.ravel()),flush=True)
        assert (labels!=0).sum()>2107
        masks.append(labels)
    np.savez_compressed(out,scene=sha(p),index=fs,masks=masks,triangles=sha(Path(__file__).with_name('silhouette.cpp')))
    print('SAVED',out.name,len(masks),flush=True)
if __name__=='__main__':
    for cut in sys.argv[sys.argv.index('--')+1:]:
        n,tag,*mode=cut.split(':')
        capture(int(n),tag,mode==['test'])
