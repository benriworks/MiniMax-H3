"""C11, revolving view. Body and image constraints are solved in camera space.
X points right, Y away from the screen, Z up. The projected correspondences
are on a 270x480 copy of the fictional drama, between seconds 50 and 55.
"""
from sling_motion import *
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator
F=240/tan(radians(25.))
# frame, pelvis, eye or crown, camera-left/right ankles, camera-left/right wrists,
# centre of shoulder girdle. Points outside frame are lower confidence.
marks=[
(1,124,196,202,130,41,278,74,290,69,101,240,185,159,154),
(8,124,196,203,131,41,278,74,290,69,101,240,185,159,154),
(15,126,210,209,144,42,266,75,275,74,96,254,185,166,168),
(20,127,234,217,169,41,263,76,268,71,104,272,195,169,185),
(22,126,246,219,180,44,260,80,263,73,110,278,207,170,199),
(25,124,255,224,197,40,249,78,258,64,113,285,215,172,210),
(29,116,258,226,208,33,232,71,245,48,99,290,217,171,217),
(32,106,254,224,211,16,211,50,225,24,93,304,213,168,221),
(36,88,240,225,222,0,178,42,177,4,102,319,211,159,226),
(39,81,236,224,237,-1,146,37,144,-17,131,315,200,153,231),
(43,84,231,219,252,-2,111,40,111,-36,166,314,180,151,231),
(47,91,234,211,288,-3,88,42,79,-51,209,320,192,155,252),
(51,98,226,205,310,0,78,43,55,-47,267,304,221,152,257),
(54,96,222,199,302,7,67,50,47,-25,299,295,230,153,266),
(58,99,207,201,293,16,55,60,31,4,324,293,224,151,258),
(62,107,215,199,299,19,60,62,30,22,342,282,226,157,264),
(64,113,215,193,301,24,59,66,32,34,341,284,226,154,264),
(68,111,216,185,298,34,63,72,34,44,344,282,224,151,268),
(73,115,220,172,292,42,76,87,52,53,329,260,217,145,263),
(76,118,217,162,289,50,89,90,62,62,323,250,217,142,263),
(80,119,219,156,283,55,103,94,82,69,317,239,217,143,258),
(86,119,218,145,278,61,119,95,103,80,308,220,219,139,257),
(88,121,220,142,278,61,128,96,110,84,304,210,222,140,254),
(92,123,223,143,272,74,146,97,129,91,305,202,229,140,251),
(97,125,223,140,265,83,168,99,151,97,306,190,238,138,250),
(101,125,222,138,263,82,182,103,167,97,303,184,234,137,248),
(107,126,224,142,262,89,198,107,184,103,303,179,240,139,250),
(111,128,225,144,266,94,209,111,195,105,301,178,241,139,251),
(115,129,229,146,270,100,214,117,201,108,298,175,246,140,253),
(120,130,233,150,276,107,218,123,205,108,301,175,248,143,257)]
# Roll is around optical axis, positive to the right.
constraints=[
#   f,   depth, relative yaw, tilt, roll, lean, head, R thigh, L thigh, R bend, L bend
    (1,3.48,45,26,-1,40,-23,1,-1,2,1),
    (8,3.48,45,26,-1,40,-23,1,-1,2,1),
    (15,3.33,46,25,-1,48,-24,5,2,11,7),
    (22,3.07,47,22,-2,59,-31,16,8,33,26),
    (30,2.67,46,15,-2,74,-39,23,6,41,33),
    (36,2.51,44,6,-2,83,-41,22,12,44,43),
    (43,2.37,40,-9,-1,91,-42,20,7,48,44),
    (51,2.25,33,-29,0,98,-36,16,4,47,37),
    (58,2.29,24,-45,1,101,-29,8,-1,38,26),
    (68,2.44,19,-63,0,105,-21,4,0,26,22),
    (76,2.88,18,-69,-1,107,-18,3,0,21,17),
    (84,3.26,19,-72,-1,112,-19,8,-2,23,15),
    (91,4.11,19,-75,0,122,-23,14,0,27,16),
    (97,5.61,20,-77,0,135,-27,21,3,31,22),
    (105,7.39,20,-77,0,143,-31,22,1,35,32),
    (120,9.97,20,-77,0,148,-34,18,3,34,32)]
def Rx(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[1.,0,0],[0,c,-s],[0,s,c]])
def Rz(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def Ry(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,0,s],[0,1.,0],[-s,0,c]])
def ray(u,v):return np.array([(u-135)/F,1.,(240-v)/F])
def screen(points):
    p=np.array(points)
    return p[...,[0,2]]/p[...,1:2]*[F,-F]+[135,240]
def transform(a):
    return Rx(a[0])@Ry(a[1])@Rz(a[2])
def joints(x):
    u,v,d,angle,tilt,roll,lean,chin,cr,cl,br,bl,sr,sl,tr,tl,bank=x
    basis=Ry(-roll)@Rx(-tilt)@Rz(angle)@Rx(lean)@Rz(bank)
    pelvis=d*ray(u,v)
    neck=np.array([0,-.021,.621])
    shoulders=np.array([0,-.017,.431])
    knees=[];ankles=[];wrists=[]
    for j,(s,th,leg,lateral,raise_) in enumerate([(-1,cr,br,sr,tr),(1,cl,bl,sl,tl)]):
        knee=np.array([s*.079,0,0])+Rx(-th)@np.array([s*.012,0,-.40182])
        ankle=knee+Rx(leg)@np.array([.024*s,0,-.40428])
        knees.append(knee);ankles.append(ankle)
        wrist=shoulders+np.array([s*.178,0,0])+Ry(-raise_*s)@Rz(lateral*s)@np.array([.529*s,0.,0.])
        wrists.append(wrist)
    return basis,pelvis,neck,knees,ankles,wrists,shoulders
def predict(x,head0,u,v):
    B,p,n,k,a,w,s=joints(x)
    head=B@Rx(x[7])
    view=head*(1.-u)+head0*u
    top=n+[0,0,0]
    P=p+n@B.T
    landmark=P+view@np.array([0,-.077*(1.-v),.046+.035*v])
    groups=np.array([*a,*w,s])
    pts=np.concatenate([[p,landmark],p+groups@B.T])
    return screen(pts),B,head,P,view
def fit_pose():
    measured=curve(marks).reshape(-1,7,2)
    acting=np.array(jget(SOURCE/'acting-11.json')['keys'])
    prior=np.c_[measured[:,0],curve(constraints),np.zeros((120,5))]
    prior[:,12:14]=np.c_[np.full(120,3.4),np.full(120,2.6)]
    prior[:,14:16]=np.c_[np.full(120,4.5),np.full(120,-4.2)]
    trajectory=[];data=[]
    for i,(g,ref,fact) in enumerate(zip(prior,measured,acting)):
        f=i+1
        head0=R(fact[:3]);conf=1.-ease(f,36.,47.)
        top=ease(f,46.,57.)
        # Use only face track while the fitted face is actually in view.
        centroid=screen(fact[3:6]+head0@[.0,-.076,.046])
        target=ref.copy();target[1]=mix(ref[1],centroid,conf*.71)
        weights=np.array([.382,1.46,.724,.736,.877,.791,.269])
        if i>=50:weights[1]=.824
        for j in range(2,6):
            if target[j,0]<5 or target[j,0]>263:weights[j]*=.214
        units=np.array([36.,39.,.431+.136*g[2],13.,4.2,6.,10.,15.,11.,10.,15.,15.,19.,18.,10.,9.,7.])
        w=3.511
        if f<10:units[8:12]=1.91
        def loss(x):
            U,B,H,P,V=predict(x,head0,conf,top)
            Rg=np.r_[(x-g)*w/units,
                   (U-target).ravel()*np.repeat(weights,2),
                   ((H-head0)*13.*conf).ravel()]
            return Rg
        sol=least_squares(loss,g,max_nfev=31)
        trajectory.append(sol.x)
        data.append(np.r_[f,sol.x,*norm((predict(sol.x,head0,conf,top)[0]-target),axis=1)])
    a=np.array(data)
    np.savetxt(D/'hurtle.csv',a,delimiter=',',fmt='%.4f',
        header='f,u,v,d,phi,tilt,roll,lean,nod,thighR,thighL,kneeR,kneeL,armR,armL,dipR,dipL,rollBody,o,h,rf,lf,rh,lh,spine')
    for f in (1,15,23,29,36,43,49,55,61,69,76,86,97,106,120):
        print(f,'fit',np.round(a[f-1,3:13],1),'err',a[f-1,18:].round().astype(int))
    return gaussian_filter1d(np.array(trajectory),1.55,axis=0)
if __name__=='__main__':
    result=fit_pose()
    np.save(D/'plane11.npy',result)
