"""C01. Projection of the hood and both shoes; no proxy skeleton for sole clearances."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
from mathutils import Matrix
import bpy,numpy as np

# Frame : top of hood, right contact, left contact. Approximate observations in a
# 620x512 crop shown at half size, with upper left pixel (330,672) on the source.
MARKS={1:(226,108,220,214,284,235),26:(225,113,220,214,284,235),43:(221,119,220,214,285,235),
52:(216,120,222,214,284,235),58:(209,119,222,214,284,235),65:(198,111,222,214,270,222),
70:(190,107,222,214,245,216),74:(182,106,222,214,213,210),78:(174,104,222,214,199,209),
82:(164,100,222,214,170,204),86:(155,96,221,213,146,198),90:(145,88,215,204,137,196),
94:(134,83,193,193,138,196),98:(124,76,169,178,138,196),102:(116,69,147,169,138,196),
106:(109,61,0,0,134,194),110:(101,54,0,0,128,187),114:(94,47,0,0,119,177),
117:(88,42,0,0,113,169),120:(83,38,0,0,105,162)}

def main(tag):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'01.blend'),load_ui=False,use_scripts=False)
    scene=bpy.context.scene;c=scene.camera
    scene.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    h=scene.objects['Hood • pull back']
    shoes=[[j for j in scene.objects[x+' • instep'].children if j.type=='MESH'] for x in 'RL']
    base=Matrix.Identity(4);rows=[]
    err=[]
    for f in range(1,121):
        scene.frame_set(f)
        inv=np.array(c.matrix_world.inverted())
        def project(p):
            v=p*.001@inv[:3,:3].T+inv[:3,3]
            xy=v[:,:2]*(1920*c.data.lens/36)/(-v[:,2:])
            return (xy*np.array([1,-1])+[210,288])*.5
        p=project(samples(h,dg,base))
        hy=p[:,1].min()
        hx=p[p[:,1]<hy+4,0].mean()
        pts=[hx,hy]
        root=scene.objects['Motion • nagi']
        body=scene.objects['Chest • pitch, roll, twist']
        for j,u in enumerate(('R','L')):
            ankle=scene.objects[u+' • instep']
            hip=body.location.copy();hip.x+=.079*(2*j-1)
            ext=(hip-ankle.location).length/.807
            if ext>1.0003:print("reach",u,f,round(ext,5))
        foot=[]
        for units in shoes:
            v=np.concatenate([samples(obj,dg,base) for obj in units])
            w=project(v)
            y=w[:,1].max()
            x=w[w[:,1]>y-3,0].mean()
            pts.extend([x,y])
            d=np.abs(v-[6574,0,1233])-[102,4212,31]
            clearance=np.linalg.norm(np.maximum(d,0),axis=1)+np.minimum(np.max(d,axis=1),0)
            foot.extend([v[:,2].min()-1080,clearance.min()])
        rows.append([f,*pts,*foot])
        if f in MARKS:
            e=np.array(pts).reshape(3,2)-np.array(MARKS[f]).reshape(3,2)
            if not MARKS[f][2]:e[1,:]=np.nan
            err.append(e)
            print(f,np.round(e,1).ravel(),flush=True)
    rows=np.array(rows)
    p=ROOT/'qa/contact'/f'launch-{tag}.csv'
    p.parent.mkdir(exist_ok=True,parents=True)
    np.savetxt(p,rows,fmt='%.4f',delimiter=',',header='f,hx,hy,rx,ry,lx,ly,Rfloor,Rlip,Lfloor,Llip')
    print('Min distance to roof and cap [mm]',rows[:,-4:].min(axis=0))
    print('R support',rows[:85,-4].min(),rows[:85,-4].max(),'L support',rows[91:107,-2].min(),rows[91:107,-2].max())
    print('Mean projection distance (405 wide)',np.nanmean(np.linalg.norm(err,axis=2),axis=0)*.75)
    print('Peak projection distance (405 wide)',np.nanmax(np.linalg.norm(err,axis=2),axis=0)*.75)
if __name__=='__main__':main(sys.argv[-1])
