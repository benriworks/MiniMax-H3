"""Contact study for the reverse angle, including self-occluded geometry."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trail_probe import *

class Yoke(Part):
    def positions(self,dg):
        if self.box is None:
            super().positions(dg)
            uv=self.objects[0].evaluated_get(dg).data.vertices
            if len(self.saved)==0:
                select=np.fromiter((any(i.group==0 and i.weight>.71 for i in v.groups) for v in uv),bool)
                self.saved.append(select[self.triangles].all(1))
            self.triangles=self.triangles[self.saved[0]]
        return self.x
def trial(tag,step):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'23.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();o=s.objects
    root=o['Motion • nagi']
    parts={}
    for j,side in enumerate('LR'):
        parts['arm'+side]=Part([o['Fleece • folds '+str(1-2*j)]])
        parts['upper'+side]=Yoke([o['Fleece • folds '+str(1-2*j)]])
        parts['hand'+side]=Part([o['Glove and fingertip • '+side]])
        parts['leg'+side]=Part([v for v in root.children if v.name.startswith('Cargo trousers • '+side)])
    parts['skull']=Part([o['Expression | nagi']])
    parts['hood']=Part([o['Hood • pull back']])
    parts['back']=Part([o['Fleece • diagonal pleats']])
    pairs=[]
    for side in 'LR':
        for q in ['arm','hand']:
            key=q+side
            pairs.extend((key,k) for k in ['skull','hood','legL','legR'])
        pairs.append(('hand'+side,'back'))
        pairs.append(('hand'+side,'upper'+side))
    pairs.extend([('handR','handL'),('armL','armR'),('handR','armL'),('handL','armR')])
    event=defaultdict(list)
    stats=[]
    for f in range(1,121,step):
        s.frame_set(f)
        for p in parts.values():p.reset()
        row=[]
        for k,v in pairs:
            info=parts[k].overlap(parts[v],dg)
            if info:
                ct,x=info
                pos=o['Sweatshirt'].parent.matrix_world.inverted()@Vector(x*.001)
                u=world_to_camera_view(s,s.camera,Vector(x*.001))
                event[k+'@'+v].append((ct,f,*[round(c*1000) for c in pos],round(u.x*1080),round((1-u.y)*1920)))
                row.append(ct)
            else:row.append(0)
        stats.append([f,*row])
        if f==1 or f%10==1:print('Contacts',f,[k+'@'+v for (k,v),a in zip(pairs,row) if a],flush=True)
    for label,ev in event.items():
        print(label,len(ev),ev[0][1],ev[-1][1],max(ev))
    loc=ROOT/'qa'/'contact'/f'watch-{tag}-{step}.csv'
    np.savetxt(loc,stats,fmt='%d',delimiter=',',header='frame,'+','.join(k+'@'+v for k,v in pairs))
    print('Intersections',len(event),'groups',len(pairs),len(stats))
if __name__=='__main__':
    tag,step=sys.argv[-2:]
    trial(tag,int(step))
