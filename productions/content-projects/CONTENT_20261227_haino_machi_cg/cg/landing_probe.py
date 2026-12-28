"""Check actual glove and sleeve geometry against the landing surface. Units: mm."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
from switch_probe import samples
import bpy,numpy as np
from mathutils import Matrix
from bpy_extras.object_utils import world_to_camera_view as project

def main(tag):
    data=[]
    for n in (2,3):
        bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/f'{n:02d}.blend'),load_ui=False,use_scripts=False)
        sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
        for side in ('L','R'):
            wrist=sc.objects[side+' • wrist']
            ids=[next(h for h in wrist.children if h.name.startswith(t+' • 1')) for t in ('Index','Middle','Ring','Little','Thumb')]
            groups=[[p for p in digit.children_recursive if p.type=='MESH'] for digit in ids]
            groups.extend([[u for u in wrist.children if u.type=='MESH'],[sc.objects['Sleeve • '+side]]+[u for u in sc.objects if u.name.startswith('Elastic • sleeve') and ('.001' in u.name)==(side=='L')]])
            shoe=sc.objects[side+' • instep']
            groups.append([k for k in shoe.children if k.type=='MESH'])
            identity=Matrix.Identity(4)
            for f in range(1,121,1):
                sc.frame_set(f)
                row=[]
                for g in groups:
                    v=np.concatenate([samples(u,dg,identity) for u in g])
                    row.append(v[:,2].min())
                pnt=wrist.matrix_world.translation
                p=project(sc,sc.camera,pnt)
                data.append([120*(n-2)+f,int(side=='R'),*row,405*p.x,720*(1-p.y),*pnt])
    data=np.array(data)
    for f in (1,31,45,47,49,50,51,52,54,100,120,121,144,160,176,190,207,216,229,240):
        print(f,np.round(data[(data[:,0]==f)&(data[:,1]==0),2:12].ravel(),1))
    p=ROOT/'qa/contact'/f'landing-{tag}.csv'
    np.savetxt(p,data,fmt='%.5f',delimiter=',',header='frame,isRight,index,middle,ring,little,thumb,palm,sleeve,shoe,x,y,wx,wy,wz')
    print('minima',np.min(data[:,2:10],axis=0).round(3),np.argmin(data[:,2:10],axis=0)%120+1)
    for side in [0,1]:
        a=data[(data[:,0]>=52)&(data[:,0]<=136)&(data[:,1]==side)]
        print('support',side,a[:,2:9].min(axis=0).round(3),'drift',1000*(a[:,12:].max(axis=0)-a[:,12:].min(axis=0)))
if __name__=='__main__':main(sys.argv[-1])
