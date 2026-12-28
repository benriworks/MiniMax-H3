"""Two handed harness release, changing grip on the first upright, then the run."""
from wire_pose import *
from scipy.spatial.transform import Slerp
from thread_elbows import capsule
def orient(forward,up):
    y=-unit(np.array(forward));x=unit(np.cross(y,up))
    return np.stack([x,y,np.cross(x,y)],axis=-1)
def turns(points):
    t=[row[0] for row in points]
    return Slerp(t,Rotation.from_matrix([row[1] for row in points]))(np.clip(F,t[0],t[-1])).as_matrix()
def beam(s,a):
    t=radians(a)
    return np.array([[0,cos(t),s*sin(t)],[0,sin(t),-s*cos(t)],[-s,0,0]])
def grip(s):
    if s>0:
        keys=[(52,13),(58,13),(62,10),(66,8),(71,10),(78,17),(83,26),(86,43),(89,81),(92,123),(94,148),(99,163)]
        pressure=curve([(54,0),(59,.109),(61,.47),(63,1),(91,1),(93,.21),(95,0)])[:,0]
        travel=curve([(54,.156,.022,.016),(58,.068,.019,.011),(60,.021,.008,.004),
                      (62,.001,.0005,0),(63,0,0,0),(91,0,0,0),(92,.001,.001,-.001),(93,.028,.013,-.001),(94,.064,.021,-.004),(96,.149,.049,-.023)])
        z=.93
    else:
        keys=[(54,11),(62,14),(68,12),(71,8),(76,6),(80,4)]
        pressure=curve([(55,0),(62,.047),(65,.42),(67,1),(70,1),(72,.4),(73,0)])[:,0]
        travel=curve([(54,.206,.053,.044),(61,.089,.026,.043),(64,.036,.024,.016),
                      (66,.005,.003,.006),(67,0,0,0),(70,0,0,0),(72,.017,.025,-.016),(76,.104,.127,-.085)])
        z=.816
    q=np.array([beam(s,r) for r in curve(keys)[:,0]])
    w=np.c_[np.zeros(120),.067+travel[:,0],.03404+travel[:,1]]
    p=mv(q,w)
    p[:,2]+=z+travel[:,2]
    return p,q,pressure
def wrists(s,d):
    q=d['pose'];hip=q[:,:3];yaw=q[:,3];b=R(q[:,4:7]);a=turn(yaw)
    sh=hip+b@[s*.175,0,.431]
    p,ori,force=grip(s)
    # Absolute end points. Pelvis motion is removed on conversion into bone space.
    local=curve([(1,.143,-.204,.151),(6,.147,-.211,.148),(10,.184,-.205,.151),
        (14,.235,-.17,.153),(18,.247,-.185,.206),(22,.257,-.188,.267),
        (25,.262,-.169,.329),(28,.313,-.118,.377),(30,.389,-.069,.371),
        (34,.445,.072,.194),(37,.423,.157,.071),(39,.364,.198,-.012),
        (41,.281,.117,-.054),(44,.333,-.076,-.069),(48,.249,-.282,-.028),
        (53,.137,-.389,.05),(58,.101,-.416,.087)])
    local[:,0]*=s
    if s<0:
        local[:,2]-=.019*ease(F,13,28)
        local[:,1]+=.077*ease(F,29,36)*(1-ease(F,37,44))
        local[:,0]+=.059*ease(F,47,54)
    release=hip+mv(a,local)
    release+=(mv(b,local)-mv(a,local))*(1-ease(F,23,46))[:,None]
    rot=turns([(1,orient([-s,-.27,-.017],[.3*s,-1,.27])),
           (7,orient([-s,-.266,.013],[.25*s,-1,.22])),
           (13,orient([-.71*s,-.53,.037],[.54*s,-1,.28])),
           (17,orient([-.64*s,.052,.475],[.42*s,-1,.3])),
           (24,orient([-s,.114,.482],[.33*s,-1,.28])),
           (29,orient([-.896*s,.119,.527],[.169*s,-1,.353])),
           (34,orient([-.725*s,.314,-.4],[.195*s,-1,.123])),
           (39,orient([-.434*s,.248,-1],[.45*s,-1,-.108])),
           (43,orient([-.221*s,-.223,-1],[.651*s,-1,.086])),
           (51,orient([-.37*s,-.792,-.19],[.9*s,-1,.113]))])
    final=turns([(1,a[0]@rot[0]),(51,a[50]@rot[50]),(57,ori[56])])
    rot=a@rot;rot[51:]=final[51:]
    roll=ease(F,48,57)[:,None];place=release*(1-roll)+p*roll
    ori[:56]=rot[:56]
    close=curve([(1,.666),(6,.61),(12,.382),(16,.41),(22,.556),(29,.712),
                 (36,.621),(39,.463),(42,.18),(49,.363),(55,.191),(59,.059),
                 (65,.128),(72,.151),(93,.061),(101,.343),(112,.64),(120,.637)])[:,0]
    if s>0:
        sweep=curve([(94,-.09,.139,.931),(96,-.224,.113,.936),(99,-.521,.066,.967),
               (102,-.64,.233,1.088),(105,-.989,.489,1.044),(108,-1.157,1.083,.916),
               (111,-1.117,1.821,.817),(114,-1.109,2.398,1.083),
               (117,-1.089,2.821,1.315),(120,-1.299,2.919,1.236)])
        start,end=94,98
        follow=turns([(94,ori[93]),(97,orient((.841,-.29,.314),(-.173,.881,.213))),
                 (102,orient((-.309,.78,-.644),(-1,-.43,-.12))),
                 (105,orient((-.257,.524,-.879),(-.944,-.361,-.058))),
                 (110,orient((.089,.667,-.756),(-.961,-.15,-.167))),
                 (116,orient((.412,.636,.721),(-.849,.269,.422))),
                 (120,orient((.646,.669,.426),(-.991,.269,.044)))])
    else:
        sweep=curve([(72,.151,.198,.779),(75,.199,.314,.682),(78,.164,.486,.625),
             (82,-.126,.413,.599),(86,-.292,.496,.555),(91,-.408,.53,.529),
             (96,-.593,.648,.627),(100,-.603,.901,.822),(104,-.324,1.052,1.042),
             (107,-.433,1.367,1.193),(110,-.534,1.745,1.129),
             (113,-.611,1.634,.949),(116,-.526,1.99,.871),(118,-.592,2.326,.911),
             (120,-.823,2.837,.971)])
        start,end=71,77
        follow=turns([(72,ori[71]),(76,orient((-.746,.553,-.364),(.682,.856,-.198))),
               (84,orient((-.493,.138,-.884),(-.281,.966,.006))),
               (94,orient((-.573,.204,-.769),(-.459,.961,.018))),
               (100,orient((-.451,.872,.261),(.442,.66,.38))),
               (107,orient((-.263,.681,.492),(.85,.36,.274))),
               (112,orient((-.176,.703,-.464),(.93,.413,-.164))),
               (118,orient((-.127,.75,-.712),(.953,.238,-.318))),
               (120,orient((-.593,.647,-.714),(.844,.473,.067)))])
    blend=ease(F,start,end)[:,None]
    place+=blend*(sweep-place)
    sel=F>(94 if s>0 else 72);ori[sel]=follow[sel]
    run,_=stride_arms(s,d,sh)
    w=ease(F,96 if s>0 else 87,103 if s>0 else 100)[:,None]
    place+=w*(run-place)
    if s>0:place+=np.exp(-((F-99)/2.412)**2)[:,None]*np.array([-.026,-.094,.029])
    if s>0:place+=a@[.071,0,.005]*np.exp(-((F-102)/2.934)**2)[:,None]
    if s>0:place+=np.exp(-((F-95.4)/.953)**2)[:,None]*np.array([-.016,.016,-.002])
    # Allow the scapula to rotate out before moving a pin on an extended arm.
    axis=unit(place-sh);dist=norm(place-sh,axis=1)
    off=np.clip((dist-.51)*.683,0,.044)-np.clip((.221-dist)*.662,0,.035)
    sh+=axis*off[:,None]
    length=norm(place-sh,axis=1)
    place+=axis*(np.minimum(.5335-length,0.)+np.maximum(.159-length,0.))[:,None]
    pinned=(force>.999)
    assert np.max(abs(place[pinned]-p[pinned]))<.001
    fingers=close[:,None]+force[:,None]*([.72362,.74728,.67708,.52861,.485]-close[:,None])
    return sh,place,ori,fingers

def stride_arms(s,d,sh):
    # The elbows swing forward as the opposite foot advances.
    q=d['pose']
    a=turn(q[:,3])
    t=curve([(86,48,64,.04),(92,38,78,.055),(96,24,92,.069),(101,43,86,.09),
       (105,63,99,.087),(108,34,96,.074),(111,-4,108,.057),
       (114,-22,116,.039),(117,-3,103,.051),(120,39,97,.061)])
    if s<0:
        t=curve([(86,-14,82,.017),(91,-24,86,.043),(96,-36,67,.04),(101,-32,99,.037),
           (105,-21,101,.066),(109,3,108,.049),(113,49,96,.045),
           (115,53,93,.066),(118,24,97,.04),(120,-6,103,.044)])
    alpha=np.radians(t[:,0]);beta=np.radians(t[:,1]-t[:,0]-90)
    v=np.c_[t[:,2]*s,.285*np.sin(alpha),-.285*np.cos(alpha)]
    e=sh+.285*mv(a,unit(v))
    w=np.c_[s*(-.036-.055*np.maximum(np.sin(beta),0)),-.255*np.cos(beta),.255*np.sin(beta)]
    hand=e+.255*mv(a,unit(w))
    return hand,e
def elbows(s,d,sh,hand,rot):
    # Find a smooth path around the post, with the wrist pinned and the elbow free.
    q=d['pose'];hip=q[:,:3];b=R(q[:,4:7]);a=turn(q[:,3]);hr=R(q[:,7:10])
    face=hip+b@[0,-.019,.621]+hr@[0,.003,.052]
    legs={}
    for side in [-1,1]:
        root=hip+a@[side*.079,0,0]
        ank=d['left' if side==1 else 'right'][:,:3]
        legs[side]=root,hinge(root,ank,a@[side*.135,-1,.01])
    pole=curve([(1,.39,.76,-.495),(17,.76,.78,-.496),(26,1.1,.707,.146),
        (34,.881,.77,.148),(40,.661,.743,-.46),(50,.781,.69,-.826),
        (60,.826,.677,-1),(68,.781,.574,-.898),(78,.677,.522,-.841),
        (86,.721,.738,-.647),(97,.861,.793,-.631),(105,.531,.694,-.621),
        (112,.398,1,-.786),(120,.647,.878,-.84)])
    pole[:,0]*=s
    orient0=mv(a,pole)
    strength=norm(hand-sh,axis=1)
    axis=unit(hand-sh);h=(strength**2+.285**2-.255**2)/(2*strength)
    o=sh+h[:,None]*axis
    r=np.sqrt(np.maximum(0,.285**2-h*h))
    X=unit(np.cross(np.cross(axis,orient0),axis));Y=np.cross(axis,X)
    angles=np.arange(192)*pi/96
    pts=o[:,None,:]+r[:,None,None]*(np.cos(angles)[:,None]*X[:,None,:]+np.sin(angles)[:,None]*Y[:,None,:])
    costs=[];links=[]
    guide=elbow_guide(s,d,sh)
    for i in range(len(o)):
        u=pts[i]
        c=np.linspace(.17,1,11)[None,:,None]
        cloud=np.concatenate([sh[i]+c*(u[:,None,:]-sh[i]),u[:,None,:]*(1-c)+hand[i]*c],axis=1)
        radii=np.array([.071]*3+[.066]*5+[.061]*3+[.059]*5+[.057]*2+[.052,.047,.038,.034])
        pref=(norm(u-pts[i,0],axis=1)/.26)**2+(norm(u-guide[i],axis=1)/(.043 if i>=96 else .057))**2
        local=(cloud-hip[i])@b[i]
        chest=norm(local[:,:,:2]*[.772,1],axis=-1)
        chest+=np.maximum(0,-local[:,:,2])*.621+np.maximum(0,local[:,:,2]-.423)*.627
        mask=norm((cloud-face[i])@hr[i]*[1,.742,.914],axis=-1)
        upright=np.hypot(cloud[:,:,0],np.maximum(0,np.minimum(cloud[:,:,1],GAP-cloud[:,:,1])))
        near=capsule(cloud,legs[1][0][i],legs[1][1][i])
        far=capsule(cloud,legs[-1][0][i],legs[-1][1][i])
        for field,shell,power in [(upright,.043,.00212),(mask,.121,.00391),(chest,.121,.011),
                                  (near,.093,.007),(far,.093,.007)]:
            dep=np.maximum(0,shell+radii-field)/power
            pref+=np.max(dep,axis=1)**2+.11*np.square(dep).sum(1)
        want=guide[i]
        if i<=45:
            pref+=max(0,1-max(0,i-36)*.11)*(np.maximum(0,u[:,2]-want[2]-.048)/.0197)**2
        # Avoid reversing the wrist when the hand comes back out of the gate.
        along=(hand[i]-u)@(-rot[i,:,1])/.255
        pref+=np.maximum(0,.021-along)**2/(.303 if 71<=i<=96 else .22)**2
        if i:
            speed=norm(u[:,None,:]-pts[i-1][None,:,:],axis=-1)
            loss=(speed/.032)**2+np.maximum(0,speed-.066)**2/.015**2
            t=costs[-1][None,:]+loss
            links.append(t.argmin(axis=1))
            pref+=t.min(axis=1)
        costs.append(pref)
    idx=[np.argmin(costs[-1])]
    for link in links[::-1]:idx.append(link[idx[-1]])
    e=pts[np.arange(120),idx[::-1]]
    for sigma in [1.39,.864]:
        t=gaussian_filter1d(e,sigma,axis=0)-o
        e=o+r[:,None]*unit(np.cross(np.cross(axis,t),axis))
    return e

def elbow_guide(s,d,sh):
    q=d['pose']
    a=turn(q[:,3]);b=R(q[:,4:7])
    hip=q[:,:3]
    ref=curve([(1,.249,.023,.166),(9,.267,.026,.177),(16,.305,.061,.182),
               (25,.344,.086,.236),(31,.288,.145,.218),(36,.265,.164,.179),
               (43,.261,.098,.176),(49,.277,-.018,.164),
               (54,.268,-.038,.156),(59,.254,-.082,.17),(63,.234,-.054,.164)])
    ref[:,0]*=s
    e=hip+mv(b,ref)
    p=curve([(59,.37,.061,1.012),(66,.276,.057,.947),(71,.235,.053,.829),
             (75,.198,.059,.715),(79,.163,.081,.706),(82,.142,.089,.692),
             (87,.074,.113,.687),(91,-.088,.106,.731),(94,-.163,.119,.812),
             (97,-.384,.107,.913),(101,-.63,.156,.979)])
    if s<0:
        p=curve([(59,.252,.303,1.003),(66,.208,.287,.962),(69,.211,.245,.872),
                 (74,.221,.206,.811),(78,.278,.526,.76),
                 (84,.022,.55,.691),(91,-.249,.567,.663),(96,-.497,.644,.723)])
    e+=(p-e)*ease(F,51,61)[:,None]
    run=stride_arms(s,d,sh)[1]
    return e+(run-e)*ease(F,94 if s>0 else 93,103 if s>0 else 99)[:,None]
def point_fingers(s,d,e,w,rot):
    # Wrist follows the forearm through each stride, with moderate pronation.
    a=turn(d['pose'][:,3])
    result=[]
    for i in range(120):
        f=i+1
        along=unit(w[i]-e[i])
        pose=rot[i]
        if s>0 and f>=106 or s<0 and f>=74:
            goal=orient(along,a[i]@[.921*s,-.141,.337])
            strength=ease(f,74,92) if s<0 else 1.
            pose=Rotation.from_rotvec(Rotation.from_matrix(goal@pose.T).as_rotvec()*strength).as_matrix()@pose
        result.append(pose)
    def interpolate(keys):
        t=[n for n,q in keys]
        result[t[0]-1:t[-1]]=list(Slerp(t,Rotation.from_matrix([q for n,q in keys]))(np.arange(t[0],t[-1]+1)).as_matrix())
    interpolate([(23,result[22]),
      (27,a[26]@orient((-.39*s,-.68,.615),(s*.42,-.60,-.1))),
      (30,a[29]@orient((.23*s,-.626,.719),(.57*s,-.467,-.032))),
      (33,a[32]@orient((.768*s,-.318,-.524),(.76*s,-.461,-.436))),
      (36,a[35]@orient((.416*s,.106,-.952),(.704*s,-.86,-.072))),
      (41,result[40])])
    if s>0:
        interpolate([(94,result[93]),
            (97,a[96]@orient((-.136,.957,-.32),(.667,.2,.49))),
            (101,a[100]@orient((-.286,.114,-.953),(.906,-.325,.36))),
            (104,a[103]@orient((-.111,-.590,-.926),(.84,-.167,.21))),
            (107,result[106])])
    for j in range(11):
        for i in range(1,119):
            f=i+1
            if not (12<=f<=46 or (74 if s<0 else 95)<=f<=116):continue
            pose=result[i]
            v=lambda u:Rotation.from_matrix(u@pose.T).as_rotvec()
            pose=Rotation.from_rotvec((v(result[i-1])+v(result[i+1]))*.25).as_matrix()@pose
            along=unit(w[i]-e[i]);axis=-pose[:,1]
            delta=acos(np.clip(axis@along,-1,1))
            limit=radians(64 if f>=94 else 60)
            if delta>limit:pose=Rotation.from_rotvec(unit(np.cross(axis,along))*(delta-limit)).as_matrix()@pose
            result[i]=pose
    return np.array(result)
def main():
    d=dict(np.load(OUT/'wire.npz'))
    out={}
    for k in ['cp','near','pose','target','left','right']:out[k]=d[k].round(8).tolist()
    for s in [-1,1]:
        sh,w,rot,cl=wrists(s,d)
        e=elbows(s,d,sh,w,rot)
        rot=point_fingers(s,d,e,w,rot)
        p=np.c_[sh,e,w,rot.reshape(-1,9),cl]
        out['glove'+str(s)]=p.round(8).tolist()
        speed=norm(np.diff(e,axis=0),axis=1)
        v=norm(np.diff(w,axis=0),axis=1)
        print(s,'max elbow mm/frame',round(speed.max()*1000,2),np.argmax(speed)+2,'wrist',round(v.max()*1000,1),np.argmax(v)+2)
    jput(SOURCE/'wire.json',out)
if __name__=='__main__':main()
