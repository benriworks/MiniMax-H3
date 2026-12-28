"""Read the collision proxies from evaluated meshes, in the actor's world frame."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from plant_masks import group as category
def volume(objects,dg,inv=np.eye(4)):
    all0=[]
    for o in objects:
        if o.hide_render or o.type not in ('CURVE','MESH'):continue
        g=o.evaluated_get(dg)
        d=g.data if o.type=='MESH' else g.to_mesh()
        if d:
            v=np.empty((len(d.vertices),3),'f')
            d.vertices.foreach_get('co',v.ravel())
            mat=inv@np.asarray(g.matrix_world)
            all0.append(v@mat[:3,:3].T+mat[:3,3])
        if o.type=='CURVE':g.to_mesh_clear()
    return np.array(np.concatenate(all0)*1000.,'f')
def build(n,tag):
    p=BUILD/tag/f'{n}.blend'
    out=DATA/f'brace_shapes_{n}_{tag}.npz'
    if out.exists():raise FileExistsError(out)
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=bpy.context.scene;s.frame_set(1)
    o=s.objects;dg=bpy.context.evaluated_depsgraph_get()
    root=o['Motion • nagi'];pr=o['Prop • rifle']
    gear=[a for a in pr.children if a.type=='MESH' and not a.name.startswith(('Volume','Amber','Flash','Incandescent'))]
    mask=[a for a in root.children_recursive if category(a)==9 and a not in gear and not a.hide_render]
    helmet=o['Reconstructed skull • OpenCV']
    inv=np.asarray(helmet.matrix_world.inverted())
    cover=volume(mask,dg,inv)
    assert len(cover)>20
    pieces=['Sweatshirt','Hip','Cargo trousers • L','Cargo trousers • R','Fleece • folds 1','Fleece • folds -1']
    info={}
    for name in ['L','R']:
        mesh=o['Glove and fingertip • '+name]
        arr=np.empty(len(mesh.data.vertices),'f')
        mesh.data.attributes['Anatomical region'].data.foreach_get('value',arr)
        info['tags'+name]=arr
    armor=[];boxes=[]
    loc=np.asarray(pr.matrix_world.inverted())
    for ob in gear:
        r=loc@np.asarray(ob.matrix_world)
        verts=volume([ob],dg,np.asarray(ob.matrix_world.inverted()))
        low=verts.min(0);hi=verts.max(0)
        centers=r[:3,:3]@((low+hi)/2)+r[:3,3]*1000.
        dims=(hi-low)/2
        boxes.append([*centers,*dims,*r[:3,:3].ravel()]);armor.append(ob.name)
    tool=volume(gear,dg,loc)
    print('MASK',n,len(cover),cover.min(0),cover.max(0),'PROP',len(tool),len(armor),flush=True)
    # Omit the hidden lining and effects. Keep the actual evaluated sleeve,
    # with the armature and a single level of Catmull-Clark.
    parts=['Chest','Hip','ThighL','ThighR','ArmL','ArmR']
    raw=[[] for _ in parts]
    for i in range(120):
        s.frame_set(i+1)
        for k,name in enumerate(pieces):
            item=o[name]
            xy=volume([item],dg)
            if k in [4,5]:xy=xy[:len(item.data.vertices)]
            raw[k].append(xy)
    for label,v in zip(parts,raw):
        print(label,np.shape(v),flush=True)
        info[label]=np.stack(v)
    last=volume(mask,dg,np.asarray(helmet.matrix_world.inverted()))
    print('Movement of mask',np.percentile(norm(last-cover),[50,95,100]),flush=True)
    np.savez(out,scene=sha(p),names=armor,boxes=boxes,tool=tool,mask=cover,**info)
    print('SAVED',out.name,flush=True)
if __name__=='__main__':
    for cut in sys.argv[sys.argv.index('--')+1:]:
        n,tag=cut.split(':')
        build(int(n),tag)
