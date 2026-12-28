"""Object-ID and Z measurements for the scientist's coat and optical surfaces."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plant_masks import *
def section(ob):
    name=ob.name
    mats=tuple(m.name for m in ob.data.materials if m)
    def prefix(*t):return name.startswith(t)
    if prefix('Performance •','Pinna','Mastoid'):return 1
    if prefix('Neck','Platysma'):return 2
    if prefix('Brow','Supercilium','Eye','Sclera','Tear','Tarsal','Enamel','Lower glint'):return 3
    if prefix('Goggles','Wraparound','Shield','Hinge rivet','Clip over','Rear seal','Acrylic'):return 4
    if prefix('Cotton • bent sleeve R'):return 5
    if prefix('Cotton • bent sleeve L'):return 6
    if prefix('Hand • black','Rubber gauntlet','Gauntlet','Rolled latex'):return 7
    if prefix('Cargo trouser','Hip','Boot','Work boot'):return 8
    if prefix('Coat • moving skirt','Coat • resting front','Coat • forepart','Braid • turned edge','Front edge','Front stitch'):return 9
    if prefix('Wool','Stockinette'):return 10
    if prefix('Bakelite','Button','Eyelet','Yellowed horn','Slot','Shallow recess'):return 11
    if prefix('Respirator','Filter','Flask','Mask','Exhalation','Shield band','Cartridge'):return 12
    if prefix('Notched','Weathered','Lapel','Collar','Turned collar','Stitch • back collar'):return 13
    if 'Stained lab coat' in mats:return 14
    if prefix('Switch','Box •','Light box','Metal panel','Lever','Control','Handle •','Radio','Wiring'):return 15
    if prefix('Groom','Silver','Flyaways','Damp hairs','White hairs','Sideburn','Locks','Hair','Temple locks'):return 16
    return 17
def read(n,tag):
    out=CACHE/'cast'/f'white_{n}_{tag}.npz'
    if out.exists():raise FileExistsError(out)
    path=BUILD/tag/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    actor=s.objects['Motion • doctor']
    chosen=[(o,section(o)) for o in actor.children_recursive if o.type in ('CURVE','MESH') and o.visible_camera and not o.hide_render]
    chosen.extend((o,15) for o in s.objects if o.name.startswith(('Metal panel','Light box and municipal streets')) and o.type=='MESH')
    if n==33:
        chosen.extend((o,18) for o in s.objects['Motion • nagi'].children_recursive if o.type in ('CURVE','MESH') and o.visible_camera and not o.hide_render)
    print('AREA',n,len(chosen),Counter(k for o,k in chosen),flush=True)
    for k in (4,5,6,9,10,13,14,16,17):
        names=[o.name for o,m in chosen if m==k and o.type=='MESH' and len(o.data.vertices)>50]
        print(k,names[:19])
    engine0=engine()
    focus=['Cotton • bent sleeve R','Cotton • bent sleeve L','Coat • forepart.001','Wool front',
            'Coat • resting front' if n in (33,34) else 'Coat • forepart']
    data={h:[] for h in focus}
    poses=sorted(set([1,5,11,25,35,45,53,60,67,76,85,94,s.frame_end]+([102,109,117] if s.frame_end==120 else [])))
    masks=[];depths=[];focal=[]
    for f in poses:
        s.frame_set(f)
        cam=s.camera.evaluated_get(dg)
        matrix=cam.calc_matrix_camera(dg,x=1080,y=1920)@cam.matrix_world.inverted()
        labels,depth=layers(s,dg,engine0,chosen,540,960)
        masks.append(labels)
        depths.append(depth)
        for key in focus:
            o=s.objects[key];count=len(o.data.vertices)
            ev=o.evaluated_get(dg)
            m=ev.data
            v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
            M=np.array(matrix@ev.matrix_world)
            result=v[:count]@M[:,:3].T+M[:,3]
            data[key].append(np.float32(np.c_[result[:,:2]/result[:,3:]*[270,-480]+[270,480],1./result[:,3]]))
        focal.append([cam.data.lens,cam.data.dof.aperture_fstop,cam.data.dof.focus_distance])
        if f in (1,60,s.frame_end):print('PIXELS',n,f,np.bincount(labels.ravel()),flush=True)
    np.savez_compressed(out,scene=sha(path),index=poses,masks=masks,depth=depths,camera=focal,**data)
    print('SAVED',out.name,out.stat().st_size,flush=True)
if __name__=='__main__':
    for name in sys.argv[sys.argv.index('--')+1:]:
        n,tag=name.split(':')
        read(int(n),tag)
