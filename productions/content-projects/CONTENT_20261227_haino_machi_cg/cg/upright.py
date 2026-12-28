"""Control the free elbow separately from the hand which takes the switch."""
from cvplayer import *
from anatomy import Skeleton

def sit(a,body):
    root=body.parent
    rig=next(o for o in root.children if o.type=='ARMATURE')
    sleeve=a.s.objects['Rubber gauntlet.001']
    wrist=a.s.objects['L • wrist']
    sleeve.scale.z=.708
    proxy=Skeleton.__new__(Skeleton)
    proxy.rig=rig
    proxy.dims={'arm':(.285,.255)}
    proxy.q={b.name:b.bone.matrix_local.to_quaternion() for b in rig.pose.bones}
    proxy.prev={}
    # Keep the camera solve, chest keys and terminal grip independent.
    track=[]
    for f in a.age:
        a.s.frame_set(int(f))
        track.append((rig.pose.bones['Upper arm.L'].head.copy(),wrist.location.copy(),wrist.rotation_quaternion.copy()))
    for f,(top,p,q) in enumerate(track,1):
        phase=ease(f,31,93)
        turn=ease(f,69,115)
        p+=V((-.041+.018*phase,-.045-.018*phase,.057-.018*turn+.0017*sin(f*.1)))
        elbow=V((.231+.0027*sin(f*.046),-.009-.018*phase,.787-.019*phase))
        proxy.pose(f,'arm',1,top,p,(.53,1.,-.61),elbow)
        axis=Quaternion((.0,1.,0.),.097-.038*turn)
        put(wrist,f,p,axis@q)
        put(sleeve,f,p,(elbow-p).to_track_quat('Z','Y'))
    a.s.frame_set(1)
