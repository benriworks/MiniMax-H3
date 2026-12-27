"""Resolve which end of the phone comes towards the camera in shot 22.

The image on the back is temporarily occluded. The bottom edge and connector
become visible at the end. Select this solution of the planar pose ambiguity.
Work in millimetres in the calibrated camera, preserving the wrist animation.
"""
from cv_cradle import *
from scipy.spatial.transform import Rotation
def ease_band(t,x):
    return PchipInterpolator([r[0] for r in x],[r[1] for r in x])(t)
def release():
    d=dict(np.load(OUT/'cloth_22_r44j.npz'))
    q=dict(np.load(OUT/'controls_22_vfx14.npz'))
    h=dict(np.load(OUT/'cradle_p8.npz'))
    pose=d['camera'][:,None]@h['pose']
    pose[:,:,:3,3]*=1e3
    skin=np.stack([h[s] for s in 'RL'],1)*1000.
    tags=np.stack([q[s+'tags'] for s in 'RL'])
    fingertip=[np.where(t==4)[0].reshape(-1,12) for t in tags]
    begin=104
    for k in range(begin,120):
        f=k+1
        l=d['film'][k]
        prior=pose[k,0].copy()
        base=h['goal'][k,:4]
        z=prior[2,3]
        turn=ease_band(f,[(104,.193),(106,.249),(109,.409),(111,.451),(114,.448),(120,.433)])
        tilt=ease_band(f,[(104,.348),(105,.399),(106,.388),(107,.243),(108,.075),(109,-.117),(110,-.34),(111,-.592),(112,-.743),(114,-.928),(116,-.958),(120,-.971)])
        hand=np.stack([tv(s,u) for s,u in zip(skin[k],pose[k,1:])])
        alpha=ease(f,104.,107.)
        seq=Rotation.from_matrix(prior[:3,:3])
        rot=Rotation.from_euler('ZX',[turn,np.pi*.5+tilt])
        softened=ease(f,109.,114.)
        if softened>0:
            guess=np.array([turn,tilt,0.,.68,2.017])
            def repro(x):
                ray=np.r_[(base.mean(0)+x[3:]-l[:2])/l[2],1.]
                z0=R.from_euler('ZXY',[x[0],np.pi*.5+x[1],x[2]])
                test=project(z0.apply(corners)+ray*z,l)
                return np.r_[((test-base)*np.array([1.32,.37,1.31,1.09])[:,None]).ravel(),(x-guess)*[26.,26.,18.,.33,.327]]
            ans=least_squares(repro,guess,method='lm',ftol=1.e-5).x
            theta,phi,offset,sx,sy=guess+(ans-guess)*softened
            rot=R.from_euler('ZXY',[theta,np.pi*.5+phi,offset])
        Q=(Rotation.from_rotvec(alpha*(rot*seq.inv()).as_rotvec())*seq).as_matrix()
        # The Y axis is the normal on the screen. The back is seen by the lens.
        xy=base.mean(0)+ease(f,108,115)*np.array([.68,2.017])
        if softened>0:xy=base.mean(0)+np.array([sx,sy])
        pix=project(prior[None,:3,3],l)[0]
        ray=np.r_[(pix*(1.-alpha)+xy*alpha-l[:2])/l[2],1.]
        point=z*ray
        cloud=hand[tags!=4]
        # Sweep each of the raised hard parts of the device down the viewing
        # ray. The last contact is the first admissible point behind all digits.
        v=(cloud-point)@Q
        direction=ray@Q
        zstep=-1e6
        for b in box:
            ctr=b[:3];r=b[3:]+.964
            u0=(v-ctr-r)/(direction+1.e-14)
            u1=(v-ctr+r)/(direction+1.e-14)
            lower=np.minimum(u0,u1).max(1);upper=np.maximum(u0,u1).min(1)
            if np.any(upper>lower):zstep=max(zstep,upper[upper>lower].max())
        point+=zstep*ray
        new=prior.copy()
        new[:3,3]=point;new[:3,:3]=Q
        pose[k,0]=new
        loc=(hand-point)@Q
        # The left thumb unhooks from the top before the lower edge rotates
        # into the lens. Keep the pad outside the upper corner at the crossing.
        idx=fingertip[1]
        thumb=loc[1][idx].copy()
        t=np.arange(len(idx))[:,None,None]
        arc=ease_band(f,[(104,0.),(105,.21),(106,.624),(107,.913),(108,1.),(109,1.),(110,.653),(111,.258),(112,.058),(113,0.),(120,0.)])
        check=ease(t,.0,14.)
        thumb[:,:,2]+=arc*check[:,:,0]*(22.93+4.*ease(t[:,:,0],14.,20.))
        thumb[:,:,0]+=arc*check[:,:,0]*(6.73+5.8*ease(t[:,:,0],14.,21.))
        thumb[:,:,1]+=arc*check[:,:,0]*(12.6-5.47*ease(t[:,:,0],14.,21.))
        base0=loc[1][idx].copy()
        origin=base0[0].mean(0)
        bend=base0[12].mean(0)
        flex=base0[22].mean(0)
        ref=thumb.mean(1)
        weight=ease(t,0.,7.)
        def turn_pad(vals):
            s=base0.copy()
            for j,(pivot,angle) in enumerate(zip((flex,bend,origin),np.reshape(vals,(3,3)))):
                angle=np.asarray(angle)
                rot=R.from_rotvec(angle).as_matrix()
                end=(s-pivot)@rot.T+pivot
                smooth=[ease(t,19.,24.),ease(t,8.,16.),weight][j]
                s=s+(end-s)*smooth
            return s
        def residual(v):
            coords=turn_pad(v)
            delta=(coords.mean(1)-ref)[[6,11,16,20,26,30,34]]
            gap=proximity(coords.reshape(-1,3),np.eye(4))[0].reshape(len(idx),-1)
            hold=np.minimum(0.,gap.min(1)-1.32)
            span=np.linalg.norm(np.diff(coords.mean(1),axis=0),axis=-1)
            return np.r_[delta.ravel(),v*np.array([22.,22.,22.,16.,16.,16.,8.,8.,8.]),hold*15.,(span-rest)*4.87]
        if arc>.002:
            rest=np.linalg.norm(np.diff(base0.mean(1),axis=0),axis=-1)
            line=ref[[11,15,25,34]]-origin
            src=base0.mean(1)[[11,15,25,34]]-origin
            target=line.mean(0);seed=src.mean(0)
            direction=np.cross(seed,target)
            direction=direction/np.linalg.norm(direction)*np.arccos(np.dot(seed,target)/(np.linalg.norm(seed)*np.linalg.norm(target)))
            v=np.r_[np.zeros(6),direction]
            opt=least_squares(residual,v,method='lm',max_nfev=150,ftol=1.e-5)
            thumb=turn_pad(opt.x)
        # replace thumb in moving wrist coordinates
        thumb=thumb@Q.T+point
        mats=pose[k,2]
        skin[k,1][idx]=(thumb-mats[:3,3])@np.linalg.inv(mats[:3,:3]).T
        hand[1][idx]=thumb
        gap=[proximity(hand[j],new)[0] for j in range(2)]
        print(f,'depth',round((point-prior[:3,3])[2],2),'gap',np.round([min(g) for g in gap],2),'thumb', np.round([min(g[tags[j]==4]) for j,g in enumerate(gap)],1),np.where(tags[1]==4)[0].searchsorted(np.argmin(gap[1]))//12,'closest',tags[0][np.argmin(gap[0])])
    return pose,skin,h,tags,d

def save(label):
    pose,skin,take,tags,d=release()
    path=OUT/f'cradle_{label}.npz'
    if path.is_file():raise FileExistsError(path)
    contacts=[]
    errors=[]
    for f,(x,relative) in enumerate(zip(pose,skin)):
        h=[tv(v,m) for v,m in zip(relative,x[1:])]
        contact=[]
        obs=[tv(corners,x[0])]
        for j in range(2):
            dist=proximity(h[j],x[0])[0]
            contact.extend([dist.min(),dist[tags[j]==0].min(),dist[tags[j]==4].min()])
            knots=[x[j+1,:3,3]]+[h[j][tags[j]==k][-12:].mean(0) for k in range(4)]
            obs.append(np.asarray(knots))
        gap=cKDTree(h[1]).query(h[0],distance_upper_bound=100.)[0].min()
        contacts.append([*contact,gap])
        errors.append(np.linalg.norm(project(np.vstack(obs),d['film'][f])-take['goal'][f],axis=1))
    pose[:,:,:3,3]*=.001
    world=np.linalg.inv(d['camera'])[:,None]@pose
    for j in (0,1):
        c='RL'[j];old=take[c]
        volume=skin[:,j]*.001
        t=tags[j]==4
        def length(v):
            return np.linalg.norm(np.diff(v[:,t].reshape(len(v),-1,12,3).mean(2),axis=1),axis=2).sum(1)
        print(c,'thumb length ratio',np.round(np.percentile(length(volume)/length(old),[0,100]),5))
        take[c]=volume
    take.update(pose=world,error=np.asarray(errors),diagnostic=np.asarray(contacts),base='p8')
    for ii in (slice(0,99),slice(99,113),slice(113,None)):
        e=take['error'][ii]
        print('median px (4 corners, wrists and tips)',np.round([np.median(e[:,ids]) for ids in ([0,1,2,3],[4,9],[5,6,7,8,10,11,12,13])],3))
    np.savez_compressed(path,**take)
if __name__=='__main__':save(sys.argv[1])
