"""Post-save per-frame contact and nonadjacent face intersections, C7/22/35.
Read actual poses and subdivisions after loading with scripts disabled. Distances
are to a conservative solid approximation of the case, glass, island and buttons.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from dexterity import device_boxes
from mathutils.bvhtree import BVHTree
import collections
def arrays(o):
    v=np.empty(3*len(o.data.vertices),np.float32)
    o.data.vertices.foreach_get('co',v)
    return v.reshape(-1,3)
def region(o):
    group=o.data.attributes['Anatomical region']
    v=np.empty(len(group.data),np.float32);group.data.foreach_get('value',v)
    return np.rint(v).astype(int)
def sign_dist(x,center,half):
    d=np.abs(x-center)-half
    return norm(np.maximum(d,0))+np.minimum(d.max(1),0)
def check(n,tag,step=1):
    path=BUILD/tag/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
    prefix='Hand • black latex ' if n==27 else 'Hand • ' if n==22 else 'Glove and fingertip • '
    objects=[s.objects[prefix+c] for c in 'RL']
    phone=next((o for o in s.objects if o.name.startswith('Phone |')),None)
    contacts=[];overlaps=[];counts=collections.Counter()
    for frame in range(1,s.frame_end+1,step):
        s.frame_set(frame)
        geometry=[o.evaluated_get(d) for o in objects]
        if frame==1:
            poly=[[tuple(p.vertices) for p in o.data.polygons] for o in objects]
            groups=[region(o) for o in objects];live=[region(o) for o in geometry]
            print('Hands',len(poly[0]),len(live[0]),flush=True)
        candidates=[]
        for j,(o,evalhand) in enumerate(zip(objects,geometry)):
            loc=np.asarray(o.matrix_world)
            v=np.empty(3*len(o.data.vertices),np.float32)
            o.data.shape_keys.key_blocks[frame-1].data.foreach_get('co',v)
            pts=v.reshape(-1,3)@loc[:3,:3].T+loc[:3,3]
            candidates.append(BVHTree.FromPolygons(pts,poly[j]))
        selferr=[]
        for j,tree in enumerate(candidates):
            pairs=tree.overlap(tree)
            cut=0
            for k,l in pairs:
                if k>=l or not set(poly[j][k]).isdisjoint(poly[j][l]):continue
                p,q=groups[j][poly[j][k][0]],groups[j][poly[j][l][0]]
                counts[(j,int(min(p,q)),int(max(p,q)))]+=1
                cut+=1
            selferr.append(cut)
        cross=candidates[0].overlap(candidates[1])
        overlaps.append([frame,*selferr,len(cross)])
        distances=[]
        if phone:
            for j,o in enumerate(geometry):
                transform0=np.array(phone.matrix_world.inverted()@o.matrix_world)
                v=arrays(o)
                x=v@transform0[:3,:3].T+transform0[:3,3]
                ds=np.minimum.reduce([sign_dist(x,c,h) for c,h in device_boxes(n)])*1000.
                minima=np.full(6,1.e6)
                np.minimum.at(minima,live[j],ds)
                distances.extend(minima.tolist())
            contacts.append([frame,*distances])
        if frame in (1,58,120):print('HAND',n,frame,selferr,len(cross),np.round(distances,2),flush=True)
    folder=ROOT/'qa'/'contact';folder.mkdir(parents=True,exist_ok=True)
    np.savetxt(folder/f'topology-{n}-{tag}-{step}.csv',np.asarray(overlaps),delimiter=',',fmt='%d',header='f,within_R,within_L,across')
    if phone:
        np.savetxt(folder/f'hand-{n}-{tag}-{step}.csv',np.asarray(contacts),delimiter=',',fmt='%.5f',
                   header='f,'+','.join(side+str(j) for side in 'RL' for j in range(6)))
        print('DISTANCE',n,'minima',np.round(np.min(contacts,axis=0)[1:],3),'worst frame',np.argmin(np.min(np.array(contacts)[:,1:],axis=1))*step+1)
    print('CROSS',n,len(overlaps),'counts per group',counts.most_common(9))
    print('MAX',n,np.max(overlaps,axis=0),'frames',np.count_nonzero(np.array(overlaps)[:,1:],axis=0),flush=True)
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,tag,step=arg.split(':');check(int(n),tag,int(step))
