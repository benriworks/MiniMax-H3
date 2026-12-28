"""Compare two iterations of the wrist and device solve to the same observations.

The unmodified rig is the baseline, without the later roll/slide. Numbers
describe fitted projective anchors in a 405 x 720 gate. They are neither
held-out accuracy nor a score for recognising hands in the film.
"""
from cv_transfer import read,apply,SEED,OUT,SOURCE_SHA
from reel import *
import numpy as np

def points(d,joints,pose):
    N=len(joints)
    wrists=pose['wrist']
    tip=apply(wrists.reshape(-1,4,4),joints.reshape(-1,20,3)).reshape(N,2,5,4,3)
    corners=apply(pose['phone'],np.tile([[-.0365,-.004,.07485],[.0365,-.004,.07485]],(N,1,1)))
    group=np.stack([tip[:,0,4,3],tip[:,0,0,3],tip[:,0,1,3],tip[:,1,0,3],tip[:,1,4,3],
            corners[:,0],corners[:,1],wrists[:,0,:3,3]],1)
    pos=apply(d['camera'],group)
    lens=d['film'][:,None]
    return lens[:,:,:2]+lens[:,:,2:]*pos[:,:,:2]/pos[:,:,2:]

def run_test(tag,label='move5'):
    d,joints=read(35)
    base=np.load(OUT/'handoff_35b.npz')
    take=np.load(OUT/f'transfer_{label}.npz')
    assert str(take['sha'])==str(base['sha'])==str(d['sha'])
    assert str(take['source'])==SOURCE_SHA
    before=points(d,joints,base)
    after=points(d,joints,take)
    assert np.max(np.abs(after-take['screen']))<.003
    goal=take['goal']
    err={'initial_rig':before,'new_rig':after}
    if tag:
        capture=np.load(OUT/f'transfer_read_{tag}.npz')
        assert str(capture['project'])==sha(BUILD/tag/'35.blend')
        final=capture['screen']
        # Corners and wrist are affine anchors of the parent matrices.
        print('corner/wrist reprojection worst',np.max(abs(after[:,5:]-final[:,5:])))
        assert np.max(abs(after[:,5:]-final[:,5:]))<.13
        err['evaluated_caps_and_rigid_references']=final
    selected=(take['weight']>.39)&np.all(goal>0,2)&np.all(goal<[405.,720.],2)
    index=np.arange(len(goal))[:,None]+1
    cases={'all':selected,'handoff':selected&(index>=58)&(index<=77),'measured_interior':selected&(take['conf']>.12)}
    result={}
    for name,keep in cases.items():
        row=dict(count=int(np.count_nonzero(keep)))
        for key,v in err.items():
            e=np.linalg.norm(v-goal,axis=2)
            def describe(sample):
                if not len(sample):return None
                vals=np.percentile(sample,[50,85,95])
                return dict(count=len(sample),median=round(float(vals[0]),3),p85=round(float(vals[1]),3),p95=round(float(vals[2]),3))
            row[key]=dict(overall=describe(e[keep]),by_feature={f:describe(q[b]) for f,q,b in zip(SEED,e.T,keep.T)})
            print(name,key,row[key]['overall'])
        result[name]=row
    path=QC/('transfer-objectives-'+str(tag)+'.json')
    jput(path,dict(shot=35,tag=tag,gate=[405,720],units='pixels at the measurement resolution',
        metric='Same fit features, equally counted after visibility, confidence and crop filtering. Not a holdout.',
        source=SOURCE_SHA,old=sha(OUT/'handoff_35b.npz'),new=sha(OUT/f'transfer_{label}.npz'),summary=result))

if __name__=='__main__':run_test(*sys.argv[1:])
