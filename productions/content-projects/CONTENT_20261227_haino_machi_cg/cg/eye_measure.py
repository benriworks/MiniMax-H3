"""Shot 29. An image of an eye pair is insufficient for full-face PnP.
Constrain lid contours and brow flow to a registered 3-D prior. All screen
coordinates are in the local 1080 x 1920 negative. No video in the shader.
"""
from reconstruction import *
from scipy.interpolate import PchipInterpolator

def interp(t,samples):
    f,value=zip(*samples)
    return PchipInterpolator(f,np.asarray(value),axis=0)(t)
def guides(n):
    x=np.arange(1,n+1)
    # From a 40 px grid on the contact sheet. The outer canthus points
    # slightly up; the folds at the inner corners are asymmetrical.
    lid=np.zeros((n,2,2,9,2),float)
    for j,side in enumerate((-1,1)):
        start=np.array([[78,938],[97,925],[124,906],[167,889],[217,876],[264,877],[310,898],[342,938],[362,979]])
        below=np.array([[78,938],[106,948],[135,966],[167,978],[217,987],[271,986],[315,976],[340,974],[362,979]])
        opened=np.array([[68,914],[98,887],[128,870],[168,856],[218,845],[273,852],[315,883],[344,930],[363,973]])
        openlow=np.array([[68,914],[96,929],[128,949],[170,962],[215,970],[269,972],[316,966],[343,964],[363,973]])
        closed=np.array([[64,978],[88,956],[119,940],[160,935],[213,931],[266,930],[306,942],[338,980],[350,1016]])
        clow=np.array([[64,978],[94,986],[124,996],[162,1010],[210,1022],[258,1018],[304,1010],[330,1009],[350,1016]])
        middle=(np.stack([start,below])*.58+np.stack([closed,clow])*.42)
        middle[:,:,1]-=16.4
        middle[0,:,1]+=5.2
        middle[1,:,1]-=1.9
        middle[0,(0,-1)]=middle[1,(0,-1)]
        a=np.stack([start,below]);b=np.stack([opened,openlow]);c=np.stack([closed,clow])
        guide=interp(x,[(1,a),(6,a+[0,-1]),(14,.17*a+.83*b),(19,b),(36,b+[-3,-4]),(50,.42*a+.58*b),
                   (63,.5*a+.5*middle),(81,middle),(95,middle+[-2,7]),(120,c)])
        if j:
            guide[:,:,:,0]=1080.-guide[:,:,:,0]-smooth(x[:,None,None],52.,116.)*17.4
            guide[:,:,:,1]-=np.array([3.,3.,1.4,1.,.3,.3,1.,1.7,2.])
        lid[:,j]=guide
    hi=np.array([[2,731],[70,706],[147,692],[257,711],[378,753]])
    lo=np.array([[2,778],[74,754],[147,761],[264,798],[390,826]])
    hi2=np.array([[0,790],[62,755],[150,753],[262,794],[390,859]])
    lo2=np.array([[0,842],[70,804],[149,821],[263,865],[397,916]])
    high=np.vstack([hi,lo]);low=np.vstack([hi2,lo2])
    brow=interp(x,[(1,high),(7,high),(17,high-[0,27]),(32,high-[0,30]),(48,high-[0,22]),
         (57,high+[0,1]),(68,.51*high+.49*low-[0,21]),(79,.19*high+.81*low-[0,38]),
         (91,low-[0,38]),(105,low-[0,24]),(120,low)])
    right=brow.copy();right[:,:,0]=1080-brow[:,:,0]-smooth(x[:,None],52,116)*18.34
    return lid,np.stack([brow,right],1)

def refine(img,guide,center,iris_radius,j):
    # Snap to the green-channel step in the eye-white. Points obscured by
    # the iris, corners or reflections keep the guide's temporal constraint.
    u=guide.copy()
    quality=np.zeros(u.shape[:2])
    Y=np.arange(-25,26)
    for k in range(2):
        for i,(x,y) in enumerate(u[k]):
            r=abs(x-center[0])
            if i in (0,8) or r<iris_radius+4:continue
            # A 12-column spatial average is stable in the presence of eyelashes.
            y0=int(round(y))
            x0=int(round(x))
            line=img[y0+Y,x0-5:x0+6,1].astype(float).mean(1)
            line=cv.GaussianBlur(line,(1,15),0,2.187).ravel()
            signed=np.gradient(line)*(1.-2*k)
            ref=float(np.percentile(line,84))
            score=signed-4.*(Y/14.8)**2
            idx=int(np.argmax(score))
            confidence=smooth(signed[idx],2.051,9.611)*smooth(ref,79,141)
            quality[k,i]=confidence
            u[k,i,1]+=np.clip(Y[idx],-12,12)*confidence*.81
    return u,quality
def track(prev,next_,a,b):
    q=np.float32(a).reshape(-1,1,2)
    ini=np.float32(b).reshape(-1,1,2)
    kw=dict(winSize=(43,39),maxLevel=3,criteria=(cv.TERM_CRITERIA_COUNT|cv.TERM_CRITERIA_EPS,27,.028))
    nxt,ok,err=cv.calcOpticalFlowPyrLK(prev,next_,q,ini.copy(),flags=cv.OPTFLOW_USE_INITIAL_FLOW,**kw)
    back,ok2,_=cv.calcOpticalFlowPyrLK(next_,prev,nxt,q.copy(),flags=cv.OPTFLOW_USE_INITIAL_FLOW,**kw)
    fb=norm(q-back).ravel()
    quality=(ok.ravel()*ok2.ravel())*smooth(fb,2.34,.17)*smooth(err.ravel(),18.,4.7)
    z=(nxt-ini).reshape(-1,2)
    g=np.minimum(1.,24./np.maximum(1.,norm(z)))
    return (ini.reshape(-1,2)+z*(quality*g*.941)[:,None]).reshape(a.shape),quality.reshape(a.shape[:-1])
def inspect_eye(img,xy,guide):
    x0,y0=xy
    begin=max(0,int(x0-128))
    end=min(1080,int(x0+128))
    part=img[792:1061,begin:end].astype('float32')
    g=part[:,:,1]
    yy,xx=np.indices(g.shape)
    x=xx+begin-x0;y=yy+792-y0
    loc=np.hypot(x,y)
    interior=(loc<49)&(np.abs(x)<34)
    window=interior&(y<0)&(g>125)&(part[:,:,0]>66)
    u=xx[window]+begin;v=yy[window]+792
    if len(v)>41:
        v0,v1=np.percentile(v,[7,93])
        strip=window&(yy+792>=v0)&(yy+792<=v1)
        yreflect=np.median(v)
        xreflect=np.median(u)
        brightness=np.percentile(g[strip],91)
        height=np.clip(v1-v0+2,4.3,17.2)
    else:xreflect,yreflect,brightness,height=x0+5,y0-35,122.,3.7
    # Arc samples at both sides of the dark limbus. High-contrast responses
    # are retained, eyelid shadows are rejected.
    theta=np.linspace(-.37,.49,17)[:,None]+np.array([[0.,np.pi]])
    phi=theta.reshape(-1,1)
    radius=np.arange(36,84)
    p=x0+np.cos(phi)*radius
    t=y0+np.sin(phi)*radius
    val=cv.remap(img[:,:,1],p.astype(np.float32),t.astype(np.float32),cv.INTER_LINEAR).astype(float)
    gradient=np.gradient(cv.GaussianBlur(val,(9,1),1.99),axis=1)
    response=gradient-.025*(radius-58.)**2
    k=np.argmax(response,axis=1)
    rate=smooth(response.max(1),1.93,10.55)*smooth(val.max(1),58,145)
    radius0=np.average(np.r_[radius[k],58.65],weights=np.r_[rate,8.87])
    white=np.percentile(g[(loc<108)&(loc>67)&(abs(y)<35)],90)
    return [radius0,white,xreflect,yreflect,brightness,height]


def run():
    fn=OUT/'wrap_29.npz'
    n=120
    p,T,lens,c=frames(29)
    raw=p['mesh'][:,:468].astype(float)
    prior=project(T,raw,lens,c)
    x=np.arange(1,n+1)
    lids,brows=guides(n)
    lid0=lids.copy()
    brow0=brows.copy()
    pts=np.loadtxt(ROOT/'qa'/'gaze'/'original.csv',delimiter=',')
    cent=sm(pts[:,[1,2,4,5]].reshape(n,2,2)*1080/405,.443)
    iris=np.zeros((n,2,5))
    iris[:,:,:2]=cent
    source=cv.VideoCapture(str(MASTER))
    source.set(cv.CAP_PROP_POS_FRAMES,limits(29)[0])
    ref=[];cf=[];bq=[];nose=[]
    prev=None
    for i in range(n):
        ok,img=source.read()
        assert ok
        now=cv.cvtColor(img,cv.COLOR_BGR2GRAY)
        if prev is None:
            q0=np.ones((2,10))
        else:
            b,q0=track(prev,now,brows[i-1],brow0[i])
            brows[i]=.91*b+.09*brow0[i]
            v,q=track(prev,now,lids[i-1],lid0[i])
            # Iris translation is independent of the tissue above it.
            weight=np.array([.65,.58,.357,.231,.189,.319,.489,.701,.726])
            lids[i]=lid0[i]*(1-weight[None,None,:,None])+v*weight[None,None,:,None]
        bq.append(q0)
        prev=now
        values=[];qualities=[]
        for j in (0,1):
            r=inspect_eye(img,cent[i,j],lids[i,j])
            u,q=refine(img,lids[i,j],cent[i,j],r[0],j)
            lids[i,j]=u
            values.append(r);qualities.append(q)
        ref.append(values);cf.append(qualities)
        # Strong blue-red step of the moulded nose piece.
        cut=img[999:1287,434:648].astype(float)
        sea=cv.GaussianBlur((cut[:,:,0]-cut[:,:,2]),(11,11),2.017)
        edge=np.gradient(sea,axis=0)
        peak=np.argmax(edge-.00072*(np.arange(len(cut))[:,None]-116)**2,axis=0)
        ok=(np.max(edge,axis=0)>1.531)
        tau=np.where(ok)[0]
        if len(tau)>40:
            xx=tau+434.;val=peak[tau]+999.
            u=np.polyfit(xx-540.,val,2)
            xx=np.clip(-u[1]/max(.001,2*u[0]),-43.,43.)
            nose.append([xx+540.,np.polyval(u,xx)])
        else:nose.append([540.,1080.])
    source.release()
    measured=sm(np.asarray(ref),1.02)
    brow=sm(brows,1.17)
    lid=sm(lids,.851)
    nose=sm(np.asarray(nose),1.79)
    iris[:,:,2]=np.clip(measured[:,:,0],51.6,63.77)
    iris[:,:,3]=smooth(pts[:,[3,6]],41,114)
    iris[:,:,4]=lid[:,:,1,4,1]-lid[:,:,0,4,1]
    # Calibrated controls are the only hard constraints. Preserve the original
    # head's depth and minimise the discrete bending energy in the eye socket.
    uv=prior.copy()
    known=np.zeros(468,bool)
    for j,(up,dn) in enumerate(EYES):
        known[up+dn+BROWS[j]]=True
        uv[:,up]=lid[:,j,0]
        uv[:,dn[1:-1]]=lid[:,j,1,1:-1]
        uv[:,BROWS[j]]=brow[:,j]
    ids=np.where(known)[0]
    z=apply(T,raw)[:,:,2]
    offset=apply(np.linalg.inv(T),rays(uv,z,lens,c))-raw
    amount=offset.copy()
    W=neighbours()
    for _ in range(21):
        amount=.972*diffuse(W,amount)
        amount[:,known]=offset[:,known]
    new=raw+amount
    corrected=project(T,new,lens,c)
    prescribed=uv.copy()
    uv=corrected.copy()
    dots=np.repeat(cent,5,axis=1)
    uv=np.concatenate([uv,dots],axis=1)
    assert np.max(abs(corrected[:,ids]-prescribed[:,ids]))<1e-4
    d0=norm(prior[:,ids]-uv[:,ids])
    conf=np.zeros((n,468))
    conf[:,ids]=1.
    data=dict(uv=uv,xyz=new,trans=np.linalg.inv(T)@T,view=T,film=T,old=raw,oldproj=prior,newproj=corrected,
         lens=lens,center=c,valid=np.ones(n,bool),knots=ids,conf=conf,iris=iris,base=p['basis'],tag=p['code'],sha=p['uid'],
         opencvd=cv.__version__,spectrum=measured,edge_coverage=cf,brow_fb=bq,nose=nose)
    print('FITTED CONTROL COUNT',len(ids),'old pixel errors',np.percentile(d0,[50,95]).round(2))
    print('iris diameter',np.percentile(iris[:,:,2]*2,[5,50,95]).round(2),'flow',np.mean(bq))
    for f in (1,9,18,26,44,80,96,120):
        print('SAMPLE',f,'XY,R,W,Gx,Gy,nu,h',np.round(cent[f-1,0]).astype(int),measured[f-1,0].round(1),'bridge',nose[f-1].round(1))
    assert not fn.exists(),fn
    np.savez_compressed(fn,**data)
if __name__=='__main__':run()
