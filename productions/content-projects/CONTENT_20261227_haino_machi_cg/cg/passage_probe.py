"""Floor contact on the sentry and prop, overlap checks and projection of Nagi."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import bpy,numpy as np
from mathutils import Matrix,Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from switch_probe import samples

def review(tag,step=0):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'26.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    d=jget(SOURCE/'approach.json')
    guard=s.objects['Motion • soldier'];hero=s.objects['Motion • nagi'];prop=s.objects['Prop • rifle']
    def meshes(o):
        return [p for p in o.children_recursive if p.type=='MESH' and not p.hide_render]
    def shape(parent,n):return next(o for o in parent.children_recursive if o.name.startswith(n))
    cache={};trees={};boxes={};hits={}
    def get(o):
        if o not in cache:
            a=samples(o,dg,Matrix.Identity(4))
            assert np.isfinite(a).all()
            cache[o]=a;boxes[o]=a.min(axis=0),a.max(axis=0)
        return cache[o]
    def tree(o):
        if o not in trees:
            a=o.evaluated_get(dg)
            trees[o]=BVHTree.FromPolygons(get(o),[tuple(p.vertices) for p in a.data.polygons])
        return trees[o]
    def check(A,B,what):
        for a in A:
            get(a);lo,hi=boxes[a]
            for b in B:
                get(b);l,h=boxes[b]
                if np.any(lo>h) or np.any(hi<l):continue
                hit=tree(a).overlap(tree(b))
                if hit:
                    name=what+' '+a.name+' x '+b.name
                    hits.setdefault(name,[]).append((f,len(hit)))
                    if f==1:
                        faces=a.evaluated_get(dg).data.polygons
                        xyz=get(a)[[faces[i].vertices[0] for i,j in hit]]
                        print('CONTACT',name,np.round(xyz.min(axis=0),2),np.round(xyz.max(axis=0),2))
    def uv(p):
        a=world_to_camera_view(s,s.camera,V(p))
        return np.array([405*a.x,720*(1-a.y)])
    def lowest(group):return min((get(o)[:,2].min(),o.name) for o in group)
    f=1;s.frame_set(f)
    g=meshes(guard);p=meshes(prop)
    fam={};assigned=set()
    for name in ['R • wrist','L • wrist','R • instep','L • instep','Dislodged respirator','Head • runner','Face • runner']:
        group=next((o for o in guard.children_recursive if o.name.startswith(name)),None)
        if group:
            fam[name]=[o for o in meshes(group) if o not in assigned];assigned.update(fam[name])
    for o in g:
        if o not in assigned:fam.setdefault('Body',[]).append(o)
    fam['Prop']=p
    mins={}
    for label,group in fam.items():
        if not group:continue
        mn,obj=lowest(group);mins[label]=[mn,obj]
        print(label,'z',round(mn,4),obj,flush=True)
        if label=='Body':
            for o in group:
                z=get(o)[:,2].min()
                if z<.25 or o.name.startswith(('Sleeve','Combat','Expression','Neck','Cargo')):print(o.name,round(z,2),np.round(get(o)[get(o)[:,2].argmin()],2))
    for side in 'LR':
        hand=fam[side+' • wrist']
        keys=[]
        if 'Sentry • relaxed fingers '+side in s.objects:
            from hand_probe import region
            ob=s.objects['Sentry • relaxed fingers '+side]
            values=region(ob.evaluated_get(dg));p0=get(ob)
            for digit in range(5):
                pts=p0[values==digit]
                keys.append(np.r_[pts[:,2].min(),uv(pts.mean(0)*.001)])
            print('Zn UV fingers',side,np.round(keys,1).ravel())
            if side=='L':
                distances=[]
                for o in p:
                    q=get(o)
                    if np.any(q.min(0)>p0.max(0)+5.) or np.any(q.max(0)<p0.min(0)-5.):continue
                    t=tree(o)
                    r=t.find_nearest
                    distances.extend([r(v)[3] for v in p0])
                print('L hand clearance',round(min(distances),4),'mm')
            continue
        for digit in ['Index','Middle','Ring','Little','Thumb']:
            tip=shape(s.objects[side+' • wrist'],digit+' • 3')
            pts=np.concatenate([get(p0) for p0 in meshes(tip)])
            keys.append(np.r_[pts[:,2].min(),uv(pts.mean(0)*.001)])
        print('Zn UV tips',side,np.round(keys,1).ravel())
    check(g,p,'prop')
    skull=meshes(shape(guard,'Face • runner'))
    check(skull,[x for x in g if x.name.startswith('Sleeve')],'head')
    check([s.objects['Sleeve • L']],[s.objects['Sleeve • R']],'guard')
    # Component groups useful to calibrate the bridge and the worn steel lip.
    for o in g+p:
        if o.name.startswith(('Filter pad','Combat helmet','Bore','Expression |','End plate')):
            co=get(o)
            print(o.name,np.round(uv(co.mean(axis=0)*.001),1),'bounds',np.round(np.c_[co.min(axis=0),co.max(axis=0)].T,1).ravel())
    rows=[]
    if step:
        hands=[meshes(shape(hero,side+' • wrist')) for side in 'LR']
        feet=[meshes(shape(hero,side+' • instep')) for side in 'LR']
        legs=[shape(hero,'Cargo trousers • '+side) for side in 'LR']
        arms=[shape(hero,'Sleeve • '+side) for side in 'LR']
        torso=[shape(hero,n) for n in ['Sweatshirt','Kangaroo pocket','Hood • pull back']]
        eye=shape(hero,'Expression | nagi')
        if 'Performance • skin' in s.objects:
            eye=s.objects['Performance • skin']
            pocket='Relay pocket' if 'Relay pocket' in s.objects else 'Kangaroo pocket'
            torso=[s.objects[n] for n in ['Pullover • shaped back',pocket,'Hood • slack and returned','Cowl • double ply']]
            arms=[s.objects['Fleece • folds '+str(side)] for side in (1,-1)]
        prop_g=g+p
        for f in range(1,121,step):
            s.frame_set(f)
            for o in list(cache):
                if o not in prop_g:cache.pop(o,None);trees.pop(o,None)
            for j in range(2):
                check(hands[j],torso+legs,'hands')
                check([arms[j]],legs,'arms')
                check(feet[j],[legs[1-j]],'boots')
                check(feet[j],prop_g,'near')
            check([legs[1]],[legs[0]],'trouser')
            check(feet[0],feet[1],'shoes')
            pt=.001*get(eye)[[33,133,263,362]].mean(axis=0)
            z=[lowest(group)[0] for group in feet]
            rows.append([f,*z,*uv(pt),*d['eye'][f-1]])
        a=np.array(rows)
        print('soles min (mm)',a[:,1:3].min(axis=0).round(3))
        print('eye centre projection',np.round(np.percentile(np.linalg.norm(a[:,3:5]-a[:,5:7],axis=1),[50,95,100]),3))
    for name,v in hits.items():print(name,v[0],v[-1],len(v))
    jput(ROOT/'qa'/'parapet'/f'passage-{tag}-{step}.json',dict(rows=rows,hits=hits,minimum=mins))
if __name__=='__main__':review(sys.argv[-2],int(sys.argv[-1]))
