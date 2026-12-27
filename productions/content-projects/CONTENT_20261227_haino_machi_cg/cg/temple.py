"""Brush the short hair over the helix, compress it underneath the harness."""
from cvplayer import *

def hairline(a):
    a.s.frame_set(1)
    root=a.skull
    for o in list(root.children_recursive):
        if o.hide_render or o.type!='MESH':continue
        if not o.name.startswith(('Groom foundation','Wind strands','Layered taper','Swept crown','Fringe •')):continue
        comp=np.array(root.matrix_world.inverted()@o.matrix_world)
        inv=np.linalg.inv(comp)
        coords=np.empty(len(o.data.vertices)*3,np.float32)
        o.data.vertices.foreach_get('co',coords)
        p=coords.reshape(-1,3)@comp[:3,:3].T+comp[:3,3]
        x,y,z=p.T
        front=a.n in (31,32)
        # The ear stretches from about -6 to 51 mm. The nape is swept
        # backwards. Cut a soft asymmetric notch at the temple.
        h=cyc(abs(x),.047,.074)
        q=y-.236*(z-.036)
        A=h*cyc(q,-.064,-.027)*cyc(q,.081 if front else .085,.021 if front else .037)
        J=A*cyc(z,.087,.037)
        lift=np.maximum(.0,.0593-z)*J
        x-=np.sign(x)*np.maximum(.0,abs(x)-.063)*J
        y+=.0083*J
        z+=.723*lift
        if front:
            # Separate a few clumps as they fall across the brow. The outer
            # line keeps the reference measurement in the centre of each lock.
            edge=cyc(y,-.043,-.091)*cyc(z,.139,.075)
            tip=edge*cyc(abs(x),.087,.057)
            angle=np.arctan2(x,.011-y)
            comb=.67*np.sin(angle*32.9+1.461)+.412*np.cos(angle*52.7-.45)
            x+=.00487*comb*tip
            z+=tip*(.00409*np.cos(angle*41.83-.97)+.0029+.00164*np.cos(angle*27.41+2.356))
            if o.name.startswith(('Layered taper','Wind strands','Groom foundation')):
                z+=tip*.00348
            y-=.00238*tip*np.cos(angle*31.02-.648)
        else:
            # Move the roots below the band. Retain a few short flyaways,
            # particularly over the nape where the lower strap disappears.
            a1=cyc(y,-.033,-.007)
            r=np.hypot(x/.104,(y-.006)/.125)
            band=np.exp(-((z-.078)/.0137)**2)
            q=np.minimum(1.,.972/np.maximum(r,.05))
            x*=1.-a1*band*(1.-q)
            y*=1.-a1*band*(1.-q)
        qc=p@inv[:3,:3].T+inv[:3,3]
        o.data.vertices.foreach_set('co',np.float32(qc.ravel()))
        o.data.update()
    for o in root.children:
        if o.name.startswith('Pinna • modelled'):
            o.scale.x*=1.041 if a.n!=33 else 1.112
            o.location.y+=.0021 if a.n!=33 else .0083
            o.location.z+=.00255
    # Individual wet hairs directly in front of each ear.
    mats=[mat('Damp sideburn '+c,c,.389,.018,grain=.131,scale=1189) for c in ('080d10','10191f','162328')]
    rng=np.random.default_rng(72587);n=183
    for side in (-1,1):
        def roll(k):return rng.normal(0.,k,(n,1))
        u=np.linspace(.0,1.,19)[None,:]
        yoff=roll(.00411);hi=roll(.00921);phase=roll(2.)
        z=.084-(.086+hi)*u
        x=side*(.094+roll(.00146)-.017*u+.00121*np.sin(u*7.21+phase)*u)
        y=-.046+yoff+.021*u-.00561*u*u+.00122*np.sin(u*5.61+phase)+.0077*u**3
        f=unitv(np.stack([x*0.+.28,y*0.+.711,z*.1+.052],2))
        h=np.stack([x,y,z],2)
        radius=rng.uniform(.000102,.00034,(n,1))*(1.-.986*u**1.4)
        dv=f*radius[:,:,None]
        points=np.stack([h-dv,h+dv],2)
        idx=np.arange(2*n*u.size).reshape(n,u.size,2)
        fs=np.stack([idx[:,:-1,0],idx[:,:-1,1],idx[:,1:,1],idx[:,1:,0]],2).reshape(-1,4)
        shade=rng.choice([0,1,2],size=n,p=[.42,.47,.11])
        mesh('Damp hairs • side',points.reshape(-1,3),fs,mats,root,smooth=True,mid=np.repeat(shade,u.size-1))
