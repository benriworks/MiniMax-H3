"""C26. Track a few manually indexed helmet and facial accents in the source.

The reference is a soft focus shot. These four points approximate the image
placement, they do not determine identity or provide depth. Keep a static pose
and unchanged prop on the floor while the film camera moves towards Nagi.
"""
from reel import *
import sys,numpy as np,cv2
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
OUT=CACHE/'cast'/'sentry26'
SEEDS=np.float32([[686,1472],[785,1376],[652,1353],[787,1430]])
def track():
    assert sha(MASTER)==SOURCE_SHA
    stream=cv2.VideoCapture(str(MASTER))
    stream.set(cv2.CAP_PROP_POS_FRAMES,CUTS[26].start)
    assert int(stream.get(cv2.CAP_PROP_POS_FRAMES))==CUTS[26].start
    rows=[];err=[]
    offset=np.float32([425,1150])
    for f in range(120):
        ok,img=stream.read()
        assert ok and img.shape==(1920,1080,3)
        p=cv2.cvtColor(img[1150:1775,425:1025],cv2.COLOR_BGR2GRAY)
        if not f:
            anchor=p.copy();q=SEEDS-offset
        opt=dict(maxLevel=3,winSize=(49,49),criteria=(3,36,.008))
        uv,status,e=cv2.calcOpticalFlowPyrLK(anchor,p,SEEDS-offset,q.copy(),flags=cv2.OPTFLOW_USE_INITIAL_FLOW,**opt)
        rt,st,_=cv2.calcOpticalFlowPyrLK(p,anchor,uv,SEEDS-offset,flags=cv2.OPTFLOW_USE_INITIAL_FLOW,**opt)
        # A repeated highlight near the rivet can capture the reverse pyramid.
        # Re-check it at native resolution, using the two nearest anchors.
        if np.linalg.norm(rt[2]+offset-SEEDS[2])>1.7:
            q0=(SEEDS-offset)[2:3].copy()
            seed=q0+(uv[[0,1]]+offset-SEEDS[[0,1]]).mean(0)
            local=dict(maxLevel=1,winSize=(35,35),criteria=(3,40,.004),flags=cv2.OPTFLOW_USE_INITIAL_FLOW)
            v0,t0,_=cv2.calcOpticalFlowPyrLK(anchor,p,q0,seed,**local)
            r0,t1,_=cv2.calcOpticalFlowPyrLK(p,anchor,v0,q0.copy(),**local)
            if t0.min() and t1.min() and np.linalg.norm(r0-q0)<np.linalg.norm(rt[2]+offset-SEEDS[2]):
                uv[2]=v0[0];rt[2]=r0[0]
        dist=np.linalg.norm(rt+offset-SEEDS,axis=-1)
        assert status.min() and st.min()
        rows.append(uv+offset)
        err.append(dist)
        q=uv
    stream.release()
    a=np.array(rows);b=np.array(err)
    print('Tracking',a[[0,59,-1]].round(2),'round trip error',np.percentile(b,[50,95,100],axis=0),flush=True)
    path=OUT/'observed02.npz'
    if not path.exists():np.savez_compressed(path,source=SOURCE_SHA,pixels=a,fb=b)
    else:
        with np.load(path) as old:
            assert old['source']==SOURCE_SHA and np.allclose(a,old['pixels'],atol=.1)
            a=old['pixels'];b=old['fb']
    return a,b
def project(cameras,head,p):
    m=cameras@head
    q=p@m[:,:3,:3].transpose(0,2,1)+m[:,None,:3,3]
    k=p@m[:,3:4,:3].transpose(0,2,1)+m[:,None,3:4,3]
    return q[:,:,:2]/k*[540,-960]+[540,960]
def compare(pixels,ref):
    d=pixels-ref
    dist=np.linalg.norm(d,axis=-1)
    print('offset',np.median(d,axis=0).round(1),'error',np.median(dist,axis=0).round(1),'mean',dist.mean(),flush=True)
    return dict(median=np.round(np.median(dist,axis=0),3).tolist(),mean=round(float(dist.mean()),3),
       maximum=np.round(dist.max(0),3).tolist(),p95=np.round(np.percentile(dist,95,axis=0),3).tolist())
def solve():
    ref,fb=track()
    prev=OUT/'drain7.npz'
    geom=np.load(prev)
    assert geom['scene']==sha(BUILD/'drain7'/'26.blend')
    cams=geom['camera']
    head=geom['head'].astype('d')
    p0=geom['points']
    assert np.allclose(project(cams,head,p0),geom['pixels'])
    print('initial',p0,head,flush=True)
    compare(geom['pixels'],ref)
    def disp(t):
        pose=head.copy();pose[:3,:3]=Rotation.from_rotvec(t[3:6]*.01).as_matrix()@head[:3,:3]
        pose[:3,3]+=t[:3]*.001
        return pose
    def error(t):
        d=project(cams,disp(t),p0)[:,:3]-ref[:,:3]
        f=np.maximum(.15,np.exp(-.12*fb[:,:3]**2))*[1.,.74,.59]
        return np.r_[(f[:,:,None]*d).ravel()/np.sqrt(len(cams)),t*[.189,.291,.128,.296,.462,.304]]
    t=least_squares(error,np.zeros(6),jac='3-point',bounds=([-28,-17,-34,-26,-23,-24],[17,19,9,24,26,25])).x
    pose=disp(t)
    print('offset mm, rad*100',t,'new',pose,flush=True)
    u=project(cams,pose,p0)
    compare(u,ref)
    print(u[[0,59,-1]].round(1))
    out=OUT/'pose02.npz'
    data=dict(prior=sha(prev),source=sha(OUT/'observed02.npz'),adjust=t,head=pose)
    if out.exists():
        with np.load(out) as old:
            for k,v in data.items():
                assert np.allclose(v,old[k]) if k in ('head','adjust') else old[k]==v
    else:np.savez_compressed(out,**data)
    # Local centres measured on the replacement ear and the new buckle
    # before adjusting their whole rest frame. The rivet sits on a curved
    # shell, so it carries much less weight than the closed eye.
    face=p0.astype('d')
    face[1:]=[[.09041,.00340,.03081],[.081,-.051,.106],[.085,-.032,-.007]]
    def update(x):
        h=pose.copy()
        h[:3,:3]=Rotation.from_rotvec(x[3:]*.01).as_matrix()@pose[:3,:3]
        h[:3,3]+=x[:3]*.001
        return h
    def loss(r):
        d=project(cams,update(r),face)-ref
        wt=np.array([1.,.68,.041,.5])[:,None]
        return np.r_[(d*wt).ravel()/11,r*[.42,.34,.19,.65,.564,.647]]
    new=least_squares(loss,np.zeros(6),jac='3-point').x
    assert np.abs(new).max()<6.
    name=OUT/'pose03.npz'
    datum=dict(prior=sha(prev),source=sha(OUT/'observed02.npz'),adjustment=new,head=update(new))
    if not name.exists():np.savez_compressed(name,**datum)
    else:
        with np.load(name) as old:
            for k,v in datum.items():
                assert np.allclose(v,old[k],atol=.00001) if k in ('head','adjustment') else old[k]==v
    print('C26',new,update(new),flush=True)
def proof():
    from finish import clip
    shot=CUTS[26]
    prev=Cut(26,'drain7',44)
    observed=np.load(OUT/'observed02.npz')
    assert observed['source']==sha(MASTER)==SOURCE_SHA
    assert observed['pixels'].shape==(120,4,2) and np.max(observed['fb'])<2.
    mats=[]
    result=dict(source=SOURCE_SHA,shot=shot.ident,metrics='Approximate indexed anchors carried by optical flow in the source, measured against projections of a 3D surface and fittings in the same camera.',
        items=['shut_eye','pinna','rivet','clasp'],samples=480,frames=120,
        max_round_trip_px=float(np.round(observed['fb'].max(),3)),measurements={})
    for c in (prev,shot):
        data=np.load(OUT/(c.tag+'.npz'))
        assert c.checked(True) and data['scene']==sha(c.scene)
        mats.append(data['mask'])
        stats=compare(data['pixels'],observed['pixels'])
        result['measurements'][c.tag]=dict(**stats,scene=sha(c.scene),film=sha(clip(c)[0]))
    assert np.allclose(*mats,atol=1.35e-6)
    geo=jget(ROOT/'qa'/'parapet'/f'passage-{shot.tag}-1.json')
    assert not geo['hits'] and len(geo['rows'])==120
    assert all(q[0]>=0 for q in geo['minimum'].values())
    topology=np.loadtxt(ROOT/'qa'/'contact'/f'topology-26-{shot.tag}-1.csv',delimiter=',')
    assert topology.shape==(120,4) and not topology[:,1:].any()
    light=jget(QC/'plant'/f'{shot.ident}.json')
    assert light['scene']==sha(shot.scene)==light['mask'] and light['source']==SOURCE_SHA
    ids=np.load(CACHE/'cast'/f'plant_id_26_{shot.tag}.npz')
    assert ids['scene']==light['scene'] and len(ids['index'])==22
    result.update(output=sha(clip(shot)[0]),contact_frames=len(geo['rows']),negative_floor_groups=0,
                  light_samples=len(ids['index']),floor_prop_unchanged=True,hand_test=120)
    jput(QC/f'sentry-{shot.ident}.json',result)
if __name__=='__main__':
    if sys.argv[-1]=='check':proof()
    else:solve()
