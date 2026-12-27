"""Parapet. Film-space cues from the silhouette and bounded image tracking.
All lengths in metres. The rear foot lands on its toe. The left leg takes weight.
"""
from cv_lean import *

def keys():
    # f, near shoulder, elbow, edge of wrist, near knee, centre of pelvis.
    # The wrist is occluded after 0:02:22 of the cut. Its last pair is a
    # staging guide to be replaced by kinematic constraints at that point.
    return glide([[1,721,1167,697,1298,651,1152,655,1377,914,1418],
        [40,728,1178,704,1309,659,1164,664,1390,924,1431],
        [51,728,1180,704,1315,661,1166,666,1392,927,1435],
        [55,721,1182,706,1316,651,1194,669,1394,925,1436],
        [58,712,1206,729,1339,646,1284,675,1398,927,1443],
        [61,718,1237,763,1362,682,1311,687,1402,941,1450],
        [65,730,1255,786,1384,718,1324,702,1404,948,1468],
        [82,739,1257,791,1386,723,1330,706,1406,951,1475],
        [106,749,1264,798,1396,732,1337,711,1414,957,1483],
        [120,755,1271,806,1404,739,1347,716,1419,964,1491]]).reshape(-1,5,2)
def anchors(g):
    a=keys()
    for i,k in [(0,11),(1,13),(3,25)]:
        a[:,i]+=.173*np.clip(g[:,k]-a[:,i],-28.,28.)
    return a

def circle(A,E,K):
    axis=unit(E-A)
    span=norm(E-A)[:,None]
    t=(.403**2-.378**2+span*span)/(2.*span)
    center=A+t*axis
    v=K-center
    v-=axis*np.sum(v*axis,1)[:,None]
    return center+unit(v)*np.sqrt(.403**2-t**2)

def solve_base(p,B,T,film,g,cues):
    upper=anchors(g)
    plan=jget(SOURCE/'search.json')
    hood=np.array(plan['hood'])*2.
    h=np.load(SOURCE/'posture.npz')['cowl'][::3].copy()
    h*=[.979,.941,.966]
    Q=np.linalg.inv(B)
    rest=Rot.from_matrix(Q[:,:3,:3]).as_euler('xyz',degrees=True)
    q=np.c_[Q[:,:3,3],rest,p[:,25],p[:,26]]
    ankle=p[:,27:29].copy()
    # Both changes are in-plane. Keep the original ground contact and foot pitch.
    ankle[:,0]+=np.array([-.027,-.010,0.])
    ankle[:,1]+=np.array([.005,-.056,0.])
    sec=np.arange(1,121)
    duck=ramp(sec,48,67)
    ga=np.c_[-9.4+5.369*duck,np.zeros(120),-24.4-2.37*duck]
    cowl=Rot.from_euler('xyz',ga,degrees=True).as_matrix()
    # Scapular rotation towards the knee draws the seam under the shoulder.
    shoulder=np.c_[.156+.002*duck,.008+.002*duck,.439-.002*duck]
    poses=[];times=sorted(set([*range(0,120,5),*range(44,73,2),119]))
    for i in times:
        n=duck[i]
        old=q[i]
        desired=upper[i]
        A,R=ankle[i]
        S=shoulder[i]
        H=h@cowl[i].T+[0,-.018,.608]
        prior=old.copy()
        prior[:3]=[-.024+.064*n,-.019+.039*n,.403-.070*n]
        prior[4:6]=[-5.-10*n,5.-5*n]
        prior[6:9]=[.091,-.388,.41+.026*n]
        prior[9:12]=[-.281,-.259,.126]
        def cost(x):
            hip=x[:3]
            torso=Rot.from_euler('xyz',x[3:6],degrees=True).as_matrix()
            k=x[6:9];m=x[9:12]
            L=hip+[.079,0.,0.]
            D=hip-[.079,0.,0.]
            z=((k-hip)@torso)
            y=((m-hip)@torso)
            S1=S@torso.T+hip
            ref=view(T[i],film[i],H@torso.T+hip)
            mid=.5*(ref.min(0)+ref.max(0))
            un=view(T[i],film[i],np.array([S1,k,hip,m]))
            leg=np.array([norm(k-L),norm(k-A),norm(m-D),norm(m-R)])
            # A gap around the knee-jacket contact is needed even as she
            # presses the hood close to the wall. Avoid an outward hip pop.
            space=norm(z[:2]/[.265,.224])
            return np.r_[(leg-[.403,.378,.403,.378])/.0006,(mid-hood[i])/[2.06,1.971],
                (un[0]-desired[0])/[13.,16.],(un[1]-desired[3])/[8.6,12.1],
                (un[2]-desired[4])/[18.,19.],
                (x-prior)/[.026,.029,.032,8.,8.,10.,.085,.102,.066,.11,.077,.039],
                min(.0,space-.945)/.056,max(.0,z[1]+.228)/.014,
                max(.0,z[2]-.302)/.026,max(.0,z[0]-.041)/.025,(x[3]-prior[3])/4.87,
                max(.0,z[0]-.143)/.031, max(.0,m[1]+.149)/.027,(m[2]-.115)/.015,
                min(.0,k[0]-.007)/.016,min(.0,norm(S-z)-.191)/.008,
                min(.0,norm(k-m)-.199)/.008,min(.0,norm(R-D)-.174)/.019,
                min(.0,norm(L-A)-.267)/.019,min(.0,(k-m)[0]-.115)/.022]
        init=prior if i==0 else .27*prior+.73*poses[-1]
        v=least_squares(cost,init,max_nfev=43,ftol=4e-6,x_scale='jac').x
        poses.append(v)
    z=PchipInterpolator(times,poses,axis=0)(np.arange(120))
    z=smooth(z,1.92,axis=0,mode='nearest')
    Q[:,:3,:3]=Rot.from_euler('xyz',z[:,3:6],degrees=True).as_matrix()
    Q[:,:3,3]=z[:,:3]
    k=p.copy()
    for j,s in enumerate([1,-1]):
        k[:,11+j]=tr(Q,shoulder if not j else np.tile([-.168,.001,.437],(len(p),1)))
        k[:,23+j]=z[:,:3]+[.079*s,.0,.0]
        k[:,27+j]=ankle[:,j]
        k[:,25+j]=circle(k[:,23+j],k[:,27+j],z[:,6+3*j:9+3*j])
    kb=tr(np.linalg.inv(Q),k[:,25])
    print('pelvis,torso,chest-knee',np.round(np.c_[z[:,:6],kb][[0,53,59,63,71,100,119]],3))
    for i,j in [(11,0),(25,3)]:
        e=norm(view(T,film,k[:,i])-upper[:,j])
        print(i,'px versus guide',np.percentile(e,[50,95,100]).round(1))
    print('biggest steps mm',(norm(np.diff(k[:,[11,23,25,26]],axis=0)).max(0)*1000).round(2))
    return k,Q,cowl

def report(tag):
    d,p,B,T,film,goal,g=prep()
    c=anchors(g)
    k,Q,cowl=solve_base(p,B,T,film,g,c)
    B=np.linalg.inv(Q)
    snap=dict(root=k,uid=d['uid'],knee=k[:,25],torso=Q,cowl=cowl,guide=c)
    for j,side in enumerate('LR'):
        g[:,13]=c[:,1]
        e,w=project_fit(k,B,T,film,g,k[:,25],side)
        snap['elbow'+side]=e;snap['wrist'+side]=w
        if not j:
            for i,x in [(11,k[:,11]),(13,e),(15,w[:,:3,3]),(25,k[:,25])]:
                print(i,'old p50,p95',np.nanpercentile(norm(d['screen'][:,i]/.375-goal[:,i]),[50,95]).round(1),
                     'current',np.nanpercentile(norm(view(T,film,x)-goal[:,i]),[50,95]).round(1))
    path=OUT/f'crouch23_{tag}.npz'
    assert not path.exists()
    np.savez_compressed(path,**snap)
if __name__=='__main__':report(sys.argv[1])
