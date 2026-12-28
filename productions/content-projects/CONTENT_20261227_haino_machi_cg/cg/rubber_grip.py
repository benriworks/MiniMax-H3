"""Turn a resting, open glove into a padded grip around the end of a switch."""
from hand_rise import *
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d

def unit(a):return a/np.maximum(1.e-8,np.linalg.norm(a,axis=-1,keepdims=True))
def world(m,p):return np.einsum('fij,fkj->fki',m[:,:3,:3],p)+m[:,None,:3,3]
def block(v,c,size,d):
    # Project rubber pads out of the collision box in millimetres.
    dx=v-np.asarray(c);sd=np.abs(dx)-size
    f,i=np.nonzero(sd.max(-1)<d)
    if not len(f):return
    q=sd[f,i]
    normal=np.maximum(.0,q)
    dist=np.linalg.norm(normal,axis=-1)
    bad=dist<1.e-6
    normal[bad]=np.eye(3)[q[bad].argmax(1)]
    dist[bad]=q[bad].max(1)
    v[f,i]+=unit(normal)*np.sign(dx[f,i])*np.maximum(.0,d-dist[:,None])
def capsule(v):
    c=[0,-27.,24.]
    q=(v-c)/[17.6,17.6,9.9]
    r=np.linalg.norm(q,axis=-1)
    i,k=np.nonzero(r<1.12)
    v[i,k]+=unit(q[i,k])*(1.12-r[i,k])[:,None]*[17.6,17.6,9.9]

def bent_tube(j,z,press,ratio):
    """Rounded proximal knuckle, flexed middle joint, short distal pad."""
    b=z.mean(2)
    start=b[:,0]
    n=z.shape[1]
    y=np.array([-47.9,-24.3,-.62,21.3])[j]
    shoulder=np.array([-46.6,-53.8,-56.7,-56.3])[j]
    x0=np.array([-50.9,-52.5,-52.83,-50.83])[j]
    pad_y=np.array([.0,.73,1.38,2.72])[j]+y
    x_end=np.array([-19.6,-10.31,-14.27,-26.84])[j]
    end_z=np.array([-26.2,-26.8,-27.3,-26.3])[j]
    width=np.array([10.25,10.96,10.77,9.36])[j]*ratio
    side=-39.28-width
    def line(dx,dy,dz):
        return np.stack(np.broadcast_arrays(dx,dy,dz,np.zeros(len(z))),-1)[:,:3]
    full=np.stack([
        start,
        line(shoulder,.49*start[:,1]+.51*y,[28.9,27.2,26.6,24.2][j]),
        line(x0,y+.487,[18.9,17.7,16.4,15.81][j]),
        line(.627*side+.373*x0,y,[10.8,8.83,8.41,6.18][j]),
        line(side-.09,y,-11.),
        line(-45.12,y,-21.72),
        line(-34.1,y+.477,end_z),
        line(x_end,pad_y,end_z-.996)
    ],axis=1)
    # Initially the bottom of the controller is flush on the desk. The
    # fingers cup its sides before folding underneath it during the lift.
    partial=np.stack([
        start,
        line(shoulder+2.,.74*start[:,1]+.26*y,[47.,43.8,40.1,35.41][j]),
        line(x0-1.71,.34*start[:,1]+.66*y,[39.,35.1,32.,25.][j]),
        line(x0-5.,.04*start[:,1]+.96*y,[24.3,24.41,21.76,13.9][j]),
        line(x0-4.1,y,[14.,15.9,11.9,10.6][j]),
        line(side-2.76,y,4.63),
        line(side+1.98,pad_y,-1.84),
        line(-42.78,pad_y,-5.26)
    ],axis=1)
    t=np.linspace(0.,1.,n)
    def sample(path):
        x=path[-1]
        r=np.r_[0,np.cumsum(np.linalg.norm(np.diff(x,axis=0),axis=1))]
        knots=r/r[-1]
        return CubicSpline(knots,path,axis=1,bc_type='natural')(t)
    path=sample(partial)*(1.-press[:,None,None])+sample(full)*press[:,None,None]
    # Ease the attachment at the web without deforming neighbouring fingers.
    w=cyc(t,0.,.096)[None,:,None]
    q=b*(1.-w)+path*w
    tangent=unit(np.gradient(q,axis=1))
    sideways=np.zeros_like(tangent);sideways[:,:,1]=1.
    a=unit(sideways-tangent*(sideways*tangent).sum(-1,keepdims=True));d=unit(np.cross(tangent,a))
    angle=(2.*np.pi*np.arange(12)/12)[None,None,:]+.035
    ring=np.cos(angle)[:,:,:,None]*a[:,:,None]+np.sin(angle)[:,:,:,None]*d[:,:,None]
    dilation=np.interp(t,[.0,.117,.247,.337,.49,.648,.72,.804,.89,.953,.983,1.],
        [1.05,1.061,1.042,1.113,.98,1.068,.962,.957,.986,.916,.709,.343])
    radius=width*dilation[None,:,None]
    wrinkles=(np.exp(-((t-.304)/.138)**2)+np.exp(-((t-.636)/.103)**2))
    radius=radius+.633*wrinkles[None,:,None]*np.cos(89.3*t[None,:,None]+.723*np.sin(angle*2.0))
    skin=q[:,:,None]+ring*radius[:,:,:,None]
    inner=cyc(t,.004,.147)[None,:,None,None]
    return z*(1-inner)+skin*inner

def arch(time):
    close=cyc(time,17.,52.)
    raised=cyc(time,93.,110.)
    return np.stack([-6.9-21.3*close-9.6*raised,9.38*close+17.7*raised,11.04+17.43*close-32.5*raised],-1)
def sculpt(a,pose,version,ratio=1.,tension=1.,curl=0.,reach=.0):
    tags=a['zone']
    hand=a['hand']
    frames=a['frames'];body=frames[:,0]
    rel=np.linalg.inv(body)@frames[:,1]
    old=world(rel,hand)*1000
    v=old.copy()
    time=np.arange(1,121)
    close=cyc(time,42.,61.)
    press=cyc(time,81.,96.)
    shift=-6.1*close-5.88*press
    # Thicken the back of the hand. Its proximal edge stays inside the cuff.
    ids=np.flatnonzero(tags==5)
    p=hand[:,ids].reshape(120,14,36,3)*1000.
    mid=p.mean(2,keepdims=True);r=np.linspace(0.,1.,14)[None,:,None]
    bias=cyc(r,.0,.34)*cyc(r,1.08,.65)
    p+=(p-mid)*bias[:,:,:,None]*[.192,.016,.373]
    v[:,ids]=world(rel,p.reshape(120,-1,3)*.001)*1000.
    def palm(q,blend):
        # Rotate the metacarpals as the palm turns over the switch. Roll the
        # weight forward onto the second knuckle and keep the wrist anchored.
        angle=-.491
        mat=Rotation.from_euler('zy', [angle,.234]).as_matrix()
        pivot=np.array([-40.,6.,58.])
        r=(q-pivot)@mat.T+pivot
        r+=np.array([-4.7,-14.83,-19.82])
        lowered=q.copy()
        lowered[:,:,2]-=5.46
        desired=lowered*(1.-press[:,None,None])+r*press[:,None,None]
        fall=cyc(q[:,:,0],19.,-13.)
        return q+(desired-q)*blend*fall[:,:,None]*close[:,None,None]
    v[:,ids]=palm(v[:,ids],cyc(r,.09,.859).repeat(36,axis=2).reshape(1,-1,1))
    # Keep the wrist seam continuous with the opening around the thumb.
    for j in range(5):
        ids=np.flatnonzero(tags==j)
        z=old[:,ids].reshape(120,-1,12,3).copy()
        n=z.shape[1];t=np.linspace(0,1,n)[None,:,None]
        cen=z.mean(2,keepdims=True)
        z+=(z-cen)*(.193 if j!=4 else .225)*cyc(t,.067,.332)[:,:,:,None]
        if j==4:
            z[:,:,:,2]+=shift[:,None,None]*.724*cyc(t,.87,.12)
        else:
            z=palm(z.reshape(120,-1,3),cyc(t,.683,.0).repeat(12,axis=2).reshape(1,-1,1)).reshape(z.shape)
            x=bent_tube(j,z,press,ratio)
            w=cyc(time,46.,64.)[:,None,None,None]
            z=z*(1-w)+x*w
        v[:,ids]=z.reshape(120,-1,3)
    if tension!=1.:
        # Offset the wrist along the metacarpals. The four fingers remain
        # anchored to the edge of the box while the carpus rolls over it.
        d=arch(time)
        for j in range(6):
            ids=np.flatnonzero(tags==j)
            m=36 if j==5 else 12
            u=np.arange(len(ids))//m
            if j==5:h=1.-.838*cyc(u,2.,14.)
            elif j==4:h=.59*cyc(u,13.,.0)
            else:h=.184*cyc(u,12.,0.)
            v[:,ids]+=d[:,None,:]*h[None,:,None]
        for j in range(4):
            ids=np.flatnonzero(tags==j)
            u=np.arange(len(ids))//12
            v[:,ids,0]+=tension*cyc(u,22.,37.)[None,:]*cyc(time,88.,101.)[:,None]
            if j in (1,2,3):
                v[:,ids,0]-=np.exp(-((u-10.)/4.51)**2)*(.0 if j==1 else 4.16)*cyc(time,50.,66.)[:,None]
                v[:,ids,2]+=np.exp(-((u-10.)/6.66)**2)*4.63*cyc(time,50.,66.)[:,None]
    if curl:
        from rolling_hand import curl as close_hand
        close_hand(v,tags,time,curl,reach)
    # Sliding along the rounded edge, then contact on the bottom of the
    # plastic housing. The free fingers cannot pass through the metal table.
    B=a['table']@pose['matrix'];I=np.linalg.inv(B)
    for itr in range(4):
        block(v,[-.17,0.,1.],[38.705,67.5,15.5],.754)
        block(v,[0,.0,-14.],[36.,63.,3.],.683)
        block(v,[0,-22.,17.],[33.5,36.,2.],.779)
        block(v,[0,-27.,21.],[21.,21.,2.],.872)
        capsule(v)
        table=world(B,v*.001)*1000
        block(table,[0.,0.,0.],a['size']*1000.,.766)
        v=world(I,table*.001)*1000.
    # The hand is closed at the wrist, and the fingers share a single mesh.
    output=world(np.linalg.inv(rel),v*.001)
    assert np.isfinite(output).all()
    print('GLOVE',version,'peak mm',round(float(np.linalg.norm((output-hand)*1000.,axis=-1).max()),3))
    for j in range(4):
        part=v[-1,tags==j].reshape(-1,12,3).mean(1)
        print('Digit',j,'mm',round(float(np.linalg.norm(np.diff(part,axis=0),axis=1).sum()),2),'end',part[-1].round(1))
    return output
def main(label,version,*settings):
    a=CAST/'controller_chemE.npz';p=CAST/f'controller_pose_{label}.npz'
    out=CAST/f'glove_{version}.npz'
    if not version.isalnum() or out.exists():raise ValueError(out)
    data=np.load(a);pose=np.load(p)
    assert str(pose['source'])==sha(a)
    co=sculpt(data,pose,version,*settings)
    np.savez_compressed(out,hand=co.astype('f'),base=sha(a),pose=sha(p),version=version,settings=settings)
if __name__=='__main__':main(sys.argv[1],sys.argv[2],*map(float,sys.argv[3:]))
