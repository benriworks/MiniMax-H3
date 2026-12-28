"""Refine the two rigid hand contacts and arm arcs using separating planes."""
from brace_fit import *
from brace_contacts import D,planes,patches,constraints,labels
import time

def rotate_to(x,y):
    x=unit(x);y=unit(y)
    k=T.linalg.cross(x,y)
    a,b,c=k.unbind(-1)
    z=a*0.
    cross=T.stack([z,-c,b,c,z,-a,-b,a,z],-1).reshape(*k.shape[:-1],3,3)
    return T.eye(3)+cross+cross@cross/(1.+(x*y).sum(-1))[...,None,None]
def xyz(R,x):
    return (R@x[...,None]).squeeze(-1)
def marked(n,tag):
    return dict(np.load(OUT/f'brace_fit_{n}_{tag}.npz'))
def stage(n,tag,initial='reach2',stock=.25,steps=62,rounds=9,limit=1.,performance=0.,ease_coat=0.,heave=0.,phase=0.,turn_elbow=0.,momentum=1.,prime=5,fidelity=1.,framing=0.,refit=0.,stance=0.,extend=0.,shrug=0.,reach=0.,plane=0.,cap=0.,sight=0.,iris=0.):
    timer=time.monotonic()
    out=OUT/f'brace_fit_{n}_{tag}.npz'
    if out.exists():raise FileExistsError(out)
    d=data(n,'lift2' if n==31 and heave else 'lift1')
    d0=marked(n,initial)
    hulls=patches(n,k=76,stock=stock)
    assert hulls['rig']==d['scene']
    print('BEGIN',n,tag,stock,initial,flush=True)
    if heave and n==31:
        from sliding_arms import update
        pairs,penalty=update(hulls,'step4','stand2',stock)
    elif refit:
        assert n==32 and framing
        from support_angle import fitted
        pairs,penalty=fitted(hulls,d)
        shell=[x for x in ('mask','band','nose2','elastic','tape','face skin')]
        j=np.isin(hulls['groups'][pairs[:,1]],shell)
        penalty[j,0]=np.maximum(1.56,penalty[j,0]-refit)
    else:
        pairs,penalty=constraints(hulls)
    shapes=hulls['shapes']
    K=shapes.shape[2]
    idx=pairs[None]+np.arange(120)[:,None,None]*shapes.shape[1]
    names=hulls['groups'].tolist()
    for j,(l,r) in enumerate(pairs):
        if names[l] in labels() and names[r] in ('collar','chest','hem'):penalty[j,0]+=ease_coat
    M0=d0['transfer']
    pv=d['prop'][:,:3,3]*1000.
    old_arms=d['arms']
    j=d['joints']
    A=array(j[:,11:13]*1000.)
    E=array(j[:,13:15]*1000.)
    W=array(j[:,15:17]*1000.)
    P=array(pv)
    film=array(d['lens'])
    N=len(j)
    f=np.arange(1,121)
    A0=A
    if shrug or reach:
        assert n==32 and refit and stance
        # As the right shoulder lifts the other one follows the reaching
        # arm. Both rotations still have to connect their own bone ends.
        t=smooth(f,32.,113.)[:,None]
        dleft=np.array([4.6,-53.,-4.8])*reach*(.764+t*.236)
        if cap:
            # Lead with the left shoulder and extend progressively into
            # the reaction. This avoids locking out the elbow at recoil.
            dleft+=cap*(1.-t)*np.array([8.,-21.4,-25.7])
        dright=(np.array([23.5,29.4,47.7])+np.array([1.5,9.2,12.7])*t)*shrug
        A=A0+array(np.stack([dleft,dright],1))
    def camera(x):
        q=x@film[:,:,:3].transpose(1,2)+film[:,None,:,3]*1000.
        return q[:,:,:2]/q[:,:,3:]*array([202.5,-360.])+array([202.5,360.])
    gate=smooth(f,19.,29.) if n==31 else np.ones(N)
    hold=1.-smooth(f,48.,57.) if n==31 else np.zeros(N)
    # Keep the leading left hand above the near knee until it turns inward.
    if n==31:
        move=np.array([[1,117,-34,4],[9,45,-6,9],[17,8,8,0],[25,47,35,11],[32,71,44,37],
            [38,75,25,63],[45,46,-26,159],[49,21,-55,148],[53,-7,-45,111],[57,1,0,0],[120,0,0,0]])
        lift=PchipInterpolator(move[:,0],move[:,1:])(f)
        early=np.array([[1,0,0,0],[31,0,0,0],[41,0,0,0],[48,-14,-31,12],[53,-57,-81,1],[59,-43,-46,19],
                        [70,-11,-27,10],[77,-28,-12,-21],[88,-28,-3,-14],[120,-36,-9,-10]])
        clearance=PchipInterpolator(early[:,0],early[:,1:])(f)
    else:
        lift=np.zeros((120,3))
        clearance=np.tile([-33.,-17.,-11.],(120,1))
    ref_target=array(d['target'])
    prior=array(d0['uv'])
    old_d=array(1.e3*d0['prop'][:,:3,3]-pv)
    old_R=array(Rotation.from_matrix(M0[:,:3,:3]).as_rotvec())
    source_arm=array(d0['elbow'])*1000.-A0
    original_body=array(d0['body_after'])
    items=array(d['items'][:,:5])*1000.-P[:,None]
    target_w=array(((d['lk']*.6+.57)*np.sqrt(.039+.961*smooth(d['target'][:,:,0],-39.,9.)))*
                  np.array([2.229,1.016,.947,.912,.848]))*array((smooth(f,51.,64.) if n==31 else np.ones(N))[:,None])
    closeup=n==31 and heave
    if closeup:
        t=smooth(f,18.,30.)*(1.-smooth(f,50.,64.))
        # The end nearest the camera is legible through most of this pan.
        # The far side is hidden by her right glove.
        target_w=target_w+array(t[:,None]*(.42+d['lk'])*np.array([3.67,.219,.566,.883,.616])*heave)
        midprior=array(1.-.931*t)
        d0['visible'][19:55]=np.c_[np.ones(36,'?'),np.zeros(36,'?'),np.ones((36,3),'?')]
    body=array(d['pose'][:,13:17,:2])
    measured=array(np.prod(d['pose'][:,13:17,3:5],axis=-1)*np.array([1.6,.286,1.472,.273]))
    if performance:
        # The silhouette of the far elbow is obscured by the wrist at
        # the end of the move. Use only a soft bound for that elbow.
        if n==32:
            shift=np.array([[1,129,351],[17,130,355],[52,128,370],[89,116,388],[120,95,407]])
            if stance:
                shift=np.array([[1,132,353],[17,131,355],[52,132,375],[89,120,429],[120,115,469]])
            gate_right=np.ones(N)
        else:
            shift=np.array([[1,75,301],[60,46,337],[75,74,334],[84,101,327],[96,111,333],[120,132,350]])
            gate_right=smooth(f,59.,81.)
        right=array(PchipInterpolator(shift[:,0],shift[:,1:])(f))
        active_right=array(gate_right)
        support=array((1.+.652*smooth(f,67.,87.) if n==31 else np.full(N,2.861)))
    grip=array(d['wrist'][:,:,:3,3]*1e3)-P[:,None]
    x0=np.zeros((120,11))
    x0[:,3:6]=clearance/53.
    x0[:,8:]=lift/79.
    if n==31:
        x0[:,6]=np.interp(f,[1,32,40,47,52,64,72,88,120],[0.,0.,.291,.611,.145,.0,.413,0.,0.])
    if phase and closeup:
        warm=marked(n,f'arc{int(prime)}')['q'].copy()
        cut=(f>28)&(f<41)
        x0=warm
        # q stores the raw coefficients. Do not filter it twice.
        if prime<8:
            x0[cut]=PchipInterpolator(f[~cut],warm[~cut])(f[cut])
        guide=smooth(f,25.,33.)*(1.-smooth(f,34.,43.))
        x0[:,4]-=phase*guide
        x0[:,3]-=phase*.416*guide
        early_weight=array(smooth(f,17.,28.)*(1.-smooth(f,48.,61.)))
        if turn_elbow:
            rate=smooth(f,15.,31.)*(1.-smooth(f,34.,49.))
            if prime<8:x0[:,7]=x0[:,7]*(1.-rate)+rate*turn_elbow
            lean=array(smooth(f,23.,30.)*(1.-smooth(f,39.,47.)))
    if framing:
        # In the tight angle the rear sight is visible between her eyes
        # and her glove. Give the visible end priority over the one outside
        # the left edge of the frame. The hands stay rigid on their grips.
        assert n==32 and not phase
        x0=marked(32,'arc3')['q'].copy()
        last=array(smooth(f,18.,97.))
        boundary=array(smooth(f,39.,105.))
        near_hand=array(PchipInterpolator([1,6,10,21,50,73,90,108,120],
                [[136,285],[145,277],[136,278],[133,288],[134,298],[127,313],
                 [117,337],[107,359],[99,376]])(f))
        weight=array([.436,1.83,.851,.674,1.363])[None]+boundary[:,None]*array([-.411,2.11,.768,-.586,.389])
        if stance:
            target_rear=array(PchipInterpolator([1,7,30,65,90,120],
                    [[150,285],[152,276],[143,284],[138,297],[126,317],[116,339]])(f))
        if extend:
            # Seed a second elbow position out in front of the mask.
            # Kept constant over the shot to avoid jumping across branches.
            x0[:,4]-=extend*3.11
            x0[:,3]+=extend*1.669
            x0[:,5]-=extend*.242
            x0[:,1]+=extend*1.364
            x0[:,2]-=extend*.641
        if plane:
            x0[:,:8]=PchipInterpolator([1,12,27,66,91,116,120],np.array([
                [-.116,-.11,.32,.57,-2.41,.14,.36,.16],
                [-.091,-.18,.41,.593,-2.35,.08,.31,-.21],
                [-.06,-.1,.24,.63,-2.2,.01,.31,-.1],
                [.10,-.19,.29,.59,-2.15,.30,.31,-.01],
                [-.06,.08,.36,.54,-2.39,.54,.39,-.22],
                [.25,-.10,-.12,.87,-2.,.54,.36,-.06],
                [.25,-.10,-.14,.81,-2.,.53,.38,-.06]]))(f)
            x0[:,4]=(-416.-1e3*d0['prop'][:,1,3])/53.
        if sight:
            assert plane
            # The rear silhouette must stay below and to the left of
            # her right eye. The support point is the centre, not the corner.
            reaction=array(smooth(f,21.,97.))
            rear_x=ref_target[:,1,0]-(6.71+11.3*reaction)
            rear_y=ref_target[:,1,1]+(1.13+1.287*reaction)
        if iris:
            assert sight and refit
            from brace_contacts import extreme
            hull=np.load(D/'brace_shapes_32_drain2.npz')['tool']
            back=hull[:,1]>96.
            hull[back,1]=96.+stock*(hull[back,1]-96.)
            pts=hull[(hull[:,2]>42.)&(hull[:,1]>-201.)]
            tips0=np.unique(extreme(pts,774),axis=0)
            outline=array(tips0@d['prop'][:,:3,:3].transpose(0,2,1))
            zone=np.load(D/'eyelid_32_stand17.npz')['uv'][:,[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246]]
            # A diagonal supporting line separates her outer canthus from
            # the top corner as the camera tracks in. Measure at 1080px.
            window=array(((zone[:,:,0]-zone[:,:,1]).min(1)-iris)*.375)
            x0=marked(32,'arc19')['q'].copy()
    kernel=np.exp(-.5*np.square((f[None]-f[:,None])/2.25))
    kernel=array(.22*np.eye(N)+.78*kernel/kernel.sum(1,keepdims=True))
    msk=array(gate)[:,None]
    left=array(hold)[:,None]
    X=T.zeros((N,11),requires_grad=True)
    if 'q' in d0:
        raise ValueError('Use a raw first solve as the baseline')
    X.data[:]=array(x0)
    fixed=T.eye(3).expand(N,3,3)
    zero=T.zeros((N,3))
    lift_gate=array(1.-.453*(smooth(f,28,36)*(1.-smooth(f,54,71))) if n==31 else np.ones(N))
    slide=array(d0['wrist'][:,:,:3,3])*1000.
    def motion():
        z=kernel@X
        x=T.cat((z[:,:6]*msk,z[:,6:8],z[:,8:]*left),1)
        ang=old_R+x[:,:3]*.128
        delta=old_d+x[:,3:6]*53.
        twist=x[:,6:8]*.571
        roll=turn(ang[:,None],fixed).transpose(1,2)
        p0=P+delta
        p1=p0-xyz(roll,P)
        shift=x[:,8:]*79.
        wrist=grip@roll.transpose(1,2)+p0[:,None]
        wrist=wrist+T.stack([shift,zero],1)
        distance=length(wrist-A)
        joint=(distance**2+285.**2-255.**2)/(2.*distance)
        radius=T.sqrt(T.clamp(285.**2-joint**2,min=162.))
        axis=unit(wrist-A)
        mid=A+axis*joint[...,None]+hinge(axis,source_arm,twist)*radius[...,None]
        top=rotate_to(E-A0,mid-A)
        low=rotate_to(W-E,wrist-mid)
        tv=A-xyz(top,A0)
        lv=mid-xyz(low,E)
        M=T.stack([fixed,roll,top[:,0],top[:,1],low[:,0],low[:,1],roll,roll],1)
        h=T.stack([zero,p1,tv[:,0],tv[:,1],lv[:,0],lv[:,1],p1+shift,p1],1)
        mark=camera(items@roll.transpose(1,2)+p0[:,None])
        uv=camera(T.cat((mid,wrist),1))
        return x,M,h,wrist,mid,distance,mark,uv
    modes=np.asarray(hulls['mode'])
    a0=np.choose(modes,[0,1,2,3,6,7])
    a1=np.choose(modes,[0,1,4,5,6,7])
    alpha=hulls['alpha']
    def evaluate(M,h):
        x=shapes@M[:,a0].transpose(0,1,3,2)+h[:,a0,None]
        ids=np.where(a0!=a1)[0]
        y=shapes[:,ids]@M[:,a1[ids]].transpose(0,1,3,2)+h[:,a1[ids],None]
        x[:,ids]+=(y-x[:,ids])*alpha[:,ids,:,None]
        return x
    def active(eq,lane):
        r=eq[:,:,3]
        near=r<penalty[None,:,0]+lane
        ff,gg=np.where(near)
        i=pairs[gg].ravel()
        a=array(shapes[np.repeat(ff,2),i])
        w=array(alpha[np.repeat(ff,2),i])[:,:,None]
        u0=T.tensor(a0[i]+np.repeat(ff*8,2),dtype=T.long)
        ii=np.flatnonzero(a0[i]!=a1[i])
        u1=T.tensor(a1[i[ii]]+np.repeat(ff*8,2)[ii],dtype=T.long)
        ii=T.tensor(ii,dtype=T.long)
        direction=array(eq[ff,gg,:3])[:,None,:]
        signs=T.stack([direction,-direction],1).reshape(-1,1,3)
        loss=array(penalty[gg,1])
        distance=array(penalty[gg,0])
        def separation(M,h):
            R=M.reshape(-1,3,3)
            t=h.reshape(-1,3)
            x=T.bmm(a,R[u0].transpose(1,2))+t[u0,None]
            y=T.bmm(a[ii],R[u1].transpose(1,2))+t[u1,None]
            x=x.index_add(0,ii,(y-x[ii])*w[ii])
            d=(x*signs).sum(-1)
            gap=-d.amax(-1).reshape(-1,2).sum(-1)
            return gap,distance,loss
        return separation
    d1=np.load(D/'brace_shapes_31_drain2.npz')['tool']
    # The rear bolster is part of the common outline in both takes.
    d1[d1[:,1]>96.,1]=96.+stock*(d1[d1[:,1]>96.,1]-96.)
    tips=array(d1)
    old_m=array(d['prop'][:,:3,:3])
    ref_h=array(d['prop'][:,:3,3])*1000.
    if n==31:
        hit=slice(18,68)
        points=T.cat([tips[array(d1[:,1])< -354.],tips[(tips[:,2]<-52.)&(tips[:,1]>-292.)]],0)
    planes0=None
    timeline=[]
    for step in range(rounds+1):
        with T.no_grad():
            x,M,h,wrist,mid,distance,mark,uv=motion()
            v=evaluate(M.numpy(),h.numpy())
            gap=planes(v,idx,planes0,margin=46.,steps=164 if step>=rounds-1 else 74)
            planes0=gap[:,:,:3]
            lowest=gap[:,:,3].min(0)
            order=np.argsort(lowest)
            bad={names[pairs[j0,0]]+'-'+names[pairs[j0,1]]:[round(float(lowest[j0]),1),int(1+gap[:,j0,3].argmin())] for j0 in order[:9] if lowest[j0]<1.54}
            print('STEP',step,'sec',round(time.monotonic()-timer,2),'overlap',int((gap[:,:,3]<.0).sum()),bad,
                  'span',round(float(distance.max()),2),flush=True)
            timeline.append(float(gap[:,:,3].min()))
            if step==rounds:break
        damp=[1.,2.,6.,13.,23.,37.,49.,72.,98.,157.]
        gain=damp[min(step,len(damp)-1)]*limit
        guard=active(gap,[26.,21.,16.,13.,11.][min(step,4)])
        prev=x
        opt=T.optim.LBFGS([X],lr=1.,max_iter=steps,max_eval=steps*2,tolerance_grad=1e-6,
         tolerance_change=8.e-9,history_size=37,line_search_fn='strong_wolfe')
        def closure():
            opt.zero_grad()
            x,M,h,wrist,mid,distance,mark,uv=motion()
            L=square(x[:,:3])*17. +square(x[:,3:6])*21.+square(x[:,6:8])*11.9+square(x[:,8:])*9.43
            L+=square(x-prev)*(.196*gain+.92)
            L+=square(x[1:]-x[:-1])*134.+square(x[2:]+x[:-2]-2.*x[1:-1])*862.
            L+=square(tf.relu(distance-536.07))*14.+square(tf.relu(distance-538.24))*250.
            L+=square(tf.relu(60.-distance))*6.37
            L+=(soft(mark-ref_target,17.).sum(-1)*target_w).sum()*.826
            L+=((soft(mark-prior,18.).sum(-1)*array([1.572,.498,.446,.381,.437])).sum(-1)*(midprior if closeup else 1.)).sum()*.773
            L+=(soft(uv-body,23.).sum(-1)*measured).sum()*.312
            if framing:
                L+=framing*(soft(mark-ref_target,23.).sum(-1)*weight).sum()
                L+=framing*(soft(uv[:,2]-near_hand,19.).sum(-1)*(.291+last*.438)).sum()
                L+=framing*(soft(uv[:,0]-body[:,0],21.).sum(-1)*(.123+.411*last)).sum()
                # Keep the far wrist from sliding down below the cuff.
                L+=framing*(soft(uv[:,3,1]-(near_hand[:,1]+15.-22.*last),26.)*last).sum()*.317
            if plane:
                point=xyz(M[:,1],P)+h[:,1]
                power=point[1:]-point[:-1]
                L+=square(tf.relu(point[:,1]+400.))*plane
                L+=square(power)*.921+square(power[1:]-power[:-1])*14.
                L+=square(M[1:,1]-M[:-1,1])*1367.
            if sight:
                L+=sight*(square(tf.relu(mark[:,1,0]-rear_x))*.869+square(tf.relu(rear_y-mark[:,1,1]))*1.153)
                L+=sight*square(tf.relu(mark[:,1,0]-rear_x-2.91))*.671
                L+=sight*square(tf.relu(rear_y-mark[:,1,1]-4.03))*.542
            if iris:
                top=camera(outline@M[:,1].transpose(1,2)+point[:,None])
                edge=(top[:,:,0]-top[:,:,1]).amax(1)
                L+=square(tf.relu(edge-window))*(4.172+min(gain*2.108,511.))
            if stance:
                L+=stance*(soft(uv[:,1]-right,22.).sum(-1)*(.765+last*.925)).sum()
                L+=stance*(soft(uv[:,3]-target_rear,22.).sum(-1)*(.636+last*1.39)).sum()
            if performance:
                L+=performance*(soft(uv[:,1]-right,25.).sum(-1)*active_right).sum()*.331
                L+=performance*(soft(uv[:,0]-body[:,0],23.).sum(-1)*measured[:,0]*support).sum()*.691
                L+=performance*(soft(uv[:,2]-body[:,2],23.).sum(-1)*measured[:,2]*support).sum()*.303
            if closeup and phase:
                v=mark[:,0]-ref_target[:,0]
                L+=square(v*early_weight[:,None])*.939*fidelity
                L+=square((mark[1:,0]-mark[:-1,0])*early_weight[1:,None])*4.35
                L+=square((mark[2:,0]+mark[:-2,0]-2*mark[1:-1,0])*early_weight[1:-1,None])*14.
                if turn_elbow:
                    # Minimise acceleration through the near-occlusion.
                    a=(M[1:,1]-M[:-1,1])
                    b=(wrist[1:,1]-wrist[:-1,1])
                    path=xyz(M[:,1],P)+h[:,1]
                    dx=path[1:]-path[:-1]
                    L+=momentum*(square(a[1:]-a[:-1])*18671.+square(a)*451.6)
                    L+=momentum*(square(dx[1:]-dx[:-1])*12.27+square(dx)*.612)
                    L+=momentum*(square(b[1:]-b[:-1])*10.5+square(b)*.338)
                    if prime>=8:
                        dw=(wrist[1:,0]-wrist[:-1,0])
                        de=(mid[1:,0]-mid[:-1,0])
                        L+=momentum*(square(dw[1:]-dw[:-1])*7.45+square(dw)*.562)
                        L+=momentum*(square(de[1:]-de[:-1])*3.5+square(de)*.311)
                    L+=square(tf.relu(uv[:,1,0]-18.)*lean)*.354
                    L+=square((x[:,7]-turn_elbow)*lean)*14.5
            if closeup:
                L+=square(tf.relu(uv[:,3,0]-body[:,3,0]-24.)*(1.-midprior))*.187
            L+=square((uv-original_body)*lift_gate[:,None,None])*.064
            L+=square((mid[2:]+mid[:-2]-2.*mid[1:-1]))*1.83
            L+=square((wrist[2:]+wrist[:-2]-2.*wrist[1:-1]))*1.47
            L+=square((wrist-slide)*lift_gate[:,None,None])*.00419
            L+=square(mid-(A+source_arm))*.0024
            if n==31:
                R=M[hit,1];Z=h[hit,1,2]+xyz(R,ref_h[hit])[:,2]
                floor=(R@old_m[hit])[:,2,:]@points.T+Z[:,None]
                low=floor.amin(-1)
                L+=square(tf.relu(.96-low))*(gain*4.4+2.)
                L+=square(tf.relu(low[:33]-4.72))*.121
                L+=square(tf.relu(12.-mid[:,:,2]))*.671
            g,dst,wt=guard(M,h)
            L+=(tf.relu(dst-g)**2*wt).sum()*gain
            loss=L/120.
            loss.backward()
            return loss
        opt.step(closure)
    with T.no_grad():
        M=M.numpy();h=h.numpy()
        transfer=np.tile(np.eye(4),(120,8,1,1))
        transfer[:,:,:3,:3]=M;transfer[:,:,:3,3]=h*.001
        bones=transfer[:,[[2,4],[3,5]]]@old_arms
        prop=transfer[:,1]@d['prop'];hands=transfer[:,6:]@d['wrist']
        ab=norm(bones[:,:,0,:3,1]*.285+bones[:,:,0,:3,3]-mid.numpy()*.001)
        bc=norm(bones[:,:,1,:3,1]*.54+bones[:,:,1,:3,3]-hands[:,:,:3,3])
        err=norm(mark.numpy()-d['target'])
        print('LINK',n,'maximum deviation (mm)',ab.max()*1.e3,bc.max()*1.e3,flush=True)
        print('TRACK',n,np.percentile(err[d0['visible']],[50,90,100]).round(2),
            'end',np.percentile(err[:,0][d0['visible'][:,0]],[50,90,100]).round(2),flush=True)
        for i in [0,2]:
            ok=(measured[:,i].numpy()>1.)&((f>57) if n==31 else True)
            print('ARM',n,i,np.percentile(length(uv-body).numpy()[ok,i],[50,90,100]).round(3))
        print('PEAK movement',np.round(norm(np.diff(mid.numpy(),axis=0)).max(0),2),
              'accel',np.round(norm(np.diff(mid.numpy(),2,axis=0)).max(0),2),flush=True)
        record=dict(prop=prop,wrist=hands,bones=bones,elbow=mid.numpy()*.001,transfer=transfer[:,1],
              prior=d0['prior'],uv=mark.numpy(),target=d['target'],lk=d['lk'],body_prior=d0['body_prior'],
              body_after=uv.numpy(),prior_error=d0['prior_error'],error=err,visible=d0['visible'],scene=d['scene'],
              original=sha(MASTER),raw=d['pose'],q=X.detach().numpy(),best=gap,pairs=pairs,names=names,
              stock=stock,timeline=timeline,backend=T.__version__,performance=performance,ease_coat=ease_coat,heave=heave,phase=phase,turn_elbow=turn_elbow,momentum=momentum,prime=prime,fidelity=fidelity,framing=framing,refit=refit,stance=stance,extend=extend,shrug=shrug,reach=reach,plane=plane,cap=cap,sight=sight,iris=iris)
        np.savez_compressed(out,**record)
        print('SAVED',out.name,flush=True)
if __name__=='__main__':
    tag,n,*opt=sys.argv[1:]
    for shot in n.split(','):
        stage(int(shot),tag,*([opt[0],float(opt[1]),int(opt[2]),int(opt[3]),*map(float,opt[4:])] if opt else []))
