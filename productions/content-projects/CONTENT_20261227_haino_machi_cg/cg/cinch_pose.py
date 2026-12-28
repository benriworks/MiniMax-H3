"""Position both hands around the clasp and the shoulder pads in C25.

Millimetres in the solver. The original actor's elbow swivel supplies the
pole for a closed two-link arm; the sleeve follows those same bones.
"""
from cv_unclip import *
from scipy.spatial.transform import Rotation as Rot
BASE='sideJ'
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1)[...,None],1e-10)
def blend(f,a,b):
    x=np.clip((f-a)/(b-a),0.,1.)
    return x*x*(3.-2.*x)
def mix(a,b,w):
    w=np.array(w)
    return a+(b-a)*w.reshape(w.shape+(1,)*(a.ndim-w.ndim))
def tr(m):return np.swapaxes(m,-1,-2)
def rotvec(p):return Rot.from_rotvec(p.reshape(-1,3)).as_matrix().reshape(p.shape+(3,))
def mix_rot(a,b,w):
    v=Rot.from_matrix((b@tr(a)).reshape(-1,3,3)).as_rotvec().reshape(a.shape[:-1])
    return rotvec(mix(np.zeros_like(v),v,w))@a
def curve(knots):
    k=np.array(knots)
    return PchipInterpolator(k[:,0],k[:,1:])(np.clip(F,k[0,0],k[-1,0]))
def vector(m,v):return (m@v[...,None])[...,0]
def at(m,v):
    out=np.zeros((*v.shape[:-1],4,4));out[...,:3,:3]=m;out[...,:3,3]=v;out[...,3,3]=1
    return out
def axis(v):
    y,p,r=np.deg2rad(v[:3])
    s=np.sin(y);c=np.cos(y)
    basis=np.array([[-s,c,0],[0,0,-1],[c,s,0]])
    return Rot.from_euler('xz',[p,r]).as_matrix()@basis
def init():
    d=dict(np.load(CAST/f'unclip_{BASE}.npz'))
    assert str(d['source'])==sha(BUILD/BASE/'25.blend')
    st=jget(SOURCE/'wire.json')
    pose=np.array(st['pose'])[:54]
    wall=at(Rot.from_euler('xyz',pose[:,4:7],degrees=True).as_matrix(),pose[:,:3]*1000.)
    p=np.stack([np.array(st['glove'+str(s)])[:54,:9].reshape(-1,3,3) for s in [-1,1]],axis=1)*1000
    assert abs(p[:,:,2]-d['wrist'][...,:3,3]).max()<.001
    return d,wall,p
def pole(a,t,w):
    r=np.linalg.norm(w-a,axis=-1,keepdims=True)
    along=(w-a)/r
    bend=unit(t-a-along*((t-a)*along).sum(-1,keepdims=True))
    k=(r*r+285.**2-255.**2)/(2*r)
    if (k>=285).any():raise ValueError((k.max(),np.where(k>=285)))
    return a+along*k+bend*np.sqrt(np.maximum(0.,285.**2-k*k))
def delta(A,B):
    c=unit(A);d=unit(B)
    axis=np.cross(c,d)
    return rotvec(unit(axis)*np.arctan2(np.linalg.norm(axis,axis=-1),(c*d).sum(-1))[...,None])
def limbs(p,w,roll=None):
    a,t,q=p.transpose(2,0,1,3)
    e=pole(a,t,w)
    if roll is not None:
        e=a+vector(rotvec(unit(w-a)*np.deg2rad(roll[...,None])),e-a)
    x=delta(t-a,e-a)
    y=delta(q-t,w-e)
    return np.stack([at(x,a-vector(x,a)),at(y,e-vector(y,t))],axis=2)
def grip(j,config):
    side=-1+2*j
    v=config['grip'][j]
    m=axis(v)
    o=np.asarray(v[3:6])-m@[0,-70,-34]
    sign=np.diag([side,1,1])
    x=sign@m@np.diag([-side,1,1])
    assert abs(np.linalg.det(x)-1.)<1.e-5
    return at(x,sign@o)
def launch(d,wall,p,config):
    targets=np.load(CAST/'unclip_cv.npz')
    assert str(targets['source'])==SOURCE_SHA
    opening=np.nonzero(targets['difference'][:15]>2.5)[0][0]+1
    assert opening==10
    original=d['wrist']
    W=original.copy()
    clips=d['clip'].copy()
    hand=d['hand'].copy()
    for j,s in enumerate((-1,1)):
        # Seat one thumb on the top of each half of the clasp. The webbing
        # stays below the thumb, with the first two pads facing the latch.
        v=curve(config['latch'][j])
        m=Rot.from_euler('xyz',v[:,3:],degrees=True).as_matrix()
        close=wall@at(m,v[:,:3])
        lift=blend(F,*config['lift'][j])
        gate=blend(F,*config['free'][j])
        cliprot=tr(wall[:,:3,:3])@clips[:,j,:3,:3]/1.012
        clips[:,j,:3,3]=mix(close[:,:3,3],clips[:,j,:3,3],gate)
        clips[:,j,:3,:3]=(wall[:,:3,:3]@mix_rot(m,cliprot,gate))*1.012
        first=close@grip(j,config)
        nxt=original[:,j].copy()
        # Small offsets are expressed in actor space to follow the turn.
        drift=curve(config['reach'][j])
        nxt[:,:3,3]+=vector(wall[:,:3,:3],drift[:,:3])
        nxt[:,:3,:3]=nxt[:,:3,:3]@Rot.from_euler('xyz',drift[:,3:],degrees=True).as_matrix()
        W[:,j,:3,:3]=mix_rot(first[:,:3,:3],nxt[:,:3,:3],lift)
        W[:,j,:3,3]=mix(first[:,:3,3],nxt[:,:3,3],lift)
        hand[:,j]=mix(np.broadcast_to(hand[0,j].copy(),hand[:,j].shape),hand[:,j],lift)
    return W,clips,hand
def meter(w,g,d,detail=False):
    a=np.load(CAST/'unclip_cv.npz')['measure'][:,:,:2]
    p=project(dict(project=d['project'],hand=g,wrist=w))
    center=np.stack([p[:,i,d['zones'][i]==5].mean(1) for i in [0,1]],axis=1)
    s=(center*.52+p.mean(2)*.48)[:len(a)]
    err=np.linalg.norm(a-s,axis=2)
    if detail:
        for f in (1,9,11,13,15,17,20,23,25,27,29,31,33,35,37,39):
            print(f,'hands',np.rint(s[f-1]).astype(int).ravel(),'est',np.rint(a[f-1]).ravel())
    print('windows R L',np.nanpercentile(err,[50,95],axis=0).round(2))
def print_pose(d,w,p):
    a,t,q=p.transpose(2,0,1,3);v=w[...,:3,3]
    e=pole(a,t,v)
    pose=np.arccos(np.clip((unit(v-e)*-w[...,:3,1]).sum(-1),-1,1))*180./np.pi
    print('wrist angle',np.round(pose[:42:3],1).T.tolist(),'max',pose[:42].max().round(1))
    print('reach',np.round(np.max(np.linalg.norm(v-a,axis=-1),axis=0),1))
CONFIG={
 'grip':[[26.02,-15.83,11.5,46.49,-43.44,-6.05],[18.17,-16.39,16.05,51.52,-42.09,-10.31]],
 'latch':[
 [[1,57,-201,136,4,0,0],[8,59,-201,135,3,0,0],[9,59,-206,136,3,0,0],[10,56,-212,137,3,0,-2],[11,25,-213,139,2,3,-3],[13,-60,-196,148,1,5,-6],[15,-115,-170,160,3,9,-8],[18,-135,-159,179,3,12,-11]],
 [[1,91,-201,136,4,0,0],[8,93,-201,135,3,0,0],[9,93,-206,136,3,0,0],[10,98,-212,137,3,0,2],[11,124,-213,137,2,-2,3],[13,190,-186,137,1,-7,12],[15,235,-142,139,3,-11,16],[18,242,-126,161,3,-7,19]]],
 'lift':[[12,18],[13,19]],'free':[[12,19],[13,20]],
 'reach':[
 [[10,0,0,0,0,0,0],[14,10,0,-16,-12,1,2],[18,24,-7,-27,-13,-4,0],[21,36,0,9,-14,-4,1],[25,52,28,21,-15,-3,2],[27,61,39,25,-14,0,1],[29,58,37,11,-13,0,0],[31,49,31,-11,-14,0,0],[34,18,1,-14,-12,0,0],[38,1,-4,-8,-8,0,0],[43,0,0,0,0,0,0]],
 [[10,0,0,0,0,0,0],[15,108,24,-17,-12,0,8],[19,101,33,-18,-29,3,17],[23,119,39,-13,-29,1,12],[25,127,52,-26,-21,1,4],[27,134,49,-43,-16,0,0],[29,108,46,-66,-13,0,0],[31,58,17,-75,-14,0,0],[34,0,3,-46,-12,0,0],[38,-3,-2,-28,-8,0,0],[43,0,0,0,0,0,0]]]
}
if __name__=='__main__':
    d,b,p=init()
    w,c,h=launch(d,b,p,CONFIG)
    print_pose(d,w,p)
    meter(w,h,d,True)
