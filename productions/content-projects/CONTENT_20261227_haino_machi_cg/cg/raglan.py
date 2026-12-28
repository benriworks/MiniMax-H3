"""Shots 4, 11, 13 and 24. Fit one knitted shirt across both animated sleeve heads.

Resample the two dual-quaternion guides in the moving torso frame. Front, back,
hem, collar and sleeves share vertex indices. No frame handlers are required.
"""
from cvplayer import *


def layout(u,market=False,jump=False,lookout=False):
    arms=u['arm']
    n=len(arms)
    blocks=[];polys=[];panels=[];ids=[];count=0
    def patch(xyz):
        nonlocal count
        data=xyz.reshape(n,-1,3).astype('f')
        ix=np.arange(count,count+data.shape[1],dtype='i')
        blocks.append(data)
        count+=len(ix)
        return ix.reshape(xyz.shape[1:-1])
    def sew(r,ring=True,panel=0,mats=0,flip=False):
        k=len(r[0]) if ring else len(r[0])-1
        near=r[:-1,:k];far=r[1:,:k]
        a=np.arange(1,k+1)%len(r[0])
        fs=np.stack([near,r[:-1,a],r[1:,a],far],axis=-1).reshape(-1,4)
        if flip:fs=fs[:,::-1]
        polys.append(fs)
        panels.extend([panel]*len(fs))
        ids.extend(np.broadcast_to(mats,(len(r)-1,k)).ravel())
    def vc(x,y,z):
        return np.stack(np.broadcast_arrays(x,y,z),-1)
    def mix(a,b,t):return a+(b-a)*t
    q=np.arange(-6,42)[None]*pi2/48.
    si=np.sin(q);ci=np.cos(q)
    holes=[];rims=[];loads=[];darts=[]
    for j,s in enumerate((-1,1)):
        arm=arms[:,j].astype(float)
        c=arm.mean(axis=2)
        D=unitv(c[:,123]-c[:,81])
        rest=cyc(-D[:,2:],.444,.999)
        high=cyc(D[:,2:],-.941,.566)
        forward=cyc(-D[:,1:2],.119,.886)
        loads.append(high)
        # A gusset below the armpit. The outside of the collar is tucked
        # under the bindings on both sides of the throat.
        x=.1152-.0321*si-.0135*ci**2-.0171*rest*cyc(-si,.44,.969)
        x+=.0056*high*cyc(si,.963,-.137)
        y=-.0065-.091*ci-.0108*forward-.0091*high*ci
        z=.416+.098*si+.0121*high+.0221*rest*cyc(-si,.063,.988)
        z+=.00847*forward*ci
        edge=vc(s*x,y,z)
        ix=patch(edge)
        rims.append(ix);holes.append(edge)
        axis=np.cross([s,0,0],D)
        def turn(x):
            return x+np.cross(axis,x)+np.cross(axis,np.cross(axis,x))/(1.+D[:,:1]*s)
        F=turn([0.,-1.,0.])
        U=turn([0.,0.,1.])
        # Register angular material coordinates to the dorsal/ventral axis.
        # Spread torsion between the collar and the upper arm. The cuff
        # retains exactly the original wrist fit.
        order=(36+6*s-s*np.arange(48))%48
        if lookout:
            # Her right arm hangs well forward. Register the upper
            # side of the elbow before cutting the pattern on the bias.
            order=np.roll(order,-(15 if s<0 else 4))
        start=100
        p=arm[:,start:,order]
        C=c[:,start:]
        t=np.arange(start,p.shape[1]+start)[None,:,None]
        v=p-C[:,:,None,:]
        r=norm(v[:,0]).mean(1,keepdims=True)
        grow=cyc(t,216.,100.)
        v*=1.+grow[...,None]*(.0542/r-1.)[:,None,:,None]
        # Only move the outside layers beyond the body. Keep the cuff and
        # finger poses independent from the extra ease around the elbow.
        straight=cyc(-D[:,2:],.414,.926)
        clearance=cyc(t,227.,176.)*cyc(t,222.,195.)
        xgoal=.194+.0146*cyc(t,114.,173.)
        dx=.5*((xgoal-C[:,:,0:1]*s)+np.hypot(xgoal-C[:,:,0:1]*s,.0076))
        dx*=straight[:,None,:]*clearance
        C=C.copy()
        C[:,:,0]+=s*dx[:,:,0]
        end=C[:,:,None,:]+v
        # The lower knit grazes the waist as the arm comes forward. In the
        # limb's interior quarter only, ease the bias over the hip curve.
        x,y,z=end.transpose(3,0,1,2)
        y0=y+.006
        radius=np.sqrt(x*x+(1.27*y0)**2)
        boundary=np.interp(z,[-.03,.012,.031,.073,.11,.14,.167,.226,.271,.332],
                          [.209,.213,.209,.202,.191,.178,.164,.161,.152,.135])
        delta=boundary-radius
        pull=.5*(delta+np.hypot(delta,.0066))*cyc(t,244.,226.)*cyc(z,.308,.247)*cyc(z,-.092,-.021)
        x+=pull*x/np.maximum(radius,.01)
        y+=pull*y0/np.maximum(radius,.01)
        # Determine twist in the moving material frame using the first
        # Fourier mode. The warp slides through this angle only once.
        radial=v[:,0]/r[:,:,None]
        a=(radial*F[:,None]).sum(axis=-1)
        b=(radial*U[:,None]).sum(axis=-1)
        twist=np.arctan2((b*ci-a*si).mean(1),(a*ci+b*si).mean(1))[:,None]
        # The upper arm is cut on the bias and curved over the shoulder.
        # Blend between the seam tangents, easing the underside inwards.
        elev=cyc(si,-.952,.913)
        prof=cyc(si,-.963,.684)
        L=.034+.058*prof
        L=L*(1.-.758*rest*(1.-prof))
        L*=1.-.467*forward*cyc(ci,.22,.901)
        d=vc(s*L,.0121*ci-.0171*forward*prof,
             .0147*(1.-prof)+.0035*prof+.022*high*prof)
        A=edge
        B=A+d
        radius=.061+.0063*rest*elev
        bend=.074+.046*elev+.038*rest*prof
        bend*=1.-.657*rest*(1.-prof)
        center=C[:,0,None,:]-D[:,None,:]*bend[...,None]
        angle=q+twist*.456
        ray=np.cos(angle)[...,None]*F[:,None]+np.sin(angle)[...,None]*U[:,None]
        armcap=center+ray*radius[...,None]
        tip=end[:,0]
        # At the ball of the shoulder keep volume over the deltoid.
        armcap[:,:,0]-=s*.0238*rest*prof
        armcap[:,:,1]+=.0013*ci
        k=np.linspace(0.,1.,34)[None,1:-1,None,None]
        sleeve=(1.-k)**3*A[:,None]+3.*k*(1.-k)**2*B[:,None]
        sleeve+=3.*k*k*(1.-k)*armcap[:,None]+k**3*tip[:,None]
        # Relax cloth in shallow folds along its bias. Do not change the
        # sewn vertices at either end of this patch.
        h=k[...,0]
        w=si[:,None,:];l=ci[:,None,:];g=high[:,None,:]
        pleat=np.sin(38.*h-2.*w-1.7*l-g*2.17)*.0049
        pleat+=np.sin(21.*h+4.6*l-5.*w+.813*g)*.00496
        pleat+=np.cos(59.*h-5.3*l-1.66*g)*.00271
        pleat*=np.sin(pi*h)**1.3*(.379+.621*cyc(-w,-.711,.619))
        curve=q[:,None,:]+twist[:,None,:]*h
        ray=F[:,None,None]*np.cos(curve)[...,None]+U[:,None,None]*np.sin(curve)[...,None]
        sleeve+=pleat[...,None]*ray
        # Give the underarm a small sewn-in gusset as the arm returns to
        # the side. This keeps the inverted fold off the side of the chest.
        under=cyc(-w,.235,.898)*np.sin(pi*h)**.862*rest[:,None,:]
        sleeve[...,0]+=s*under*.0168
        # Hide the internal cap of the authoring guides at the wrist.
        matindex=u['tags'][start:,(order-(s==1))%48]
        m=np.zeros((33+len(matindex),48),np.int32)
        m[33:]=matindex
        joint=np.vstack([ix,patch(sleeve),patch(end)])
        sew(joint,True,j+1,m,s==1)
        darts.append(joint)
    # Match the cut of each sleeve to the corresponding yoke, sewing from
    # the front left underarm towards screen right, then back to the left.
    panels0=[];guides=[]
    for side in (0,1):
        v=np.linspace(0.,1.,61)[None,None,:,None]
        near,far=holes[side],holes[1-side]
        sub=np.arange(13) if side==0 else np.arange(36,23,-1)
        a=near[:,sub,None];b=far[:,sub,None]
        curved=mix(a,b,v)
        U=v[...,0]
        V=np.linspace(0.,1.,13)[None,:,None]
        taper=(1.-np.square(2.*U-1.))**.833
        X,Y,Z=curved.transpose(3,0,1,2)
        lift=loads[0][:,None,:]
        contour=.0346-.0023*cyc(V,.071,.512)-.0168*cyc(V,.512,.983)
        contour=contour+.0015*lift*(1.-V)*U
        Y+=(1 if side else -1)*contour*taper
        Z-=taper*(.0098*(1.-V)+(.0087 if side else .0307)*V)
        if not side:
            # Long diagonal lines from the raised arm to the opposite hip.
            phase=V*3.2+U*(1.19+.674*lift)+.211*np.sin(U*5.+2.*V)
            t=.0037*np.cos(phase*2*pi+.48)+.0023*np.sin((phase-.76*U)*3.91)
            t+=.00231*np.cos((U-.113*V)*39.7+2.71*V)*cyc(U,.337,.957)
            Y+=t*taper**.572
        r=np.column_stack([rims[side][sub],patch(curved[:,:,1:-1]),rims[1-side][sub]])
        sew(r,False)
        panels0.append(r);guides.append(curved)
    low=np.arange(0,-12,-1)%48
    back=np.arange(36,48)
    order=lambda a,b,c,d:np.roll(np.concatenate([a,b,c,d],axis=-1),-66,axis=-1)
    A,B=panels0
    around=order(A[0,:-1],rims[1][low],B[0,:-1],rims[0][back])
    top=order(A[-1,:-1],rims[1][np.arange(12,24)],B[-1,:-1],rims[0][np.arange(24,12,-1)])
    p=np.roll(np.concatenate([guides[0][:,0,:-1],holes[1][:,low],
                  guides[1][:,0,:-1],holes[0][:,back]],axis=1),-66,axis=1)
    sel=np.r_[np.arange(0,10),np.arange(10,99,2)]
    base=u['base'][sel]
    waist=np.repeat(base[None],n,0)
    # Bring in the underarm under the resting sleeve without lifting the
    # hand pocket or distorting the lower ribbing.
    X,Y,Z=waist.transpose(3,0,1,2)
    alpha=np.abs(np.cos(np.arange(144)*pi2/144.))[None,None,:]
    X*=1.-.118*cyc(Z,.079,.241)*cyc(alpha,.719,.966)
    q=waist[:,-1]
    t=np.linspace(0.,1.,17)[None,1:-1,None,None]
    infill=mix(q[:,None],p[:,None],t)
    x,y,z=infill.transpose(3,0,1,2)
    alpha=np.arange(144)[None,None,:]*pi2/144.
    t=t[...,0]
    b=np.sin(t*pi)
    fold=b*(.0033*np.cos(12*alpha+2*t)+.00216*np.cos(7*alpha+7.11*t+loads[0][:,None,:]))
    x+=fold*np.cos(alpha)-.0087*np.cos(alpha)*cyc(np.abs(np.cos(alpha)),.741,.983)*cyc(t,.073,.581) * cyc(t,1.,.884)
    y+=fold*np.sin(alpha)
    stem=np.vstack([patch(waist),patch(infill),around])
    sew(stem,True,0,(np.arange(len(stem)-1)[:,None]<4).astype(int))
    pos=np.concatenate(blocks,axis=1)
    # Roll the yoke under the hood. The two rings turn into the lining.
    neck=pos[:,top]
    anchor=neck.copy()
    anchor[:,:,:2]*=.618
    anchor[:,:,2]=.481+neck[:,:,1]*.269
    sew(np.vstack([top,patch(mix(neck,anchor,.4)),patch(anchor)]))
    pos=np.concatenate(blocks,axis=1)
    fs=np.concatenate(polys,axis=0)
    # Relax just the shared boundaries of the panels and preserve selvage.
    ix=np.unique(np.r_[*rims,around,top,stem[len(base)-1],darts[0][33],darts[1][33]])
    for passes in range(9):
        pairs=np.stack([fs.ravel(),np.roll(fs,-1,axis=1).ravel()],axis=1)
        pairs=np.vstack([pairs,pairs[:,::-1]])
        pairs=np.unique(pairs[np.isin(pairs[:,0],ix)],axis=0)
        degree=np.bincount(pairs[:,0],minlength=count)
        near=np.zeros((len(ix),degree.max()),int)
        z=np.where(np.r_[True,pairs[1:,0]!=pairs[:-1,0]])[0]
        rows=np.searchsorted(ix,pairs[:,0])
        col=np.arange(len(pairs))-z[rows]
        near[rows,col]=pairs[:,1]
        weights=(np.arange(degree.max())<degree[ix,None])/degree[ix,None]
        for _ in range(3 if passes<2 else 1):
            target=np.einsum('frnc,rn->frc',pos[:,near],weights)
            pos[:,ix]+=.49*(target-pos[:,ix])
        ix=np.unique(pairs[:,1])
    # Pull the front panel diagonally from her right shoulder. The crest
    # travels along a material line, shared by the yoke and the lower panel.
    worn=np.unique(np.r_[A.ravel(),stem.ravel(),darts[0][:30].ravel(),darts[1][:30].ravel()])
    p=pos[:,worn].copy()
    x,y,z=p.transpose(2,0,1)
    load=loads[0]
    coverage=cyc(z,.176,.262)*cyc(z,.487,.396)*cyc(y,-.037,-.113)
    coverage*=cyc(abs(x),.208,.123)
    phase=86.*z+(34.+24.*load)*x-1.01*np.cos(19.*x-14.*z)-1.97*load
    ripple=.0051*np.sin(phase)+.00283*np.sin(1.59*phase+1.71)+.0025*np.sin(41.*z+24.*x+load)
    ripple-=.0072*np.exp(-((z+.417*x-.317+.027*load)/.0137)**2)
    ripple-=(.0082*np.sin(171.*x-32.1*z+1.98*np.sin(z*16.))+ .0026*np.cos(276.*x+22*z))*cyc(abs(x),.059,.123)
    y+=.858*coverage*ripple
    y+=.0083*cyc(y,-.039,-.13)*np.exp(-((z-.373)/.061)**2)
    # Drop the side seam from the neck to the underarm. The stitches
    # gather the fabric on the inside of the two upper arms.
    k=cyc(z,.239,.351)*cyc(z,.515,.444)*cyc(y,.021,-.068)
    bias=(abs(x)+.488*z-.323-.012*load*cyc(-x,-.107,.112))
    y+=k*(.00581*np.exp(-(bias/.0056)**2)-.00387*np.exp(-((bias-.011)/.009)**2))
    pos[:,worn]=p
    # Measured silhouette in the shot: she hunches against the wind while
    # her head is down, and drops her elbow as the hood slips back. Increase
    # ease across the ribs and taper the one-piece pattern into the wrists.
    f=np.arange(1,n+1)[:,None]
    pose=cyc(f,47.,30.) if not (market or jump or lookout) else np.zeros_like(f,dtype=float)
    release=cyc(f,74.,89.) if not (market or jump or lookout) else np.zeros_like(f,dtype=float)
    guide=np.ones(pos.shape[1])
    for tube in darts:
        guide[tube]*=cyc(np.arange(len(tube)),166.,86.)[:,None]
    X,Y,Z=pos.transpose(2,0,1)
    ax=np.abs(X)
    ease=(.0221*cyc(ax,.044,.135)-.0343*cyc(ax,.133,.227))
    ease+=.027*cyc(ax,.217,.336)*cyc(-X,.117,.297)
    width=cyc(Z,.073,.216)*cyc(Z,.516,.374)*guide[None]
    # Keep the fitted kangaroo-pocket seams in place.
    width*=1.-cyc(-Y,.04,.071)*cyc(Z,.256,.209)
    X+=width*np.sign(X)*ease
    lift=cyc(ax,.073,.155)*cyc(Z,.19,.452)
    fall=cyc(-X,.008,.207)*cyc(Z,.273,.463)*cyc(Z,.644,.568)
    Z+=guide[None]*(.0434*lift*pose-.038*fall*release)
    if lookout:
        from rain_yoke import tailor
        tailor(pos,darts,stem,loads)
    if jump:
        from jump_tailor import sail
        sail(pos,darts)
    if market:
        from market_knit import drape
        drape(pos,darts,stem,loads)
    assert np.isfinite(pos).all()
    return pos,fs,ids,panels,np.unique(np.r_[A.ravel(),B.ravel(),top,darts[0][:27].ravel(),darts[1][:27].ravel()])


def jumper(a,body):
    name='Raglan • fleece'
    s=a.s
    market=a.n==13
    guide=DATA/('cloth_take13_bag9.npz' if market else 'cloth_take04_grip07.npz')
    if not guide.exists():
        raise RuntimeError('Prepare the two authoring guides with read_tailoring.py first')
    with np.load(guide) as u:
        if market:assert u['sha']==sha(BUILD/'bag9'/'13.blend')
        p,fs,ids,panels,shoulders=layout(u,market)
    a.yoke=p[:,shoulders]
    chest=s.objects['Sweatshirt' if market else 'Pullover • shaped back']
    collar=s.objects['Fleece • folds -1']
    fabrics=list(collar.data.materials)
    chest.hide_render=True
    chest.hide_set(True)
    hide(collar)
    hide(s.objects['Fleece • folds 1'])
    for o in list(body.children):
        if o.name.startswith('Pullover • side seam'):hide(o)
    o=surface(name,p,fs.tolist(),fabrics,body,mid=ids,level=1)
    attr=o.data.attributes.new(name='Panel id',type='INT',domain='FACE')
    attr.data.foreach_set('value',np.int32(panels))
    o.data.update()
    print('Jacket',name,p.shape,fs.shape,flush=True)
    return o
