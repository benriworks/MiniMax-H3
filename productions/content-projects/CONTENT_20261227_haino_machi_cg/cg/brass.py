"""Rolled mask hardware and its woven straps. Millimetres in the cutting pattern."""
from cvplayer import *

def keeper(m,points,side,pivot=None,tilt=14.37):
    centre=V((-.06239,-.02311,-.01168) if side<0 else (.03821,-.02231,-.01164))
    if pivot is not None:centre=V(pivot)
    # u runs away from the ear, v rises towards the orbits. The buckle
    # twists around the cheek, so even its back must have a turned return.
    u=V((-side*.682,-.731,.0)).normalized()
    v=V((0.,0.,1.))
    n=-side*u.cross(v)
    w=R(tilt)
    u,v=u*cos(w)-v*sin(w),v*cos(w)+u*sin(w)
    dark=mat('Latch • dark nickel','183439',.386,.269,.055,grain=.221,scale=921,bump=.000061)
    seat=mat('Latch • dark seat','0d1d24',.643,.115,.074)
    bright=mat('Latch • shaved edge','889ea3',.309,.692,.267,grain=.133,scale=864,bump=.000046)
    graphite=mat('Latch • graphite edge','526971',.377,.536,.193,grain=.151,scale=1146,bump=.000061)
    if side<0:points[4]=np.array(centre)
    def pt(x,z,d):
        return centre+.001*(u*x+v*z+n*(d-.0091*z*z-.0034*x*x))
    outline=np.array([[-1.,14.65],[-6.71,13.04],[-9.27,10.31],[-9.5,7.91],[-9.,3.41],
        [-8.86,-4.76],[-9.26,-8.18],[-7.7,-11.06],[-5.81,-12.84],[-1.4,-14.47],
        [3.16,-14.6],[7.88,-12.62],[10.34,-9.3],[10.49,-6.82],[8.04,-5.93],
        [7.44,-4.98],[7.12,-1.41],[7.71,4.65],[8.59,5.97],[10.66,6.33],[10.96,7.81],
        [9.34,10.66],[5.41,13.64],[2.21,14.39]])
    hole=np.array([[-2.83,9.29],[-4.51,8.97],[-5.92,8.],[ -6.13,7.27],[-6.13,3.13],
        [-6.13,-4.76],[-6.19,-6.97],[-5.83,-8.],[-4.46,-8.91],[-3.43,-9.18],
        [-2.58,-9.19],[-1.52,-9.06],[-.59,-8.54],[-.07,-8.01],[.14,-7.14],
        [.19,-6.28],[.06,-1.43],[.12,5.73],[.18,6.67],[.12,7.43],
        [-.34,8.45],[-1.01,8.92],[-1.73,9.15],[-2.16,9.27]])
    def smoothloop(q):
        return curve(np.concatenate([q[-1:],q,q[:2]])[None],(len(q)+2)*5+1)[0,5:-6]
    outside=smoothloop(outline)
    inner=smoothloop(hole)
    width=len(outside)
    def local(row,d):return [pt(x,z,d) for x,z in row]
    verts=[]
    for a,b in [(1.,-2.),(1.,-.41),(.916,-.03),(.831,.08),(.173,.15),(.064,.07),(.0,-.27),(.0,-2.)]:
        verts.extend(local(outside*a+inner*(1.-a),b))
    fs=grid(width,8,True)
    fs.extend((7*width+i,7*width+(i+1)%width,(i+1)%width,i) for i in range(width))
    ob=mesh('Slotted clasp • return',verts,fs if side<0 else [tuple(reversed(q)) for q in fs],
            [dark,graphite,seat],m,smooth=True,mid=np.repeat([0,1,0,0,0,1,2,2],width))
    subdiv(ob,1)
    line('Latch • highlight',local(outside,.0),.000311,graphite,m,bz=False,loop=True)
    line('Latch • inlay',local(inner,-.241),.000152,graphite,m,bz=False,loop=True)
    path0=local(outside[-24:],.177)+local(outside[:22],.177)
    line('High edge',path0,.000611,bright,m,bz=False)
    # A lug behind the plate sinks into the cheek of the mould.
    sleeve=[pt(x,z,d) for d in (-1.21,-13.11) for x,z in
           ((-.62,-11.2),(7.81,-8.11),(14.8,-6.11),(15.2,5.21),(6.7,7.9),(-.71,11.14))]
    peg=mesh('Buckle socket',sleeve,walls(2,6),dark,m)
    bevel(peg,.00187,4)
    # Shallow seat seen through the punched slit.
    ob=mesh('Behind the slot',local(inner,-2.147),[tuple(range(width))],seat,m)
    thick(ob,.000671)
    return pt

def braid(m,points,side,pt,upper):
    start=pt(-5.13,4.21 if upper else -7.02,.348)
    hook=pt(-3.71,5.02 if upper else -7.11,1.89)
    pivot=pt(-6.14,5.31 if upper else -6.91,2.34)
    if side<0:
        stations=[(-71.22,-15.29,3.37),(-75.76,-6.26,10.97),(-78.21,6.11,18.66),
                  (-84.46,19.7,27.7),(-90.65,35.86,37.64),(-95.34,53.,48.7),
                  (-92.3,72.17,62.47),(-90.2,97.,76.22),(-78.,126.,85.),
                  (-59.,148.,83.),(-34.,165.,78.),(0.,172.,77.)] if upper else [
                  (-70.28,-14.21,-21.64),(-70.31,-5.13,-26.21),(-70.9,7.4,-32.37),
                  (-70.6,24.51,-36.84),(-66.51,42.22,-42.61),(-60.19,58.73,-47.41),
                  (-52.21,79.55,-48.41),(-51.3,99.77,-40.61),(-49.42,123.,-30.3),
                  (-33.,137.,-26.90),(0.,149.,-24.)]
    else:
        stations=[(47.11,-12.2,-3.6),(53.21,-3.61,-.41),(60.89,8.87,4.3),
            (66.14,17.6,8.1),(72.,31.81,16.1),(75.,47.1,25.6),(77.2,66.75,42.8),(76.,84.13,64.4),
            (78.,104.,83.),(70.,140.,86.),(36.,165.,80.),(0.,172.,77.)] if upper else [
            (37.61,-15.37,-18.91),(41.6,-3.5,-22.1),(46.88,9.31,-24.73),
            (53.87,23.1,-26.7),(64.71,47.,-29.41),(68.,68.,-30.16),(66.,88.,-32.32),
            (64.9,105.,-31.32),(48.,124.,-29.),(28.,141.,-26.),(0.,149.,-24.)]
    ink=mat('Pigmented elastic','142027',.683,.063,.091,grain=.426,scale=1871,bump=.000209)
    selvage=mat('Double warp','24373c',.571,.163,.093,grain=.436,scale=1631,bump=.000153)
    underside=mat('Rubber core','07131b',.821)
    press=mat('Nickel sleeve • pressed','8b9ea2',.297,.587,.354,grain=.327,scale=713,bump=.000039)
    master=np.concatenate([np.array([start,hook,pivot]),np.array(stations)*.001],axis=0)
    n=(len(master)-1)*10+1
    centre=curve(master[None],n)[0]
    if side<0:points[6 if upper else 5]=centre[30]
    tangent=unitv(np.gradient(centre,axis=0))
    nx=side*np.ones(n)
    ny=-.47*cyc(centre[:,1],.031,-.023)+.79*cyc(centre[:,1],.081,.164)
    nx*=1.-cyc(centre[:,1],.117,.159)
    axis=unitv(np.cross(np.stack([nx,ny,np.zeros(n)],1),tangent))*side
    outside=unitv(np.cross(tangent,axis))*side
    w=(.00519 if upper else .00563)+.000461*cyc(np.arange(n),21.,43.)
    def band(t,r=0.):
        return centre+axis*(t*w)[:,None]+outside*(.00057*(1.-t*t)+r)
    N=33
    coords=np.stack([band(t,.000141*cos(t*pi*14)) for t in np.linspace(-1,1,N)],1)
    textile=mesh('Diagonal braid' if upper else 'Neck band',coords.reshape(-1,3),
                 grid(N,n),ink,m,smooth=True)
    subdiv(textile,1)
    under=mesh('Underside • elastic',(coords[:,::4]-outside[:,None]*.000717).reshape(-1,3),
               grid(9,n),underside,m,smooth=True)
    thick(under,.00128)
    for j,t in enumerate(np.linspace(-.96,.96,16)):
        path0=band(t,.000119)
        line('Silk • warp thread',path0,.000211 if j in (0,15) else .000128,selvage,m,bz=False)
    # Crimp facing, ridged along the short axis. Its highlights are textured
    # on real rolled threads rather than painted across the cheek.
    b=Batch('Triple crimp • bound strap',m)
    for j in (28,30,32):
        i=centre[j]+outside[j]*.001064
        width=axis[j]*w[j]*1.054
        b.pipe(i-width,i+width,.000511 if j==30 else .000374,press,9)
    for t in np.linspace(-.91,.92,11):
        path0=band(t,.00061)
        for j in range(27,33):
            b.pipe(path0[j],path0[j+1],.000321,selvage,6)
    b.done(smooth=True)
    if upper:
        line('Fold • burnished edge',band(.973,.000396)[11:35],.00025,press,m,bz=False)

def web(m,points):
    for side in (-1,1):
        pt=keeper(m,points,side)
        for upper in (False,True):braid(m,points,side,pt,upper)
