"""C25 trousers. Two cut panels share their fly, seat and inseam vertices.

Coordinates below are in the actor's moving chest basis, in metres. The
skeleton gives us the actual knee/ankle centres, including the deep bend
under the fence. No shrinkwrap to reference images or per-view offsets.
"""
import numpy as np
W=40
OUT=28
UP=10
BRIDGE=14
def ease(t,a,b):
    h=np.clip((t-a)/(b-a),0.,1.)
    return h*h*(3.-2.*h)
def dot(a,b):return np.sum(a*b,axis=-1,keepdims=True)
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-8)
def mix(a,b,t):return a+(b-a)*t
def cubic(a,b,c,d,t):
    return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
def sign(index):return -1 if not index else 1
def topography(bones):
    v=bones[:,:,0,:3,2]
    flex=np.arctan2(-v[:,:,1],-v[:,:,2])
    center=flex.mean(1)
    lock=ease(center,.41,1.91)
    bias=np.clip((flex[:,0]-flex[:,1])*.59,-.56,.56)
    return flex,center,lock,bias
def hemwarp(points,values):
    flex,center,lock,bias=values
    x,y,z=np.moveaxis(points,-1,0)
    w=lock.reshape((-1,)+(1,)*x.ndim)
    b=bias.reshape(w.shape)
    side=np.clip(-x/.128,-1,1)
    front=ease(y,.032,-.103)
    amount=front*(.121+b*side*.034)-.078*ease(y,-.052,.102)
    a=points+np.zeros((*w.shape[:-x.ndim],*points.shape))
    a[...,2]+=w*amount*ease(z,.313,-.034)
    a[...,1]+=w*((.029+.017*b*side)*front-.040*ease(y,.029,.125))*ease(z,.295,-.014)
    # Where the lifted knee compresses the pocket, share the change in
    # profile between the knit garment and the front of the trouser leg.
    press=ease(flex[:,0],2.28,2.579).reshape(w.shape)
    a[...,1]+=.021*press*np.exp(-((x+.069)/.108)**2-((a[...,2]-.217)/.136)**2)*ease(y,-.025,-.079)
    return a
def longitudinal(bones,j):
    a=bones[:,j,0].astype(float);b=bones[:,j,1].astype(float)
    p=a[:,None,None,:3,3]
    d=unit(a[:,None,None,:3,2]);e=unit(b[:,None,None,:3,2])
    knee=p+.402*d
    bend=np.arccos(np.clip(dot(d,e),-.999999,.999999))
    lateral=unit(np.cross(d,e))
    # -Z down, +Y behind. The lateral axis points to the actor's left.
    back=unit(np.cross(lateral,d))
    assert np.min(dot(lateral,a[:,None,None,:3,0]))>.80
    return p,d,knee,e,lateral,back,bend
def lower(bones,j):
    """Sweep the bent knee. The cloth on the inside stops short of the
    hinge instead of rotating right through the shin on deep flexion."""
    p,d,k,e,side,back,theta=longitudinal(bones,j)
    s=sign(j)
    t=(np.arange(W)-OUT/2.)*2*np.pi/W
    u=np.cos(t)[None,None,:,None];v=np.sin(t)[None,None,:,None]
    lateral=side*s
    back2=np.cross(side,e)
    a=np.linspace(0,1,28)[None,:,None,None]
    span=.139
    depth=.402+(2*a-1.)*span
    fold=np.sin(4*t[None,None,:,None]+depth*83.+.7*j)*.023+np.cos(depth*124.-3*t[None,None,:,None])*.025
    fold+=np.sin(156*depth+2*np.sin(2*t[None,None,:,None]))*.024
    rad=(.0654+.009*ease(a,.43,0.)-.0035*ease(a,.42,.67)+.003*ease(a,.74,.96))*(1.+fold)
    x=u*rad
    y=v*rad*1.058
    alpha=theta*ease(a,.287,.713)
    arc=np.cos(alpha)*back-np.sin(alpha)*d
    away=k+d*np.minimum(0.,a-.5)*2*span+e*np.maximum(0.,a-.5)*2*span
    outside=away+arc*y
    dip=y*np.tan(theta*.5)
    hold=np.maximum(.0,dip)*1.04+.001
    start=k-span*d+back*y
    corner=k-d*dip+back*y
    end=k+span*e+back2*y
    r=np.clip(.16+hold*1.24,.18,.36)
    before=2*np.minimum(.5,a)
    after=2*np.maximum(.0,a-.5)
    # Round the concave crease just before the theoretical tangent crossing.
    inside=mix(start,corner,before)+after*(end-corner)
    inside+=np.maximum(1.-abs(2*a-1.)/r,0.)**2*r*.25*(start+end-2*corner)
    rings=mix(outside,inside,ease(v,-.41,.26))+lateral*x
    # Continue with the boot opening on the original lower leg axis.
    z=np.r_[np.linspace(.553,.681,10),.692,.704,.717,.725,.732,.74,.747,.752,.762,.771,.779,.790]
    r=np.interp(z,[.553,.61,.662,.70,.72,.729,.741,.748,.76,.775,.790],
        [.064,.055,.050,.049,.045,.052,.048,.052,.050,.041,.039])
    g=t[None,None,:,None];h=z[None,:,None,None]
    wave=.047*np.sin(g*4-h*92)+.057*np.cos(5*g+143*h)+.032*np.cos(8*g-82*h)
    wave*=ease(h,.53,.595)*(.98-.54*ease(h,.744,.776))
    cuff=k+e*(h-.402+.004*np.sin(3*g+28*h)*ease(h,.536,.569))
    cuff=cuff+(lateral*u+back2*v*1.03)*r[None,:,None,None]*(1+wave)
    return np.concatenate([rings,cuff],axis=1)
def panel(bones,j,values):
    flex,center,lock,bias=values
    p,d,k,e,side,back,theta=longitudinal(bones,j)
    s=sign(j)
    w=lock[:,None,None,None]
    x=np.linspace(0,1,OUT+1)[None,None,:,None]
    u=np.linspace(0,1,UP+1)[None,:,None,None]
    t=np.pi*x
    ca=np.cos(t);sa=np.sin(t)
    # Front and back midlines of the top edge meet under the sweatshirt.
    waist=np.stack([.140*s*sa,-.109*ca+.005,.010+ca*0.],axis=-1).reshape(OUT+1,3)
    top=hemwarp(waist,values)[:,None]
    yy=(np.arange(W)-OUT*.5)*(2*np.pi/W)
    phi=yy[None,None,:,None]
    g=np.cos(phi);h=np.sin(phi)
    edge=np.cos(yy[0])
    spread=np.maximum(0.,(g-edge)/(1.-edge))
    rise=np.clip(np.sin(np.linspace(0,np.pi,W-OUT+1)),0.,1.)**1.35
    seam=np.r_[np.zeros(OUT+1),rise[1:-1]][None,None,:,None]
    # Rotate the saddle part way towards the thigh. Neighbouring panels
    # keep the same centre seam even as one knee rises above the other.
    b=center[:,None,None,None]*.475+spread*.235*(flex[:,j]-center)[:,None,None,None]
    down=np.concatenate([b*0.,-np.sin(b),-np.cos(b)],axis=-1)
    post=np.concatenate([b*0.,np.cos(b),-np.sin(b)],axis=-1)
    fwd=.106+.024*ease(h,-.83,.81)
    y=h*fwd-.014*ease(h,.14,.886)
    y+=.019*ease(h,.24,.82)*ease(spread,.377,.0)
    xoff=(.163+.009*w)*spread
    offset=.072+.047*seam-.016*w*ease(h,.19,-.66)
    offset-=.011*w*ease(h,.10,.85)
    saddle=xoff*s*np.array([1.,0.,0.])+down*offset+post*y
    # A rounded upper seat and a shorter path from the fly to the crotch.
    point=saddle[:,:,:OUT+1]
    width=sa*np.array([s,0.,0.])
    front=-ca*np.array([0.,1.,0.])
    a=top+np.array([.0,.0,-.033])+width*.009+front*.012
    bridge=point-.037*down[:,:,:OUT+1]+width*.003+front*.019
    cloth=cubic(top,a,bridge,point,u)
    # Join the fork to a full, circular knee band.
    legs=lower(bones,j)
    target=legs[:,:1]
    amt=np.linalg.norm(target-saddle,axis=-1,keepdims=True)
    t=np.linspace(0.,1.,BRIDGE+1)[None,:,None,None]
    arch=cubic(saddle,saddle+.436*amt*down,target-.317*amt*d,target,t)
    phi2=phi+1.1*j
    ripple=(.0019*np.sin(phi2*5+17.*t)+.0021*np.cos(8*phi2-8*t)+.0022*np.sin(11.1*t+2*phi2))
    arch+=np.sin(np.pi*t)**2*ripple*(s*g*side+h*back)
    # Allow cloth near the inside of each leg to leave the common seam
    # before rotating towards the knee. The two inner panels part smoothly.
    xx=arch[...,0:1]*s
    pad=(np.full_like(w,.007)+.0075*h*w)*np.sin(np.pi*t)
    soft=pad+.5*(xx-pad+np.hypot(xx-pad,.0068*np.sin(np.pi*t)))
    w0=ease(g,-.19,-.52)*ease(t,1.,.56)
    arch[...,0:1]=s*mix(xx,soft,w0)
    arch[arch==0.]=0.  # Normalize signed zero at the shared seam.
    for _ in range(7):
        blur=(np.roll(arch,1,axis=2)+np.roll(arch,-1,axis=2)+np.roll(arch,1,axis=1)+np.roll(arch,-1,axis=1))*.25
        arch[:,1:-1]=mix(arch[:,1:-1],blur[:,1:-1],.68*ease(g,.2,-.45))
    rings=np.concatenate([arch[:,:-1],legs],axis=1)
    x,y,z=np.moveaxis(rings,-1,0)
    press=ease(flex[:,j],2.28,2.579)[:,None,None]
    rings[...,1]-=.032*press*ease(y,-.228,-.118)*ease(z,.04,.165)*ease(z,.364,.284)
    return cloth[:,:-1],rings
def cut(bones):
    values=topography(bones)
    n=len(bones)
    pieces=[];faces=[];count=0;guides=[]
    for j in [0,1]:
        yoke,leg=panel(bones,j,values)
        before=leg.shape[1]
        coords=np.concatenate([yoke.reshape(n,-1,3),leg.reshape(n,-1,3)],axis=1)
        pos=np.arange(coords.shape[1])
        def stitch(ix):
            upper=ix[:UP*(OUT+1)].reshape(UP,OUT+1)
            loop=ix[UP*(OUT+1):].reshape(before,W)
            return np.r_[upper[:,0],loop[0,0],loop[0,:OUT-1:-1],upper[::-1,-1]]
        select=np.ones(len(pos),bool)
        if j:select[stitch(pos)]=False
        ix=pos.copy()
        ix[select]=np.arange(np.count_nonzero(select))+count
        if j:ix[stitch(pos)]=join
        else:join=stitch(ix)
        count+=np.count_nonzero(select)
        pieces.append(coords[:,select])
        top=ix[:UP*(OUT+1)].reshape(UP,OUT+1)
        ring=ix[UP*(OUT+1):].reshape(before,W)
        top=np.vstack([top,ring[0,:OUT+1]])
        for grid,close in [(top,False),(ring,True)]:
            for a,b in zip(grid,grid[1:]):
                for h in range(len(a)-1+int(close)):
                    nxt=(h+1)%len(a)
                    row=[a[h],a[nxt],b[nxt],b[h]]
                    faces.append(row if j==0 else row[::-1])
        guides.append(np.r_[top[:-1,OUT//2],ring[:,OUT//2]])
    points=np.concatenate(pieces,axis=1)
    return points,np.asarray(faces,dtype=np.int32),guides
