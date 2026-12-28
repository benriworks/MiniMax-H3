"""C25. Double support, two short steps, deep fold and acceleration through the gate."""
from mesh_track import *
from scipy.spatial.transform import Rotation
from scipy.sparse import coo_matrix
from numpy.linalg import norm
def R(angles):
    return Rotation.from_euler('xyz',angles,degrees=True).as_matrix()
def unit(p):return p/norm(p,axis=-1,keepdims=True)
def turn(yaw):
    return Rotation.from_euler('z',yaw,degrees=True).as_matrix()
def mv(m,v):
    return np.einsum('...ij,...j->...i',m,v)
def T(m):return m.swapaxes(-1,-2)
def hinge(p,q,pole,l1=.402,l2=.405):
    d=norm(q-p,axis=-1,keepdims=True);axis=(q-p)/d
    u=(d*d+l1*l1-l2*l2)/(2*d)
    return p+axis*u+np.sqrt(np.clip(l1*l1-u*u,0,l1*l1))*unit(pole-axis*np.sum(axis*pole,axis=-1,keepdims=True))
def feet():
    # X,Y, height above the contact plane, toe-down angle, roll and azimuth.
    K={-1:[(1,.487,.166,0,0,0,-38.8),(45,.487,.166,0,0,0,-38.8),
           (47,.483,.17,.013,6.8,-2,-42),(50,.417,.247,.067,17.1,-6,-69),
           (53,.318,.329,.061,2.3,-4,-89),(55,.292,.345,.032,-8.8,-1,-95),
           (57,.287,.347,.0,0,0,-93.5),(84,.287,.347,.0,0,0,-93.5),
           (87,.238,.35,.023,24,-4,-104),(90,.105,.412,.103,38.5,-8,-108),
           (92,-.139,.44,.08,13,-3,-112),(94,-.332,.454,.003,-4,0,-114),
           (95,-.335,.456,0,0,0,-114),(98,-.335,.456,0,0,0,-114),
           (101,-.351,.554,.038,42,3,-136),(103,-.532,.589,.139,64,3,-146),
           (105,-.709,.847,.111,44,3,-155),(107,-.887,1.071,.046,17,3,-161),
           (109,-.976,1.207,0,0,0,-158),(111,-.976,1.207,0,0,0,-158),
           (113,-.999,1.285,.022,31,-2,-159),(115,-1.027,1.455,.143,62,-5,-162),
           (117,-1.066,1.78,.258,84,-1,-174),(119,-1.083,2.116,.167,69,2,-181),
           (120,-1.116,2.315,.112,48,3,-179)],
        1:[(1,.765,.055,.0,.0,.0,-4.1),(56,.765,.055,0,0,0,-4.1),
           (59,.727,.038,.002,5,1,-18),(63,.693,.022,.038,12,2,-58),
           (66,.682,.034,.019,7.3,0,-72),(69,.676,.039,.0,0,0,-83.648),
           (82,.676,.039,0,0,0,-83.648),(86,.642,.055,.018,16,1,-87),
           (89,.444,.102,.128,53,7,-95),(91,.318,.178,.062,27,4,-98),
           (93,.246,.211,0,0,0,-99.2),(95,.246,.211,0,0,0,-99.2),
           (97,.176,.215,.016,28,0,-105),(99,-.026,.27,.114,56,7,-113),
           (101,-.396,.266,.089,25,4,-127),(103,-.665,.479,.011,4.1,0,-145),
           (104,-.716,.531,0,0,0,-149),(105,-.716,.531,0,0,0,-149),
           (107,-.769,.642,.022,38,2,-151),(109,-.821,.831,.182,72,0,-155),
           (111,-1.133,1.081,.235,77,4,-163),(113,-1.276,1.506,.104,41,7,-168),
           (115,-1.275,2.097,.062,7,0,-171),(117,-1.313,2.362,.0,0,0,-166),
           (119,-1.313,2.362,0,0,0,-166),(120,-1.326,2.418,0,18,0,-166)]}
    out={}
    soles=np.load(SOURCE/'soles.npz')
    for side in (-1,1):
        v=curve(K[side])
        p=soles[str(side)]*.001
        # Rotate on the actual forefoot contact when toeing off.
        v[:,2]+=.00086-np.min(R(v[:,3:])[:,2]@p.T,axis=1)
        out[side]=v
    return out

def support():
    return curve([
        (1,.628,.106,.865,-19.3,1.1,0,-13.8,2.2,-1.6,-38.9),
        (9,.633,.104,.86,-19,2,-.3,-13.6,2.4,-2.3,-38),
        (16,.639,.103,.856,-18,1.8,.7,-12.9,3,-2.7,-42.3),
        (25,.638,.104,.861,-19,-1.9,1.1,-11.9,3.1,0,-40.7),
        (30,.622,.111,.858,-19,-5.4,-.5,-12.9,3.3,-1.1,-45),
        (36,.622,.117,.865,-23,-3.4,.2,-18.8,3.9,-1,-51.2),
        (42,.653,.105,.856,-29,1.2,-1.4,-29,5,1.5,-53.5),
        (46,.672,.117,.843,-37,2,-3.6,-43,5,2,-53.7),
        (51,.641,.155,.855,-51.4,3.5,-3.4,-56,5.8,4.5,-58),
        (56,.531,.204,.842,-66.4,6.9,1,-69,6.6,2,-60),
        (61,.448,.241,.818,-73.1,10.4,.8,-79,7,0,-64.2),
        (65,.424,.241,.793,-78.8,15.7,1.4,-85.3,10,-2,-63),
        (69,.441,.223,.767,-82,25.9,1.1,-87.7,15,-2.7,-65),
        (74,.454,.213,.691,-83.3,45.8,3.9,-91,31,-3.8,-67.3),
        (80,.453,.227,.641,-84.8,56.6,1,-92,40,-5,-69),
        (84,.423,.239,.63,-87,61.5,1.8,-93,41.1,-7,-72.2),
        (87,.371,.262,.613,-89.2,59.1,.7,-92.1,37.3,-6,-75),
        (90,.306,.267,.633,-91.6,57.4,1.4,-95.5,29,-6,-75.3),
        (94,.089,.313,.68,-102,49,1,-103.7,17,-7,-79.1),
        (97,-.096,.326,.726,-110,44.1,.8,-117,14,-6,-96.4),
        (100,-.284,.362,.741,-122,36.4,-4,-134.1,11,-5,-118.3),
        (103,-.483,.478,.728,-133,35.8,-9,-140.3,7,-4,-139.4),
        (106,-.694,.731,.797,-150,35.4,-12,-144.4,10,1,-149),
        (109,-.804,1.059,.842,-165,30.6,-12,-161,11,-1,-159),
        (111,-.924,1.277,.754,-163,29,-10,-177,12,-4,-160),
        (114,-1.032,1.688,.816,-164,27.6,-8,-180,9,-4.1,-164.1),
        (116,-1.097,2.052,.856,-168,24,-7,-172,8,-4.5,-165),
        (118,-1.166,2.347,.802,-172,20,-7,-161.5,6,-4,-167),
        (120,-1.213,2.628,.776,-172,19,-6,-155,6,-3,-171)])
def goals():
    # Manually marked head centre / belt centre, once the hands occlude the mask
    # and the pose tracker confuses Nagi with the dangling cloth.
    g=curve([(1,217,234,219,408),(32,217,234,219,407),(41,213,236,218,410),
       (46,212,238,226,415),(51,205,241,225,416),(57,186,247,213,416),
       (61,177,249,207,414),(65,168,255,214,418),(70,162,282,239,430),
       (74,166,323,261,446),(77,167,354,274,459),(80,161,369,284,464),
       (84,147,379,282,457),(87,134,385,272,456),(90,116,378,246,454),
       (93,104,354,227,450),(97,101,319,185,434),(101,110,298,153,431),
       (104,130,301,146,430),(109,163,297,148,434),(112,178,302,158,433),
       (116,197,307,178,427),(120,204,309,194,426)])
    a=np.load(OUT/'pose25.npz')['screen']
    for j,id0 in enumerate([7,23]):
        uv=a[:70,id0:id0+2,:2].mean(axis=1)-[0,6 if j==0 else 14]
        obs=g[:70,2*j:2*j+2]
        w=.74*(1-ease(np.arange(70),58,70))[:,None]
        obs+=w*np.clip(gaussian_filter1d(uv,1.17,axis=0)-obs,-5.,5.)
    return g


def smooth_track(start,evaluate,axes,damping,limit=40):
    """Local residuals with a shared acceleration penalty. Different frames share no
    IK variables so a small central Jacobian suffices to form the banded problem."""
    from scipy.sparse import diags, vstack, eye
    from scipy.sparse.linalg import spsolve
    n,k=start.shape
    d=np.array(damping)
    z=np.zeros(k*n)
    w=np.tile(1/d,n-2)
    sm=diags([w,-2*w,w],[0,k,k*2],shape=((k*(n-2),k*n)),format='csr')
    ss=sm.T@sm
    nrows=evaluate(start).shape[1]
    row=np.repeat(np.arange(n*nrows),k);col=np.tile(np.arange(k),(n*nrows,1)).reshape(-1)+np.repeat(np.arange(n)*k,k*nrows)
    def jac(x):
        dx=np.diag(np.asarray(axes))
        z=np.stack([(evaluate(x+step)-evaluate(x-step))/(step[j]*2) for j,step in enumerate(dx)],axis=2)
        return coo_matrix((z.ravel(),(row,col)),shape=(n*nrows,k*n)).tocsr()
    x=start.copy()
    last=np.inf
    for it in range(limit):
        fx=evaluate(x)
        cost=norm(fx)**2+norm(sm@x.ravel())**2
        q=jac(x)
        eps=.001*diags(q.multiply(q).sum(axis=0).A1)
        change=spsolve(q.T@q+ss+eps,-(q.T@fx.ravel()+ss@x.ravel())).reshape(n,k)
        for alpha in (1,.56,.28,.143,.067,.027,.011,.004,.001):
            y=x+change*alpha
            val=norm(evaluate(y))**2+norm(sm@y.ravel())**2
            if val<cost:break
        if val>=cost:break
        x=y
        if abs(last-val)<.000002*(1+val):break
        last=val
    print('banded iterations',it,'residual',round(cost,1),flush=True)
    return x
def screen(cp,p):
    x,y,z,t,v,fl=cp.T
    a,b,c=(p-cp[:,:3]).T
    k=fl/(-a*np.sin(t)+b*np.cos(t))
    return np.c_[202.5+k*(a*np.cos(t)+b*np.sin(t)),v-c*k]
def trunk(cp,ft,target,seed=None):
    start=support()
    if seed is None:seed=start.copy()
    def residual(q):
        hip=q[:,:3];a=turn(q[:,3]);b=R(q[:,4:7]);head=R(q[:,7:10])
        face=hip+b@[0,-.019,.621]+head@[0,.003,.052]
        early=(F<=47)
        late=F>=69
        data=[(q-start)/np.array([.071,.055,.038,7.,8.4,6.42,8.,5,6,6.7]),
              (screen(cp,face)-target[:,:2])/np.where(late,4.41,2.966)[:,None],
              (screen(cp,hip)-target[:,2:])/np.where(late,9.086,7)[:,None],
              ((q[:,6]-q[:,3])-(start[:,6]-start[:,3]))/12.1]
        def pass_by(p,r):
            d=np.abs(p[:,0])
            for y in (0.,GAP):
                dist=np.hypot(d,np.maximum((p[:,1]-y)*(1 if y==0 else -1),0))
                data.append(np.minimum(dist-r,0)/.0037)
        pass_by(face,.151)
        pass_by(face+head@[0,-.164,-.053],.084)
        pass_by(hip,.222)
        pass_by(hip+b@[0.,.018,.233],.206)
        pass_by(hip+b@[0.,.142,.427],.204)
        for s in [-1,1]:
            origin=hip+a@[s*.079,0,0]
            ankle=ft[s][:,:3]
            length=norm(ankle-origin,axis=1)
            pole=a@[s*.135,-1,.01]
            data.extend([np.maximum(length-.8001,0)/.00071,
                         np.minimum(length-.472,0)/.035])
            knee=hinge(origin,ankle,pole)
            pass_by(knee,.112)
            pass_by((knee+origin)*.5,.136)
            sh=hip+b@[s*.175,0,.431]
            pass_by(sh,.117)
            if s==1:
                d=norm(sh-[.078,.015,.932],axis=1)
                data.extend([np.minimum(d-.196,0)/.0089*(F>=62)*(F<=94),
                    np.maximum(d-.549,0)/.0061*(F>=62)*(F<=94)])
            if s==-1:
                d=norm(sh-[.08,.081,.828],axis=1)
                data.append(np.maximum(d-.57,0)/.012*(F>=65)*(F<=73))
        return np.column_stack(data)
    return smooth_track(seed,residual,[1.e-5]*3+[.001]*7,[.0063,.0041,.0051,1.21,.91,.786,1.116,.873,.647,.951],80)
def main():
    cp,near=plan()
    ft=feet();target=goals()
    q=trunk(cp,ft,target)
    hip=q[:,:3];a=turn(q[:,3]);b=R(q[:,4:7]);head=R(q[:,7:10])
    face=hip+b@[0,-.019,.621]+head@[0,.003,.052]
    left=hip+b@[.175,0,.431];right=hip+b@[-.175,0,.431]
    error=np.c_[screen(cp,face),screen(cp,hip)]-target
    for i in [0,27,47,52,56,59,62,65,68,70,72,74,76,78,80,82,84,86,88,90,92,94,96,98,100,102,104,106,109,111,113,115,117,119]:
        print('%03d'%(i+1),' '.join(str(v) for v in np.rint(np.r_[hip[i]*1000,q[i,3:7],left[i]*1000,right[i]*1000,face[i]*1000,error[i]]).astype(int)))
    print('head & hip mean abs, max abs',abs(error).mean(axis=0).round(2),abs(error).max(axis=0).round(2))
    for s in [-1,1]:
        origin=hip+a@[s*.079,0,0]
        d=norm(ft[s][:,:3]-origin,axis=1)
        print('leg',s,d.min(),d.max(),np.argmax(d)+1)
    np.savez_compressed(OUT/'wire.npz',cp=cp,near=near,pose=q,target=target,left=ft[1],right=ft[-1])
if __name__=='__main__':main()
