"""Secondary contact solve for the roof watch. Work in thorax coordinates."""
from cv_vigil import *

def tr(T,x):
    return np.einsum('nij,nj->ni',T[:,:3,:3],x)+T[:,:3,3]
def glide(rows,frame=np.arange(1,121)):
    x=np.array(rows,float)
    return PchipInterpolator(x[:,0],x[:,1:],axis=0)(np.clip(frame,x[0,0],x[-1,0]))

def target(j):
    if j==0:
        # Near elbow rests on the raised knee. From the half crouch, fold
        # over the outside of her knee into the shadow of the tank.
        e=glide([[1,146,-206,245],[45,149,-203,245],[52,151,-186,231],
                 [56,202,-105,205],[59,246,-27,192],[62,267,24,178],
                 [68,283,48,187],[110,289,46,185],[120,287,47,185]])
        w=glide([[1,63,-179,482],[48,62,-178,482],[52,77,-184,479],
                 [55,96,-206,425],[58,158,-202,387],[61,177,-164,368],[64,156,-133,359],
                 [68,140,-126,371],[104,141,-123,372],[120,144,-122,377]])
        axis=glide([[1,-.455,.024,.89],[48,-.447,.012,.89],[53,-.511,-.231,.805],[56,-.552,-.711,.484],
                    [61,-.652,-.192,.751],[64,-.676,-.049,.744],[68,-.788,.012,.645],[120,-.771,.014,.656]])
        up=glide([[1,.868,.11,.31],[52,.92,-.069,.384],[59,-.108,-.927,-.217],[62,-.401,-.811,-.435],[66,-.024,-.99,-.047],[120,.024,-.937,.012]])
    else:
        e=glide([[1,-267,-82,174],[47,-274,-82,176],[56,-301,-75,185],
                 [68,-354,-31,214],[120,-359,-29,225]])
        w=glide([[1,-149,-242,348],[47,-152,-242,347],[56,-169,-236,353],
                 [68,-187,-188,359],[120,-185,-184,355]])
        axis=glide([[1,-.43,-.65,-.61],[47,-.43,-.65,-.61],[61,.415,-.885,-.08],
                    [68,.756,-.64,.06],[120,.737,-.671,.086]])
        up=glide([[1,-.857,.22,.41],[47,-.83,.22,.49],[68,-.64,-.32,.69],[120,-.64,-.35,.71]])
    y=-unit(axis)
    x=unit(np.cross(y,up))
    rig=np.stack([x,y,np.cross(x,y)],2)
    return e*.001,w*.001,rig

def project_fit(p,B,T,film,g,left,side):
    # The hand targets within the hidden quadrant are guided by the
    # garment, the shin and the previous pose, not by the detector alone.
    j=int(side=='R')
    kn=left if j==0 else p[:,26]
    ell,wr,rig=target(j)
    shoulder=tr(B,p[:,11+j])
    hip=tr(B,p[:,23+j])
    knee=tr(B,kn)
    ankle=tr(B,p[:,27+j])
    q=np.linspace(0.,1.,9)[:,None]
    axis=np.linspace(0.,1.,13)[:,None]
    cam=T@np.linalg.inv(B)
    fits=[];indices=sorted(set([*range(0,120,4),*range(43,79),119]))
    for i in indices:
        a=shoulder[i]
        thigh=hip[i]*(1.-axis)+knee[i]*axis
        shin=knee[i]*(1.-axis)+ankle[i]*axis
        segments=np.r_[thigh,shin]
        radius=np.r_[np.linspace(.093,.071,13),np.linspace(.071,.047,13)]
        guide=ell[i];w0=wr[i]
        palm=-rig[i,:,1]
        extended=np.stack([.034*palm,.079*palm,.117*palm,.149*palm],axis=0)
        clear=np.r_[np.linspace(.081,.043,len(q)),.042,.038,.033,.018]
        def residual(x):
            e=x[:3];w=x[3:]
            hard=np.r_[norm(e-a)-.285,norm(w-e)-.255]/.00082
            # Forearm, palm and fingertips against the lower limb.
            limb=e+(w-e)*q
            hand=w+extended
            tips=np.r_[limb,hand]
            leg_distance=norm(tips[:,None]-segments[None])-radius[None]
            obstacle=np.minimum(.0,leg_distance.min(1)-clear)/.004
            turn=ramp(i,52.,66.) if not j else 0.
            room=np.array([.253,.206])-np.array([.056,.077])*turn
            garment=np.maximum(.0,1.-norm(tips[:,:2]/room))*9.*ramp(tips[:,2],.52,.384)
            wrist=(w-w0)/[.022,.021,.020]*(1.+2.066*turn)
            camera=(view(cam[i],film[i],e)-g[i,13])/[37.,42.] if j==0 else np.zeros(2)
            region=max(.0,1.-abs(int(i)-55.)/13.)
            lift=max(.0,guide[2]-e[2])/.0171
            press=max(.0,w[1]+.125)*turn/.0037
            return np.r_[hard,obstacle,garment,(e-guide)/.047,wrist,camera*(1.3-region*.364),lift,press]
        init=np.r_[guide,w0]
        x=least_squares(residual,init,max_nfev=26,ftol=2.e-6).x
        fits.append(x)
    v=PchipInterpolator(indices,fits,axis=0)(np.arange(120))
    v=smooth(v,1.53,axis=0,mode='nearest')
    e=shoulder+.285*unit(v[:,:3]-shoulder)
    w=e+.255*unit(v[:,3:]-e)
    c=np.linalg.inv(B)
    wrist=c.copy()
    wrist[:,:3,:3]=c[:,:3,:3]@rig
    wrist[:,:3,3]=tr(c,w)
    print(side,'section',np.round(1.e3*np.c_[e,w][[0,47,54,60,70,119]]).astype(int))
    return tr(c,e),wrist

def run(tag):
    d,p,B,T,film,goal,g=prep()
    left=knee(p,T,film,g)
    snap=dict(root=p,uid=d['uid'],knee=left)
    for j,side in enumerate('LR'):
        e,w=project_fit(p,B,T,film,g,left,side)
        snap['elbow'+side]=e;snap['wrist'+side]=w
        if not j:
            for k,target in [(13,e),(15,w[:,:3,3]),(25,left)]:
                old=d['screen'][:,k]/.375
                new=view(T,film,target)
                print(k,'p50/p95',np.nanpercentile(norm(old-goal[:,k]),[50,95]).round(1),
                    np.nanpercentile(norm(new-goal[:,k]),[50,95]).round(1),'peak step',np.round(norm(np.diff(target,axis=0)).max()*1e3,1))
    path=OUT/f'crouch23_{tag}.npz'
    assert not path.exists()
    np.savez_compressed(path,**snap)
if __name__=='__main__':run(sys.argv[1])
