"""A clumped bob in two wind regimes. Build narrow tubes, animated in head space."""
from cvplayer import *

def loose(a):
    dive=a.n==12
    parent=a.head if dive else a.skull
    rng=np.random.default_rng(10374)
    colors=[]
    for j,tone in enumerate(('0b1016','11161c','16181b','050a0e','1c2329')):
        m=mat('Kohl • wisp '+str(j),tone,.473,.041,grain=.162,scale=611,bump=.000081)
        bs=next(b for b in m.node_tree.nodes if b.type=='BSDF_PRINCIPLED')
        socket(bs,'Specular IOR Level',.167)
        socket(bs,'Sheen Weight',.045)
        colors.append(m)
    # Root positions follow the meridians over the crown. The wind accelerates
    # the unrestrained ends; the visible roots stay under the main clumps.
    for tier,clumps,fibres in [(0,49,4),(1,94,9),(2,96,14)]:
        def g(sig):return rng.normal(.0,sig,(clumps,1,1))
        def h(sig):return rng.normal(.0,sig,(clumps,fibres,1))
        theta=np.linspace(-1.839,1.81,clumps)[:,None,None]+g(.062)
        phi=theta+h(.021)
        phase=g(5.31)
        k=np.linspace(0.,1.,21)[None,None,:]
        rise=k**1.58
        r0=rng.uniform(.012,.055,(clumps,1,1))
        layer=np.clip(rng.normal(.574,.39,(clumps,1,1)),.0,1.)
        gust=(.371+.629*cyc(abs(theta),1.88,.52))
        protrude=(g(.015)+h(.0057))*rise
        t=np.minimum(k*(.792+.534*layer),1.)
        radius=r0*(1.-t)+.091*t+.011*np.sin(pi*t)+.0021*np.sin(8.21*t+phase)*t
        rad=radius+g(.0023)+h(.00131)
        az=phi+.391*np.sin(theta*3.31+1.7)*k+.069*np.sin(7.68*k+phase)*k+.089*k*k*h(.51)
        x=rad*np.sin(az)
        y=.012+1.107*rad*np.cos(az)
        z=.144-.043*layer+.011*np.sin(pi*k)-.022*k+.0056*np.sin(5.1*az+1.9)*rise
        z+=.00284*np.sin(k*11.+phase)+h(.00153)
        if dive:
            # Different clumps leave the crown at different heights. Fan the
            # tips towards the risers, across both sides of the occiput.
            z+=(-.014-.062*layer)*k**1.4
            y+=(.019+.062*layer)*rise*gust
        else:
            z+=(-.036-.068*layer)*k**1.4
            y+=.0085*rise*gust
        x+=.0034*np.sin(8.1*k+phase)*rise
        y+=protrude
        z+=.704*protrude
        v=np.stack([x,y,z],axis=-1)
        n=5 if tier==0 else 3
        angle=np.arange(n)*pi2/n
        tangent=unitv(np.gradient(v,axis=2))
        width=unitv(np.cross(tangent,np.array([.173,.671,.429])))
        depth=np.cross(tangent,width)
        amplitude=(.972+h(.14))*[.00223,.000732,.000246][tier]*(1.-k**1.591)**.832+.000016
        shell=np.cos(angle)[None,None,None,:,None]*width[:,:,:,None,:]+.573*np.sin(angle)[None,None,None,:,None]*depth[:,:,:,None,:]
        tube=v[:,:,:,None,:]+amplitude[:,:,:,None,None]*shell
        poly=np.array(grid(n,k.size,True))
        faces=(poly[None]+np.arange(clumps*fibres)[:,None,None]*(n*k.size)).reshape(-1,4)
        palette=np.repeat(rng.choice(5,clumps*fibres,p=(.274,.275,.136,.286,.029)),len(poly))
        ob=mesh('Breeze • loose fibres '+str(tier),tube.reshape(-1,3),faces,colors,parent,smooth=True,mid=palette)
        ob.shape_key_add(name='Close to the scalp')
        # The three responses peak at different times, even within one lock.
        for m,name in enumerate(['Wind pressure','Tip vibration','Turn']):
            delta=np.zeros_like(v)
            if m==0:
                delta[:,:,:,1]=rise*gust*(.052+g(.019)+h(.0057))
                delta[:,:,:,2]=rise*gust*((.133 if dive else .048)+g(.024)+h(.0067))
                delta[:,:,:,0]=rise*(.017*np.sin(theta*2.39)+g(.0061))
            if m==1:
                delta[:,:,:,0]=k**2*np.cos(phase+2.7*k)*.019
                delta[:,:,:,1]=rise*np.cos(phase+1.7*k)*.021
                delta[:,:,:,2]=rise*np.sin(phase+6.1*k)*.024
            if m==2:
                delta[:,:,:,0]=rise*(.025+.0091*np.cos(phase+1.11*k))
                delta[:,:,:,2]=rise*.031*np.cos(theta-1.71*k)
            channel=ob.shape_key_add(name=name,from_mix=False)
            channel.data.foreach_set('co',np.asarray(tube+delta[:,:,:,None,:],dtype='f').ravel())
            channel.slider_min=-1.
            for f in a.age:
                if m==0:
                    if dive:
                        value=(.673+.169*sin(.169*f-1.164)+.127*sin(.234*f-1.071))*(1.-.618*ease(f,46.,72.))
                    else:
                        value=.231+.386*ease(f,4.,18.)-.377*ease(f,39.,59.)+.396*ease(f,76.,104.)+.07*sin(.217*f+.614)
                elif m==1:value=.598*sin(.357*f+.79)+.244*cos(.516*f-.33)
                else:value=.523*sin(.138*f)+.413*cos(.308*f+.61)
                channel.value=value
                key(channel,int(f),'value')
