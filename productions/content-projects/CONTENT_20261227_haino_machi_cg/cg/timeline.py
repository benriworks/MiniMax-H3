"""Build and re-open the 36 graded movie strips in Blender's Video Editing workspace."""
from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from reel import *

def check_media(base,meta):
    assert meta['fps']==FPS and meta['frames']==TOTAL
    if meta['complete']:
        assert [u['id'] for u in meta['clips']]==list(range(1,37))
    for u in [meta['mix'],*meta['clips']]:
        p=base/'Media'/u['file']
        assert p.is_file() and p.stat().st_size==u['bytes'] and sha(p)==u['sha256']
    assert meta['mix']['aac_payload']==TRACK and meta['mix']['samples']==TOTAL*2000

def prepare():
    bpy.ops.wm.read_factory_settings(use_empty=True,app_template='Video_Editing')
    s=bpy.context.scene
    s.name='灰の街 ｜ 3DCG v01'
    s.frame_start=1;s.frame_end=TOTAL
    s.sync_mode='AUDIO_SYNC'
    r=s.render
    r.fps=24;r.fps_base=1.;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=100
    r.pixel_aspect_x=1.;r.pixel_aspect_y=1.
    r.dither_intensity=0.;r.use_compositing=False;r.use_sequencer=True
    r.filepath='//../Renders/Edit/Hai-no-Machi_Timeline_'
    r.use_overwrite=False;r.use_placeholder=False
    r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
    f=r.ffmpeg;f.format='MPEG4';f.codec='H264';f.constant_rate_factor='PERC_LOSSLESS';f.ffmpeg_preset='GOOD'
    f.video_bitrate=23500;f.gopsize=48
    f.audio_codec='AAC';f.audio_mixrate=48000;f.audio_bitrate=256;f.audio_channels='STEREO'
    s.display_settings.display_device='sRGB';s.view_settings.view_transform='Standard'
    s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
    s.sequencer_colorspace_settings.name='sRGB'
    return s

def pack(base,meta,path):
    s=prepare()
    se=s.sequence_editor or s.sequence_editor_create()
    m=meta['mix']['file']
    tr=se.strips.new_sound(name='灰の街 ｜ 原版音声 48kHz',filepath=str(base/'Media'/m),channel=1,frame_start=1)
    assert tr.content_duration==TOTAL,(tr.content_duration,tr.duration)
    tr.volume=1.;tr.color_tag='COLOR_04';tr.show_waveform=True
    tr.select=False
    for item in meta['clips']:
        n=item['id']
        label=f'{n:02d}  {item["title"]}'
        x=se.strips.new_movie(name=label,filepath=str(base/'Media'/item['file']),channel=2,
            frame_start=item['start'],fit_method='ORIGINAL')
        x.select=False
        x.color_tag='COLOR_'+('05' if n<=12 else '03' if n<19 else '06' if n<=21 else '04' if n<=24 else '02' if n<31 else '01' if n<=32 else '07')
        assert x.content_duration==item['frames'] and x.right_handle==item['stop'],(x.name,x.content_duration,x.right_handle)
        # Keep per-cut labels short enough to read without covering the next strip.
        s.timeline_markers.new(f'{n:02d}',frame=item['start'])
    print('CHANNELS',[(i,ch.name) for i,ch in enumerate(se.channels[:4])],flush=True)
    se.channels[1].name='原音'
    se.channels[2].name='3DCG'
    s['source_film']='灰の街 | v08'
    s['grade']='Baked shot grades, timing cards and captions'
    s['mix']='48 kHz stereo, 8 592 000 samples after AAC padding removal'
    s['start_code']='00:00:00:00'
    s.frame_set(1)
    att=bpy.context
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='FILE_BROWSER':
                area.type='TEXT_EDITOR'
                note=bpy.data.texts.get('編集ガイド.txt') or bpy.data.texts.new('編集ガイド.txt')
                note.write('灰の街 ｜ 3DCG v01\n\n24 fps　縦 1080 × 1920\n1 ～ 4296 フレーム\n\n上段はカラー調整と\nテロップを含む36カット。\n下段は原版のステレオ音声。\n\n立体や動きの修正は\nShots 内の同じ番号の\nシーンを開いてください。\n\n全体表示は Home キー。\n再生と停止はスペース。\n\nMedia はこのファイルと\n同じ場所に置きます。\n')
                space=area.spaces.active;space.text=note;space.show_line_numbers=False
                space.show_word_wrap=True;space.show_syntax_highlight=False
                note.current_line_index=0
            if area.type!='SEQUENCE_EDITOR':continue
            space=area.spaces.active
            space.show_region_ui=False
            if screen==att.screen:
                for rr in area.regions:
                    if space.view_type=='SEQUENCER' and rr.type=='WINDOW':
                        with att.temp_override(area=area,region=rr):
                            if bpy.ops.sequencer.view_all.poll():bpy.ops.sequencer.view_all()
    assert not path.exists()
    bpy.context.preferences.filepaths.save_version=0
    # Sound strips keep their own path as well as the audio datablock.
    # Relativize both in a scratch project, then remap to the destination.
    seed=EDIT/('timeline-seed-%s.blend'%time.time_ns())
    bpy.ops.wm.save_as_mainfile(filepath=str(seed),compress=True,relative_remap=False,check_existing=False)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=True,check_existing=False)

def inspect_edit(base,meta,path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    se=s.sequence_editor
    assert s.render.fps==24 and s.render.fps_base==1. and (s.frame_start,s.frame_end)==(1,TOTAL)
    assert (s.render.resolution_x,s.render.resolution_y)==(1080,1920)
    assert s.render.use_sequencer and s.view_settings.view_transform=='Standard'
    strips=list(se.strips)
    assert len(strips)==len(meta['clips'])+1 and not any(x.mute for x in strips)
    sound,=[x for x in strips if x.type=='SOUND']
    assert sound.left_handle==1 and sound.right_handle==TOTAL+1 and sound.channel==1
    assert sound.sound.filepath.replace(chr(92),'/')=='//Media/'+meta['mix']['file'] and sound.volume==1.
    assert Path(bpy.path.abspath(sound.sound.filepath)).is_file()
    assert sorted(m.frame for m in s.timeline_markers)==sorted(c['start'] for c in meta['clips'])
    for m,item in zip(sorted([x for x in strips if x.type=='MOVIE'],key=lambda x:x.left_handle),meta['clips'],strict=True):
        assert m.channel==2 and (m.left_handle,m.right_handle)==(item['start'],item['stop'])
        assert m.content_duration==item['frames'] and m.duration==item['frames'],m.name
        assert m.filepath.replace(chr(92),'/')=='//Media/'+item['file'] and Path(bpy.path.abspath(m.filepath)).is_file()
        assert m.transform.scale_x==1. and m.transform.scale_y==1. and m.blend_alpha==1.
    for ref in bpy.utils.blend_paths(packed=False):
        if not ref:continue
        p=Path(bpy.path.abspath(ref)).resolve()
        if 'essentials_brushes' in p.name and p.is_relative_to(Path(bpy.app.binary_path).parent):continue
        assert p.is_file() and p.is_relative_to(base) and ref.replace(chr(92),'/').startswith('//Media/'),ref
    print('EDIT',s.name,'shots',len(strips)-1,'mix',sound.duration,'markers',len(s.timeline_markers),flush=True)
    return s

def main(args):
    label=args[0] if args else 'all'
    assert label.isalnum() and label.isascii()
    base=PROJ/'Edit' if label=='all' else EDIT/('cut-test-'+label)
    meta=jget(base/'Edit.json')
    assert (label=='all')==meta['complete']
    check_media(base,meta)
    path=base/('Hai-no-Machi_Timeline_'+JOB+'.blend')
    if not path.exists():pack(base,meta,path)
    s=inspect_edit(base,meta,path)
    qc=QC/('edit-'+label)
    qc.mkdir(exist_ok=True,parents=True)
    frames=sorted(set([f for row in meta['clips'] for f in (row['start'],row['stop']-1)]))
    if '--check' in args:
        s.render.image_settings.media_type='IMAGE'
        s.render.image_settings.file_format='PNG'
        s.render.image_settings.color_mode='RGB'
        for f in frames:
            p=qc/f'{f:04d}.png'
            if not p.is_file():
                s.frame_set(f);s.render.filepath=str(p)
                bpy.ops.render.render(write_still=True)
            assert p.stat().st_size>0
    jput(qc/'structure.json',dict(blender=bpy.app.version_string,edit=sha(path),metadata=sha(base/'Edit.json'),
        checked_frames=frames if '--check' in args else [],shots=len(meta['clips']),samples=meta['mix']['samples']))
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:])
