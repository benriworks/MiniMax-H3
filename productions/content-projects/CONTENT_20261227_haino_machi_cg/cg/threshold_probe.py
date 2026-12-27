"""Evaluate the saved C36. Supports of both shoes, door clearance, travel per foot plant."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from switch_probe import *

def main(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'36.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    root=s.objects['Motion • nagi'];shoes=[s.objects[token+' • instep'] for token in 'RL']
    doors=[s.objects['Door leaf '+token] for token in 'LR']
    parts=[o for o in root.children_recursive if o.type=='MESH' and not o.hide_render and len(o.data.vertices)<27500]
    from mathutils import Matrix
    inv=Matrix.Identity(4)
    data=[]
    last=[None,None]
    for f in range(1,121):
        s.frame_set(f)
        t=(f-1)/24
        gap=np.array([d.matrix_world.translation.x for d in doors])*1000
        near=9999.
        if -1.1<root.location.y<1.1:
            body=np.concatenate([samples(o,dg,inv)[::3] for o in parts])
            # Signed distance to the two door leaves, modelled as slabs at y=-89..+45 mm.
            gapx=np.minimum(body[:,0]-gap[0],gap[1]-body[:,0])
            gapy=np.abs(body[:,1]+22.)-67.
            near=(np.hypot(np.maximum(0,gapx),np.maximum(0,gapy))+np.minimum(0,np.maximum(gapx,gapy))).min()
        row=[f,root.location.y*1000,near,gap[1]-gap[0]]
        for k,o in enumerate(shoes):
            foot=np.concatenate([samples(p,dg,inv) for p in o.children if p.type=='MESH'])
            ground=np.where(foot[:,1]<-34.5,1.5,0.)
            dz=foot[:,2]-ground
            at_sill=abs(abs(foot[:,1])-107)<9
            sill=np.min(foot[at_sill,2]-np.where(foot[at_sill,1]<0,1.55,.08)) if np.any(at_sill) else 999.
            pivot=foot[np.argmin(dz)]
            move=-1
            if last[k] is not None and dz.min()<2.5:
                d0=last[k][:,2]-np.where(last[k][:,1]<-34.5,1.5,0.)
                if d0.min()<2.5:
                    j=(d0+dz).argmin()
                    move=np.linalg.norm(foot[j,:2]-last[k][j,:2])
            last[k]=foot
            row+=[dz.min(),sill,move,pivot[1],o.matrix_world.translation.y*1000]
        data.append(row)
    a=np.asarray(data)
    dst=ROOT/'qa/contact';dst.mkdir(exist_ok=True,parents=True)
    np.savetxt(dst/f'threshold-{tag}.csv',a,delimiter=',',fmt='%.5f',header='f,rootY,clearance,gate,Rfloor,Rsill,Rdrift,Rsy,Ry,Lfloor,Lsill,Ldrift,Lsy,Ly')
    print('DOOR',a[:,2].min(),a[:,2].argmin()+1,'FINAL GAP',a[-1,3])
    for i in (4,9):
        print('SOLE',i,a[:,i].min(),a[:,i].argmin()+1,'SILL',a[:,i+1].min(),a[:,i+1].argmin()+1)
        drift=a[:,i+2];print('STANCE DRIFT',np.median(drift[drift>=0]),drift.max(),drift.argmax()+1)
        print('HEELS',np.flatnonzero((a[:-1,i]>2.51)&(a[1:,i]<=2.51))+2)
    print('BOTH ABOVE FLOOR',np.flatnonzero((a[:,4]>3.5)&(a[:,9]>3.5))+1)
if __name__=='__main__':main(sys.argv[-1])
