"""C08. Follow the nose, two gloves, elbows, chest, hem and feet.
Only the positional data are retained. The camera, foreground and skyline remain fixed."""
from track_pov import *
REF=np.array([(202,234),(171,245),(235,245),(173,264),(235,264),(203,269),(200,295),
              (199,369),(210,357),(198,335),(215,333),(202,223),(125,280),(306,134),(145,386)],float)
def measure():
    v=cv.VideoCapture(str(MASTER));v.set(cv.CAP_PROP_POS_FRAMES,limits(8)[0])
    frames=[]
    for j in range(120):
        ok,im=v.read()
        assert ok
        frames.append(cv.cvtColor(cv.resize(im,(540,960),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY))
    v.release()
    p=track(frames,0,REF,False)
    for k in (0,6,13,20,27,32,39,46,53,59,66,76,88,95,102,112,119):
        print(k+1,np.round(p[k,[0,1,2,6,7,8,12]]).astype(int).ravel())
    out=ROOT/'qa'/'parapet'
    np.savetxt(out/'walk8.csv',p.reshape(len(p),-1),delimiter=',',fmt='%.3f')
    return p
if __name__=='__main__':measure()


def proj(p,tilt=17.3,z=2.007):
    # Distance along -X, world Y, elevation
    x,y,h=np.asarray(p).T
    t=np.radians(tilt);c,s=np.cos(t),np.sin(t)
    depth=x*c+(z-h)*s
    return np.stack([202.5+F*y/depth,360.-F*(x*s-(z-h)*c)/depth],axis=-1)
def ray(u,v,level,tilt=17.3,h=2.007):
    t=np.radians(tilt)
    d=(h-level)/np.tan(t+np.arctan((v-360.)/F))
    y=(u-202.5)/F*(d*np.cos(t)+(h-level)*np.sin(t))
    return np.stack([d,y,np.broadcast_to(level,d.shape)],axis=-1)
def fit():
    from scipy.spatial.transform import Rotation
    g=jget(SRC/'prop_fit.json')
    support=np.array(g['support'][:3])*.001
    firm=np.array(g['firm'][:3])*.001
    def q(*angles):return Rotation.from_euler('xyz',angles,degrees=True).as_matrix()
    def cost(p,pr=False):
        x,y,z,sc,yaw,tx,tz,hz,X,Y,Z,pitch,roll,azi=p
        root=np.array([x,y,z])
        r=np.diag([-1.,1,1])@q(0,0,yaw)
        t=q(tx,.3,tz)
        j=q(-tx-2.2,-4,hz)
        h=np.array([0,0,.847])
        w=q(pitch,roll,azi)
        arm=np.array([X,Y,Z])
        def dot(v):return root+sc*(r@v)
        def helmet(v):return dot(h+t@(np.array([-.012,-.025,.621])+j@v))
        def prop(v):return dot(arm+w@v)
        l=h+t@np.array([.192,0,.431]);b=h+t@np.array([-.192,0,.431])
        raised=arm+w@support;rear=arm+w@firm
        d=raised-l;n=d/np.linalg.norm(d)
        u=np.array([.48,.41,-.841]);u-=n*(n@u);u/=np.linalg.norm(u)
        e=(d@d+.285**2-.255**2)/(2*np.linalg.norm(d))
        elbow=l+e*n+np.sqrt(max(0,.285**2-e**2))*u
        marks=np.array([helmet([0,0,.199]),helmet([.119,0,.077]),helmet([.057,-.146,-.047]),
                       dot(l),dot(elbow),prop(support),prop([0,-.649,.052]),prop([0,-.418,.128]),prop([0,-.416,.052])])
        pts=proj(marks)
        ref=np.array([[454,116],[354,200],[356,283],[366,383],[305,562],[278,570],[111,682],[167,583],[198,610]])
        e=(pts-ref)*np.array([.38,1,.57,.47,.64,.52,1,.834,.74])[:,None]
        norm=(p-ini)*weights
        reach=np.array([np.linalg.norm(raised-l),np.linalg.norm(rear-b)])
        if pr:print('marks',pts.round(1),'reach',reach.round(3),'params',p.round(6));print('near roof',ray(203,433,z),'stripe',ray(203,476,z))
        return np.r_[e.ravel(),norm,np.maximum(0,reach-.536)*2001,np.maximum(0,reach-.46)*123]
    ini=np.array([.894,.376,.544,1.073,-64,6,-7,-3,-.072,-.286,1.046,47,3,13])
    weights=np.array([17,28,54,85,.78,1.4,.4,.42,116,84,58,.63,.53,.58])
    res=least_squares(cost,ini,max_nfev=2500)
    cost(res.x,True)
    print('depth start and hem',ray(203,374,0),ray(202,296,.793))
    print('depth end and hem',ray(206,415,0),ray(200,315,.773))
    print('tank and rear',ray(307,322,0),ray(86,314,.096))
    print('face',ray(202,233,1.53),ray(203,235,1.552))


def control():
    obs=np.loadtxt(ROOT/'qa/parapet/walk8.csv',delimiter=',').reshape(120,-1,2)
    # Maintain the independently observed lateral movement of nose and hands.
    obs=gaussian_filter1d(obs,1.223,axis=0)
    side=(obs[:,0,0]-202.5)/F
    a=np.radians(17.3)
    u=np.arange(120)/119
    dist=6.199-1.174*u
    marks=np.c_[dist,side*(dist*np.cos(a)+np.sin(a)*.46)]
    det=np.loadtxt(ROOT/'qa/parapet/track-8.csv',delimiter=',')
    assert len(det)==120 and np.array_equal(det[:,0],np.arange(1,121))
    obs[:,0]=gaussian_filter1d(det[:,5:7],1.48,axis=0)
    # Preserve the angular reference in camera pixels. These are not anatomy coordinates.
    jput(SOURCE/'surrender.json',dict(camera=[8.81,0,2.007,17.3,64.8],root=marks.round(6).tolist(),tracked=obs[:,:7].round(3).tolist()))
if __name__=='__main__':control()
