"""Reopen the revised arcade shot. Compare the CG hand centre and the tracked
skin region, and recheck the supporting shoes against the floor."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trail_probe import *
from switch_probe import samples

def inspect(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'13.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    hero=s.objects['Motion • nagi']
    shoes=[next(o for o in hero.children if o.name.startswith(side+' • instep')) for side in 'RL']
    ob=s.objects['Glove and fingertip • R']
    arm=Part([ob])
    bag=s.objects['Navy bag | swing']
    ref=np.load(CACHE/'cast/grasp_13.npz')
    good=ref['observation'][:,2]>.37
    def xy(p):
        v=world_to_camera_view(s,s.camera,Vector(p))
        return np.array([405.*v.x,720.*(1.-v.y)])
    rows=[]
    for f in range(1,121):
        s.frame_set(f)
        q=[]
        arm.reset()
        center=arm.positions(dg).mean(0)*.001
        for foot in shoes:
            z=np.concatenate([samples(v,dg,Matrix.Identity(4)) for v in foot.children if v.type=='MESH' and not v.hide_render])
            q.append(z[:,2].min())
        rows.append([f,*q,*xy(center),*xy(bag.matrix_world.translation)])
        if f%30==0:print('Shoes',f,np.round(q,2),flush=True)
    data=np.array(rows)
    print('Lowest mm',np.min(data[:,1:3],axis=0),'contacts',(data[:,1:3]<1.05).sum(0))
    for direct,target in [(good,ref['observation'][:,:2]),(np.ones_like(good),ref['goal'])]:
        err=np.linalg.norm(data[direct,3:5]-target[direct],axis=1)
        print('Palm center',len(err),np.round(np.percentile(err,[50,95,100]),2))
    np.savetxt(ROOT/'qa/contact'/f'walk-{tag}.csv',data,delimiter=',',fmt='%.6f',
               header='frame,right_mm,left_mm,palmX,palmY,loadX,loadY')

if __name__=='__main__':inspect(sys.argv[-1])
