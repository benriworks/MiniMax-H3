"""Store self-contained, editable shots and verify a fresh re-open in Blender.
Reads production .blend files only. Never packs an animated VDB sequence.
"""
from pathlib import Path
import sys,os,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from reel import *
from portable_cache import SEQ
from renderlib import configure

def stamp(c):
    return 'C'+c.code+'_'+c.tag

def directory(test):
    return (CACHE/'edit'/JOB/'scene-test-b' if test else PROJ)/'Shots'

def image_files():
    for o in list(bpy.data.images)+list(bpy.data.fonts):
        if not o.filepath or o.filepath=='<builtin>':continue
        if isinstance(o,bpy.types.Image) and o.source!='FILE':continue
        yield o

def checksum(o):
    p=o.packed_file
    assert p is not None and p.size>0,(o.name,o.filepath)
    return hashlib.sha256(p.data).hexdigest()

def in_scene(c):
    s=bpy.context.scene
    assert s['version']==c.tag and s['v08_inclusive_start']==c.start and s['v08_exclusive_end']==c.stop
    assert s.render.fps==24 and s.render.fps_base==1. and (s.frame_start,s.frame_end)==(1,c.length)
    assert s.camera is not None and not bpy.data.libraries
    assert s.sequence_editor is None and not bpy.data.texts
    return s

def configured(c):
    s=in_scene(c);r=s.render
    assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(1080,1920,100)
    assert r.engine=='CYCLES' and s.cycles.samples==c.spp and s.cycles.device=='CPU'
    assert r.filepath.startswith('//') and not r.use_border
    assert r.image_settings.file_format=='PNG'
    # A zero in render.json means no command line override. Shots 02 and
    # 18 carry their own camera exposure settings in the source scene.
    expected={2:.347,18:.398}.get(c.n,0.)
    actual=r.motion_blur_shutter if r.use_motion_blur else 0.
    assert abs(actual-expected)<1.e-5,(c.ident,actual,expected)
    assert not bpy.data.movieclips and not bpy.data.sounds
    return s

# Blender records the source filename even on local data imported via Append.
# Only retire this hint on the two self-contained profile rigs. Linked data,
# an unrecognised origin or an unpacked image is an error.
def local_head(c,s):
    if c.n not in (10,27):return
    raw=CACHE/'cast'/'rigs'/f'profile_{c.n}_x1.blend'
    assert raw.is_file() and not bpy.data.libraries
    fields=[]
    for ob in bpy.data.user_map():
        source=ob.library_weak_reference
        if not source or not source.filepath:continue
        if Path(bpy.path.abspath(source.filepath)).resolve()!=raw.resolve():continue
        assert ob.library is None and ob.override_library is None
        assert ob.id_type in {'IMAGE','MATERIAL','MESH','CURVE','COLLECTION','NODETREE'}
        if ob.id_type=='IMAGE':checksum(ob)
        fields.append((ob.id_type,ob.name,source.id_name))
        source.filepath=''
    assert fields and any(i[0]=='COLLECTION' and i[1].startswith('Head • ') for i in fields)
    s['rig_origin']=raw.name
    s['rig_origin_sha256']=sha(raw)
    s['local_rig_ids']=len(fields)
    s['local_rig_id_digest']=hashlib.sha256(json.dumps(sorted(fields)).encode()).hexdigest()
    print('Appended data already local',raw.name,len(fields),'IDs',flush=True)

def confirm_head(c,s):
    if c.n not in (10,27):return {}
    fields=[]
    for ob in bpy.data.user_map():
        source=ob.library_weak_reference
        if not source or source.filepath:continue
        assert ob.library is None and ob.override_library is None
        fields.append((ob.id_type,ob.name,source.id_name))
    assert len(fields)==s['local_rig_ids']
    assert hashlib.sha256(json.dumps(sorted(fields)).encode()).hexdigest()==s['local_rig_id_digest']
    assert s['rig_origin']==f'profile_{c.n}_x1.blend'
    return {k:s[k] for k in ('rig_origin','rig_origin_sha256','local_rig_ids','local_rig_id_digest')}

# Two already rendered takes retained their predecessor's label. The
# frame manifest and the linked fitting data identify them unambiguously.
# Future captures write 'version' before saving in both builders.
INHERITED={
    '35_weep5':('still7','Blink study','4605ec7ce19f9ad95d78f93356da8137ca88a0fff0dd439afd00f8c5dd0e7bcc'),
    '26_drain7':('sideH','Plant fit source','8ab533c86fd71d8e2adcf660623ce5958ff164532a3c595aa41a6c47a5d6be30')
}
def identify(c):
    s=bpy.context.scene
    if s['version']==c.tag:return
    if c.ident not in INHERITED:raise ValueError((c.ident,s['version']))
    prior,key,expected=INHERITED[c.ident]
    source=BUILD/prior/(c.code+'.blend')
    manifest=jget(c.slate)
    if not (s['version']==prior and expected==sha(c.scene)==manifest['project_sha']
            and manifest['status']=='checked' and manifest['requested']['revision']==c.tag
            and manifest['requested']['shot']==c.n and s[key]==sha(source)):
        raise ValueError('Unconfirmed source take '+c.ident)
    print('Verified inherited label',prior,c.tag,key,flush=True)
    s['source_version_label']=prior
    s['version']=c.tag

def pack(c,path,test):
    bpy.ops.wm.open_mainfile(filepath=str(c.scene),load_ui=False,use_scripts=False)
    # Restore bundled brush paths before changing the number of parent
    # directories in the copy. Media dependencies are remapped below.
    bpy.ops.file.make_paths_absolute()
    identify(c)
    s=in_scene(c)
    configure(s,1080,c.spp,'cpu')
    s.frame_set(1)
    s.render.filepath='//../Renders/'+stamp(c)+'/'
    s.render.use_border=False
    s.render.use_crop_to_border=False
    s.render.use_overwrite=False
    s.render.use_placeholder=False
    s.render.use_file_extension=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s['production_archive']=JOB+' / '+stamp(c)
    s['base_sha256']=sha(c.scene)
    s['picture_range']=tc(c.start)+' - '+tc(c.stop-1)
    s['renderer_note']='Raw plate, before the timing cards, broadcast captions and colour grade'
    s['audio_note']='Master soundtrack is in the main video edit'
    s['blender_version']=bpy.app.version_string
    for o in image_files():
        if not o.packed_file:
            infile=Path(bpy.path.abspath(o.filepath))
            assert infile.is_file(),infile
            o.pack()
        digest=checksum(o)
        name=Path(o.filepath).name
        ref='//Packed/'+digest[:10]+'_'+name
        if isinstance(o,bpy.types.Image):
            o.filepath_raw=ref
            for p in o.packed_files:
                if not p.is_property_readonly('filepath'):p.filepath=ref
        else:
            o.filepath=ref
        assert checksum(o)==digest
    local_head(c,s)
    for vol in bpy.data.volumes:
        assert vol.is_sequence and vol.frame_duration==120 and not vol.packed_file
        original=Path(bpy.path.abspath(vol.filepath)).resolve()
        assert original.name=='fog_0001.vdb' and original.parent.name==SEQ[c.n]
        moved=PROJ/'FX'/SEQ[c.n]/original.name
        assert moved.exists() and sha(moved)==sha(original)
        vol.filepath='//'+Path(os.path.relpath(moved,path.parent)).as_posix()
    # Match the editor view to the camera on all layouts. Leave hidden
    # helper meshes and all keyed actions available to the editor.
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                space=a.spaces.active
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=3.
                space.overlay.show_overlays=False
                space.shading.type='SOLID'
                space.shading.color_type='MATERIAL'
                space.clip_end=1200;space.clip_start=.01
                space.camera=s.camera
    from preview_visibility import sync_scene
    sync_scene(s)
    configured(c)
    contents={o.name:checksum(o) for o in image_files()}
    assert not path.exists(),path
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False,check_existing=False)
    return contents

def validate(c,path,contents=None,volumes=False):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=configured(c)
    from preview_visibility import drift
    unaligned=drift(s)
    if unaligned:raise ValueError('Viewport disagrees with render flags: '+str(list(unaligned.items())[:5]))
    assert s['base_sha256']==sha(c.scene)
    images={o.name:checksum(o) for o in image_files()}
    if contents is not None:
        assert all(contents[n]==v for n,v in images.items()),'Packed data changed after reopening'
    assert all(o.filepath.replace(chr(92),'/').startswith('//Packed/') for o in image_files()),[o.filepath for o in image_files()]
    pack={'source_sha256':s['base_sha256'],'tag':c.tag,'shot':c.n,
        'blender':bpy.app.version_string,'destination_sha256':sha(path),
        'filesize':path.stat().st_size,'objects':len(s.objects),'mesh_count':len(bpy.data.meshes),'visibility_repairs':s.get('studio_visibility_repairs',0),
        'cameras':len(bpy.data.cameras),'actions':len(bpy.data.actions),'armatures':len(bpy.data.armatures),
        'key_blocks':sum(len(q.key_blocks) for q in bpy.data.shape_keys),
        'motion_blur_shutter':round(s.render.motion_blur_shutter,6) if s.render.use_motion_blur else 0.,
        'packed':len(images),'frames':c.length,'volumes':len(bpy.data.volumes)}
    if 'source_version_label' in s:
        old,field,known=INHERITED[c.ident]
        assert old==s['source_version_label'] and s['base_sha256']==known
        assert s[field]==sha(BUILD/old/(c.code+'.blend'))
        pack.update(inherited_label=old,prior_sha256=s[field])
    pack.update(confirm_head(c,s))
    external=[]
    for value in bpy.utils.blend_paths(packed=False):
        if not value:continue
        p=Path(bpy.path.abspath(value)).resolve()
        # Some versions of Blender enumerate the application's default brush library.
        if 'essentials_brushes' in p.name and p.suffix=='.blend' and p.is_relative_to(Path(bpy.app.binary_path).parent):continue
        assert value.startswith('//') and p.is_file() and p.is_relative_to(PROJ),value
        external.append(p.relative_to(PROJ).as_posix())
    pack['external']=external
    assert bool(external)==(c.n in SEQ),(external,c.n)
    dg=bpy.context.evaluated_depsgraph_get()
    for f in [1,c.length//2,c.length]:
        s.frame_set(f)
        cam=s.camera.evaluated_get(dg)
        assert cam.data.lens>0 and all(math.isfinite(v) for row in cam.matrix_world for v in row)
        for obj in s.objects:
            if obj.type!='VOLUME':continue
            sample=obj.evaluated_get(dg).data
            assert not sample.packed_file and sample.grids.load()
            assert Path(sample.grids.frame_filepath).resolve()==PROJ/'FX'/SEQ[c.n]/f'fog_{f:04d}.vdb'
    if c.n in SEQ and volumes:
        from fog_probe import volume_file
        volume_file(path,stamp(c),c.n)
        pack['sequence_read_checks']=120
    print('CHECKED',c.ident,pack['objects'],'objects',pack['packed'],'packed',external,flush=True)
    return pack

def main(args):
    test='--test' in args
    validate_only='--read' in args
    all_grids='--volume' in args
    out=directory(test)
    out.mkdir(exist_ok=True,parents=True)
    qc=QC/('portable-tests' if test else 'portable')
    qc.mkdir(exist_ok=True,parents=True)
    selected=[]
    for x in args:
        if x.startswith('--'):continue
        for field in x.split(','):
            ids=list(map(int,field.split('-')))
            selected+=list(range(ids[0],ids[-1]+1))
    assert selected and all(1<=i<=36 for i in selected)
    for n in selected:
        c=CUTS[n]
        if not test:assert c.checked(True),c.ident
        target=out/(stamp(c)+'.blend')
        expected=None
        if not target.is_file() and not validate_only:expected=pack(c,target,test)
        detail=validate(c,target,expected,all_grids)
        jput(qc/(stamp(c)+'.json'),detail)
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:])
