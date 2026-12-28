"""Keep the lab coat outside the knee, with a cuff-sized opening at the elbow."""
from cotton_light import *
from neckline import readco,writeco

def stand_off(s,side,co,phase):
    root=s.objects['Motion • doctor'];dg=bpy.context.evaluated_depsgraph_get()
    body=s.objects['Cargo trousers • '+('L' if side else 'R')]
    cloth=body.evaluated_get(dg)
    T=np.asarray(root.matrix_world.inverted()@cloth.matrix_world)
    samples=readco(cloth.data.vertices)@T[:3,:3].T+T[:3,3]
    samples=samples[(samples[:,1]<-.12)&(samples[:,2]>.36)]
    if len(samples)<70:raise ValueError('Need seated boundary')
    def unwrap(p):
        x,y,z=p.T
        if side:
            # Straight across the upper leg, around the bend, down the
            # knee. Unroll the three sections into one distance field.
            a=-y-.341;b=z-.432
            phi=np.arctan2(np.maximum(.0,a),b)
            height=np.where(a<0.,b,np.where(b<0.,a,np.hypot(a,b)))
            u=x;v=np.where(a<0.,a,np.where(b<0.,.146*pi/2-b,.146*phi))
            phi=np.clip(phi,0.,pi/2)
            normal=np.stack((np.zeros_like(a),-np.sin(phi),np.cos(phi)),1)
        else:
            # The shorter flap tucks over the outside of the other leg.
            a=-x-.114;b=z-.49
            u=y
            phi=np.arctan2(np.maximum(0.,a),b)
            height=np.where(a<0.,b,np.where(b<0.,a,np.hypot(a,b)))
            v=np.where(a<0.,a,np.where(b<0.,.094*pi/2-b,.094*phi))
            phi=np.clip(phi,0.,pi/2)
            normal=np.stack((-np.sin(phi),np.zeros_like(a),np.cos(phi)),1)
        return u,v,height,normal
    x,y,z,_=unwrap(samples)
    def correction(p):
        u,v,h,d=unwrap(p)
        e=[]
        # The envelope tapers away from the knee to preserve loose seams.
        for start in range(0,len(u),168):
            du=(x-u[start:start+168,None]);dv=(y-v[start:start+168,None])
            r=np.sqrt(np.square(du)+np.square(dv)+.003**2)
            e.append(np.max(z-1.026*r,axis=1))
        lift=np.maximum(0.,np.concatenate(e)+.0148-h)
        return d*lift[:,None]
    # The hem under the wrist is almost fixed. Sample the whole waistband
    # every six frames, then interpolate the signed-distance corrections.
    knots=sorted(set(range(0,len(co),6))|{len(co)-1})
    k=42
    p=co[knots,:k].copy()
    e=np.stack([correction(q.reshape(-1,3)).reshape(k,26,3) for q in p])
    for _ in range(11):
        lo=np.pad(e,((0,0),(1,1),(1,1),(0,0)),mode='edge')
        avg=.25*(lo[:,:-2,1:-1]+lo[:,2:,1:-1]+lo[:,1:-1,:-2]+lo[:,1:-1,2:])
        diff=avg-e
        # Lift the surrounding folds while retaining most of the clearance.
        e+=diff*np.where((diff*e).sum(-1,keepdims=True)>.0,.548,np.where(norm(e)[...,None]<.00001,.47,.118))
    f=np.arange(len(co));idx=np.clip(np.searchsorted(knots,f),1,len(knots)-1)
    m=np.asarray(knots)
    t=((f-m[idx-1])/(m[idx]-m[idx-1]))[:,None,None,None]
    shift=e[idx-1]*(1.-t)+e[idx]*t
    co[:,:k]+=shift
    print('Drape',side,'max offset',round(float(norm(shift).max()*1000.),2),'mm',flush=True)

def roll_cuff(s,sleeve,frame):
    for index,key in enumerate(sleeve.data.shape_keys.key_blocks):
        f=0 if index==0 else int(key.name[-3:])-1
        M=frame[f]
        inv=np.linalg.inv(M)
        v=readco(key.data)
        q=v@inv[:3,:3].T+inv[:3,3]
        height=q[:,2]
        radius=norm(q[:,:2])
        u=np.arange(len(v))//48
        limit=np.interp(height,[.117,.146,.176,.197,.208,.238],[.043,.045,.051,.055,.063,.083])
        amount=cyc(u,77.,92.)*cyc(height,.228,.188)
        wanted=.0017*np.logaddexp(0.,(radius-limit)/.0017)
        q[:,:2]*=1.-(amount*wanted/np.maximum(radius,.0001))[:,None]
        p=q@M[:3,:3].T+M[:3,3]
        writeco(key.data,p)
        if not index:writeco(sleeve.data.vertices,p)
    sleeve.data.update()
