"""C02+03. Validate the placed and evaluated meshes, including the cut point."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hand_probe import arrays,region
from trail_probe import Part
from cvplayer import *

def inspect(tag,step):
    pair=tag.split('+')
    test=step<0
    step=abs(step)
    metrics=[]
    hits={}
    foot=[]
    history=[]
    tip=[]
    for n in [2,3]:
        bpy.ops.wm.open_mainfile(filepath=str(BUILD/pair[min(len(pair)-1,n-2)]/f'{n:02d}.blend'),load_ui=False,use_scripts=False)
        s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
        root=s.objects['POV rig']
        parts={}
        for j,name in enumerate('RL'):
            sign=str(2*j-1)
            parts['hand'+name]=Part([s.objects['Glove and fingertip • '+name]])
            parts['arm'+name]=Part([s.objects['Fleece • folds '+sign],s.objects['Stretched rib • '+sign]])
            parts['pants'+name]=Part([s.objects['Cargo trousers • '+name]])
            parts['shoe'+name]=Part(list(s.objects[name+' • instep'].children_recursive))
        pairs=[]
        for name in 'RL':
            for other in 'RL':
                pairs.append(('hand'+name,'shoe'+other))
                pairs.append(('hand'+name,'pants'+other))
                pairs.append(('arm'+name,'shoe'+other))
                pairs.append(('arm'+name,'pants'+other))
        pairs.extend([('shoeR','shoeL'),('armR','armL'),('pantsR','pantsL'),('pantsR','shoeL'),('pantsL','shoeR')])
        fastener=s.objects.get('Jacket • centre fold')
        extra=[]
        if fastener:
            extra=[('placket',p) for p in parts]
            parts['placket']=Part([fastener])
        cache={}
        selected=range(1,56,step) if n==2 else range(55,90,step)
        for f in sorted(set([*(selected if test else range(1,121,step)),1,120])):
            frame=f+(n-2)*120
            s.frame_set(f)
            data={};pose=[]
            for k,p in parts.items():
                p.reset()
                data[k]=p.positions(dg)
            labels=[];full=[]
            for j,side in enumerate('RL'):
                e=s.objects['Glove and fingertip • '+side].evaluated_get(dg)
                if side not in cache:cache[side]=region(e)
                u=data['hand'+side]
                h=np.full(6,1.e6)
                np.minimum.at(h,cache[side],u[:,2])
                w=s.objects[side+' • wrist']
                mat=np.array(w.matrix_world)
                pose.append(mat[:3,3]*1000.)
                row=[frame,j,*h,data['arm'+side][:,2].min(),data['shoe'+side][:,2].min(),
                     data['pants'+side][:,2].min(),*pose[-1]]
                metrics.append(row)
                full.append(u)
                if f in [1,52,120] and j==1:
                    print('Support (mm)',frame,np.round(row[2:11],2),flush=True)
            if frame in [120,121]:tip.append(np.vstack(full))
            for k,v in pairs+(extra if fastener and not fastener.hide_render else []):
                q=parts[k].overlap(parts[v],dg)
                if q:
                    count,xyz=q
                    c=s.camera
                    p=c.matrix_world.inverted()@V(xyz*.001)
                    xy=np.asarray(p[:2])/(-p[2])*c.data.lens*720/c.data.sensor_height+[202.5,360]
                    hits.setdefault(k+'@'+v,[]).append((frame,count,*np.round(xy,1)))
    for k,q in hits.items():
        print(k,len(q),q[0],q[-1],max(q,key=lambda x:x[1]))
    if test:
        print('Partial',tag,len(pairs),'pairs',len(metrics)//2,'frames',len(hits),'flagged',flush=True)
        return
    a=np.array(metrics,float)
    print('Pairs',len(pairs),'groups flagged',len(hits))
    print('Cut delta',np.max(norm(tip[0]-tip[1])).round(6))
    for i in (0,1):
        z=a[a[:,1]==i]
        sub=z[(z[:,0]>=52)&(z[:,0]<=136)]
        print(i,'min',z[:,2:11].min(0).round(3),'at',z[z[:,2:11].argmin(0),0])
        print(i,'support',sub[:,2:11].max(0).round(2),'drift',np.ptp(sub[:,11:],axis=0).round(6))
    np.savetxt(ROOT/'qa'/'contact'/f'touch-{tag}-{step}.csv',a,delimiter=',',fmt='%.7f',
               header='frame,side,index,middle,ring,little,thumb,palm,sleeve,shoe,trousers,wx,wy,wz')
if __name__=='__main__':inspect(sys.argv[-2],int(sys.argv[-1]))
