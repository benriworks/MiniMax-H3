"""Assemble a new, independent C04 take from the fitted control surfaces."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from hand_probe import region
from renderlib import still
from waist04 import bias
from hand_probe import arrays

def update(o,shapes):
    keys=o.data.shape_keys.key_blocks
    assert len(keys)==120 and len(shapes)==len(keys) and len(o.data.vertices)==shapes.shape[1]
    assert np.isfinite(shapes).all()
    o.data.vertices.foreach_set('co',np.asarray(shapes[0],dtype='f').ravel())
    for k,v in zip(keys,shapes):
        k.data.foreach_set('co',np.asarray(v,dtype='f').ravel())
    o.data.update()
def welts(o):
    index=region(o)
    mask=np.zeros(len(index),int)
    for k,end in enumerate([22,21,17,16,20]):
        digit=np.flatnonzero(index==k).reshape(-1,12)
        mask[digit[:end]]=1
        mask[digit[end]]=2
    for poly in o.data.polygons:
        idx=poly.vertices[0]
        if poly.material_index==0 and mask[idx]:
            poly.material_index=int(mask[idx])
    o.data.update()
def belt(o,tilt):
    if o.type=='CURVE':
        A=np.array([k.co[:] for k in o.data.splines[0].points])
    else:
        A=np.array([k.co[:] for k in o.data.vertices])
    raw=A[None,:,:3].repeat(120,axis=0)
    raw=bias(raw,tilt[:,None])
    o.shape_key_add(name='Unstressed hem')
    # The displacement is linear in torso tilt. One target per piece keeps
    # file size stable and preserves the authored per-frame easing.
    hi=tilt.argmax()
    keyobj=o.shape_key_add(name='Weight on knees')
    for p,v in zip(keyobj.data,raw[hi]):p.co=v
    for frame,x in enumerate(tilt,1):
        keyobj.value=float(x/tilt.max())
        keyobj.keyframe_insert(data_path='value',frame=frame)
def fitseat(o):
    p=arrays(o)
    rib=cyc(p[:,2],.185,.012)
    # Leave the knee and the hand support zone in the fitted shape.
    # Retain the inner leg under the waistband, taper the outer fabric.
    limbs=[g.name for g in o.vertex_groups if g.name.startswith('Thigh.')]
    if len(limbs)==1:side=-1. if limbs[0].endswith('R') else 1.
    else:
        first=o.data.vertices[0]
        link=max(first.groups,key=lambda v:v.weight)
        side=-1. if o.vertex_groups[link.group].name.endswith('R') else 1.
    p[:,0]*=1.-(.296-.134*cyc(-side*p[:,0],.008,.072))*rib
    p[:,1]*=1.-.216*rib
    o.data.vertices.foreach_set('co',p.ravel())
    o.data.update()
def work(tag,frames='',width='360',samples='6'):
    src=BUILD/'grip14'/'04.blend'
    fit=DATA/('drape04_'+tag+'.npz')
    with np.load(fit) as d:
        assert str(d['source'])==sha(src)
        bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
        s=bpy.context.scene
        o=s.objects['Raglan • fleece']
        update(o,d['coat'])
        if 'lift' in d:
            for a in o.parent.children:
                if a.name=='Relay pocket' or a.name.startswith(('Lockstitched edge','Hem • folded over')):belt(a,d['lift'])
            for ob in o.parent.parent.children:
                if ob.name.startswith(('Cargo trousers •','Stitch • leg')):fitseat(ob)
        gloves=d['hands']
        w=d['wrist']
        space=[]
        for f in range(1,121):
            s.frame_set(f)
            space.append(np.array(o.parent.parent.matrix_world.inverted()@o.matrix_world))
        for j,h in enumerate('RL'):
            g=s.objects['Glove and fingertip • '+h]
            assert g.parent.parent==o.parent.parent
            assert np.allclose(np.array(g.matrix_local),np.eye(4),atol=.00001)
            keypose(g.parent,np.array(space)@w[:,j])
            update(g,gloves[:,j])
            welts(g)
        s.frame_set(1)
        o['drape']='Continuous rest sleeve / raised arm'
        s['version']=tag
        s['costume_fit']=sha(fit)
        configure(s,1080,50,'cpu')
        save(s,BUILD/tag/'04.blend')
        if frames:
            configure(s,int(width),int(samples),'cpu')
            still(s,[int(x) for x in frames.split(',')],DAILY/tag/'04')
if __name__=='__main__':work(*sys.argv[sys.argv.index('--')+1:])
