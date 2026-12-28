"""The last scene: cloth pinned by the hip, deep pocket and worn fasteners."""
from cotton_light import *

def neck(s,n):
    # Widen the base of the neck well below the jaw, close the inside of the
    # ribbed crew neck and carry two fine knit edges across the shoulder.
    def tube(p):
        p=p.reshape(47,115,3)
        center=p.mean(1,keepdims=True)
        t=np.linspace(0.,1.,len(center))[:,None,None]
        band=cyc(t,.667,.20)
        p+=(p-center)*band*[.163,.114,.0]
        p+=band*[.0021,-.0084,.0]
        return p.reshape(-1,3)
    shape(s.objects['Neck • sternomastoid'],tube)
    def inner(p):
        x,y,z=p.T
        t=cyc(z,.388,.467)*cyc(y,.0,-.091)
        x*=1.-.123*t
        y+=.0131*t
        z+=.0042*t
        return p
    shape(s.objects['Wool • fitted rib opening'],inner)
    # Avoid a hole between the far shoulder and the sweater at the collar.
    body=s.objects['Chest • pitch, roll, twist']
    wool=bpy.data.materials['Charcoal roll neck']
    h=.453 if n==34 else .491
    v,u=np.mgrid[0:1:34j,0:1:27j]
    x=.029+.094*u
    y=-.141+.084*u**2+.019*v+.0051*np.cos(12*v+3.*u)-.0057*np.cos(24*u)
    z=h-.035*u-.279*v
    q=np.stack((x,y,z),axis=-1)
    b=mesh('Wool • under the fold',q.reshape(-1,3),grid(27,34),wool,body,smooth=True)
    subdiv(b,1);thick(b,.00113)
    for x in range(1,25):
        p=q[:,x].copy()
        p[:,1]-=.00073
        line('Shadow rib',p,.00049,bpy.data.materials['Raised wool loop'],body,bz=False)
    # Extend the two folds just above the belt while retaining the rows of
    # real knit loops. Operate on the surfaces in a common coordinate system.
    def front(p):
        x,y,z=p.T
        t=cyc(z,.322,.207)*cyc(z,.083,.128)*cyc(np.abs(x),.107,.036)
        fold=z+.0107*np.sin(x*17.-3.12)+.0031*np.cos(x*23.+11.*z)
        y-=t*(.0046+.00513*np.sin(fold*113.+1.017)+.0043*np.cos(fold*139.))
        return p
    for key in ['Wool front','Stockinette']:shape(s.objects[key],front)

def reshape(s,n,phase):
    ob=s.objects['Coat • resting front'];root=ob.parent
    # Open the near edge as it falls over the leg. Keep all the carrier
    # vertices attached to the front panel and avoid the grounded hand.
    def ease(p):
        z=p[:,2]
        w=cyc(z,.011,.102)*cyc(z,.457,.278)
        dx=.0241+.0194*np.exp(-((z-.149)/.089)**2)
        dy=-.0287-.0163*np.exp(-((z-.146)/.096)**2)
        w*=cyc(-p[:,1],.099,.216)
        if phase>=3:
            # At knee height travel down the side of the slacks instead
            # of cutting into the thigh. Gather the panel near the hand.
            h=cyc(z,.171,.282)
            dx=h*.0264-.0034
            dy=-.0357-(1.-h)*.0286
            w*=cyc(-p[:,1],.132,.219)
        p[:,0]+=dx*w;p[:,1]+=dy*w
        return p
    shape(ob,ease)
    for prefix in ['Braid • turned edge','Seam • over the knee']:shape(s.objects[prefix],ease)
    for o in list(root.children):
        if not o.name.startswith('Coat • worn button'):continue
        for k in o.children:hide(k)
    for o in list(s.objects['Chest • pitch, roll, twist'].children):
        if o.name.startswith(('Bakelite button','Button','Eyelet')) and o.location.x<0:hide(o)
    blocks=ob.data.shape_keys.key_blocks
    keys=np.empty((len(blocks),len(ob.data.vertices),3),'f')
    for j,k in enumerate(blocks):k.data.foreach_get('co',keys[j].ravel())
    t=np.array([1]+[int(k.name[-3:]) for k in blocks[1:]])
    x=np.arange(1,s.frame_end+1)
    j=np.clip(np.searchsorted(t,x),1,len(t)-1)
    w=((x-t[j-1])/(t[j]-t[j-1]))[:,None,None]
    p=((1-w)*keys[j-1]+w*keys[j]).reshape(len(x),96,26,3)
    normal=unitv(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=2)))
    ray=np.float64([-.596,-.718,.328])
    normal*=np.sign((normal*ray).sum(-1,keepdims=True))
    # Extend the pocket laterally over the part of the hip that is visible.
    # Keep the bottom anchored inside the seam, the upper opening rolls out.
    dy,dx=np.mgrid[:20,:10]
    q=p[:,13:33,5:15]
    nr=normal[:,13:33,5:15].copy()
    for _ in range(9):
        nr[:,1:-1,1:-1]=.4*nr[:,1:-1,1:-1]+.15*(nr[:,2:,1:-1]+nr[:,:-2,1:-1]+nr[:,1:-1,2:]+nr[:,1:-1,:-2])
    nr=unitv(nr)
    off=.00294+.00237*cyc(dy,12.,19.)+.00131*np.sin(dx*.861)*cyc(dy,6.,18.)
    pts=q+nr*off[None,:,:,None]
    cloth=bpy.data.materials['Stained lab coat'].copy()
    cloth.name='Pocket • worker cotton'
    adjust(cloth.name,(.503,.417,.339),.916,.127)
    h=surface('Folded side pocket',pts,grid(10,20),cloth,root,level=1,step=5)
    thick(h,.0012)
    thread=mat('Thread • waxed', '8c8768',.813,grain=.29,scale=196.)
    border=mat('Button • unpolished rim','b8b59f',.524,grain=.291,scale=138.,bump=.00011)
    core=mat('Button • fibre','817f66',.531,grain=.33,scale=111.)
    trace('Top of pocket',pts[:,-1],.00214,cloth,root)
    trace('Backstitch',pts[:,-2]+.0011*nr[:,-2],.000628,thread,root)
    trace('Pocket seam',pts[:,:,0],.000843,thread,root)
    # Four shallow dished buttons, independently oriented from the adjacent
    # triangles of the cloth. No parent relationship to the wrist.
    for k,u in enumerate([20,38,50,60]):
        i=3
        j=p[:,u,i]
        b=unitv(p[:,u+1,i]-p[:,u-1,i])
        axis=unitv(normal[:,u,i])
        a=unitv(np.cross(b,axis));axis=unitv(np.cross(a,b))
        T=np.tile(np.eye(4),(len(p),1,1))
        T[:,:3,0]=a;T[:,:3,1]=b;T[:,:3,2]=axis;T[:,:3,3]=j+.0037*axis
        o=empty('Button loop • column',parent=root)
        keypose(o,T)
        cyl('Yellowed horn • seat',(0,0,0),.01012,.0034,core,o,n=32,bev=.00127)
        hoop('Yellowed horn • edge',(0,0,.00187),.00854,.00164,border,o,n=32)
        for z in (-.00197,.00197):
            for h in (-.00183,.00183):
                cyl('Slot • stitch',(z,h,.00183),.00114,.00035,'292e26',o,n=16)
            line('Mending stitch',[(z,-.00178,.0021),(z,.0,.00266),(z,.00178,.0021)],.00057,thread,o)
def hands(s,phase):
    for side in ('R','L'):
        o=s.objects['Hand • black latex '+side]
        label=np.empty(len(o.data.vertices),'f')
        o.data.attributes['Anatomical region'].data.foreach_get('value',label)
        f=side=='R'
        def relax(p):
            for i in range(5):
                ids=np.flatnonzero(label==i)
                v=p[ids].reshape(-1,12,3)
                centers=v.mean(1,keepdims=True)
                v0=v-centers
                r=np.arange(len(v))[:,None]
                t=r/(len(v)-1.)
                a=(np.arange(12.)[None,:]-8.)*pi/6
                top=cyc(np.cos(a),-.4,.64)
                spread=cyc(t,.0,.178)*cyc(t,.96,.684)
                first=np.exp(-((t-.317-.033*i)/.083)**2)
                mid=np.exp(-((t-.676-.021*i)/.078)**2)
                curl=spread*(.00331*first+.00263*mid+.0011*np.sin(39.*t+.921*np.cos(3*a)))*top
                if f:
                    # A relaxed arch. Widen the top of each fingertip only
                    # where it clears the floor, and hold the last pad down.
                    v[:,:,2]+=.0037*np.sin(pi*t)**2*spread*(1.-.072*i)
                    v[:,:,2]+=.0026*(top**2)*spread
                else:curl*=.619
                v+=unitv(v0)*curl[:,:,None]*([.117,.14,.618] if phase>=3 else [1.,1.,1.])
                v[:,:,0]+=spread*top*v0[:,:,0]*(.017 if phase>=3 else .092 if f else .066)
                p[ids]=v.reshape(-1,3)
            return p
        shape(o,relax)

def detail(s,n,phase):
    neck(s,n)
    reshape(s,n,phase)
    hands(s,phase)
