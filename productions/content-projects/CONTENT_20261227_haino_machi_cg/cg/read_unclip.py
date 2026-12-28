"""Local-space geometry for the two hands opening the pack in C25."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wire_probe import *
def verts(o):
    a=np.empty(len(o.vertices)*3,dtype='f')
    o.vertices.foreach_get('co',a)
    return a.reshape(-1,3)
def snapshot(tag):
    path=BUILD/tag/'25.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    def obj(stem):return s.objects[stem]
    hands=[obj('Glove and fingertip • '+c) for c in 'RL']
    pads=[obj('Load bearing pad • '+c) for c in 'RL']
    tape=[obj('Waistband • '+c) for c in 'RL']
    cl=[obj('Sternum clip • '+c) for c in ['socket','tongue']]
    hardware=[o for o in s.objects if o.name.startswith('D-ring •')]
    if not hardware:raise AssertionError(tag)
    rows=[]
    def transform(objects):
        p=np.asarray([tuple(tuple(x) for x in o.matrix_world) for o in objects])
        p[:,:3,3]*=1000.
        return p
    def skins(objects):
        return np.asarray([verts(o.data) if not o.data.shape_keys else
                    np.array([v.co[:] for v in o.data.shape_keys.key_blocks[f-1].data]) for o in objects],dtype='f')*1000.
    def rigid(o):
        vs=np.concatenate([samples(o1,dg,o.matrix_world.inverted()) for o1 in o.children if o1.type=='MESH'])
        return vs
    def projection():
        return np.asarray(s.camera.calc_matrix_camera(dg,x=1080,y=1920)@s.camera.matrix_world.inverted())
    fields=dict(source=sha(path),block=rigid(cl[0]),fork=rigid(cl[1]),ring=rigid(hardware[0]),
                ring_names=[o.name for o in hardware],
                zones=[[int(a.value) for a in o.data.attributes['Anatomical region'].data] for o in hands])
    for f in range(1,55):
        s.frame_set(f)
        rows.append(dict(hand=skins(hands),wrist=transform(hands),clip=transform(cl),
            belt=skins(tape),pad=skins(pads),guide=transform(hardware),project=projection()))
    out=CACHE/'cast'/f'unclip_{tag}.npz'
    fields.update({k:np.stack([p[k] for p in rows]) for k in rows[0]})
    if out.is_file():
        saved=np.load(out)
        assert all(np.array_equal(v,saved[k]) for k,v in fields.items())
    else:np.savez_compressed(out,**fields)
    print('SNAPSHOT',out.name,out.stat().st_size,fields['ring_names'],flush=True)
if __name__=='__main__':
    snapshot(sys.argv[-1])
