"""Check the fitted gloves against faces, grips, latches and cloth in action shots.

An approximate surface distance from sparsely sampled vertices is a diagnostic.
The overlap counts are computed on all evaluated triangles inside the bboxes.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import numpy as np,bpy
from mathutils.bvhtree import BVHTree
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view
from collections import defaultdict

class Part:
    def __init__(self,objects,panel=None):
        self.panel=panel
        self.objects=[o for o in objects if o and not o.hide_render and o.type in ('MESH','CURVE')]
        assert self.objects
        self.old={}
        self.baked=None
        self.box=None
        self.saved=[]
    def positions(self,dg):
        if self.box is None:
            verts=[];triangles=[];size=0
            for ob in self.objects:
                ev=ob.evaluated_get(dg)
                ok=ob.type=='MESH'
                data=ev.data if ok else ev.to_mesh()
                v=np.empty(len(data.vertices)*3,np.float32)
                data.vertices.foreach_get('co',v)
                T=np.array(ev.matrix_world)
                x=v.reshape(-1,3)@T[:3,:3].T+T[:3,3]
                verts.append(x)
                key=ob.name,len(v)
                if key not in self.old:
                    data.calc_loop_triangles()
                    ix=np.empty(3*len(data.loop_triangles),np.int32)
                    data.loop_triangles.foreach_get('vertices',ix)
                    tri=ix.reshape(-1,3)
                    if self.panel is not None:
                        h=np.empty(len(tri),np.int32)
                        data.loop_triangles.foreach_get('polygon_index',h)
                        codes=np.empty(len(data.polygons),np.int32)
                        data.attributes['Panel id'].data.foreach_get('value',codes)
                        tri=tri[codes[h]==self.panel]
                        assert len(tri)
                    self.old[key]=tri
                triangles.append(self.old[key]+size)
                size+=len(x)
                if not ok:ev.to_mesh_clear()
            self.x=np.vstack(verts)*1e3
            self.triangles=np.vstack(triangles)
            self.box=self.x.min(0),self.x.max(0)
        return self.x
    def tree(self,dg):
        if not self.baked:
            self.baked=BVHTree.FromPolygons(self.positions(dg),self.triangles,all_triangles=True)
        return self.baked
    def overlap(self,other,dg):
        x=self.positions(dg);y=other.positions(dg)
        if np.any(self.box[1]<other.box[0]) or np.any(other.box[1]<self.box[0]):return None
        hit=self.tree(dg).overlap(other.tree(dg))
        if not hit:return None
        k=self.triangles[[r for r,s in hit],0]
        return len(hit),x[k].mean(0)
    def gap(self,other,dg):
        x=self.positions(dg);y=other.positions(dg)
        lo,hi=other.box
        t=other.tree(dg)
        near=lambda p:t.find_nearest(p)[-1]
        return min(map(near,x[::max(5,len(x)//167)]))
    def reset(self):
        self.box=self.baked=None

def run(n,tag,step=1,low=1,hi=120):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n:02d}.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();o=s.objects
    hand=['R','L']
    pieces={j:Part([o['Glove and fingertip • '+j]]+[x for x in s.objects if x.get('embroidered')==j]) for j in hand}
    joined=o.get('Raglan • fleece') if n in (11,13) else None
    coat=joined or next(v for v in o['Expression | nagi'].parent.parent.children if v.name.startswith('Sweatshirt'))
    pieces.update(face=Part([o['Performance • skin']]),chest=Part([coat],0 if joined else None))
    names=[]
    for j,r in enumerate(hand):
        key='sleeve'+r
        pieces[key]=Part([coat],j+1) if joined else Part([o['Fleece • folds '+str(2*j-1)]])
        if n==9:
            for short,title in [('wide','Shoulder webbing • '),('strap','Chest strap • '),('loose','Loose webbing • ')]:
                pieces[short+r]=Part([o[title+r]]);names.append(short+r)
            for short,node in [('metal','D-ring • '+('right' if j==0 else 'left')),
                              ('clip','Sternum clip • '+('socket' if j==0 else 'tongue'))]:
                pieces[short+r]=Part(o[node].children_recursive);names.append(short+r)
        elif n==13:
            if 'Cross-body • indigo strap' in o:
                if j==0:
                    pieces['bagR']=Part([o['Cross-body • indigo strap']])
                    names.append('bagR')
            else:
                pieces['bag'+r]=Part([o['Long handles'+('' if j==0 else '.001')]])
                names.append('bag'+r)
    if n==9:
        pieces['cowl']=Part([o['Hood • shoulder load']])
        names.append('cowl')
    if n==13:
        pieces['cowl']=Part([o['Crossed hood • fleece']])
        names+=['cowl']
        if not o['Shoulder pad'].hide_render:
            pieces['pad']=Part([o['Shoulder pad']])
            names+=['pad']
    pairs=[(k,v) for k in hand for v in ['face','chest',*names]]
    pairs+=[('face',k) for k in ['sleeveR','sleeveL',*names]]
    if n==9:
        legs=[q for q in o['Motion • nagi'].children if q.name.startswith('Cargo trousers')]
        pieces['trousers']=Part(legs)
        pairs+=[('trousers','chest')]
        for k in hand:
            pairs+=[(u+k,'sleeve'+k) for u in ('wide','metal','clip')]
            pairs+=[(u+k,'cowl') for u in ('metal','clip')]
            pairs+=[(k,'trousers')]
            pairs+=[(u+k,'chest') for u in ('clip','metal')]
            pairs+=[('strap'+k,'cowl')]
    if n==13:
        legs=[q for q in o['Motion • nagi'].children if q.name.startswith('Cargo trousers')]
        pieces['trousers']=Part(legs)
        pairs.extend([('trousers','chest'),('L','trousers'),('satchel','trousers')])
        pieces['satchel']=Part(o['Navy bag | swing'].children_recursive)
        pairs.extend([('bagR','sleeveR'),('bagR','chest'),('bagR','cowl'),('satchel','sleeveR'),('satchel','chest')])
    if n==11 and joined:
        pieces['canopy']=Part(o['Pack • canopy'].children_recursive)
        pieces['legs']=Part([q for q in o['Motion • nagi'].children if q.name.startswith('Cargo trousers')])
        pieces['roll']=Part([o['Rolled hood']])
        pieces['hood']=Part([o['Hood • shoulder load']])
        pieces['hanger']=Part([k for k in o['Parachute • harness'].children_recursive if
            k.name.startswith(('Shoulder strap','Webbing • chest','Keeper','Socket','Retainer','Bright edge'))])
        for k in ['canopy','legs','roll','hood','hanger']:
            pairs += [(k,r) for r in ('R','L','face')]
        pairs += [('R','sleeveL'),('L','sleeveR'),('roll','canopy')]
        pairs += [(k,'sleeve'+a) for k in ('canopy','legs','roll') for a in hand]
    if n==13 and joined:
        # The hand extends under its own elastic cuff. Compare it with
        # the other two panels and keep the three panels distinct.
        pairs += [('R','sleeveL'),('L','sleeveR'),('bagR','sleeveL'),('satchel','sleeveL')]
        if 'Personal cable' in o:
            pieces['wire']=Part([o[k] for k in ['Personal cable','In-line relief']])
            pairs+=[('wire',k) for k in ('face','bagR','R','L','sleeveR','sleeveL','cowl','chest')]
    hands=[pieces[i].objects[0].parent for i in hand]
    for k in names:
        print('PART',k,len(pieces[k].objects),flush=True)
    contact=[];events=defaultdict(list)
    measured=[]
    def uv(p):
        u=world_to_camera_view(s,s.camera,p)
        return np.array([405*u.x,720*(1-u.y)])
    for f in range(low,hi+1,step):
        s.frame_set(f)
        for g in pieces.values():g.reset()
        row=[]
        for i,j in pairs:
            p,q=pieces[i],pieces[j]
            hit=p.overlap(q,dg)
            if hit:
                count,center=hit
                if i in hand:
                    h=hands[hand.index(i)]
                    co=h.matrix_world.inverted()@Vector(center*.001)
                    center=1e3*np.array(co)
                events[i+'@'+j].append((count,f,*(np.round(center,1))))
                row.append(count)
            else:row.append(0)
        if n==13:
            gaps=[pieces['bagR'].gap(pieces['R'],dg)]
        elif n==9:
            gaps=[]
            for k in 'RL':
                u='wide' if f<=64 else 'clip'
                gaps.append(pieces[u+k].gap(pieces[k],dg))
        else:gaps=[]
        measured.append([f,*np.asarray([uv(h.matrix_world.translation) for h in hands]).ravel(),*gaps])
        contact.append([f,*row])
        if f==low or f%24==0:print(f,[i+j for (i,j),c in zip(pairs,row) if c],np.round(gaps,1),flush=True)
    prefix=ROOT/'qa'/'contact'/f'trail-{n}-{tag}-{step}-{low}'
    np.savetxt(str(prefix)+'-counts.csv',contact,fmt='%d',delimiter=',',header='f,'+','.join(i+'@'+j for i,j in pairs))
    np.savetxt(str(prefix)+'-grips.csv',measured,fmt='%.4f',delimiter=',',header='frame,Rx,Ry,Lx,Ly,approx mm')
    for key,line in sorted(events.items()):
        peak=max(line)
        print(key,len(line),line[0][1],line[-1][1],'peak',peak[:2],'local mm',np.round(peak[2:],1))
    print('pairs',len(pairs),'flags',len(events),len(contact),'frames')
if __name__=='__main__':
    n,tag,*args=sys.argv[sys.argv.index('--')+1:]
    run(int(n),tag,*map(int,args))
