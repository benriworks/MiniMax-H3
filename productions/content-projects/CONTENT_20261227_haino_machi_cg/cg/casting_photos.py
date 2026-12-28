"""Photograph the animated actor at one instant from additional 3D cameras.

Keep all shape keys, materials, bones and props in place. These are presentation
views under new lights, never substituted for frames in the movie.
"""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reel import *
from renderlib import configure
import bpy
from mathutils import Vector as V,Matrix,Quaternion
from math import radians,sin,cos

def shoot(label,shot,frame,yaws,width,spp,dev='cpu',phase=1,edition=None):
    c=CUTS[shot]
    assert label.isalnum() and c.tag.isalnum()
    dst=QC/'model'/label/f'C{c.code}'
    dst.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(c.scene),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(frame)
    m=s.objects['Performance • skin']
    main='doctor' if shot in (28,30,33,34) else 'nagi'
    actor=s.objects['Motion • '+main]
    if phase>=2:
        from round_view import change
        change(s,shot,phase)
        s.frame_set(frame)
    show=set(actor.children_recursive)
    for ob in s.objects:
        if ob.type in ('CAMERA','EMPTY','ARMATURE'):continue
        if ob not in show or ob.type=='LIGHT':
            ob.animation_data_clear()
            ob.hide_render=True
    world=bpy.data.worlds.new('Portrait studio')
    world.color=(.053,.067,.089)
    s.world=world
    camdata=bpy.data.cameras.new('Portrait lens')
    cam=bpy.data.objects.new('Camera for the actor study',camdata)
    s.collection.objects.link(cam)
    s.camera=cam
    camdata.lens=96. if phase>=8 else 104.
    camdata.sensor_fit='VERTICAL'
    camdata.sensor_height=36.
    camdata.dof.use_dof=False
    camdata.clip_start=.02
    camdata.clip_end=200.
    configure(s,width,spp,dev)
    r=s.render
    r.resolution_y=round(width*1.22)
    r.film_transparent=False
    r.use_border=False
    s.cycles.adaptive_threshold=.008
    s.cycles.max_bounces=6
    s.cycles.diffuse_bounces=2
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-.21
    scale=sum(m.matrix_world.to_scale())/3.
    orientation=m.matrix_world.to_quaternion()
    anchor=m.matrix_world@V((0.,-.009,.019))
    def spot(name,local,w,power,tint):
        lamp=bpy.data.lights.new(name,'AREA')
        lamp.energy=power*scale*scale
        lamp.color=tint
        lamp.shape='DISK'
        lamp.size=w*scale
        ob=bpy.data.objects.new(name,lamp)
        s.collection.objects.link(ob)
        ob.location=anchor+orientation@(V(local)*scale)
        ob.rotation_euler=(anchor-ob.location).to_track_quat('-Z','Y').to_euler()
    spot('Soft light',(-.39,-.452,.345),.568,16.4,(1.,.878,.789))
    spot('Separation',(.474,.152,.271),.335,19.31,(.66,.832,1.))
    spot('Reflection from the table',(.361,-.318,-.096),.544,3.13,(.72,.811,.963))
    spot('Light in the hair',(-.174,.433,.455),.367,18.7,(.957,.902,.797))
    if phase>=4:
        s.view_settings.exposure=-.323
        for sphere in ('Soft light','Separation','Light in the hair'):
            k=s.objects[sphere].data
            if sphere!='Soft light':k.energy*=.696
            k.size*=1.115
    if edition:
        from actor_studio import write
        return write(s,m,actor,c,frame,cam,anchor,orientation,scale,edition)
    light=sha(c.scene)
    for azimuth in yaws:
        f=math.radians(azimuth)
        cam.location=anchor+orientation@(V((sin(f),-cos(f),.051))*scale*1.121)
        cam.rotation_mode='QUATERNION'
        cam.rotation_quaternion=orientation@(V((-sin(f),cos(f),-.051))).to_track_quat('-Z','Y')
        path=dst/f'f{frame:03d}-{azimuth:+04d}.png'
        if path.exists():raise FileExistsError(path)
        r.filepath=str(path)
        bpy.context.view_layer.update()
        bpy.ops.render.render(write_still=True,scene=s.name)
        jput(path.with_suffix('.json'),dict(shot=c.ident,source=light,frame=frame,angle=azimuth,
                verts=len(m.data.vertices),polys=len(m.data.polygons),keys=len(m.data.shape_keys.key_blocks),
                resolution=[r.resolution_x,r.resolution_y],spp=spp,device=s.cycles.device,
                camera=list(tuple(v) for v in cam.matrix_world),subject=list(tuple(v) for v in m.matrix_world),
                phase=phase,sha256=sha(path)))
        print(c.ident,frame,azimuth,path.name,flush=True)
if __name__=='__main__':
    label,width,spp,dev,phase,*shots=sys.argv[sys.argv.index('--')+1:]
    for slot in shots:
        n,f,angles=slot.split(':')
        shoot(label,int(n),int(f),list(map(int,angles.split(','))),int(width),int(spp),dev,int(phase))
