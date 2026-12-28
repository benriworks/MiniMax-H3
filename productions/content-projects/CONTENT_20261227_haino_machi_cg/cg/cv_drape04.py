"""C04. Seat the hands on the thighs; cut the hanging sleeves to the forearms.

Everything is solved in 3D using the animated chest or wrist as reference.
The median visible outline is measured in camera space on the original film.
Keep the fast moving right glove and the edge of the falling hood intact.
"""
from reel import *
from waist04 import bias
from crease04 import elbow
import cv2 as cv
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d,maximum_filter,gaussian_filter,map_coordinates
from scipy.interpolate import PchipInterpolator
import sys
DATA=CACHE/'cast'
COUNT=202*48
F=np.arange(1,121)
def norm(p):return np.linalg.norm(p,axis=-1)
def tr(T,p):return p@T[:3,:3].T+T[:3,3]
def turn(t,a,b):
    h=np.clip((t-a)/(b-a),0.,1.)
    return h*h*(3-2*h)
def rectify(t):return .5*(t+np.hypot(t,.0015))
def lens(t,v):
    return v[...,:2]*t[2]/v[...,2:]+t[:2]
def read():
    db=dict(np.load(DATA/'bend04_grip14.npz'))
    g=np.load(DATA/'cloth_04_r48f.npz')
    assert sha(BUILD/'grip14'/'04.blend')==str(db['source'])
    assert np.max(abs(db['world']-g['body']))<.00001
    db['cam']=g['camera']@db['world']
    db['lens']=g['film']
    db['targets']=np.load(DATA/'hood_04_screen.npz')['pose']
    return db
def seat(t,pts,faces):
    """Depth of the actual frontmost triangle at each wrist sample.

    A small uniform grid keeps the triangle search bounded. Project the larger
    facets separately, interpolating depth with barycentric coordinates.
    """
    V=tr(np.linalg.inv(t),pts)
    triangle=V[faces]*1000.
    origin=np.array([134.,206.])
    tri=triangle+np.r_[origin,0.]
    L=tri[:,:,:2].min(1).astype(int)
    H=tri[:,:,:2].max(1).astype(int)
    size=H-L+1
    sel=(H.min(1)>3)&(L.max(1)<264)&(tri[:,:,2].max(1)>-145.)
    grid=np.full((268,268),-200.)
    for a,b in [(0,16),(16,32),(32,96),(96,267)]:
        mask=sel&(size.max(1)<=b)&(size.max(1)>a)
        if not mask.any():continue
        i,j=np.mgrid[0:b,0:b].reshape(2,-1)
        X,Y=L[mask].T
        x=X[:,None]+i;y=Y[:,None]+j
        A,B,C=tri[mask].transpose(1,2,0)
        u,v,w=(B-A)[:,:,None];p,q,r=(C-A)[:,:,None]
        den=u*q-p*v
        good=abs(den)>.00001
        den=np.where(good,den,1.)
        xx=x-A[0,:,None];yy=y-A[1,:,None]
        f=(q*xx-p*yy)/den
        g=(u*yy-v*xx)/den
        z=A[2,:,None]+f*w+g*r
        inside=good&(x>=0)&(x<268)&(y>=0)&(y<268)&(f>=0)&(g>=0)&(f+g<=1.)
        np.maximum.at(grid,(x[inside],y[inside]),z[inside])
    def gap(p):
        u=(p[:,:2]*1000.+origin).T
        return p[:,2]-.001*map_coordinates(grid,u,order=1,mode='constant',cval=-200.)
    return gap
def curve_hand(hand,groups,amount,side):
    for h,flex in enumerate((.174,.039,.096,.334,.067)):
        sel=groups==h
        f=hand[sel]
        t=turn(-f[:,1],.080 if h<4 else .054,.149 if h<4 else .105)*amount*flex
        y=f[:,1]+(.081 if h<4 else .054)
        z=f[:,2]+.006
        f[:,1]+=y*(np.cos(t)-1.)-z*np.sin(t)
        f[:,2]+=z*(np.cos(t)-1.)+y*np.sin(t)
        hand[sel]=f
    return hand
def contact(db,j,strength=.266):
    side=2*j-1
    W=db['wrist'][:,j]
    hands=db['hands'][:,j].copy()
    guide=db['targets'][:,16-j,:2]
    lens0=db['lens']
    f0,f1=((32.,40.) if not j else (46.,56.))
    m=turn(F,f1,f0)
    # Lean on the outer surface of the thigh, following the measured
    # separation between the wrist and elbow. Drive a single rigid wrist.
    X=np.stack([lens(t,tr(c,w[:3,3])) for t,c,w in zip(lens0,db['cam'],W)])
    lateral=gaussian_filter1d(side*(guide[:,0]-X[:,0]),2.,mode='nearest')
    angle=(strength+np.clip((lateral-6.)*.0024,-.03,.035))*side*m
    R=Rotation.from_rotvec(np.stack([.008*m,angle,-.064*side*m],1)).as_matrix()
    A=np.repeat(np.eye(4)[None],120,axis=0)
    A[:,:3,:3]=R
    A[:,:3,3]=R[:,:,2]*.126-np.array([0.,0.,.126])+np.array([0.,.006,0.])*m[:,None]
    lows=np.zeros(120);mount=np.zeros((120,6));G=db['groups'][j]
    for i in range(int(f1)):
        gap=seat(W[i],db['leg'][i,j],db['leg_faces_'+str(j)])
        hp=curve_hand(hands[i],G,m[i],side)
        dist=gap(tr(A[i],hp))
        for k in range(6):mount[i,k]=dist[G==k].min()
        lows[i]=.00184-dist.min()
    support=np.maximum(lows,gaussian_filter1d(lows,1.21,mode='nearest'))
    support=gaussian_filter1d(support,.662,mode='nearest')
    Wt=W@A
    # Blend into the source motion as the fingers leave the knee. Never
    # snap to a guessed depth while the hand rises through the frame.
    bias=np.minimum(np.maximum(support,lows),.032)
    bias=np.maximum(bias,-.0085*m)
    bias=np.where(m>0,bias,0.)
    Wt[:,:3,3]+=W[:,:3,2]*bias[:,None]
    print('HAND',j,'mm correction',np.round(bias[:int(f1):3]*1e3,2),
          'median gap by finger',np.round(np.median(mount[:int(f0)]+bias[:int(f0),None],axis=0)*1e3,2))
    return Wt,hands


def outline(db):
    """Measure the leftmost and rightmost contrast edges in the original.
    Follow a narrow band around the observed limb. Stop when it swings up.
    """
    if sha(MASTER)!=SOURCE_SHA:raise ValueError('Different master')
    cap=cv.VideoCapture(str(MASTER));cap.set(1,CUTS[4].start)
    out=np.zeros((56,2,720,2),np.float32)
    for f in range(56):
        ok,bgr=cap.read();assert ok
        plane=cv.resize(cv.cvtColor(bgr,cv.COLOR_BGR2GRAY),(405,720),interpolation=cv.INTER_AREA)
        im=cv.GaussianBlur(plane.astype(np.float32),(5,5),1.)
        grad=cv.Sobel(im,cv.CV_32F,1,0,ksize=3)/8.
        x=np.arange(405)[None];y=np.arange(720)
        for j,s in enumerate([-1,1]):
            if not j and f>=39:continue
            r=db['targets'][f,[12-j,14-j,16-j],:2]
            core=np.interp(y,r[:,1],r[:,0])
            aim=core+s*np.interp(y,r[:,1],[24,22,15])
            bias=np.exp(-.5*((x-aim[:,None])/13.4)**2)
            bias*=turn((x-core[:,None])*s,2,12)
            gradient=np.maximum(grad*s,0.)
            peak=gaussian_filter1d(gradient*bias,2.1,axis=0)
            idx=peak.argmax(1)
            local=np.exp(-.5*((x-idx[:,None])/1.7)**2)*gradient
            out[f,j,:,0]=(local*x).sum(1)/np.maximum(local.sum(1),1e-4)
            out[f,j,:,1]=peak[y,idx]*turn(y,r[0,1]+2,r[0,1]+35)*turn(y,r[2,1]+3,r[2,1]-8)
    cap.release()
    return out
def widths():
    return PchipInterpolator([0,20,34,42,63,76,93,106,128,141,153,160,166,177,185,193,201],
                  [.065,.061,.053,.052,.051,.050,.048,.047,.045,.042,.041,.040,.039,.036,.035,.035,.033])(np.arange(202))
def projected(db,f,v):
    return lens(db['lens'][f],tr(db['cam'][f],v))
def pathj(db,f,j,p,w,edge):
    s=j*2-1
    k=np.arange(202)
    c=p.mean(1)
    shift=w[:3,3]-db['wrist'][f,j,:3,3]
    a=turn(k,20.,182.)
    # Distributed strain between the humerus and the wrist. Guide 201
    # is inside the glove. Its position comes from the contact solve.
    C=c+shift*a[:,None]
    angle=np.clip(-(c[85,1]+.006)*12.,-.12,1.)
    dy=-.048+.014*angle
    C[:,1]+=PchipInterpolator([0,23,42,78,101,124,146,166,201],
          [0,-.021,-.034,dy,dy*.898,dy*.8,dy*.71,dy*.42,0])(k)
    C[:,2]+=PchipInterpolator([0,19,40,69,92,111,128,151,188,201],
          [0,0,.016,.021,.023,.009,.001,.002,0,0])(k)
    tuck=turn(f,55.,39.)*j+(1.-j)
    swing=turn(-c[75,1],.012,.108)
    bend=turn(k,18.,81.)*turn(k,162.,92.)
    C[:,1]-=bend*(.035-.020*swing)*tuck
    C[:,2]+=bend*(.018-.009*swing)*tuck
    C[:,1:]=gaussian_filter1d(C[:,1:],6.,axis=0,mode='nearest')
    C[:,1:]+=turn(k,147,201)[:,None]*((c[-1]+shift)-C[-1])[1:]
    C[:,0]=s*PchipInterpolator([0,15,34,70,94,120,162,201],
          [.12,.179,.184,.187,.188,.185,.178,s*(c[-1,0]+shift[0])])(k)
    uv=projected(db,f,C)
    ix=np.clip(np.rint(uv[:,1]).astype(int),0,719)
    X,confidence=edge[min(f,55),j,ix].T
    ratio=tr(db['cam'][f],C)[:,2]/db['lens'][f,2]
    observed=(X-uv[:,0])*ratio-s*widths()
    used=turn(confidence,3.6,13.)*turn(k,14.,42.)*turn(k,187.,151.)
    dx=gaussian_filter1d(np.clip(observed*s,-.031,.017)*used,14.)
    C[:,0]+=s*dx*.674
    C[:,0]+=turn(k,93,194)*turn(f,46,56)*shift[0]*.25
    late=turn(f,49,59)*j
    C[:,0]+=(c[:,0]-C[:,0])*turn(k,43.,112.)*late*.685
    C[:,0]+=turn(k,159.,201.)*((c[-1]+shift)-C[-1])[0]
    return C
def unit(v):return v/np.maximum(norm(v)[...,None],1e-6)
def tubular(p,C,s,f):
    """Lay rings perpendicular to the new centreline. Retain the sleeve
    grain direction and the raised rib at the cuff. Rings 0..12 are sewn.
    """
    a=np.arange(48)*np.pi/24.
    i=np.arange(202)
    base=p-p.mean(1,keepdims=True)
    U=2.*(base*np.cos(a)[None,:,None]).mean(1)
    V=2.*(base*np.sin(a)[None,:,None]).mean(1)
    tangent=unit(gaussian_filter1d(np.gradient(C,axis=0),8.,axis=0))
    U=unit(U-(U*tangent).sum(1,keepdims=True)*tangent)
    Y=np.cross(tangent,U)
    V=Y*np.where((Y*V).sum(1,keepdims=True)>0,1.,-1.)
    wave=a[None,:]-np.pi*.21
    u=i[:,None]+4.*np.cos(wave+1.4)+1.9*np.sin(3*wave-.4)
    drape=.00264*np.sin(.303*u+1.38*np.sin(2*wave)+.37*np.cos(u*.12))
    drape+=.00153*np.cos(.521*u-2.1*wave-.36*np.sin(u*.24))
    drape+=.00172*np.sin(.112*u+4.*wave+np.sin(u*.172+.07*f)*.31)
    drape-=.00293*np.exp(-((u-99)/4.1)**2)+.0036*np.exp(-((u-157)/3.2)**2)
    drape+=.00373*np.exp(-((u-153)/3.8)**2)-.00282*np.exp(-((u-175)/2.8)**2)
    drape*=turn(i[:,None],24,85)*turn(i[:,None],194,167)
    radius=widths()[:,None]+drape+.00038*np.sin(23*wave)*turn(i[:,None],161,179)
    depth=1.+.046*np.sin(i/51.-.6)
    v=np.cos(a)[None,:,None]*U[:,None,:]+np.sin(a)[None,:,None]*V[:,None,:]
    v[:,:,1]*=depth[:,None]
    result=C[:,None,:]+v*radius[...,None]
    # A narrow binding hugs the glove above the wrist. Keep the
    # voluminous forearm clear of the thigh.
    under=turn(i[:,None],132.,174.)*turn(i[:,None],205.,191.)
    into=np.maximum(0.,-v[:,:,2])
    result[:,:,2]+=.0096*under*into**1.35
    result[:,:,1]-=.0038*under*into
    result+=.00214*(np.sin(2.*wave)-np.sin(wave))[:,:,None]*tangent[:,None,:]
    return p+(result-p)*turn(i,24.,44.)[:,None,None]
def press(p,s,body,pocket):
    # Project only the inside bias of the sleeve away from the chest.
    # Work in cylindrical coordinates about the torso. Densify bins in the
    # vertical direction, keeping the front pocket in the clearance field.
    q=np.concatenate([body,pocket[::2]])
    X,Y,Z=q.T
    h=(s*X>.009)&(Z<.423)
    q=q[h]
    def axes(v):
        x,y,z=v.T
        return np.stack([z*1000.+77.,np.arctan2(y,s*x)*175.+332.],0)
    idx=np.rint(axes(q)).astype(int)
    grid=np.zeros((512,665),float)
    np.maximum.at(grid,tuple(idx),norm(q[:,:2]))
    grid=maximum_filter(grid,(21,15))
    grid=gaussian_filter(grid,(4.1,3.3))
    x=p.reshape(-1,3)
    limit=map_coordinates(grid,axes(x),order=1,mode='nearest')
    need=rectify(.00322+limit-norm(x[:,:2]))
    need=need.reshape(202,48)
    reach=gaussian_filter(need,(4.,2.1),mode=['nearest','wrap'])
    need=.43*need+.57*reach+rectify(.586*(need-reach))
    need=gaussian_filter(need,(2.03,1.1),mode=['nearest','wrap'])*turn(np.arange(202),23,35)[:,None]
    p[:,:,:2]+=unit(p[:,:,:2])*need[...,None]
    # Preserve a few millimetres of ease where the inside seam crosses
    # diagonally over the ribs as the wearer takes a breath.
    x,y,z=p.transpose(2,0,1)
    extra=turn(z,.225,.263)*turn(z,.334,.305)*turn(y,-.146,-.082)
    x+=s*.0074*extra*turn(s*x,.186,.155)*turn(y,.044,-.036)
    # Remove the occasional inward cusp where the pressure field is almost
    # tangential to the pocket. Keep the sleeve's outside profile.
    blend=turn(need,.00045,.009)
    for _ in range(2):
        relaxed=gaussian_filter(p,(2.3,1.47,0.),mode=['nearest','wrap','nearest'])
        p+=(relaxed-p)*blend[...,None]*.76
    return p
def measure(db,edge,n,p):
    old=[];new=[]
    q=db['coat'][:,:2*COUNT].reshape(120,2,202,48,3)
    for f in range(n):
        for j in [0,1]:
            if (j==0 and f>=36) or (j==1 and f>=49):continue
            sign=2*j-1
            for w,g in [(q[f,j],old),(p[f,j],new)]:
                uv=projected(db,f,w)
                pos=uv[39:162]
                k=np.argmax(pos[:,:,0]*sign,axis=1)
                x,y=pos[np.arange(len(k)),k].T
                u=np.clip(np.rint(y).astype(int),0,719)
                ref,mag=edge[f,j,u].T
                error=(x-ref)[mag>6.]
                g.extend(error)
    def report(e):
        return np.round(np.percentile(abs(np.array(e)),[25,50,75,95]),2).tolist()
    print('SILHOUETTE',len(old),len(new),report(old),report(new))
    return dict(scale=[405,720],early_frames=[36,49],sample_ring=[39,161],gradient_min=6,
                percentiles=[25,50,75,95],baseline=dict(n=len(old),px=report(old)),revised=dict(n=len(new),px=report(new)))
def saved(tag):
    p=DATA/('drape04_'+tag+'.npz')
    dst=QC/'tailor'/('silhouette-'+tag+'.json')
    db=read()
    with np.load(p) as jacket:
        assert jacket['source']==db['source']
        sides=jacket['coat'][:,:2*COUNT].reshape(120,2,202,48,3)
    result=measure(db,outline(db),49,sides)
    meta=dict(tag=tag,source=SOURCE_SHA,mesh=sha(p),**result)
    if dst.exists():assert meta==jget(dst)
    else:jput(dst,meta)
def main(out):
    db=read()
    edge=outline(db)
    base=DATA/('drape04_'+out+'.npz')
    if base.exists():raise FileExistsError(base)
    jacket=db['coat'].copy()
    sides=jacket[:,:2*COUNT].reshape(120,2,202,48,3)
    trunk=jacket[:,2*COUNT:]
    pocket=db['pocket']
    tilt=-db['cam'][:,1,1]
    lift=PchipInterpolator([0.,.17,.28,.36,.44,.50,.567,.603,.641,.7],
                          [.012,.015,.023,.044,.059,.072,.092,.105,.117,.122])(np.clip(tilt,0.,.7))
    bias(trunk,lift[:,None])
    wrists=[];hands=[]
    for j,s in enumerate([-1,1]):
        w,h=contact(db,j)
        if j==0:
            ix=np.flatnonzero(db['groups'][0]==4)
            t=turn(np.linspace(0.,1.,len(ix)//12),.056,.837).repeat(12)
            curl=turn(F,89.,115.)[:,None]*t[None,:]
            h[:,ix]+=curl[...,None]*np.array([-.0031,-.0159,.0023])
        wrists.append(w);hands.append(h)
        moment=turn(F,42.,37.) if not j else turn(F,60.,52.)
        x,y,z=trunk.transpose(2,0,1)
        # Ease the side seam under a compressed arm. The front label,
        # bindings and kangaroo pocket are held out of this weight field.
        fit=turn(s*x,.098,.158)*turn(z,.08,.196)*turn(z,.369,.304)*turn(y,-.085,-.018)
        x-=s*fit*(.012+.010*turn(z,.309,.207))*moment[:,None]
        for f in range(59):
            if moment[f]<=0:continue
            p=sides[f,j]
            C=pathj(db,f,j,p,w[f],edge)
            front=tubular(p,C,s,f)
            new=p+(front-p)*moment[f]
            sides[f,j]=press(new,s,trunk[f],bias(pocket.copy(),lift[f]))
    for f in range(120):
        elbow(sides[f,0],f+1)
        if f>=58:
            p=sides[f,1]
            z=np.arange(202)
            load=turn(f,57.,64.)
            clear=press(p.copy(),1,trunk[f],bias(pocket.copy(),lift[f]))
            p+=(clear-p)*load*turn(z,48.,86.)[:,None,None]
    measure(db,edge,49,sides)
    np.savez_compressed(base,source=db['source'],coat=jacket,lift=lift,
            hands=np.stack(hands,axis=1),wrist=np.stack(wrists,axis=1))
    print(base.name,flush=True)
if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[2]=='--measure':saved(sys.argv[1])
    elif len(sys.argv)==2:main(sys.argv[1])
    else:raise SystemExit('cv_drape04.py TAG [--measure]')
