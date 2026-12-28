"""Render in a dedicated background process. Keep the live Blender profile intact."""
import bpy,os,time,sys,json
from pathlib import Path
def configure(s,width=1080,spp=8,engine='gpu'):
    s.render.resolution_x=width;s.render.resolution_y=round(width*16/9)
    s.render.resolution_percentage=100
    if engine=='ee':
        s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=spp
        s.eevee.shadow_pool_size='256'
        return
    s.render.engine='CYCLES'
    # The five long fog paths use a slightly wider step in final resolution.
    # Keep the original grid, lighting, density and animated transform.
    if width==1080 and (s.get('underlying_scene') or s.get('version')) in ('r57e','r58e','r59d','r64e','r65h') and not s.get('fog_refine'):
        s.cycles.volume_step_rate*=1.788
        s.cycles.volume_max_steps=round(s.cycles.volume_max_steps*.697)
        s['fog_refine']=True
        print('Volume steps',s.cycles.volume_step_rate,s.cycles.volume_max_steps,flush=True)
    s.cycles.samples=spp
    s.cycles.device='CPU'
    s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.denoising_use_gpu=False
    if engine!='cpu':
        p=bpy.context.preferences.addons['cycles'].preferences
        for backend in ('OPTIX','CUDA'):
            try:p.compute_device_type=backend;p.refresh_devices()
            except:continue
            boards=[]
            for d in p.devices:
                d.use=(d.type==backend)
                if d.use:boards.append(d.name)
            if boards:
                s.cycles.device='GPU';print('Backend',backend,boards,flush=True)
                if backend=='OPTIX' and engine=='gpu':
                    s.cycles.denoiser='OPTIX'
                break
    s.cycles.use_denoising=True
    print('Renderer',s.render.engine,s.cycles.device,width,spp,flush=True)
def still(s,frames,target):
    target=Path(target);target.mkdir(parents=True,exist_ok=True)
    for f in frames:
        path=target/f'{f:04d}.png'
        if path.exists():continue
        s.frame_set(f)
        stamp=time.perf_counter()
        s.render.filepath=str(path)
        bpy.ops.render.render(write_still=True,scene=s.name)
        if not path.exists():raise RuntimeError(str(path))
        print('FRAME',f,'took',round(time.perf_counter()-stamp,3),flush=True)
def save(s,dst):
    path=Path(dst)
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():raise FileExistsError(str(dst))
    s.frame_set(1)
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                space=a.spaces.active
                space.region_3d.view_perspective='CAMERA'
                space.overlay.show_overlays=False
                space.shading.color_type='MATERIAL'
                space.clip_end=1200;space.clip_start=.01
    # A packed file on a volume sequence refers to its first sample.
    # Keep the animated grids external next to the edit project.
    if any(v.is_sequence for v in bpy.data.volumes):
        for item in list(bpy.data.images)+list(bpy.data.fonts):
            if item.filepath and not item.packed_file and Path(bpy.path.abspath(item.filepath)).is_file():item.pack()
    else:bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=True,check_existing=False)
    print('PROJECT',path.name,len(s.objects),flush=True)
