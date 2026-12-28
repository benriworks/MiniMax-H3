"""Render a portrait from real viewpoints, with a fixed light rig per pass.

The face and expression stay fixed. The arc passes through all five cameras
from the editable Blender file. Intermediate views are new Cycles renders.
No saved .blend, film source, head motion or actor material is overwritten.
"""
from pathlib import Path
import sys, math, time, os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reel import *

VIEWS=tuple(range(-84,85,3))
DEFAULTS={'color':40,'clay':24,'wire':26}
WIDTH=900
def home(label,n,look):
    assert label.isalnum() and look in DEFAULTS and n in (7,34)
    return CACHE/'cast'/'views'/label/f'C{n:02d}'/look

def positions(scene,mesh):
    from mathutils import Vector as V
    from actor_studio import CAMERAS
    orientation=mesh.matrix_world.to_quaternion()
    scale=sum(mesh.matrix_world.to_scale())/3
    anchor=mesh.matrix_world@V((0.,-.009,.019))-mesh.matrix_world.translation
    def view(angle):
        theta=math.radians(angle)
        a,b=math.sin(theta),math.cos(theta)
        position=anchor+orientation@(V((a,-b,.051))*scale*1.121)
        rotation=orientation@V((-a,b,-.051)).to_track_quat('-Z','Y')
        return position,rotation
    for deg,name in CAMERAS:
        p,q=view(deg)
        test=scene.objects[name]
        assert (test.location-p).length<.00002,(deg,p,test.location)
        assert abs(test.rotation_quaternion.dot(q))>.9999999,deg
        assert test.data.lens==96 and not test.data.dof.use_dof
    return view

def shoot(label,n,look,angles,quality,engine):
    import bpy
    from actor_studio import FACES,CAMERAS,MESH,target,status
    from model_plate import studio
    from renderlib import configure
    folder=home(label,n,look)
    folder.mkdir(parents=True,exist_ok=True)
    c=CUTS[n]
    info=jget(status(c,'release')/'checked.json')
    fn=target(c,'release')
    assert info['hash']==sha(fn) and info['source']==sha(c.scene)
    bpy.ops.wm.open_mainfile(filepath=str(fn),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    f=FACES[n][1]
    assert info['referenceFrame']==f and s.frame_current==f
    s.frame_set(f)
    configure(s,WIDTH if quality else 400,DEFAULTS[look] if quality else 5,engine)
    s.render.resolution_y=round(1.22*s.render.resolution_x)
    s.render.use_persistent_data=True
    m=s.objects[MESH]
    view=positions(s,m)
    assert len(m.data.vertices)==2606 and len(m.data.polygons)==4228
    if look!='color':
        studio(s,n,look=='wire',keep_lights=True)
        # Same studio lamps in all views. Reduce the white plaster exposure
        # and narrow its key to separate the lids and nasolabial folds.
        s.view_settings.exposure=-.702 if look=='wire' else -.91
        if look=='clay':
            s.objects['Soft light'].data.size*=.68
            s.objects['Reflection from the table'].data.energy*=.75
    cam=s.camera
    assert cam.parent and cam.rotation_mode=='QUATERNION'
    print('FIVE CAMERAS',c.ident,look,s.frame_current,flush=True)
    for angle in angles:
        assert angle in VIEWS
        cam.location,cam.rotation_quaternion=view(angle)
        bpy.context.view_layer.update()
        assert s.frame_current==f and s.camera==cam
        stem=f'{angle+84:03d}'
        out=folder/(stem+'.png')
        rec=folder/(stem+'.json')
        meta=dict(shot=c.ident,portrait=info['hash'],frame=f,angle=angle,look=look,
              dimensions=[s.render.resolution_x,s.render.resolution_y],
              spp=s.cycles.samples,device=s.cycles.device)
        if rec.is_file() or out.exists():
            assert jget(rec)==dict(**meta,sha256=sha(out))
            continue
        stamp=time.perf_counter()
        s.render.filepath=str(out)
        bpy.ops.render.render(write_still=True,scene=s.name)
        assert out.is_file()
        jput(rec,dict(**meta,sha256=sha(out)))
        print('VIEW',n,look,angle,stem,round(time.perf_counter()-stamp,2),flush=True)
    assert sha(fn)==info['hash']

if __name__=='__main__':
    if os.name=='nt':
        import ctypes
        api=ctypes.windll.kernel32
        api.GetCurrentProcess.restype=ctypes.c_void_p
        api.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
        if not api.SetPriorityClass(api.GetCurrentProcess(),0x4000):
            raise ctypes.WinError()
    label,mode,device,shots,looks,subset=sys.argv[sys.argv.index('--')+1:]
    assert mode in ('test','render')
    order=(0,-42,42,-84,84)
    angles=tuple(map(int,subset.split(','))) if subset!='all' else order+tuple(i for i in VIEWS if i not in order)
    for look in looks.split(','):
        for n in map(int,shots.split(',')):
            shoot(label,n,look,angles,mode=='render',device)
