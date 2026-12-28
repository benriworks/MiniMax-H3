"""C04. Wind around the parapet. Fit the right sleeve, finger flexion and rim."""
from cvplayer import *
from anatomy import Skeleton

def arm_rig(root):
    o=next(x for x in root.children if x.type=='ARMATURE')
    rig=object.__new__(Skeleton)
    rig.rig=o
    rig.dims={'arm':(.285,.255),'leg':(.402,.405)}
    rig.prev={}
    rig.q={b.name:b.bone.matrix_local.to_quaternion() for b in o.pose.bones}
    return rig

def have_pose(a,d):
    n=a.n;body=a.head.parent;root=body.parent
    motion=np.load(DATA/'pull_04.npz')
    j=np.load(DATA/f'joints_{n:02d}_{a.input}.npz')
    g=np.load(DATA/f'grasps_{n:02d}_{a.input}.npz')
    assert motion['sha']==j['uid']==g['sha']==d['sha']
    d['bones']=g['bones'].swapaxes(0,1)
    assert d['bones'].shape[:2]==(a.N,2)
    d['hand_model']=g
    d['pickup']=motion
    shoulder=transform(np.linalg.inv(j['root']),j['P'])[:,12]
    rig=arm_rig(root)
    w=next(x for x in root.children if x.name.startswith('R • wrist'))
    hand=motion['hand']
    keypose(w,hand)
    for f,(x,e,u) in enumerate(zip(shoulder,motion['elbow'],hand[:,:3,3]),1):
        rig.pose(f,'arm',-1,x,u,(-.83,.03,-.4),e)
    s=a.s;s.frame_set(1)
def knit_hood(a,d,top,rib,seam):
    body=a.head.parent
    om=a.s.objects['Hood | stitched']
    lining=om.data.materials[4];hide(om)
    motion=d['pickup']
    p=motion['shell'].copy()
    count=84*28
    outer=p[:,:count].copy()
    section=outer.reshape(len(outer),28,84,3)
    # Turn down the centre seam near the front. A small amount of fullness
    # behind the temple travels along with the scripted wind motion.
    theta=np.arange(84)*pi2/84.
    tilt=np.sin(theta)[None,None,:]
    c=np.cos(theta)[None,None,:]
    v=np.linspace(0.,1.,28)[None,:,None]
    t=np.arange(len(p))[:,None,None]/24.
    k=cyc(t,1.9,3.8)
    strength=cyc(v,.0,.25)*cyc(v,.97,.596)*(1.-k*.816)
    wt=.00337*np.sin(theta[None,None,:]*11.+v*21.4+np.cos(t*2.9)*.45)+.00115*np.sin(theta[None,None,:]*13.-v*11.1)
    section[:,:,:,0]+=wt*strength*tilt
    section[:,:,:,2]+=wt*strength*c
    from hood_tailor import fold,channel
    band=p[:,count:count+84*8]
    section=fold(a,section,band)
    channel(a,body,section,top,rib,seam)
    fs=grid(84,28,True);fs.append(tuple(range(count-84,count)))
    roof=surface('Hood • fitted',outer,fs,[top,lining,rib],body,mid=np.where(np.arange(len(fs))<168,2,0),level=1)
    thick(roof,.00361)
    roof.modifiers[-1].material_offset=1
    # The bound edge is the actual point of contact. It remains a closed
    # channel with its own colour and round profile, without a second shell.
    band=p[:,count:count+84*8]
    faces=grid(8,85,True)
    faces=[tuple(i%(84*8) for i in q) for q in faces]
    rim=surface('Hood • turned edge',band,faces,rib,body,level=1)
    guide=section[:,:23,0,:]
    width=np.linspace(.00094,.00111,guide.shape[1])
    trace('Hood • flat fell',guide,width,seam,body,level=1,k=6)
    # Raise the crossover neckline. The opposite side carries the strain
    # as the right hand draws the binding up the side of the head.
    from heather import neck_opening
    hide(a.s.objects['Collar • facing'])
    neck_opening(a,body,d,(top,rib,seam))
    a.s.frame_set(1)

def remove_hood(a):
    from windcoat import marl,cloth as sew,pocket_front
    from dexterity import tailor
    from sleeve_drape import overarm
    body=a.head.parent
    d=dict(np.load(DATA/f'cloth_{a.n:02d}_{a.input}.npz'))
    assert d['sha']==a.data['sha']
    have_pose(a,d)
    color=marl(a)
    cloth,rib,seam,lining=color
    for ob in list(body.children):
        if ob.name.startswith(('Pocket facing','Hand pocket • bound edge','Top stitch','Armhole seam')):hide(ob)
        if ob.name.startswith('Knit waist'):hide(ob)
    chest=sew(a,body,color)
    pocket_front(body,chest,cloth,rib)
    overarm(a,body,cloth)
    tailor(a,d)
    if a.edition!='grip07':
        from raglan import jumper
        jumper(a,body)
    knit_hood(a,d,cloth,rib,seam)
    a.s.frame_set(1)
