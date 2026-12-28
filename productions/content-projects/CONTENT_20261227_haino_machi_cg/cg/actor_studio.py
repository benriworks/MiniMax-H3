"""A separate local portrait setup for studying the two performances.

The shot files themselves and their film grading stay unchanged. These two
portraits share the original 3D animation but use the registered character
sheet for the opposite cheek, with lights that the editor can move.
"""
from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector as V
import numpy as np
from reel import *
from delivery_scene import image_files,checksum
from renderlib import configure
from math import radians,sin,cos

CAMERAS=[(-84,'01   Profile R'),(-42,'02   Three quarter R'),(0,'03   Front'),(42,'04   Three quarter L'),(84,'05   Profile L')]
FACES={7:('Nagi',116),34:('Scientist',45)}
MESH='Performance • skin'
def target(c,edition):
    assert edition.isalnum()
    root=PROJ/'Portraits' if edition=='release' else CACHE/'cast/studio'/edition
    return root/f'Hai-no-Machi_{FACES[c.n][0]}_{JOB}.blend'
def status(c,edition):
    return QC/'model'/('portrait'+edition)/f'C{c.code}'
def set_home(s):
    for w in bpy.data.screens:
        for a in w.areas:
            if a.type=='VIEW_3D':
                v=a.spaces.active
                v.region_3d.view_perspective='CAMERA'
                v.region_3d.view_camera_zoom=3.
                v.overlay.show_overlays=False
                v.shading.type='SOLID'
                v.shading.color_type='MATERIAL'
                v.clip_start=.01;v.clip_end=1200
                v.camera=s.camera

def write(s,m,actor,c,f,hero,anchor,Q,scale,edition):
    path=target(c,edition)
    root=path.parent;root.mkdir(exist_ok=True,parents=True)
    if path.exists():raise FileExistsError(path)
    bpy.ops.file.make_paths_absolute()
    visible=set(actor.children_recursive)|{actor,hero}
    rig=bpy.data.collections.new('01   Five camera angles')
    lights=bpy.data.collections.new('02   Portrait lights')
    s.collection.children.link(rig)
    s.collection.children.link(lights)
    dolly=bpy.data.objects.new('Follow the head • translation',None)
    dolly.empty_display_size=.018
    rig.objects.link(dolly)
    root0=m.matrix_world.translation.copy()
    co=dolly.constraints.new('COPY_LOCATION')
    co.target=m
    bpy.context.view_layer.update()
    names=['Soft light','Separation','Light in the hair','Reflection from the table']
    for ob in list(s.objects):
        if ob in visible or ob==dolly:continue
        if ob.type=='LIGHT' and ob.name in names:
            lights.objects.link(ob);s.collection.objects.unlink(ob)
            ob.parent=dolly
            ob.location-=root0
        else:
            ob.hide_set(True)
    hero.name='06   Portrait lens source'
    hero.hide_set(True);hero.hide_render=True
    for yaw,name in CAMERAS:
        angle=radians(yaw)
        new=bpy.data.objects.new(name,hero.data.copy())
        rig.objects.link(new)
        new.parent=dolly
        new.location=anchor-root0+Q@(V((sin(angle),-cos(angle),.051))*scale*1.121)
        new.rotation_mode='QUATERNION'
        new.rotation_quaternion=Q@V((-sin(angle),cos(angle),-.051)).to_track_quat('-Z','Y')
        new.data.display_size=.032
        new.data.name=name+f'  •  {int(new.data.lens)} mm'
        new['view_degrees']=yaw
        if yaw==-42:s.camera=new
    s.frame_set(f)
    s.name='Portrait • '+FACES[c.n][0]
    s['presentation_source']=c.ident
    s['presentation_scene_hash']=sha(c.scene)
    s['reference_frame']=f
    s['studio']='Portrait lighting and reusable skin. See Shots for the film camera.'
    s['camera_tip']='Select a camera in 01 and use Ctrl Numpad 0. Render a still with F12.'
    s.render.filepath='//../Renders/Portraits/'+FACES[c.n][0]+'/'
    s.render.use_overwrite=False
    s.render.use_placeholder=False
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.use_motion_blur=False
    bpy.context.view_layer.objects.active=m
    m.select_set(True)
    set_home(s)
    from preview_visibility import sync_scene
    sync_scene(s)
    for item in image_files():
        if not item.packed_file:
            assert Path(bpy.path.abspath(item.filepath)).is_file()
            item.pack()
        h=checksum(item)
        hint='//Packed/'+h[:16]+Path(item.filepath).suffix
        if isinstance(item,bpy.types.Image):
            item.filepath_raw=hint
            for t in item.packed_files:
                if not t.is_property_readonly('filepath'):t.filepath=hint
        else:item.filepath=hint
        assert checksum(item)==h
    assert not bpy.data.volumes
    before={o.name:checksum(o) for o in image_files()}
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False,check_existing=False)
    verify(c,edition,before)

def verify(c,edition,before=None):
    fn=target(c,edition)
    bpy.ops.wm.open_mainfile(filepath=str(fn),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    name,frame=FACES[c.n]
    assert s['presentation_source']==c.ident and s['presentation_scene_hash']==sha(c.scene)
    assert s.frame_current==s['reference_frame']==frame and s.frame_end==c.length and s.frame_start==1
    assert s.camera==s.objects[CAMERAS[1][1]]
    from preview_visibility import drift
    assert not drift(s),list(drift(s))[:4]
    assert s.render.fps==24 and s.render.resolution_percentage==100
    assert s.render.filepath.startswith('//') and s.cycles.device=='CPU'
    assert not bpy.data.volumes and not bpy.data.movieclips and not bpy.data.libraries and not bpy.data.sounds and not bpy.data.texts
    packs={o.name:checksum(o) for o in image_files()}
    assert packs and all(o.filepath.replace(chr(92),'/').startswith('//Packed/') for o in image_files())
    if before:assert all(before[k]==v for k,v in packs.items())
    for p in bpy.utils.blend_paths(packed=False):
        if not p:continue
        q=Path(bpy.path.abspath(p)).resolve()
        assert 'essentials_brushes' in q.name and q.is_relative_to(Path(bpy.app.binary_path).parent),p
    m=s.objects[MESH]
    assert m['Character reference'] in packs.values()
    assert len(m.data.vertices)==2606 and len(m.data.polygons)==4228
    assert len(m.data.shape_keys.key_blocks)==120
    assert not m.hide_render and not m.hide_get()
    assert 'Original cast portrait' in m.data.uv_layers
    for deg,cam in CAMERAS:assert s.objects[cam]['view_degrees']==deg
    err=[]
    for k in range(1,c.length+1):
        s.frame_set(k)
        assert not m.hide_render
        centre=m.matrix_world.translation
        assert np.isfinite(np.array(centre)).all()
        diff=(s.objects['Follow the head • translation'].matrix_world.translation-centre).length
        err.append(diff)
        assert diff<.00002
        for _,cam in CAMERAS:
            offset=s.objects[cam].matrix_world.inverted()@centre
            assert -.075<offset.x<.075 and abs(offset.y)<.08 and -1.7<offset.z<-.78
    s.frame_set(frame)
    report=status(c,edition)
    report.mkdir(parents=True,exist_ok=True)
    stats=dict(shot=c.ident,character=name,hash=sha(fn),source=s['presentation_scene_hash'],imageCount=len(packs),
               bytes=fn.stat().st_size,checkedFrames=len(err),maxTrackingErrorM=max(err),controls=len(m.data.shape_keys.key_blocks),
               cameras=list(map(list,CAMERAS)),referenceFrame=frame,external=[],schema='portrait.1')
    record=report/'checked.json'
    if record.exists():assert stats==jget(record)
    else:jput(record,stats)
    print('CHECK',c.ident,name,len(packs),'images',len(err),'frames',max(err),flush=True)


def render(c,edition,selection,width,spp,dev,rel):
    assert rel.isalnum()
    ctx=status(c,edition)
    record=jget(ctx/'checked.json')
    path=target(c,edition)
    assert record['hash']==sha(path)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    configure(s,width,spp,dev)
    s.render.resolution_y=round(1.22*width)
    for f,yaw in selection:
        assert 0<f<=c.length
        s.frame_set(f)
        camera=s.objects[dict(CAMERAS)[yaw]]
        s.camera=camera
        parent=ctx/rel
        parent.mkdir(parents=True,exist_ok=True)
        fn=parent/f'f{f:03d}-{yaw:+04d}.png'
        meta=fn.with_suffix('.json')
        data=dict(shot=c.ident,portrait=record['hash'],frame=f,angle=yaw,resolution=[width,s.render.resolution_y],spp=spp,device=s.cycles.device)
        if fn.is_file():
            assert jget(meta)==dict(**data,sha256=sha(fn))
            continue
        s.render.filepath=str(fn)
        bpy.ops.render.render(write_still=True,scene=s.name)
        jput(meta,dict(**data,sha256=sha(fn)))
        print('PORTRAIT',c.n,f,yaw,fn.name,flush=True)

if __name__=='__main__':
    import casting_photos
    action,edition,shots,*args=sys.argv[sys.argv.index('--')+1:]
    for n in map(int,shots.split(',')):
        c=CUTS[n]
        if action=='pack':
            casting_photos.shoot('stage'+edition,n,FACES[n][1],[],1200,48,'cpu',int(args[0]),edition)
        elif action=='verify':verify(c,edition)
        elif action=='render':
            label,width,spp,dev,times,angles=args
            frames=[FACES[n][1]] if times=='ref' else list(map(int,times.split(',')))
            yaws=[x[0] for x in CAMERAS] if angles=='all' else list(map(int,angles.split(',')))
            render(c,edition,[(k,a) for k in frames for a in yaws],int(width),int(spp),dev,label)
        else:raise ValueError(action)
