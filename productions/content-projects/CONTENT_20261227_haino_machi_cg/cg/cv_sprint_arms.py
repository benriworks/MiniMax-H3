"""C18 • fit projective two-link gestures to the filmed runner."""
from reconstruction import *
from scipy.ndimage import gaussian_filter1d,median_filter

def solve():
    a=np.load(OUT/'joints_18_r60g.npz')
    b=np.load(ROOT/'qa'/'parapet'/'pose18.npz')['screen']
    f=np.load(OUT/'cloth_18_r60g.npz')
    assert f['sha']==a['uid']
    N=len(b);ix=np.arange(N)
    H=a['T']@a['root']
    D=np.linalg.inv(a['body'])@a['root']
    s=a['screen']
    ctr=a['film'][:,:2];focal=a['film'][:,2]
    pts=apply(np.linalg.inv(a['root']),a['P'])
    s0=s[...,0].copy()
    head_err=norm(b[:,0,:2]-s[:,0])
    save=[];conf=[]
    for k,side in [(0,1),(1,-1)]:
        shoulder=pts[:,11+k].copy();E0=pts[:,13+k];W0=pts[:,15+k]
        q0=b[:,15+k,:2];visibility=b[:,15+k,3]
        valid=(ix<(41 if side>0 else 51))&(head_err<11.)&(visibility>.628)
        valid&=np.all(q0>0,1)&np.all(q0<[400.,690.],axis=1)
        obs=q0-s[:,15+k]
        r=np.where(valid)[0]
        v=np.array([np.interp(ix,r,obs[r,j]) for j in range(2)]).T
        change=gaussian_filter1d(v,.861,axis=0)
        w=smooth(ix,(47 if side>0 else 54),(40 if side>0 else 49))[:,None]
        target=s[:,15+k]+change*w*.963
        # Lift the tracked wrist to a camera ray at the original working depth.
        # Pull it in front of a swinging lapel when the arm is crossing the chest.
        W=apply(H,W0[:,None])[:,0]
        q=np.c_[(target-ctr)/focal[:,None],np.ones(N)]
        inv=np.linalg.inv(H)
        ray=np.einsum('fij,fj->fi',inv[:,:3,:3],q)
        Q=inv[:,:3,3]+W[:,2:]*ray
        local=apply(D,Q[:,None])[:,0]
        sidearm=side*local[:,0]
        front=smooth(local[:,1],-.118,-.232)
        swing=smooth(local[:,2],.062,.243)
        block=np.maximum(smooth(sidearm,.337,.208)*.893,swing)*w[:,0]
        dest=np.minimum(-.297-.058*block,local[:,1])
        dy=(local[:,1]-dest)*block
        Q-=ray/(ray[:,1:2]+1e-6)*dy[:,None]
        z=apply(D,Q[:,None])[:,0]
        # Keep the descending hand outside the waist and flying jacket tails.
        q2=smooth(z[:,1],-.352,-.225)
        z[:,0]=side*(side*z[:,0]+q2*np.maximum(0.,.308+.026*smooth(z[:,1],-.18,.022)-side*z[:,0]))
        Q=apply(np.linalg.inv(D),z[:,None])[:,0]
        Q=W0+w*(Q-W0)
        Q=gaussian_filter1d(Q,.51,axis=0)
        Q=W0+(Q-W0)*w
        delta=Q-shoulder
        Q=shoulder+delta*(np.minimum(1.,.529/np.maximum(1e-8,norm(delta)))[:,None])
        # Hint the elbow towards the outside and relax loss of angle near a
        # straight arm. Projecting only the wrist leaves the elbow underdetermined.
        elbow=E0-.5*(shoulder+W0)
        elbow+=(Q-W0)*.035
        elbow[:,0]+=side*.018
        arm=Q-shoulder
        L=norm(arm)[:,None]
        L0=.285;L1=.255
        axis=arm/L
        N0=elbow-axis*(axis*elbow).sum(1,keepdims=True)
        B=N0/np.maximum(norm(N0)[:,None],1e-6)
        slide=.5*(L+(L0**2-L1**2)/L)
        elbow=shoulder+slide*axis+np.sqrt(np.maximum(.0,L0**2-slide**2))*B
        B2=project(H,Q[:,None],focal,ctr)[:,0]
        error=norm(B2[valid]-q0[valid])
        print('WRIST',side,valid.sum(),'mean px',np.mean(norm(obs[valid])).round(2),'->',np.mean(error).round(2),'p95',np.percentile(error,95).round(2),'max',error.max().round(2),'extent',L.max().round(5))
        print('Largest changes',np.round(np.max(abs(Q[valid]-W0[valid]),axis=0),4),'shortest displacement',np.min(L).round(4))
        save.append(np.stack((shoulder,elbow,Q),1))
        conf.append(valid)
    return dict(local=np.stack(save,axis=1),uid=a['uid'],used=np.stack(conf,axis=1),target=b[:,15:17,:2],
                stage=s[:,15:17],head_delta=head_err,cv=cv.__version__)

if __name__=='__main__':
    path=OUT/'elbows_18.npz'
    if path.exists():raise FileExistsError(path)
    np.savez_compressed(path,**solve())
