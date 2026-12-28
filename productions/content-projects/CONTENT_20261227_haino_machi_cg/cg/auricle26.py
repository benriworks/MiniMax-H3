"""C26. Marginal helix, triangular fossa, crura, tragus and soft lobule."""
import numpy as np
from look_back import put_shape
from cvplayer import cyc

def contour(guide,n):
    # Continuous tangent at the top of the helix. Start at the crown, follow
    # the posterior rim down and return along the attachment of the ear.
    knots=np.asarray(guide,dtype=float)
    u=np.arange(n)*len(knots)/n
    k=np.floor(u).astype(int)
    t=(u-k)[:,None]
    a,b,c,d=(knots[(k+i)%len(knots)] for i in (-1,0,1,2))
    return b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*b-3*c+d-a)))

def shape_ear(obj,side):
    guide=[(4.,28.),(11.,27.),(16.,22.),(17.2,15.),(16.5,5.),(13.7,-4.),
       (9.,-13.),(3.,-22.),(-3.,-26.),(-10.,-25.),(-13.,-21.),(-13.,-13.),
       (-14.,-7.),(-15.,1.),(-14.,12.),(-11.,20.),(-4.,26.)]
    n,rows=96,54
    assert len(obj.data.vertices)==n*(rows+3)
    r=np.linspace(.001,1.,rows)[:,None]
    yz=contour(guide,n)
    y=-2.+r*(yz[None,:,0]+2.)
    z=-4.+r*(yz[None,:,1]+4.)
    def spot(a,b,i,j):
        return np.exp(-((y-a)/i)**2-((z-b)/j)**2)
    def ridge(points,w):
        g=np.full_like(y,1000.)
        for (u,v),(a,b) in zip(points,points[1:]):
            p=y-u;q=z-v
            t=np.clip((p*(a-u)+q*(b-v))/((a-u)**2+(b-v)**2),0.,1.)
            g=np.minimum(g,(p-t*(a-u))**2+(q-t*(b-v))**2)
        return np.exp(-g/(w*w))
    helix=np.exp(-((r-.842)/.139)**2)*cyc(z,-19.,-1.)
    scapha=np.exp(-((r-.661)/.132)**2)*cyc(z,-11.,8.)*cyc(y,-11.,3.)
    crus=ridge([(-11.,8.),(-8.,6.),(-3.,5.),(.3,3.4)],2.17)
    anti=ridge([(-1.,-12.),(3.,-8.),(6.,-3.),(7.,4.),(5.,10.),(3.,14.),(-1.,17.)],2.91)
    lower=ridge([(-6.,10.),(-3.,11.),(1.,11.),(4.,9.)],1.89)
    fossa=spot(-3.,15.,4.3,3.13)
    bowl=spot(-2.6,-2.2,7.9,7.1)
    notch=spot(-6.,-10.4,3.62,2.19)
    canal=spot(-6.,-3.1,3.91,2.83)
    return_arm=spot(-1.8,7.8,4.06,3.31)
    tragus=spot(-10.5,-5.,3.1,4.2)
    antitragus=spot(-.3,-12.,4.,3.19)
    lobe=spot(-4.,-19.6,8.2,8.2)
    base=90.6+.279*y+.074*z
    x=base+4.2*helix-1.9*scapha+2.94*crus+3.07*anti+2.27*lower-2.2*fossa
    x+=-3.2*bowl-1.61*notch-1.32*canal-1.28*return_arm+4.71*tragus+1.89*antitragus+3.65*lobe
    x-=4.37*cyc(r,.915,1.)
    y+=3.44+.39*helix-.68*crus+.98*tragus
    z+=32.17-.91*scapha+.79*crus+.78*lobe
    color=.536+.399*helix-.16*scapha+.2*crus+.311*anti+.216*lower-.153*fossa
    color+=-.31*bowl-.28*notch-.27*canal-.136*return_arm+.102*tragus+.089*antitragus+.476*lobe
    color=np.clip(color*(.928-.369*cyc(z,28.,53.)),.012,1.17)
    xyz=np.stack((x*side,y,z),-1)
    # Close the back well inside the side plane of the skull.
    rim=xyz[-1]
    centre=np.array([73.*side,.7,30.5])
    outside=np.stack([(1.-u)*rim+u*centre for u in (.318,.672,.998)])
    points=np.concatenate((xyz,outside),axis=0)*.001
    put_shape(obj.data.vertices,points.reshape(-1,3))
    tone=np.concatenate((color,np.full((3,n),.41)))
    obj.data.attributes['Concha falloff'].data.foreach_set('value',np.float32(tone).ravel())
    obj.data.update()
