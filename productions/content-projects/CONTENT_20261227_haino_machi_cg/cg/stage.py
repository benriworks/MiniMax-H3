"""Small construction and cinematography vocabulary, metres, +Z up, actors face -Y."""
from config import *
from math import *
from mathutils import Vector as V, Euler, Quaternion, Matrix
from functools import lru_cache
from contextlib import contextmanager
import bpy, bmesh, random, numpy as np, time
R=radians
pi2=2*pi
deg=lambda z:tuple(map(radians,z))
def unit(a):
    return V(a).normalized()
def smooth(t):
    t=max(0,min(t,1));return t*t*(3-2*t)
def ease(t,a,b):
    return smooth((t-a)/(b-a))
def sat(t):return max(0,min(1,t))
def mix(a,b,f):
    if isinstance(a,(float,int,np.floating)):return a+(b-a)*f
    return tuple(x+(y-x)*f for x,y in zip(a,b))
def path(t,*points,linear=False):
    if t<=points[0][0]:return points[0][1]
    for (t0,p),(t1,q) in zip(points,points[1:]):
        if t<=t1:
            f=(t-t0)/(t1-t0)
            return mix(p,q,f if linear else smooth(f))
    return points[-1][1]
def bez(p0,p1,p2,f):
    return mix(mix(p0,p1,f),mix(p1,p2,f),f)
def lin(x):
    x=x/255
    return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def color(c):
    if isinstance(c,str):
        c=c.strip('#')
        return tuple(lin(int(c[i:i+2],16)) for i in (0,2,4))+(1,)
    return tuple(c[:3])+(1,)
def tint(c,k):
    return tuple(x*k for x in color(c)[:3])+(1,)
def newnode(tree,kind,xy=(0,0)):
    q=tree.nodes.new(kind);q.location=xy;return q
def socket(n,s,v):
    k=n.inputs.get(s)
    if k is not None:k.default_value=v
def mat(name,c,rough=.62,metal=0,glow=0,grain=0,scale=14,bump=.0,alpha=1,luster=0):
    if isinstance(c,bpy.types.Material):return c
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name);m.diffuse_color=color(c)
    m.use_nodes=True; t=m.node_tree
    p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    p.location=(40,180)
    socket(p,'Base Color',color(c));socket(p,'Roughness',rough);socket(p,'Metallic',metal)
    socket(p,'Specular IOR Level',.35)
    if glow:
        socket(p,'Emission Color',color(c)); socket(p,'Emission Strength',glow)
    if alpha<1:
        socket(p,'Alpha',alpha)
        try:m.surface_render_method='DITHERED'
        except:pass
    if luster:socket(p,'Sheen Weight',luster);socket(p,'Sheen Roughness',.55)
    if grain or bump:
        ctr=newnode(t,'ShaderNodeTexCoord',(-1070,110))
        no=newnode(t,'ShaderNodeTexNoise',(-830,100));socket(no,'Scale',scale);socket(no,'Detail',4.5);socket(no,'Roughness',.68)
        t.links.new(ctr.outputs['Object'],no.inputs[0])
        if grain:
            ramp=newnode(t,'ShaderNodeValToRGB',(-530,210))
            e=ramp.color_ramp.elements
            for a,f,k in zip(e,(.26,.72),(1-grain,1+grain)):
                a.position=f;a.color=tint(c,k)
            t.links.new(no.outputs[0],ramp.inputs[0]);t.links.new(ramp.outputs[0],p.inputs['Base Color'])
        if bump:
            b=newnode(t,'ShaderNodeBump',(-330,-90))
            socket(b,'Strength',.46);socket(b,'Distance',bump);t.links.new(no.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal'])
    return m
def asmat(m):
    if isinstance(m,str):return mat('C • '+m,m)
    return m
def skin(o,m):
    if m is not None:o.data.materials.append(asmat(m))
    return o
def image_shader(name,file,c='ffffff',strength=.72,rough=.66,emit=.0):
    m=mat(name,c,rough)
    t=m.node_tree
    p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    im=newnode(t,'ShaderNodeTexImage',(-760,210))
    im.image=bpy.data.images.load(str(file),check_existing=True)
    im.extension='EXTEND'
    mixn=newnode(t,'ShaderNodeMixRGB',(-310,210))
    mixn.inputs[0].default_value=strength;mixn.inputs[1].default_value=color(c)
    t.links.new(im.outputs[0],mixn.inputs[2]);t.links.new(mixn.outputs[0],p.inputs['Base Color'])
    if emit:
        socket(p,'Emission Strength',emit)
        t.links.new(mixn.outputs[0],p.inputs['Emission Color'])
    return m

class Set:
    scene=None
    group=None
    shot=0
    N=120
    rng=random.Random(248)
    @classmethod
    def start(cls,n):
        cls.shot=n
        cls.N=limits(n)[1]-limits(n)[0]
        cls.rng=random.Random(2782+n)
        random.seed(291+n)
        s=bpy.data.scenes.new(f'灰の街 | {n:02d}  {labels[n-1]}')
        bpy.context.window.scene=s
        cls.scene=s
        s.world=bpy.data.worlds.new('Air • haze')
        s.render.fps=24;s.render.fps_base=1
        s.frame_start=1;s.frame_end=cls.N
        s.render.resolution_x=1080;s.render.resolution_y=1920
        s.render.resolution_percentage=100
        s.render.film_transparent=False
        s.render.image_settings.file_format='PNG'
        s.render.image_settings.color_mode='RGB'
        s.render.image_settings.color_depth='8';s.render.image_settings.compression=12
        s.render.use_file_extension=True;s.render.use_persistent_data=True
        s.render.engine='CYCLES'
        s.cycles.samples=6;s.cycles.use_denoising=True
        s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2
        s.cycles.volume_bounces=0;s.cycles.transparent_max_bounces=6
        s.cycles.sample_clamp_indirect=3;s.cycles.sample_clamp_direct=12
        s.cycles.use_adaptive_sampling=False;s.cycles.use_animated_seed=False
        s.cycles.use_light_tree=True
        try:s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
        except:pass
        s.eevee.taa_render_samples=12
        s.render.filepath='//shots/%02d/'%n
        s.render.use_motion_blur=False
        s.render.motion_blur_shutter=.26
        s['edition']='灰の街 CG | v01'
        s['v08_inclusive_start']=limits(n)[0];s['v08_exclusive_end']=limits(n)[1]
        cls.group=s.collection
        s.timeline_markers.new(labels[n-1], frame=1)
        return s
    @classmethod
    def frames(cls,step=2):
        return sorted(set([*range(1,cls.N+1,step),cls.N]))
def timeat(frame):return (frame-1)/24
def coll(name):
    c=bpy.data.collections.new(name);Set.group.children.link(c)
    return c
@contextmanager
def group(name):
    prev=Set.group
    Set.group=coll(name)
    try:yield Set.group
    finally:Set.group=prev
def obj(name,data=None,at=(0,0,0),parent=None):
    o=bpy.data.objects.new(name,data)
    Set.group.objects.link(o)
    if parent is not None:o.parent=parent
    if at is not None:o.location=at
    if data is None:o.empty_display_size=.035;o.empty_display_type='PLAIN_AXES'
    return o
def empty(name,at=(0,0,0),parent=None,rot=None):
    o=obj(name,None,at,parent)
    if rot is not None:o.rotation_euler=deg(rot)
    return o
def key(o,f,*args):
    for k in args:o.keyframe_insert(k,frame=f)
def put(o,f,loc=None,rot=None,sc=None):
    if loc is not None:o.location=loc;key(o,f,'location')
    if rot is not None:
        if isinstance(rot,Quaternion):
            o.rotation_mode='QUATERNION'
            if rot.dot(o.rotation_quaternion)<0:rot=-rot
            o.rotation_quaternion=rot;key(o,f,'rotation_quaternion')
        else:o.rotation_euler=deg(rot);key(o,f,'rotation_euler')
    if sc is not None:
        o.scale=(sc,sc,sc) if isinstance(sc,(float,int)) else sc
        key(o,f,'scale')
    return o
def invisible(o,shadow=True):
    o.visible_camera=False
    if not shadow:o.visible_shadow=False
def mesh(name,vs,fs,m=None,parent=None,loc=(0,0,0),smooth=False,uv=None,mid=None):
    d=bpy.data.meshes.new(name)
    d.from_pydata(vs,[],fs)
    if smooth:d.polygons.foreach_set('use_smooth',np.ones(len(d.polygons),dtype=np.bool_))
    if mid is not None:
        for ma in m:d.materials.append(asmat(ma))
        d.polygons.foreach_set('material_index',np.array(mid,dtype=np.int32))
    elif m is not None:d.materials.append(asmat(m))
    if uv is not None:
        coords=np.asarray(uv,dtype='f')
        ids=np.empty(len(d.loops),dtype=np.int32);d.loops.foreach_get('vertex_index',ids)
        d.uv_layers.new(name='Source').data.foreach_set('uv',coords[ids].ravel())
    d.update()
    return obj(name,d,loc,parent)
def subdiv(o,level=1):
    md=o.modifiers.new('Silhouette','SUBSURF')
    md.levels=md.render_levels=level
    return o
def bevel(o,rad=.008,segs=2):
    if not rad:return o
    mod=o.modifiers.new('Edge light','BEVEL');mod.width=rad; mod.segments=segs
    mod.harden_normals=True
    return o
def thick(o,w):
    mod=o.modifiers.new('Hem','SOLIDIFY');mod.thickness=w
    return o
BPOS=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
BF=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(name,p,whd,m,parent=None,bev=0,rot=None):
    vs=[(x*whd[0]/2,y*whd[1]/2,z*whd[2]/2) for x,y,z in BPOS]
    o=mesh(name,vs,BF,m,parent,p)
    if rot:o.rotation_euler=deg(rot)
    return bevel(o,bev)
class Batch:
    """Merge static architecture by material without baking its transforms into characters."""
    def __init__(self,name='Architecture',parent=None):
        self.v=[];self.f=[];self.m=[];self.ids=[];self.map={};self.name=name;self.parent=parent
    def geo(self,vs,fs,m):
        k=len(self.v);self.v.extend(vs)
        if m not in self.map:
            self.map[m]=len(self.m);self.m.append(m)
        self.ids.extend([self.map[m]]*len(fs))
        self.f.extend([tuple(k+i for i in face) for face in fs])
    def b(self,p,size,m,rot=None):
        x,y,z=p; a,b,c=[q*.5 for q in size]
        if rot:
            mm=Euler(deg(rot)).to_matrix()
            vs=[V(p)+mm@V((u*a,v*b,w*c)) for u,v,w in BPOS]
        else:vs=[(x+u*a,y+v*b,z+w*c) for u,v,w in BPOS]
        self.geo(vs,BF,m)
    def pipe(self,p,q,r,m,n=8):
        a,b=V(p),V(q);d=b-a
        if d.length<.00001:return
        dz=d.normalized()
        dx=dz.orthogonal().normalized()*r
        dy=dz.cross(dx)
        pts=[dx*cos(phi)+dy*sin(phi) for phi in angles(n)]
        self.geo([a+z for z in pts]+[b+z for z in pts],walls(2,n),m)
    def done(self,bev=0,smooth=False):
        if not self.f:return
        return bevel(mesh(self.name,self.v,self.f,self.m,self.parent,smooth=smooth,mid=self.ids),bev)
@lru_cache(None)
def angles(n):
    return [i*pi2/n for i in range(n)]
@lru_cache(None)
def walls(count,n,caps=True):
    ff=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(count-1) for j in range(n)]
    if caps: ff.extend((tuple(reversed(range(n))),tuple(range((count-1)*n,count*n))))
    return ff
def lathe(name,rings,m,parent=None,loc=(0,0,0),n=24,rot=None,soft=0,caps=True,fn=None):
    """rings as (z, xr, yr, center_y, center_x) with trailing values optional."""
    vs=[]
    for i,row in enumerate(rings):
        h,r,*args=row
        d,cy,cx=(args+[0,0,0])[:3]
        if len(row)==2:d=r
        for a in angles(n):
            v=V((cx+r*cos(a),cy+d*sin(a),h))
            vs.append(fn(i,a,v) if fn else v)
    o=mesh(name,vs,walls(len(rings),n,caps),m,parent,loc,True)
    if rot:o.rotation_euler=deg(rot)
    if soft:subdiv(o,soft)
    return o
def cyl(name,p,r,h,m,parent=None,n=32,rot=None,bev=0):
    o=lathe(name,[(-h/2,r),(h/2,r)],m,parent,p,n,rot)
    for q in o.data.polygons[-2:]:q.use_smooth=False
    return bevel(o,bev)
def ball(name,p,rad,m,parent=None,rot=None,n=24,k=14):
    if isinstance(rad,(float,int)):rad=(rad,)*3
    keyid='ellipsoid%dx%d'%(n,k)
    d=bpy.data.meshes.get(keyid)
    if d is None:
        d=bpy.data.meshes.new(keyid);bm=bmesh.new()
        bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=k,radius=1)
        bm.to_mesh(d);bm.free();d.update()
        d.polygons.foreach_set('use_smooth',np.ones(len(d.polygons),dtype=np.bool_))
        d.materials.append(asmat(m))
    o=obj(name,d,p,parent);o.scale=rad
    o.material_slots[0].link='OBJECT';o.material_slots[0].material=asmat(m)
    if rot:o.rotation_euler=deg(rot)
    return o
def tube(name,p,q,r,m,parent=None,n=16,bev=0):
    a,b=V(p),V(q)
    o=cyl(name,(a+b)*.5,r,max(.00001,(a-b).length),m,parent,n,bev=bev)
    o.rotation_mode='QUATERNION';o.rotation_quaternion=(b-a).to_track_quat('Z','Y')
    return o
def line(name,coords,r,m,parent=None,roundness=1,bz=True,loop=False,radii=None):
    d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=4
    d.bevel_depth=r;d.bevel_resolution=roundness;d.use_fill_caps=True
    s=d.splines.new('BEZIER' if bz else 'POLY')
    ps=s.bezier_points if bz else s.points;ps.add(len(coords)-1)
    for i,(p,co) in enumerate(zip(ps,coords)):
        if bz:p.co=co;p.handle_left_type=p.handle_right_type='AUTO'
        else:p.co=(*co,1)
        if radii is not None:p.radius=radii[i]
    s.use_cyclic_u=loop
    return skin(obj(name,d,(0,0,0),parent),m)
def hoop(name,p,r,t,m,parent=None,rot=None,n=32):
    o=line(name,[(cos(a)*r,sin(a)*r,0) for a in angles(n)],t,m,parent,1,False,True)
    o.location=p
    if rot:o.rotation_euler=deg(rot)
    return o
def grid(nx,ny,cyclic=False):
    return [(y*nx+x,y*nx+(x+1)%nx,(y+1)*nx+(x+1)%nx,(y+1)*nx+x) for y in range(ny-1) for x in range(nx if cyclic else nx-1)]
def aim(ob,target,roll=0):
    q=(V(target)-ob.location).to_track_quat('-Z','Y')@Quaternion((0,0,1),R(roll))
    ob.rotation_mode='QUATERNION'
    if q.dot(ob.rotation_quaternion)<0:q=-q
    ob.rotation_quaternion=q
def camera(p,target,angle,focus=None,fstop=0,roll=0):
    d=bpy.data.cameras.new('Lens');d.sensor_fit='VERTICAL';d.sensor_height=36
    d.clip_start=.015;d.clip_end=1200
    cam=obj('CAM | 9:16',d,p)
    Set.scene.camera=cam
    d.dof.use_dof=bool(fstop)
    d.dof.aperture_fstop=fstop or 5.6
    d.dof.aperture_blades=8
    shoot(cam,None,p,target,angle,focus,roll)
    return cam
def shoot(cam,frame,p,target,angle,focus=None,roll=0):
    cam.location=p;aim(cam,target,roll)
    cam.data.lens=18/tan(R(angle)*.5)
    cam.data.dof.focus_distance=focus if isinstance(focus,(int,float)) else (V(focus if focus is not None else target)-V(p)).length
    if frame:
        key(cam,frame,'location','rotation_quaternion')
        key(cam.data,frame,'lens')
        key(cam.data.dof,frame,'focus_distance')
def light(kind,name,p,target,c,energy,size=1,spread=52,shadow=True,parent=None):
    d=bpy.data.lights.new(name,kind);d.energy=energy;d.color=color(c)[:3]
    d.use_shadow=shadow
    if kind=='AREA':d.shape='DISK';d.size=size
    if kind in ('POINT','SPOT'):d.shadow_soft_size=size
    if kind=='SUN':d.angle=R(size)
    if kind=='SPOT':d.spot_size=R(spread);d.spot_blend=.59
    o=obj(name,d,p,parent)
    if target is not None:aim(o,target)
    return o
def area(name,p,target,c,energy,size=1,**kwargs):
    return light('AREA',name,p,target,c,energy,size,**kwargs)
def point(name,p,c,energy,size=.15,**kwargs):
    return light('POINT',name,p,None,c,energy,size,**kwargs)
def sun(p,c,energy,angle=5):return light('SUN','Sun',p,(0,0,0),c,energy,angle)
def sky(c='a0bbcd',power=.55,horizon=None,zenith=None):
    w=Set.scene.world;w.use_nodes=True
    t=w.node_tree
    b=next(n for n in t.nodes if n.type=='BACKGROUND')
    b.inputs['Color'].default_value=color(c);b.inputs['Strength'].default_value=power
    if horizon:
        tc=newnode(t,'ShaderNodeTexCoord',(-1150,230))
        sep=newnode(t,'ShaderNodeSeparateXYZ',(-920,230))
        mr=newnode(t,'ShaderNodeMapRange',(-710,230))
        mr.inputs['From Min'].default_value=.09;mr.inputs['From Max'].default_value=-.68
        t.links.new(tc.outputs['Normal'],sep.inputs[0]);t.links.new(sep.outputs['Z'],mr.inputs[0])
        ra=newnode(t,'ShaderNodeValToRGB',(-500,230));r=ra.color_ramp
        r.elements[0].color=tint(horizon,2.9);r.elements[1].color=tint(zenith or c,1.4)
        r.elements.new(.13).color=tint(horizon,2.2);r.elements.new(.44).color=tint(c,1.9)
        t.links.new(mr.outputs[0],ra.inputs[0])
        lp=newnode(t,'ShaderNodeLightPath',(-510,-80));mx=newnode(t,'ShaderNodeMixRGB',(-230,220))
        mx.inputs[1].default_value=color(c)
        t.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);t.links.new(ra.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],b.inputs['Color'])
