"""Motion into depth for the leap. Calibrate the roof corner and visible street."""
from plunge_solve import *
def view(x,heading):
    return Rz(heading-x[3])@Rx(x[4])@Ry(x[5])
def heading():
    return curve([(1,-20.),(13,-20.),(27,-22.),(38,-26.),(49,-36.),(64,-61.),(75,-76.),(91,-80.),(120,-79.)])[:,0]
def track(X):
    # Reparameterisation of a short time in flight. The drop accelerates
    # relative to the camera; the second part is compressed by perspective.
    h=heading()
    t=curve([(1,0.),(7,.0),(14,.074),(25,.207),(37,.355),(49,.49),(65,.716),(81,.954),
             (99,1.216),(120,1.492)])[:,0]
    return np.stack([-t*1.711,-.66-t*2.567,.581+.537*t-4.905*t*t,h],axis=-1)
def fly(x,a):
    M=view(x,a[3])
    p=x[2]*ray(*x[:2]);c=a[:3]-M@p
    return c,M
def projection(x,a,pts):
    c,M=fly(x,a)
    return screen((np.array(pts)-c)@M)
def edges(X,W,corner=2.94):
    for f in (1,15,22,29,32,36,39,43,47,51,55,62,68,76,84,94,107,120):
        x,a=X[f-1],W[f-1]
        c,M=fly(x,a)
        pg=projection(x,a,[(corner,0,0),(corner,0,-.37),(corner-.161,.31,-.406)])
        line=projection(x,a,[(corner,0,-z) for z in np.arange(.7,47.4,.08)])
        flat=line[abs(line[:,1]-315).argmin()]
        g=projection(x,a,[(v,0,-29.1) for v in np.arange(-36,28,.05)])
        k=g[abs(g[:,1]-244).argmin()]
        print(f,'camera',np.round(c,2),'cap',pg[0].round().astype(int),'wall315',round(flat[0]),'floor244',round(k[0]))
if __name__=='__main__':
    q=np.load(D/'plane11.npy')
    edges(q,track(q))


def below():
    path=D/'blocks11.npy'
    if path.is_file():return np.load(path)
    cap=cv.VideoCapture(str(MASTER))
    cap.set(cv.CAP_PROP_POS_FRAMES,limits(11)[0]+44);g=[]
    for f in range(45,121):
        ok,v=cap.read();assert ok
        g.append(cv.cvtColor(cv.resize(v,(810,1440),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY))
    cap.release()
    a=np.array([[117,74],[248,509],[260,90],[320,246],[192,114],[244,275],
        [292,456],[243,319],[276,428],[350,639],[226,354],[92,346],[106,380],[125,619],
        [207,411],[90,191],[138,689],[146,422],[122,308],[232,375]],dtype='f')*2
    data=[a];last=g[-1]
    for j,im in enumerate(g[-2::-1]):
        p,ok,err=cv.calcOpticalFlowPyrLK(last,im,a,None,winSize=(25,25),maxLevel=3,
                                        criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,35,.005))
        data.append(p);a=p;last=im
    d=np.array(data[::-1])*.5
    np.save(path,d)
    return d
def grid(data):
    for f in [60,68,72,76,80,86,91,96,101,106,110,115,120]:
        print(f, np.rint(data[f-45,[0,1,2,3,7,8,10,11]]*.66667).astype(int).ravel())


# The upper lip of the roof, then the point where two walls meet under it.
# Landmark tracks only enter the solver while visible.
ARCH=[
    (1,206,378,143,421,24.,-59.,0.),
    (8,206,378,143,421,24.,-59.,0.),
    (15,194,371,130,416,24.,-59.,.158),
    (20,187,364,126,407,22.4,-60.,.267),
    (22,182,358,121,402,22.,-60.,.301),
    (25,174,346,107,392,21.2,-61.,.357),
    (29,159,311,96,355,18.71,-62.,.421),
    (32,148,263,82,314,15.1,-63.,.469),
    (36,142,211,71,262,9.04,-65.,.529),
    (39,128,129,51,184,3.598,-67.,.583),
    (43,118,6,44,65,-3.32,-67.,.659),
    (47,96,-77,33,-29,-9.5,-69.,.707),
    (51,69,-156,28,-102,-19.4,-73.,.756),
    (58,24,-243,18,-201,-32.5,-92.,.814),
    (64,8,-339,0,-260,-43.,-102.,.868),
    (73,0,-471,-8,-380,-56.,-106.,.965),
    (80,0,-600,0,-541,-66.,-108.,1.058),
    (93,0,-600,0,-542,-73.5,-109.,1.239),
    (107,0,-600,0,-545,-76.,-109.,1.382),
    (120,0,-600,0,-542,-75.4,-108.7,1.493)]
# Two lamps on the street and the corner of a house. When the character covers
# one of the markers the fit falls back to the other points and the camera arc.
LAMP=[(1,56,759),(56,56,618),(62,79,409),(64,76,362),(68,74,299),(73,76,233),
      (76,77,194),(80,77,146),(86,76,141),(91,75,120),(101,75,86),(110,76,65),(120,78,49)]
GROUND=-32.45
def world(t):
    return np.array([-1.711*t,-.67-2.567*t,.581+.314*t-4.905*t*t])
def direction(a):return Rz(a[0])@Rx(a[1])@Ry(a[2])
def compose(X):
    arch=curve(ARCH);pref=curve(LAMP);data=below()/1.5
    ground=np.array([[12.44,-6.88,6.427],[-3.38,-5.6,6.],[9.96,-11.4,6.447],
                    [3.78,-10.99,6.447],[5.32,-2.44,0.]])+[0,0,GROUND]
    fit=[];scores=[]
    cap=np.array([[2.94,.0,0.],[2.69,.599,-.43]])
    for j,(x,tgt,lp) in enumerate(zip(X,arch,pref)):
        f=j+1;alpha,tilt,roll=x[3:6]
        a0=np.r_[tgt[5],tgt[4],roll,tgt[6]]
        aim=x[2]*ray(*x[:2])
        def loss(z):
            M=direction(z)
            c=world(z[3])-M@aim
            line=screen((cap-c)@M)
            slope=screen((np.array([0.,0.,0.])-c)@M)
            # Before separation, the top plane meets the toe boxes.
            t=2.*ease(f,6.,10.)
            rms=(z-a0)/[5.,3.18,2.67,.00023+.064*ease(f,7,18)]
            res=list(5.4*rms)
            if f<50:
                w=1-ease(f,42,50)
                res.extend(((line-tgt[:4].reshape(2,2))*[[.769,.67],[.485,.214]]*w).ravel())
                res.append((slope[1]-293.-.401*slope[0])*.32*(1-ease(f,7,21)))
            A=screen((ground-c)@M)
            if f>=55:
                res.extend((A[0]-lp)*.831*ease(f,55,63))
            if f>=68:
                v=data[f-45]
                adj=np.array([ease(f,80,86),ease(f,75,87),ease(f,95,100),ease(f,94,103),ease(f,68,77)])
                res.extend(((A-v[[0,1,2,3,11]])*adj[:,None]*.653).ravel())
            return res
        a=least_squares(loss,a0,max_nfev=48)
        fit.append(a.x)
    a=gaussian_filter1d(fit,2.461,axis=0);a[:6,-1]=0
    a[:,-1]=np.maximum.accumulate(a[:,-1])
    # As the wall slides out of the image the next building appears directly
    # behind it. Frame the side of that building and keep its roof off centre.
    az=curve([(1,-58.54),(29,-57.99),(39,-60.72),(43,-65.36),(47,-79.1),
        (51,-97.48),(55,-108.08),(59,-114.12),(64,-116.04),(73,-117.1),(120,-108.84)])[:,0]
    weight=ease(np.arange(1,121),38,44)*(1-ease(np.arange(1,121),62,73))
    a[:,0]=mix(a[:,0],gaussian_filter1d(az,1.34),weight)
    cams=[]
    for j,(x,z) in enumerate(zip(X,a)):
        M=direction(z);t=z[3];p=world(t);c=p-M@(x[2]*ray(*x[:2]))
        section=cap if j<53 else ground[[0,1]]
        err=screen((section-c)@M)
        scores.append(np.r_[j+1,z,c,err.ravel()])
        cams.append(dict(camera=c,lens=M,pos=p,seconds=t))
    h=np.array(scores)
    np.savetxt(D/'building11.csv',h,delimiter=',',fmt='%.6f',header='frame,pan,tilt,roll,seconds,cx,cy,cz,edgeX,edgeY,wallX,wallY')
    for f in [1,12,15,22,29,32,36,39,43,47,51,58,62,64,68,73,80,86,94,102,110,120]:
        print(f,h[f-1,1:5].round(2),h[f-1,5:8].round(1),h[f-1,8:].round().astype(int))
    print('peak camera move/rotation',np.max(abs(np.diff(h[:,1:8],axis=0)),axis=0))
    return cams
