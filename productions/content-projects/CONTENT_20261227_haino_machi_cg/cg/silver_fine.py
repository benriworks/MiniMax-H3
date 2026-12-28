"""Fine curly roots along the swept front and a few translucent locks."""
from cvplayer import *

def tousle(a,cloud,layers):
    # The streaks alternate with the actor's darker natural colour.
    # Width tapers over the last third of each subdivided guide.
    rng=np.random.default_rng(47915)
    total=0
    for mode,n,k in [(0,101,8),(1,48,5),(2,41,7)]:
        count=n*k;total+=count
        def jitter(lo,hi,sigma):
            return np.repeat(rng.uniform(lo,hi,(n,1)),k,axis=0)+rng.normal(0.,sigma,(count,1))
        theta=jitter(-1.26,1.25,.0267)
        if mode==1:theta*=.563
        left=np.where(theta<.017,-1.,1.)
        phase=jitter(0.,pi2,.27)
        u=np.linspace(0,1,25)[None,:]
        x0=.071*np.sin(theta)
        y0=-.0787*np.cos(theta)-.0042
        z0=.109-.045*np.sin(theta)**2+.0041*np.cos(theta*13+.918)
        if mode==0:
            # A narrow change of colour at the hair line. Coarse silver hairs
            # arc away in small groups, crossing the darker roots.
            amount=jitter(.021,.056,.0035)
            x=x0+(.0151*left-.0074)*u-.0137*np.sin(2.7*u+theta)*u
            y=y0+.025*u-.0167*np.sin(pi*u)
            z=z0+amount*u+.0161*np.sin(2.73*u)
            brightness=jitter(4.6,9.6,1.15)
            width=jitter(.000037,.000091,.0000063)
            amount=.0031
        elif mode==1:
            x0+=.014*theta
            x=x0-.0239*np.sin(3.76*u)+(.009+.0294*np.sin(theta*4))*u
            y=y0+.096*u-.0243*np.sin(3.7*u)
            z=z0+.017+jitter(.041,.074,.00273)*np.sin(3.063*u)+u*.0071
            brightness=jitter(6.17,10.73,.862)
            width=jitter(.000051,.000079,.00001)
            amount=.0038
        else:
            x=x0+(.036*left-.0047)*u-.0231*np.sin(3.31*u)*left
            y=y0-.0061+.035*u+.0125*(1.-np.cos(theta))*np.sin(4.*u)
            z=z0+.0421+.0098*np.sin(theta*5.)-.0251*u+.0257*np.sin(3.4*u)
            brightness=jitter(5.1,9.24,.768)
            width=jitter(.000041,.000106,.00001)
            amount=.0037
        wiggle=amount*(.632+.356*np.sin(pi*u))
        x+=wiggle*np.sin(13.1*u+phase)+jitter(-.006,.008,.00147)*u
        y+=wiggle*np.cos(15.9*u+phase)+jitter(-.005,.007,.00134)*u
        z+=wiggle*np.cos(12.67*u+.624*phase)+jitter(-.004,.004,.0019)*u
        if a.n==30:
            z+=.0058*np.sin(pi*u)*np.cos(theta*1.724)
            y+=.009*cyc(z,.149,.094)
        v=np.stack([x,y,z],axis=-1)
        d=unitv(np.gradient(v,axis=1))
        side=unitv(np.cross(d,[0.,1.,-.1]))
        span=side*(width*(.11+.89*cyc(u,1.,.496)))[:,:,None]
        vertices=np.stack([v-span,v+span],axis=2).reshape(-1,3)
        idx=np.arange(count*25).reshape(count,25)[:,:-1].ravel()*2
        faces=np.stack([idx,idx+1,idx+3,idx+2],axis=1)
        shade=np.clip(np.rint(brightness*(.32+.68*cyc(u,.0,.416))[:,:-1]),0,len(layers)-1).astype(int)
        mesh0=mesh(('Fine sideburns','Wisp of silver','Top edge of the rolled curls')[mode],vertices.tolist(),faces.tolist(),layers,cloud,mid=shade.ravel(),smooth=True)
        mesh0.visible_shadow=False
        mesh0['strands']=count
        mesh0.shape_key_add(name='Loose')
        bend=mesh0.shape_key_add(name='Air over temples')
        du=np.zeros_like(v)
        du[:,:,0]=.0029*u**1.21*np.sin(4.4*u+.57*phase)
        du[:,:,2]=.00168*u**1.14*np.sin(3.3*theta+.517*u)
        bend.data.foreach_set('co',np.float32(vertices+np.repeat(du.reshape(-1,3),2,axis=0)).ravel())
        for f in range(1,a.N+1,3):
            bend.value=.44+.291*sin(.096*f+.37)+.106*sin(.207*f-.821)
            key(bend,f,'value')
    return total
