"""Fit the phone angle and the actor's grip at the beginning of shot 35.
Constrain the fingertips against the glass and backplate in device coordinates.
Maintain the original contact-release sequence after the wrist starts turning.
"""
from cv_gesture import *

def run():
    d,poses=read(35)
    anchor=d['measure']
    phone=d['phone']
    view=d['camera']@phone
    previous=np.linalg.inv(phone)[:,None]@d['hands']
    gl=np.load(OUT/'glove_probe35.npz')
    palm=gl['p'][0,0]
    group=gl['tag'][0]
    weight=gl['tag'][0]<5
    obs=poses[:,0]
    N=len(view)
    corner=np.array([-.0365,0.,.07485])
    other=np.array([-.0365,0.,-.07485])
    def scene(f,x):
        s=d['film'][f]
        angle=x[0]
        K=view[f].copy()
        K[:3,:3]=R.from_rotvec([0.,0.,angle]).as_matrix()@K[:3,:3]
        H=previous[f,0].copy()
        H[:3,:3]=R.from_rotvec(x[3:6]).as_matrix()@H[:3,:3]
        H[:3,3]+=x[6:9]*.1
        p=K[:3,:3]@corner+K[:3,3]
        dest=anchor[f,3]+x[1:3]*100
        K[:2,3]+=(dest-s[:2])*p[2]/s[2:]-p[:2]
        return K,H
    def init(f,x,debug=False):
        K,H=scene(f,x)
        s=d['film'][f]
        def screen(p):return s[:2]+s[2:]*(p[...,:2]/p[...,2:])
        M=K@H
        wp=screen(M[:3,3])
        joint=screen(obs[f]@M[:3,:3].T+M[:3,3])
        edge=screen(np.array([corner,other])@K[:3,:3].T+K[:3,3])
        grip=palm@H[:3,:3].T+H[:3,3]
        near=grip[:,1]
        q=anchor[f]
        target_wrist=q[1]
        target_t=q[2]
        dor=M[:3,2]
        diff=np.abs(grip)-[.0365,.00652,.07485]
        dist=norm(np.maximum(diff,.0))+np.minimum(.0,diff.max(1))
        gap=np.full(6,9.)
        np.minimum.at(gap,group,dist)
        # Stem of the phone fits between the thumb pad and the other fingers.
        mid=(obs[f,:,3]*.718+obs[f,:,2]*.282)@H[:3,:3].T+H[:3,3]
        if debug:
            print('pose',np.round(x,3),'wrist',wp.round(1),'joints',joint[:,3].round(1).ravel(),'edge',edge.round(1).ravel(),'gap',np.round(gap*1e3,2),flush=True)
        losses=[x[:1]*3.6,x[1:3]*5.2,x[3:6]*1.12,x[6:]*1.378,
            (wp-target_wrist)*[.056,.067],(joint[4,3]-target_t)*.074,
            (joint[0,2]-target_t-[18.,53.])*.038,
            (joint[1,2]-target_t-[23.,91.])*.025,
            (joint[2,2]-target_t-[26.,123.])*.021,
            (edge[0]-edge[1]-[88.,-218.])*.016,
            (dor-[.214,-.31,-.91])*1.17,
            np.minimum(.0,(-.0104-mid[:4,1]))*551,
            np.array([max(.0,.011-mid[4,1])])*491,
            np.maximum(.0,np.abs(mid[:,0])-.0321)*173,
            np.maximum(.0,np.abs(mid[:,2])-.0671)*142,
            np.maximum(.0,gap[:5]-[.0041,.0016,.0034,.0114,.002])*241,
            np.minimum(.0,gap-.0002)*1080]
        return np.concatenate([a.ravel() for a in losses])
    x0=np.array([-.041,-.051,.062,0.,-.423,0.,.105,.0,-.201])
    results=[]
    for x in [x0,x0*.1,x0*np.array([0,1,1,1,-1,1,0,1,1])]:
        res=least_squares(lambda y:init(0,y),x,method='lm',max_nfev=150,ftol=1e-6)
        results.append(res)
    best=min(results,key=lambda y:y.cost)
    x=best.x
    print('Best',best.cost,flush=True)
    for f in (0,25,44):init(f,x,True)
    # A single grasp in the body of the shot. Then the actor slides her fingers
    # around the case as she withdraws the other hand and hides the phone.
    near=previous[:,0].copy()
    prop=phone.copy()
    for f in range(N):
        u=1.-smooth(float(f),42.,58.)
        K,H=scene(f,x)
        base=view[f].copy()
        delta=K[:3,:3]@base[:3,:3].T
        base[:3,:3]=R.from_rotvec(R.from_matrix(delta).as_rotvec()*u).as_matrix()@base[:3,:3]
        base[:3,3]+=u*(K[:3,3]-base[:3,3])
        prop[f]=np.linalg.inv(d['camera'][f])@base
        near[f,:3,:3]=R.from_rotvec(x[3:6]*u).as_matrix()@near[f,:3,:3]
        near[f,:3,3]+=x[6:]*.1*u
    t=np.arange(N,dtype=float)
    near[:,0,3]-=.00653*(1-smooth(t,42.,58.))+.00136*(1.-smooth(t,48.,55.))
    end=previous[:,1].copy()
    end[:,0,3]+=.00977*(1.-smooth(t,47.,57.))
    end[:,2,3]+=.00612*(1.-smooth(t,47.,57.))
    z=d['hands'].copy()
    z[:,0]=prop@near
    z[:,1]=prop@end
    np.savez_compressed(OUT/'handoff_35b.npz',phone=prop,wrist=z,fit=x,sha=d['sha'])
if __name__=='__main__':run()
