"""Retarget the supported turn and both wrists, retaining the finger contacts."""
from cvplayer import *
def apply(s,n,version):
    path=CACHE/'cast'/f'brace_fit_{n}_{version}.npz'
    d=dict(np.load(path))
    assert d['scene']==s['Plant fit source']
    rig=s.objects['Rig • articulated cloth']
    inv=np.asarray(rig.matrix_world.inverted())
    obs=s.objects
    prop=obs['Prop • rifle']
    assert np.allclose(prop.parent.matrix_world,np.eye(4))
    if 'stock' in d:
        # The compact rear silhouette is constant across both camera views.
        ratio=float(d['stock'])
        for name in ['Buttstock','End plate']:
            ob=obs[name]
            relative=prop.matrix_world.inverted()@ob.matrix_world
            inv0=relative.inverted()
            for point in ob.data.vertices:
                x=relative@point.co
                if x.y>.096:x.y=.096+(x.y-.096)*ratio
                point.co=inv0@x
            ob.data.update()
    keypose(prop,d['prop'])
    for j,c in enumerate('LR'):
        wrist=obs[c+' • wrist']
        assert wrist.parent==prop.parent
        keypose(wrist,d['wrist'][:,j])
        for k,name in enumerate(['Upper arm','Forearm']):
            bone=rig.pose.bones[name+'.'+c]
            assert bone.parent is None
            rest=np.array(bone.bone.matrix_local.inverted())
            keypose(bone,(rest@inv)@d['bones'][:,j,k])
    if n==32:
        # Sparks are parented. Transfer the point of departure of the
        # spent shell and each independent cloud, preserving their velocity.
        actors=[q for q in s.objects if q.name.startswith('Volume • Curl ') or q.name=='Spent casing']
        old=[]
        for f in range(1,121):
            s.frame_set(f);old.append([np.array(o.location) for o in actors])
        for j0,o in enumerate(actors):
            shell=o.name=='Spent casing'
            j=int(o.name[-2:]) if not shell else 0
            t=9 if shell else 1+round(24*(.253+.053*j if j<5 else .031+(j-5)*.134))
            A=d['transfer'][t-1]
            x=old[t-1][j0]
            v=A[:3,:3]@x+A[:3,3]-x
            for f,poses in enumerate(old,1):
                offset=v.copy()
                if shell:offset[2]*=ease(f,23,11)
                put(o,f,poses[j0]+offset)
    counter=np.zeros(3)
    for f in range(120):
        s.frame_set(f+1)
        ratio=lambda x:np.max(np.abs(x))
        counter[0]=max(counter[0],ratio(np.array(prop.matrix_world)-d['prop'][f]))
        for j,c in enumerate('LR'):
            counter[1]=max(counter[1],ratio(np.array(obs[c+' • wrist'].matrix_world)-d['wrist'][f,j]))
            upper=rig.pose.bones['Upper arm.'+c]
            lower=rig.pose.bones['Forearm.'+c]
            counter[2]=max(counter[2],ratio(np.array(rig.matrix_world@upper.tail)-d['elbow'][f,j]),
                ratio(np.array(rig.matrix_world@lower.matrix@V((0,.54,0)))-d['wrist'][f,j,:3,3]))
    print('FOLLOW',n,counter,flush=True)
    assert max(counter)<.000009
    s.frame_set(1)
    s['Rehearsal']=sha(path)
