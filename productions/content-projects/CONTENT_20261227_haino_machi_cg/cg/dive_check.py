"""Audit changes in the projection of the lead after the revolving camera pass."""
from cv_dive import *

def check(tag):
    base=dict(np.load(DATA/'flight_roofA.npz'))
    new=dict(np.load(DATA/f'flight_{tag}.npz'))
    assert base['scene']==sha(BUILD/'roofA'/'11.blend')
    assert new['scene']==sha(BUILD/tag/'11.blend')
    A=np.array([[0.,0.,0.],[-.03,-.093,.045],[.03,-.093,.045],[0.,-.115,-.019],[0.,0.,.15]])
    R=np.array([[0.,0.,0.],[-.176,-.014,.43],[.176,-.014,.43]])
    def panel(d):
        h=project(d['projection']@d['head'],A)
        r=project(d['projection']@d['chest'],R)
        a=[project(d['projection']@u,A[:1]) for u in d['hand'].transpose(1,0,2,3)]
        return np.concatenate([h,r,*a],1)
    gap=np.linalg.norm(panel(new)-panel(base),axis=2)
    print('control projections',gap.shape,'median',np.median(gap),'max',gap.max())
    if not np.isfinite(gap).all() or gap.max()>.1:raise ValueError('Framing changed')
    def peak(d):
        camera=d['camera']
        q=camera[:,:3,:3]
        delta=np.matmul(q[1:].transpose(0,2,1),q[:-1])
        omega=np.rad2deg(np.arccos(np.clip((np.trace(delta,axis1=1,axis2=2)-1.)*.5,-1.,1.)))
        return dict(rotation_deg=float(omega.max()),speed_m=float(np.max(np.linalg.norm(
            np.diff(camera[:,:3,3],axis=0),axis=1))))
    prior,after=peak(base),peak(new)
    print('camera maximum per frame',prior,after)
    qa=QC/f'leap-{tag}.json'
    report=dict(tag=tag,project=str(new['scene']),frames=120,controls=gap.shape[1],
       maxScreenDistance=float(gap.max()),medianScreenDistance=float(np.median(gap)),
       previousCameraPeak=prior,cameraPeak=after)
    if qa.exists():
        assert jget(qa)==report
    else:jput(qa,report)
if __name__=='__main__':check(sys.argv[-1])
