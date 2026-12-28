"""C26. Indent the upper sleeve locally where the resting helmet presses it."""
from cvplayer import *
from look_back import read,put_shape
from mathutils.bvhtree import BVHTree

def press(s):
    dg=bpy.context.evaluated_depsgraph_get()
    army=s.objects['Motion • soldier']
    sleeve=s.objects['Sleeve • R']
    shell=s.objects['Combat helmet']
    clothes=[o for o in army.children_recursive if o.name.startswith(('Sleeve • R','Stitch • arm')) and not o.hide_render]
    assert sleeve in clothes
    before=[]
    def coords(o):
        a=o.evaluated_get(dg)
        m=np.asarray(a.matrix_world)
        return read(a.data.vertices)@m[:3,:3].T+m[:3,3]
    def bvh(o):
        v=coords(o)
        polys=[tuple(f.vertices) for f in o.evaluated_get(dg).data.polygons]
        return BVHTree.FromPolygons(v,polys)
    helmet=bvh(shell)
    def test():return len(helmet.overlap(bvh(sleeve)))
    print('Initial cloth contact',test(),flush=True)
    for o in clothes:
        for mod in o.modifiers:
            if mod.type!='ARMATURE':
                before.append((mod,mod.show_viewport));mod.show_viewport=False
    dg.update()
    keys={}
    for o in clothes:
        p=coords(o)
        assert len(p)==len(o.data.vertices)
        centre=[.143,-.978,.117]
        weight=np.exp(-np.sum(((p-centre)/[.046,.054,.061])**2,axis=1))*cyc(p[:,2],.016,.082)
        if weight.max()<.0002:continue
        if not o.data.shape_keys:o.shape_key_add(name='Sewn cloth')
        k=o.shape_key_add(name='Under the helmet',from_mix=False)
        k.value=1.
        a=read(k.data)
        def apply(q):
            put_shape(k.data,a+q)
            o.data.update()
        deriv=[]
        for dx in np.eye(3)*.006:
            apply(dx);dg.update()
            deriv.append((coords(o)-p)/.006)
        apply(np.zeros(3));dg.update()
        assert np.allclose(coords(o),p,atol=4e-6)
        # Soft compression, feathered across the sleeve and matching stitches.
        offset=weight[:,None]*np.array([-.434,.783,-.445])
        move=(np.linalg.inv(np.stack(deriv,axis=2))@offset[:,:,None])[:,:,0]
        keys[o]=(k,a,move)
    for mod,state in before:mod.show_viewport=state
    assert sleeve in keys
    for dist in np.arange(.0005,.0095,.0005):
        for o,(k,a,move) in keys.items():
            put_shape(k.data,a+dist*move)
            o.data.update()
        dg.update()
        if test()==0:break
    assert test()==0 and dist<=.009
    print('Correction in millimetres',dist*1000,'sleeves',len(keys))
    s['Sentry • sleeve compression mm']=float(dist*1000)
