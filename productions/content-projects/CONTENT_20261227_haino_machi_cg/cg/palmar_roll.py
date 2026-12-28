"""Carry a fitted gripping surface continuously around the rounded enclosure."""
from rubber_grip import *

def roll(q,travel,softness,upper,limit):
    x=q[:,:,0];y=q[:,:,1];z=q[:,:,2]
    # Smooth tangent field to the left, lower and upper faces of the
    # controller in its local frame. Integrate in small midpoint steps.
    # Positive displacement goes under the case and stops short of the thumb.
    def tangent(x,z):
        a=-(x+38.875)/softness
        b=(z-16.5)/softness
        c=(-z-17.)/softness
        peak=np.maximum(np.maximum(a,b),c)
        dx=-np.exp(a-peak)
        dz=np.exp(b-peak)-np.exp(c-peak)
        active=cyc(x,16.,-33.)*cyc(z,79.,39.)
        speed=cyc(z,9.,-18.)+active*cyc(z,-18.,9.)*upper
        speed*=cyc(y,92.,27.)*(1.-cyc(x,13.,38.))
        speed*=cyc(x,32.,-4.)+cyc(x,-4.,32.)*cyc(-z,9.,18.)
        u=speed*travel/np.sqrt(dx*dx+dz*dz+1.e-8)
        return -u*dz,u*dx
    steps=48
    for _ in range(steps):
        u,w=tangent(x,z)
        a,b=tangent(x+u*(.5/steps),z+w*(.5/steps))
        x+=a/steps;z+=b/steps
    # Account for subdivision as rubber turns around the two edges.
    m=cyc(-x,26.,38.)*cyc(x,-61.,-44.)*cyc(np.abs(z),6.,15.)*cyc(np.abs(z),28.,17.)
    x-=limit*m;z+=np.sign(z)*limit*m

def apply(old,new,amount,softness,upper,limit,press=.0,hold=.0,spread=.0):
    base=CAST/f'glove_{old}.npz'
    f=CAST/f'glove_{new}.npz'
    if f.exists() or not new.isalnum():raise ValueError(f)
    a=np.load(CAST/'controller_chemE.npz')
    source=dict(np.load(base))
    p=np.load(CAST/'controller_pose_lift2.npz')
    B=a['table']@p['matrix'];I=np.linalg.inv(B)
    M=np.linalg.inv(a['frames'][:,0])@a['frames'][:,1]
    w=source['wrist_change']
    v=world(M,source['hand'])*1000.+w[:,None,:]*1000.
    tags=a['zone']
    t=np.arange(1,121)
    u=cyc(t,89.,103.)
    if press:
        # Roll the knuckles over the button while the left half of the
        # housing is supported by the desk. Keep the wrist inside the cuff.
        active=cyc(t,27.,55.)*cyc(t,99.,81.)
        x,y,z=v.transpose(2,0,1)
        rate=cyc(y,87.,-13.)*cyc(z,20.,56.)*active[:,None]*press
        x+=rate*cyc(x,-46.,2.)*cyc(x,52.,19.)*6.7
        z-=rate*12.16
        y-=rate*10.14
    if hold:
        ids=tags==4
        z=v[:,ids].reshape(len(t),-1,12,3)
        h=cyc(np.arange(z.shape[1]),1.,13.)*cyc(np.arange(z.shape[1]),34.,30.)
        z+=(z-z.mean(2,keepdims=True))*hold*h[None,:,None,None]
        v[:,ids]=z.reshape(len(t),-1,3)
    roll(v[89:],u[89:,None]*amount,softness,upper,limit)
    if spread:
        for j,d in [(0,-1.),(1,.344),(2,.524),(3,.583)]:
            ids=np.flatnonzero(tags==j)
            knot=cyc(np.arange(len(ids))//12,16.,3.)
            v[:,ids,1]+=spread*d*cyc(t,88.,98.)[:,None]*knot
    for _ in range(3):
        block(v,[-.17,0.,1.],[38.705,67.5,15.5],.803)
        block(v,[0.,0.,-14.],[36.,63.,3.],.799)
        block(v,[0.,-22.,17.],[33.5,36.,2.],.758)
        block(v,[0.,-27.,21.],[21.,21.,2.],.682)
        capsule(v)
        table=world(B,v*.001)*1000.
        block(table,[.0,.0,.0],a['size']*1000.,.691)
        v=world(I,table*.001)*1000.
    for k in range(4):
        q=v[-1,tags==k].reshape(-1,12,3)
        c=q.mean(1)
        print(k,round(float(np.linalg.norm(np.diff(c,axis=0),axis=1).sum()),1),
               c[[0,12,26,-1]].round(1).flatten(),flush=True)
    v=world(np.linalg.inv(M),v*.001-w[:,None])
    source.update(hand=np.float32(v),version=new,before_roll=sha(base),roll=[amount,softness,upper,limit,press,hold,spread])
    np.savez_compressed(f,**source)
if __name__=='__main__':apply(sys.argv[1],sys.argv[2],*map(float,sys.argv[3:]))
