"""Apply the fitted arm motion and the webbing to the fully lit C25."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
def meters(mat):
    m=mat.copy()
    m[...,:3,3]*=.001
    return m
def change(ob,co,offset=False):
    keys=ob.data.shape_keys.key_blocks
    n=len(co)
    for i,k in enumerate(keys[:n]):
        v=co[i]*.001
        if offset:
            base=np.empty(len(k.data)*3,dtype='f')
            k.data.foreach_get('co',base)
            v=base.reshape(-1,14,3)+v[:,None,:]
        assert v.size==len(k.data)*3,(v.shape,len(k.data))
        k.data.foreach_set('co',np.asarray(v,dtype='f').ravel())
        if not i:ob.data.vertices.foreach_set('co',np.asarray(v,dtype='f').ravel())
    ob.data.update()
def apply(s,d):
    rigid=s.objects['Rig • articulated cloth']
    base=[]
    before=[]
    def side(x):
        return np.array([np.asarray(rigid.pose.bones[b+'.'+x].matrix) for b in ('Upper arm','Forearm')])
    for f in range(1,55):
        s.frame_set(f)
        base.append(np.array(rigid.matrix_world))
        before.append(np.stack([side(c) for c in 'RL']))
        assert all(np.allclose(rigid.matrix_world,s.objects[c+' • wrist'].parent.matrix_world) for c in 'RL')
    base=np.array(base)
    inv=np.linalg.inv(base)
    for j,c in enumerate('RL'):
        hand=s.objects['Glove and fingertip • '+c]
        wrist=s.objects[c+' • wrist']
        assert np.allclose(np.array(hand.matrix_basis),np.eye(4))
        keypose(wrist,inv@meters(d['wrist'][:,j]))
        for k,part in enumerate(('Upper arm','Forearm')):
            bone=rigid.pose.bones[part+'.'+c]
            assert bone.parent is None
            rest=np.asarray(bone.bone.matrix_local.inverted())
            m=meters(d['arm'][:,j,k])
            keypose(bone,rest@inv@m@base@np.array(before)[:,j,k])
        change(hand,d['hand'][:,j])
        change(s.objects['Load bearing pad • '+c],d['pad'][:,j])
        change(s.objects['Waistband • '+c],d['belt'][:,j])
        change(s.objects['Adjustment • '+c],d['adjust'][:,j],True)
        clip=s.objects['Sternum clip • '+('socket' if not j else 'tongue')]
        keypose(clip,meters(d['clip'][:,j]))
        top=s.objects['D-ring • '+('right' if not j else 'left')]
        keypose(top,meters(d['guide'][:,2*j]))
    dif=[]
    for f in range(1,55):
        s.frame_set(f)
        for j,c in enumerate('RL'):
            wrist=s.objects[c+' • wrist']
            fore=rigid.pose.bones['Forearm.'+c]
            upper=rigid.pose.bones['Upper arm.'+c]
            target=V(d['wrist'][f-1,j,:3,3]*.001)
            dif.extend([(rigid.matrix_world@fore.matrix@V((0,.54,0))-target).length,
                        (fore.matrix@V((0,.285,0))-upper.tail).length,
                        (wrist.matrix_world.translation-target).length])
    print('hinges and wrists',max(dif)*1000,'mm')
    assert max(dif)<1.e-5
    s.frame_set(1)
def pigments(s):
    from hall_wash import adjust
    # Outdoor exposure in this angle is colder than on the roof.
    adjust('Temperature • fingertips',(.418,.376,.364),.601,.173,.009)
    adjust('Nail • pearl',(.546,.468,.438),.532,.259,.003)
    adjust('Edge of the nail',(.412,.354,.391),.54,.152,.001)
    adjust('Clasp • gunmetal',(.513,.552,.564),.382,.299,.014)
    adjust('Harness • flat',(1.75,1.966,2.112),.374,.382,.037)
    adjust('Pullover • diagonal knit',(1.436,1.318,1.253),.873,.312,None,.136)
    adjust('Palm • cotton twill',(.845,.818,.799),.783,.227,None,.076)
    m=bpy.data.materials['Clasp • gunmetal'].copy()
    m.name='Brushed metal • release'
    adjust(m.name,(1.541,1.426,1.313),.403,.367,.09)
    for x in ['Sternum clip • socket','Sternum clip • tongue']:
        for u in s.objects[x].children:
            if u.name.startswith(('Retainer','Release','Rib','Socket')):u.data.materials[0]=m
def revise(tag,name,*args):
    file=BUILD/'sideJ'/'25.blend'
    cache=DATA/f'cinch_{name}.npz'
    d=dict(np.load(cache))
    assert str(d['root'])==sha(file)
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene;Set.N=120;Set.shot=25;Set.group=s.collection
    apply(s,d)
    if not args or args[0]!='raw':pigments(s)
    s['version']=tag
    s['Buckle motion']=sha(cache)
    s['Measured gloves']=str(d['measured'])
    configure(s,1080,44,'cpu')
    save(s,BUILD/tag/'25.blend')
if __name__=='__main__':revise(*sys.argv[sys.argv.index('--')+1:])
