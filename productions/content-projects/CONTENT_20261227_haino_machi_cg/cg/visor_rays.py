"""C28. Survey the moving visor in camera space and the reflected wall plane."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reel import *
from switch_lens import plane,length
import numpy as np

DIR=CACHE/'cast/visor'
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-7)

def read(s,frames,tag,verbose):
    import bpy
    from neckline import readco
    cam=s.camera
    obj=s.objects['Wraparound lens']
    deps=bpy.context.evaluated_depsgraph_get()
    if verbose:
        print('visor',len(obj.data.vertices),obj.parent.name,tuple(obj.scale),s.view_settings.exposure,
              [(m.type,m.show_render) for m in obj.modifiers])
        for o in obj.parent.children_recursive:
            if o.hide_render:continue
            print('glass',o.name,o.type,[m.name for m in o.data.materials] if o.type in ('MESH','CURVE') else '')
        for m in bpy.data.materials:
            if any(q in m.name.lower() for q in ['silver','ivory','enamel','tooth','teeth','frost','pepper','filament','age •','white •','crown','dermis','tuft','hair •','temple','steel •','steel hair']):
                print('pigment',m.name,m.users)
        for m in obj.active_material.node_tree.nodes:
            if m.type=='TEX_IMAGE':print('IMG',m.name,m.image.name,m.image.size[:],m.location[:])
    out=[]
    for idx,f in enumerate(frames):
        s.frame_set(int(f))
        dg=bpy.context.evaluated_depsgraph_get()
        o=obj.evaluated_get(dg)
        m=o.data
        world=np.array(o.matrix_world)
        coord=readco(m.vertices)
        v=coord@world[:3,:3].T+world[:3,3]
        nor=np.empty((len(m.vertices),3),dtype='f')
        m.vertices.foreach_get('normal',nor.ravel())
        n=unit(nor@np.linalg.inv(world[:3,:3]))
        v0=unit(v-np.array(cam.matrix_world.translation))
        r=v0-2.*(v0*n).sum(-1,keepdims=True)*n
        p=v-np.array(plane)
        uv=(p+r*(p[:,1:2]/np.maximum(-r[:,1:2],.001)))[:,[0,2]]
        proj=np.array(cam.calc_matrix_camera(dg,x=1080,y=1920)@cam.matrix_world.inverted())
        P=v@proj[:,:3].T+proj[:,3]
        pix=(P[:,:2]/P[:,3:]*[1.,-1.]+1.)*[540,960]-.5
        if idx==0:
            print('evaluated',len(v),'faces',len(m.polygons),'forward rays',np.mean(r[:,1]<0.))
            m.calc_loop_triangles()
            tri=np.empty((len(m.loop_triangles),3),dtype=np.int32)
            m.loop_triangles.foreach_get('vertices',tri.ravel())
        if f in (1,54,70,82,98,120):
            print(f,'corners',np.round([pix.min(0),pix.max(0)],1).ravel().tolist(),
                  'wallXZ',np.round(np.percentile(uv,[10,50,90],axis=0),2).ravel().tolist(),flush=True)
        out.append(np.column_stack((pix,uv,-r[:,1])).astype('f'))
    return np.stack(out),tri

def survey(tag,verbose):
    import bpy
    path=BUILD/tag/'28.blend'
    assert path.is_file()
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    assert s.frame_end==120 and s.frame_start==1
    frames=np.arange(1,121)
    data,faces=read(s,frames,tag,verbose)
    folder=DIR/tag
    folder.mkdir(exist_ok=True,parents=True)
    target=folder/'rays.npz'
    if target.exists():
        v=np.load(target)
        assert np.allclose(v['p'],data,atol=.0001) and v['source']==sha(path)
    else:
        np.savez_compressed(target,p=data,tri=faces,frames=frames,source=sha(path))
    print('survey',tag,data.shape,target.stat().st_size)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    survey(args[0],'show' in args)
