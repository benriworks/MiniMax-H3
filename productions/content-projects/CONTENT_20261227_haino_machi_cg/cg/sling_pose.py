"""C09. Recover the silhouette of a kneeling figure with a planted right knee.
The legs and head are solved in world space. The soft straps have separate controls.
Distances in metres. Screen targets are at 270 by 480; the take is 1080 by 1920.
"""
from sling_camera import *
from numpy.linalg import norm
from scipy.ndimage import gaussian_filter1d
from math import *
def unit(p):return np.asarray(p)/max(1.e-7,norm(p))
def frame_z(p,yaw):
    n=unit(p);z=np.array([0.,0.,1.])
    u=np.cross(z,n);l=norm(u)
    return Rotation.from_rotvec(unit(u)*atan2(l,n[2])).as_matrix()@R([0,0,yaw])
def angle(v):return Rotation.from_matrix(v).as_euler('xyz',degrees=True)
def glove_angles(v,back):
    y=-unit(v);x=unit(np.cross(y,back));z=np.cross(x,y)
    return np.array([x,y,z]).T
def hinge(p,q,pole,l1=.285,l2=.255):
    d=norm(q-p);n=unit(q-p)
    h=(d*d+l1*l1-l2*l2)/max(.0001,2*d)
    return p+n*h+sqrt(max(0,l1*l1-h*h))*unit(pole-n*(n@pole))

def plan():
    motion=jget(D/'dolly.json')
    cp=np.array(motion['cp'])
    head=np.array(jget(SOURCE/'acting-9.json')['keys'])
    soles=np.load(SOURCE/'soles.npz')
    footR,footL=R([73.2,-7,66]),R([0,0,89.3])
    def height(s,q):return (-(soles[str(s)]@q[2]).min()+.67)/1000.
    K=np.array([-.047,-.103,.07175])
    right=np.array([-.392,.046,height(-1,footR)])
    right[0]=K[0]-sqrt(.405**2-sum((K[1:]-right[1:])**2))
    left=np.array([-.069,.181,height(1,footL)])
    # Pivot at the lower back, compression on the way down, lengthening on the last look.
    hip=curve([(1,-.242,.134,.368),(9,-.238,.131,.374),(16,-.227,.174,.395),(23,-.196,.192,.428),
       (31,-.148,.183,.446),(37,-.152,.177,.46),(43,-.179,.159,.429),(49,-.244,.15,.361),
       (55,-.258,.147,.352),(61,-.235,.166,.379),(69,-.236,.156,.357),(87,-.24,.167,.352),
       (95,-.235,.139,.368),(101,-.231,.123,.374),(107,-.231,.109,.378),(120,-.217,.079,.393)])
    # The silhouette of the raised knee guides the turn of the trunk.
    bend=curve([(1,.089,.05,.45),(11,.107,.038,.448),(22,.164,-.019,.389),
                (29,.217,.005,.381),(39,.191,.023,.396),(49,.139,.042,.426),(61,.124,.041,.421),
                (78,.143,.053,.412),(91,.142,.043,.423),(102,.154,.041,.408),(120,.145,.026,.41)])
    twist=curve([(1,66.,41.),(8,66.,42.),(16,61.,14.),(20,59.,15.5),(24,58.,32.),(29,61.,56.),
             (34,66.,68.),(40,67.,68.),(49,68.,59.),(55,68.,57.),(61,67.,64.),(70,67.,48.),
             (78,65.,39.),(90,65.,37.),(98,62.,16.),(103,62.,10.),(107,62.,18.),
             (113,63.,32.),(120,64.,38.)])
    # Arm reach when both gloves are still on the hanging loops.
    target=curve([(1,.223,.002,.597),(9,.221,.004,.598),(17,.116,-.13,.481),(25,-.205,-.24,.821),
                  (36,-.112,-.116,1.07),(48,-.065,-.128,.714),(120,-.107,-.14,.643)])
    depth=curve([(1,-.014),(9,-.024),(15,-.001),(24,.191),(29,.249),(36,.205),(42,.106),
        (49,.023),(54,.022),(60,.051),(70,-.003),(85,-.032),(92,-.02),(100,-.032),
        (107,-.047),(114,-.075),(120,-.107)])[:,0]
    rows=[];pv=None
    for j in range(120):
        cam=cp[j];rx,ry,rz,x,d,z=head[j,:6]
        q=R([-cam[3],0,cam[4]])
        N=cam[:3]+q@np.array([x,d,z])
        screen=project(N,cam)
        a,b=twist[j];off=R([0,0,a])@np.array([.079,0,0])
        start=np.r_[hip[j],N,bend[j]];start[4]=depth[j]
        def loss(v):
            p=v[:3];n=v[3:6];k=v[6:]
            # The original places the camera-left arm across both straps at frame one.
            shoulder=p+.711*(n-p)-frame_z(n-p,b)[:,0]*.174
            reach=max(0,norm(target[j]-shoulder)-.609)*max(0,min(1,(13-j)/4))
            return np.r_[(p-hip[j])*[27.,22.,36.],
                    (norm(n-p)-.615)*63.,max(0,.569-norm(n-p))*171.,
                    (project(n,cam)-screen)*1.72,(n[1]-N[1])*3.11,(n[1]-depth[j])*39.,
                    (norm(p-off-K)-.402)*1071,(norm(p+off-k)-.402)*1071,(norm(k-left)-.405)*1071,
                    (k-bend[j])*[32,15,36],max(0,k[0]-.232)*208,
                    max(0,.116-(k[1]-K[1]))*57,reach*64,
                    max(0,norm(n[:2]-p[:2])-.34)*152]
        fit=least_squares(loss,start,max_nfev=40)
        rows.append(fit.x)
    track=gaussian_filter1d(rows,1.114,axis=0)
    res=[];checks=[]
    for j,row in enumerate(track):
        h=row[:3];n=row[3:6];k=row[6:]
        a,b=twist[j];off=R([0,0,a])@np.array([.079,0,0])
        # Project the articulated chains back onto both spheres.
        p=K+unit(h-off-K)*.402+off
        k=hinge(p+off,left,k-left,.402,.405)
        rot=frame_z(n-p,b)
        cam=cp[j];rx,ry,rz,x,d,z=head[j,:6]
        q=R([-cam[3],0,cam[4]])
        N=cam[:3]+q@np.array([x,d,z])
        diff=project(n,cam)-project(N,cam)
        # During the oblique downward stare, the lower eyelids are partly lost.
        # Use the direction of the clasp as an additional eye line.
        load=exp(-((j-75.61)/18.13)**6)
        rh=q@R([rx+28.75*load+8.35*exp(-((j-32)/14.)**4),ry+1.67*load,
                        rz-6.95*load-3.66*exp(-((j-98)/6.)**4)])
        head[j,7]-=10.67*load
        checks.append([*diff,*p,*n,*k,norm(n-p),*(angle(rot.T@rh))])
        res.append(dict(hip=p,neck=n,roll=rot,face=rh,lift=k,pelvis=float(a)))
    g=np.array(checks)
    print('Feet',right,left,K)
    print('projections, hip neck knee, spine, local head')
    for f in [1,13,19,26,32,38,44,53,61,73,88,99,107,120]:print(f,g[f-1,2:8].round(3))
    print('peak',np.max(abs(g[:,:2]),axis=0),'spine',g[:,11].min(),g[:,11].max(),'local',abs(g[:,12:]).max(axis=0))
    return dict(cp=cp,head=head,frames=res,feet=[right,left],sole=[footR,footL],knee=K)
if __name__=='__main__':plan()
