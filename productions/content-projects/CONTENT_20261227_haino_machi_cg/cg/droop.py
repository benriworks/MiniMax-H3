"""Rest the left wrist on the thigh, dropping the fingers over the near seam.
The silhouettes of the cuff and the tips come from the last close-up.
"""
from seat_fit import *
def drape():
    r0=np.load(CACHE/'cast'/'cloth_34_r41g.npz')
    H=r0['camera'][0]@r0['root'][0]
    film=r0['film'][0]
    def project(p):
        a=.001*p@H[:3,:3].T+H[:3,3]
        return a[:,:2]/a[:,2:]*film[2]+film[:2]
    seat=np.load(SOURCE/'seat.npz')
    faces=seat['p'][seat['ix']]
    faces=faces[(faces[...,1].max(axis=1)>-429)&(faces[...,1].min(axis=1)<-55)]
    v,a,b=faces.transpose(1,0,2);a=a-v;b=b-v
    n=np.cross(a,b);n/=np.maximum(1.e-12,np.linalg.norm(n,axis=1,keepdims=True))
    pts=np.concatenate([v+s*a+t*b for s in np.arange(0,1,.125) for t in np.arange(0,1-s,.125)])
    tree=cKDTree(pts)
    radii=np.r_[R[:90]+.5,np.repeat([21.,19.,17.,15.8],6),np.full(5,15.5)]
    def distance(p):
        _,idx=tree.query(p,k=3)
        m=n[idx%len(n)]
        d=np.sum((p[:,None,:]-pts[idx])*m,axis=-1)
        return d.mean(axis=1)-radii
    target=np.array([[284,469],[311,499],[316,532],[332,538],[346,540],[357,534],[290,517]])
    def attempt(init):
        scale=np.r_[[38.,31.,29.],[17.,24.,15.],[.16,.13,.14,.126,.12,.14]]
        def align(x):
            g=glove(x)
            return project(np.vstack((x[:3],g[[18,17,35,53,71,89]])))
        def cost(y):
            x=init+y*scale
            g=glove(x)
            s=distance(g)
            return np.r_[y,(align(x)-target).ravel()*.236,np.minimum(0.,s-.41)*2.1,
                         s[:90].reshape(5,-1).min(axis=1)*.142,s[90:].min()*.334,
                         np.minimum(x[6:11],.05)*48,np.minimum(x[11],-.036)*44,
                         np.diff(x[6:10])*10.,(x[3]-38)*.105,(x[5]+22)*.121,np.minimum(x[6:10]-.092,0)*61.]
        q=least_squares(cost,np.zeros_like(init),max_nfev=120,ftol=2.e-7,diff_step=.00027)
        x=init+q.x*scale
        d=distance(glove(x))
        print(round(q.cost,2),x.round(4))
        print('screen',align(x).round().ravel(),'digits',d[:90].reshape(5,18).min(1).round(1),'palm',round(d[90:].min(),3))
        return q.cost,x
    solutions=[attempt(np.array(v,dtype=float)) for v in [
      [128,-184,259,32,-33,-9,.22,.22,.25,.28,.25,-.011],
      [114,-216,241,31,-55,-12,.2,.21,.27,.37,.34,.0],
      [127,-178,273,9,-24,-19,.35,.36,.34,.36,.32,-.01],
      [109,-199,242,29,-46,-8,.29,.3,.32,.34,.25,.01]]]
    return min(solutions,key=lambda q:q[0])[1]
if __name__=='__main__':
    x=drape()
    print('wrist',x.round(6))
    if 'record' in sys.argv:jput(SRC/'droop.json',x.round(6).tolist())
