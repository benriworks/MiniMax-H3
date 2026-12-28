"""Inspect the side profile and the buildings behind the runner in C10."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from reel import *
from neckline import readco
from mathutils import Vector as V
from collections import Counter

def survey(tag,verbose):
    path=BUILD/tag/'10.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    o=s.objects
    c=s.camera
    dg=bpy.context.evaluated_depsgraph_get()
    skull=o['Continuity • from 11']
    g=o['Performance • skin']
    assert g.parent==skull
    cols=[]
    rays=[]
    if verbose:
        s.frame_set(1)
        print('VISTA',Counter(x.name.split('.')[0] for x in bpy.data.collections['Past the gutter • tiled roofs'].objects))
        print('FACE',tuple(skull.scale),skull.rotation_mode,skull.parent.name)
        for ob in [o['Pack • canopy'],o['Canopy • padded case'],o['Cover'],o['Breeze.001'],o['Slipstream.001'],o['Cargo trousers • R'],o['R • wrist']]:
            print('BIND',ob.name,np.round(np.array(ob.location),3),np.round(np.array(ob.scale),2),ob.rotation_mode, bool(ob.animation_data))
        for k in ['R','L']:
            for ob in (o['Cargo trousers • '+k],o['Stitch • leg'+('.001' if k=='L' else '')]):
                if ob.type=='MESH':
                    print('ACTUAL',ob.name,ob.data.shape_keys.key_blocks[0].name,ob.data.shape_keys.use_relative,ob.data.shape_keys.eval_time,[(x.type,x.show_render) for x in ob.modifiers],[(x.name,len(x.data)) for x in ob.data.shape_keys.key_blocks[:2]])
        for nm in ['Sun','Sun.001']:
            print('SUN',nm,o[nm].data.energy,list(o[nm].location))
        print('FILM',c.data.lens,c.data.sensor_height)
        m=c.matrix_world
        for x in (49,208,622,846,1014):
            row=[]
            for y in (738,767,791,818,841,865,890,923,951,990,1020):
                q=V(((x-540)*36/1920,(960-y)*36/1920,-c.data.lens))
                hit,p,normal,i,b,mat=s.ray_cast(dg,m.translation,m.to_quaternion()@q)
                row.append((y,b.name if hit else '-',round(p.y,1)))
            print(x,row)
        print('RINGS',len(o['Cargo trousers • R'].data.vertices))
    for f in range(1,121):
        s.frame_set(f)
        # Use the evaluated shape keys before the smoothing pass.
        for q in g.modifiers:
            if q.type=='SUBSURF':q.show_viewport=False
        dg.update()
        e=g.evaluated_get(dg)
        points=readco(e.data.vertices)
        assert len(points)==len(g.data.vertices)
        inv=np.asarray(c.matrix_world.inverted())
        local=inv@np.asarray(e.matrix_world)
        def uv(x):
            return x[...,:2]*np.array([-1.,1.])*(1920*c.data.lens/36)/x[...,2:]+[540,960]
        marks=points[[159,1,13,152,234,10,33,133,61],:].copy()
        projected=uv(marks@local[:3,:3].T+local[:3,3])
        item=[o[n].matrix_world.translation for n in ('R • wrist','L • wrist','R • instep','L • instep','Chest • pitch, roll, twist','Pack • canopy')]
        projected=np.vstack((projected,uv(np.array(item)@inv[:3,:3].T+inv[:3,3])))
        cols.append(projected)
        rays.append([*c.matrix_world.translation,*c.matrix_world.to_quaternion(),c.data.lens])
    inputs=np.load(CACHE/'cast/profile_10_x1.npz')
    error=np.array(cols)[:,:4]-inputs['markers'][:,:4]
    print('Projected residual from fitted guides',np.median(error,axis=0).round(2),np.percentile(np.linalg.norm(error,axis=2),90,axis=0).round(2))
    dest=CACHE/'cast'/f'runner-{tag}.npz'
    if dest.exists():
        data=np.load(dest);assert data['scene']==sha(path) and np.allclose(data['pixels'],cols)
    else:np.savez_compressed(dest,pixels=cols,camera=rays,scene=sha(path))
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    survey(args[0],'show' in args)
