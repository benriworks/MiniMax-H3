"""Intersection of the evaluated optical surface and visor with the forehead.
Soft seal contact is reported independently. All distances are head-local mm.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from junction_probe import *
from mathutils import Matrix

def check(n,tag,step):
    path=BUILD/tag/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    m=s.objects['Performance • skin']
    dg=bpy.context.evaluated_depsgraph_get()
    mask=[o for o in s.objects if not o.hide_render and o.name.startswith(
          ('Wraparound lens','Pressed shield • forehead','Pressed shield • return','Plastic clip','Shield hinge','Hinge rivet')) and o.type=='MESH']
    sample=sorted({*range(1,s.frame_end+1,step),s.frame_end})
    report={o.name:[] for o in mask}
    out=QC/'face'
    out.mkdir(exist_ok=True,parents=True)
    tri={}
    for f in sample:
        s.frame_set(f)
        inv=m.matrix_world.inverted()
        def info(o):
            item=o.evaluated_get(dg)
            if o.name not in tri:tri[o.name]=faces(item.data)
            v=data(item.data,np.asarray(inv@item.matrix_world))*1000.
            return v,tri[o.name]
        points,fac=info(m)
        take=(points[:,1]<-17)&(points[:,2]>-11)
        fac=fac[take[fac].any(1)]
        skin=tree(points,fac)
        for o in mask:
            v,p=info(o)
            hits=skin.overlap(tree(v,p))
            if not hits:continue
            ids=np.array(hits)[:,0]
            at=points[fac[ids]].mean(1)
            lo=at.min(0).round(2).tolist()
            hi=at.max(0).round(2).tolist()
            report[o.name].append([f,len(hits),lo,hi])
    for a,v in report.items():
        print(a,len(v),max(v,key=lambda h:h[1]) if v else '-',flush=True)
    jput(out/f'visor-{n}-{tag}-{step}.json',dict(shot=n,edition=tag,sha256=sha(path),frames=sample,contact=report))

if __name__=='__main__':
    for item in sys.argv[sys.argv.index('--')+1:]:
        sn,tag,step=item.split(':')
        check(int(sn),tag,int(step))
