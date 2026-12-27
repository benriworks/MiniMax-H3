"""Validate animated contacts, trajectories and sightlines in the pump gallery."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
import bpy,numpy as np
from mathutils import Matrix,Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

def inspect(tag,step):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'27.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();obs=s.objects
    d=jget(SOURCE/'gantry.json')
    refs=np.asarray(d['survey']);ids=d['ids']
    vessel=obs['Pour • drum'];doc=obs['Motion • doctor']
    def meshes(obj):
        return [p for p in obj.children_recursive if p.type in ('MESH','CURVE') and not p.hide_render]
    def group(prefix):
        return [p for p in obs if p.name.startswith(prefix) and not p.hide_render and p.type in ('MESH','CURVE')]
    boots=[meshes(obs[j+' • instep']) for j in 'RL']
    gloves=[meshes(obs[j+' • wrist']) for j in 'RL']
    arms=group(('Rubber gauntlet','Sleeve • ','White sleeve •'))
    overall=group(('Sweatshirt','Skirt • cotton','Lapels','Coat •','Rib collar','Wool front','Respirator •'))
    jar=meshes(vessel)
    head=obs['Face • doctor']
    headparts=group(('Goggle shield','Expression | doctor','Shield rim','Performance • skin','Wraparound lens'))
    liquid=obs['Pour • moving surface']
    static=group(('Lidded drum','Barrel wall','Container shoulder','Sight • line','Glass cover','Tube guard','Funnel','Lip','Recirculating lines'))
    I=Matrix.Identity(4)
    hits={};points={};tree={};bounds={}
    def get(obj):
        if obj not in points:
            ev=obj.evaluated_get(dg)
            if obj.type=='MESH':
                poly=ev.data;co=samples(obj,dg,I)
            else:
                poly=ev.to_mesh()
                co=np.array([tuple(ev.matrix_world@p.co) for p in poly.vertices])*1000
            assert len(co)>0 and np.isfinite(co).all(),obj.name
            points[obj]=co
            bounds[obj]=co.min(0),co.max(0)
            tree[obj]=BVHTree.FromPolygons(co,[tuple(p.vertices) for p in poly.polygons])
            if obj.type!='MESH':ev.to_mesh_clear()
        return points[obj]
    def bvh(x):
        get(x);return tree[x]
    def overlaps(what,g0,g1):
        for a in g0:
            get(a);l,h=bounds[a]
            for b in g1:
                get(b);lo,hi=bounds[b]
                if np.any(lo>h) or np.any(hi<l):continue
                q=tree[a].overlap(tree[b])
                if q:
                    k=what+' '+a.name+' x '+b.name
                    hits.setdefault(k,[]).append([f,len(q)])
    def uv(p):
        a=world_to_camera_view(s,s.camera,V(p))
        return np.array([675*a.x,1200*(1-a.y)])
    def nearest(hand,parts):
        pts=np.vstack([get(o) for o in hand])
        dst=1e4
        for o in parts:
            t=bvh(o);l,h=bounds[o]
            sel=pts[(np.maximum(pts-h,l-pts)<min(8.,dst)).all(axis=1)]
            if not len(sel):continue
            dst=min(dst,min(t.find_nearest(q)[-1] for q in sel))
        return dst
    rows=[];errs=[];sig=[]
    for f in range(1,121,step):
        s.frame_set(f)
        for o in list(points):
            if o not in static:points.pop(o);tree.pop(o)
        for r in boots:
            overlaps('boots',r,static)
        overlaps('arm',arms+overall+headparts,jar)
        overlaps('arm',arms,[liquid])
        overlaps('near',jar,static)
        overlaps('inner',gloves[0]+gloves[1]+group('Rubber gauntlet'),overall+headparts)
        overlaps('cloth',group('Skirt • cotton'),group(('Cargo trousers •','Boot • shaft')))
        if f==1:
            for i in range(2):
                overlaps('hands',gloves[i],jar)
            print('Glove gaps mm',nearest(gloves[0],group('Pour • bar')),nearest(gloves[1],group('Pour • body')),flush=True)
            for o in overall:print('coat',o.name,flush=True)
            for obj in static:
                if obj.name.startswith(('Barrel wall','Container shoulder')):
                    reg=[a for a in static if a!=obj and a.parent!=obj.parent and not a.name.startswith(('Funnel','Lip'))]
                    overlaps('stored',[obj],reg)
        start=get(liquid)[:20].mean(0)*.001
        end=get(liquid)[-20:].mean(0)*.001
        # Use the centre of the first and last mesh rings on the original cage.
        ev=liquid.evaluated_get(dg)
        co=ev.data.vertices
        if len(co)>=560:
            start=np.mean([tuple(co[j].co) for j in range(20)],axis=0)
            end=np.mean([tuple(co[j].co) for j in range(540,560)],axis=0)
        hole=vessel.matrix_world@V((.052,0,.559))
        gap=np.linalg.norm(np.array(hole)-start)*1000
        w=[min(get(o)[:,2].min() for o in k) for k in boots]
        rows.append([f,*w,gap,np.linalg.norm(end[:2])*1000,end[2]*1000,*uv(head.matrix_world.translation),*uv(hole)])
        cam=s.camera
        m=[np.linalg.norm(uv(d['world'][j])-refs[f-1,j]) for j in ids if d['visible'][f-1][j]]
        errs.extend(m)
        sig.append([(vessel.matrix_world.inverted()@obs[c+' • wrist'].matrix_world).translation[:] for c in 'RL'])
    a=np.array(rows)
    print('minimal boot height mm',a[:,1:3].min(0).round(3),'nozzle, radius, level',np.min(a[:,3:6],0).round(4),np.max(a[:,3:6],0).round(4))
    print('wrist drift mm',np.ptp(np.array(sig),axis=0).max()*1000,'camera residual',np.percentile(errs,[50,95,100]).round(2))
    for k,v in hits.items():print(k,v[0],v[-1],len(v))
    jput(ROOT/'qa'/'parapet'/f'pour-{tag}-{step}.json',dict(rows=rows,hits=hits,residual=np.percentile(errs,[50,95,100]).tolist()))
if __name__=='__main__':inspect(sys.argv[-2],int(sys.argv[-1]))
