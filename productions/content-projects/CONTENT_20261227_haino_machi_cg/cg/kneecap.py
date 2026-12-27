"""After the slide, roll the hood outwards and dampen her sleeves, shoes and gloves."""
from cvplayer import *

def damp(a):
    from heather import dress,lower_legs
    from sleeve_drape import overarm
    from dexterity import tailor
    suffix='_nagi' if a.n==33 else ''
    d=np.load(DATA/f'cloth_{a.n:02d}_{a.input}{suffix}.npz')
    assert d['sha']==a.data['sha']
    body=a.head.parent;root=body.parent
    dress(a,d)
    m=bpy.data.materials['Indigo • woven jersey']
    overarm(a,body,m)
    if a.n in (31,32):align_sleeve(a)
    lower_legs(a,root)
    from soaked import outfit
    outfit(a,m)
    frames=[]
    for f in a.age:
        a.s.frame_set(int(f))
        frames.append(np.array(a.s.objects['Prop • rifle'].matrix_world))
    a.s.frame_set(1)
    gear={k:d[k] for k in d.files};gear['prop']=np.array(frames)
    tailor(a,gear)


def finger_contact(a,d,j,v,tags):
    T=np.linalg.inv(d['prop'])@d['hands'][:,j]
    p=transform(T,v)
    old=p.copy()
    x,y,z=p.transpose(2,0,1)
    # Roll the index pad along the rigid edge. It needs a fraction of a
    # millimetre of clearance after the final subdivision.
    if j==0:
        m=cyc(x,-.014,-.027)*cyc(z,-.013,.0028)*cyc(z,.11,.088)*cyc(y,-.177,-.128)*cyc(y,.118,.08)
        x-=m*np.maximum(.03263+x,.0)
    else:
        # The heel of the palm fits beneath the rail.
        m=cyc(y,-.117,-.144)*cyc(y,-.432,-.391)*cyc(abs(x),.038,.031)*cyc(z,.025,.018)
        z-=m*np.maximum(.0,z-.01315)
        m=cyc(y,-.117,-.144)*cyc(y,-.432,-.391)*cyc(abs(x),.016,.026)*cyc(z,.008,.015)
        x+=np.sign(x)*m*np.maximum(.0,.03339-abs(x))*cyc(z,.104,.081)
        if a.n==31:p[:]=old+(p-old)*cyc(a.age[:,None,None],45,54)
    print('Contact adjustment',j,np.percentile(norm(p-old)*1e3,[95,99,99.9,100]).round(2),flush=True)
    return transform(np.linalg.inv(T),p)


def align_sleeve(a):
    filename=DATA/f'arm_{a.n:02d}_{a.input}.npz'
    match=np.load(filename)
    assert match['reference']==a.data['sha']
    rig=next(o for o in a.head.parent.parent.children if o.type=='ARMATURE')
    shoulder,forearm=(rig.pose.bones[k+'.L'] for k in ('Upper arm','Forearm'))
    orig=[]
    for f in a.age:
        a.s.frame_set(int(f))
        orig.append((rig.matrix_world.copy(),shoulder.matrix.copy(),forearm.matrix.copy()))
    for i,f in enumerate(a.age):
        k=V(match['A'][i])
        pivot=Matrix.Translation(k)
        rot=Quaternion(V(match['axis'][i]),R(float(match['theta'][i]))).to_matrix().to_4x4()
        base,arm,cuff=orig[i]
        m=base.inverted()@pivot@rot@pivot.inverted()@base
        for bone,pose in ((shoulder,arm),(forearm,cuff)):
            p,q,sc=(bone.bone.matrix_local.inverted()@m@pose).decompose()
            if i==0:bone.rotation_quaternion=q
            put(bone,int(f),p,q,sc)
    drift=[]
    for i,f in enumerate(a.age):
        a.s.frame_set(int(f))
        drift.append((rig.matrix_world@shoulder.tail-V(match['altered'][i])).length)
    a.s.frame_set(1)
    print('SLEEVE',a.n,'deviation (mm)',max(drift)*1000.,flush=True)
    assert max(drift)<.00001
    rig['Reference elbow roll']=sha(filename)
    rig['Optical fit']='OpenCV '+str(match['opencvd'])
