"""C25. Fit the joined trousers, hem and pocket to the posed rig."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from neckline import readco
from windcoat import pocket_front
from yoke25 import cut,topography,hemwarp
def pocket(s,shell):
    from hall_wash import adjust
    chest=shell.parent
    top=bpy.data.materials['Pullover • diagonal knit']
    rib=bpy.data.materials['Rib • double layer']
    seam=bpy.data.materials['Raised seam • hem']
    for q in chest.children:
        if q.name.startswith('Woven tag'):hide(q)
    old=s.objects['Kangaroo pocket']
    pocket_front(chest,shell,top,rib)
    old.name='Original pattern • pocket'
    fresh=s.objects['Relay pocket']
    fresh.name='Kangaroo pocket'
    # A second line of binding, stitched just inside the turned edge.
    p=readco(fresh.data.vertices).reshape(83,83,3)
    for path in (p[3],p[-4],p[:,3],p[:,-4]):
        edge=path+np.array([0,-.00065,.0])
        line('Stitch • pocket facing',edge,.00067,seam,chest,1,bz=False)
    adjust('Raised seam • hem',(.787,.755,.705),.87,.177,None,.031)
def record(s,shell):
    clothes=[s.objects['Cargo trousers • '+c] for c in 'RL']
    frames=[]
    for f in range(1,s.frame_end+1):
        s.frame_set(f)
        inv=shell.matrix_world.inverted()
        pairs=[]
        for o in clothes:
            r=o.modifiers[0].object
            basis=inv@r.matrix_world
            rest=r.matrix_world.inverted()@o.matrix_world
            for g in o.vertex_groups:
                b=r.pose.bones[g.name]
                pairs.append(np.asarray(basis@b.matrix@b.bone.matrix_local.inverted()@rest))
        frames.append(pairs)
    s.frame_set(1)
    return np.array(frames).reshape(len(frames),2,2,4,4)
def transfer(s,shell,bones):
    fields=topography(bones)
    chest=shell.parent
    graph=bpy.context.evaluated_depsgraph_get()
    for o in list(chest.children):
        if o.hide_render:continue
        if o.name.startswith('Trouser cord'):hide(o);continue
        if o.type=='CURVE' and o.name.startswith(('Stitch • pocket facing','Lockstitched edge','Hem • folded over','Pullover • side seam')):
            meshdata=bpy.data.meshes.new_from_object(o.evaluated_get(graph))
            q=bpy.data.objects.new('Flex • '+o.name,meshdata)
            q.parent=chest
            q.matrix_basis=o.matrix_basis.copy()
            s.collection.objects.link(q)
            hide(o)
            o=q
        elif o not in (shell,s.objects['Kangaroo pocket']):continue
        assert not o.data.shape_keys
        old=readco(o.data.vertices)
        assert np.allclose(np.asarray(o.matrix_basis),np.eye(4))
        co=hemwarp(old,fields)
        assert np.allclose(co[0],old)
        morph(o,co)
def tailor(s,shell):
    bones=record(s,shell)
    points,faces,guide=cut(bones)
    chest=shell.parent
    denim=s.objects['Cargo trousers • R'].data.materials[0]
    seam=s.objects['Stitch • leg'].data.materials[0]
    for o in s.objects:
        if o.name=='Hip' or o.name.startswith(('Cargo trousers • ','Stitch • leg')):hide(o)
    drape=surface('Trousers • joined seat',points,faces.tolist(),denim,chest,level=1)
    side=drape.data.attributes.new('Tailor panel','INT','FACE')
    side.data.foreach_set('value',np.repeat(np.array([0,1],dtype='i4'),len(faces)//2))
    drape['Cut']='Matched inseam, rolled knee, original ankle axis'
    for j,path in enumerate(guide):
        curve=points[:,path]
        across=unitv(points[:,path+1]-points[:,path-1])
        normal=unitv(np.cross(across,np.gradient(curve,axis=1)))*(1-2*j)
        trace('Topstitch • outer leg '+('R','L')[j],curve+.00007*normal,.00079,seam,chest,level=1)
    transfer(s,shell,bones)
    print('TROUSERS',points.shape,faces.shape,flush=True)
def revise(tag,src):
    source=BUILD/src/'25.blend'
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene;Set.N=120;Set.shot=25;Set.group=s.collection
    s.frame_set(1)
    shell=s.objects['Pullover • shaped back']
    pocket(s,shell)
    tailor(s,shell)
    s['version']=tag;s['Clothing base']=sha(source)
    configure(s,1080,44,'cpu')
    save(s,BUILD/tag/'25.blend')
if __name__=='__main__':revise(*sys.argv[sys.argv.index('--')+1:])
