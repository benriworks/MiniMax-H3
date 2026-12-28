"""Show the actual animated control mesh in the hero cameras. Presentation only.

Scene, animation, camera and props remain on disk untouched. Render the same
instant with diffuse materials, with the actual control edges and in the film.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reel import *
import bpy
from mathutils import Vector as V
from renderlib import configure,still
import numpy as np

def studio(s,n,wire,keep_lights=False):
    m=s.objects['Performance • skin']
    name='nagi' if n==7 else 'doctor'
    root=s.objects['Motion • '+name]
    c=s.camera
    anchor=m.matrix_world.translation.copy()+m.matrix_world.to_quaternion()@V((0.,-.068,.013))
    cam=c.matrix_world.to_quaternion()
    def shade(name,color,matt=.59,power=0.):
        mat=bpy.data.materials.new('Study • '+name)
        mat.use_nodes=True
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(*color,1.)
        bs.inputs['Roughness'].default_value=matt
        bs.inputs['Specular IOR Level'].default_value=.108 if wire else .255
        if power:
            bs.inputs['Emission Color'].default_value=(*color,1.)
            bs.inputs['Emission Strength'].default_value=power
        return mat
    board=shade('Chalk',(.49,.42,.334) if not wire else (.024,.074,.087))
    cloth=shade('Textile',(.209,.211,.195) if not wire else (.042,.069,.079),.78)
    shadow=shade('Socket',(.024,.019,.017))
    brow=shade('Detail',(.245,.176,.138) if not wire else (.031,.054,.029))
    hair=shade('Curled clay',(.217,.193,.158) if not wire else (.037,.057,.054))
    enamel=shade('Resin',(.51,.468,.407) if not wire else (.252,.316,.302),.328)
    rim=shade('Mould',(.096,.106,.109) if not wire else (.031,.056,.049),.401)
    actors=set(root.children_recursive)
    skull=set(m.parent.children_recursive)
    protect=('Wraparound lens','Lens glint','White strip','Lower glint','Tear lake')
    for o in list(s.objects):
        if o==c or o.type in ('CAMERA','EMPTY','ARMATURE'):continue
        if keep_lights and o.type=='LIGHT':continue
        if o not in actors or o.name.startswith(protect):
            o.hide_render=True
            continue
        if o.hide_render or o.type not in ('MESH','CURVE'):continue
        material=cloth
        if o in skull:
            if o==m or o.name.startswith(('Pinna','Medial canthus','Tarsal margin','Tear duct')):
                material=board
            elif o.name.startswith(('Sclera','Enamel')):material=enamel
            elif o.name.startswith(('Supercilium','Eyelashes','Grown out')):material=brow
            elif o.name.startswith(('Goggles','Hinge','Plastic clip','Temple loop','Shield ','Clip over','Rear seal','Celluloid','Side reflection')):material=rim
            elif o.name.startswith('Oral'):material=shadow
            else:material=hair
        elif o.name.startswith(('Mastoid','Neck')):material=board
        for slot in o.material_slots:
            slot.link='OBJECT'
            slot.material=material
    # Shape keys are already evaluated in the current frame. Remove only
    # subdivision on the topology pass so that the lines coincide with the
    # artist's control cage, including mixed triangle/quad boundaries.
    if wire:
        for mod in m.modifiers:
            if mod.type in ('SUBSURF','DISPLACE'):
                mod.show_viewport=False
                mod.show_render=False
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        skin=m.evaluated_get(dg).data
        assert len(m.data.vertices)==len(skin.vertices)
        edge=shade('Edge',(.716,.555,.244),.394,.827)
        coords=np.array([tuple(v.co+v.normal*.000034) for v in skin.vertices])
        segments=np.array([e.vertices[:] for e in skin.edges])
        curve=bpy.data.curves.new('Control edges',type='CURVE')
        curve.dimensions='3D'
        curve.resolution_u=1
        curve.bevel_depth=.000124
        curve.bevel_resolution=0
        curve.use_fill_caps=True
        for a,b in segments:
            spline=curve.splines.new('POLY')
            spline.points.add(1)
            spline.points[0].co=(*coords[a],1.)
            spline.points[1].co=(*coords[b],1.)
        curve.materials.append(edge)
        ob=bpy.data.objects.new('Mesh • actual skin edges',curve)
        s.collection.objects.link(ob)
        ob.matrix_world=m.matrix_world.copy()
        ob.visible_shadow=False
    if keep_lights:return
    def area(title,local,size,intensity,color):
        lamp=bpy.data.lights.new(title,'AREA')
        lamp.energy=intensity
        lamp.shape='DISK'
        lamp.size=size
        lamp.color=color
        ob=bpy.data.objects.new(title,lamp)
        s.collection.objects.link(ob)
        ob.location=anchor+cam@V(local)
        ob.rotation_euler=(anchor-ob.location).to_track_quat('-Z','Y').to_euler()
        return ob
    area('Modelling key',(.326,.382,.291),.385,9.52,(1.,.834,.662))
    area('Desk light',(-.256,-.041,.471),.549,2.434,(.709,.866,1.))
    area('North bounce',(-.379,.311,-.362),.274,17.916,(.718,.869,1.))
    area('Rim',(.352,.182,-.298),.297,8.971,(1.,.921,.754))
    world=bpy.data.worlds.new('Modelling studio')
    world.color=(.017,.028,.033)
    s.world=world
    s.view_settings.exposure=-.875 if wire else -.284
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    c.data.dof.use_dof=False
    s.cycles.max_bounces=4
    s.cycles.diffuse_bounces=2
    s.cycles.adaptive_threshold=.007
    s.render.film_transparent=False
    return dict(shot=n,frame=s.frame_current,kind='edges' if wire else 'clay',
                mesh=m.name,vertices=len(m.data.vertices),edges=len(m.data.edges),faces=len(m.data.polygons),
                keys=len(m.data.shape_keys.key_blocks),method=m.parent['measurement'])

def show(p,n,f,bounds,mode,width,spp):
    a=CUTS[n]
    output=QC/'model'/p/f'C{a.code}'/mode
    output.mkdir(parents=True,exist_ok=True)
    target=output/f'{f:04d}.png'
    if target.exists():raise FileExistsError(target)
    bpy.ops.wm.open_mainfile(filepath=str(a.scene),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(f)
    configure(s,width,spp,'cpu')
    if mode=='look':
        # Untouched source camera and animated materials. Supersample the
        # same crop to let a reader zoom in on the join at each eyelid.
        m=s.objects['Performance • skin']
        meta=dict(shot=n,frame=f,kind='look',mesh=m.name,vertices=len(m.data.vertices),
            edges=len(m.data.edges),faces=len(m.data.polygons),keys=len(m.data.shape_keys.key_blocks))
    else:meta=studio(s,n,mode=='wire')
    x,y,w,h=bounds
    r=s.render
    r.use_border=r.use_crop_to_border=True
    r.border_min_x=x/1080.
    r.border_max_x=(x+w)/1080.
    r.border_min_y=1.-(y+h)/1920.
    r.border_max_y=1.-y/1920.
    still(s,[f],output)
    meta.update(tag=a.tag,studio_frame=bounds,sha=sha(a.scene),spp=spp,renderWidth=width,image=sha(target))
    jput(target.with_suffix('.json'),meta)
    print(meta,flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    label,n,f,mode,width,spp,x,y,w,h=args
    for item in mode.split(','):
        assert item in ('clay','wire','look')
        show(label,int(n),int(f),list(map(int,(x,y,w,h))),item,int(width),int(spp))
