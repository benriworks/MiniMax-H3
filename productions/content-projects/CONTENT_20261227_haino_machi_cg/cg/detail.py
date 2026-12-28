"""Close-up facial detailing projected onto the subdivided head in object space."""
from portrait import *
from mathutils.bvhtree import BVHTree

def face_surface(a,shape=None,weight=0):
    if shape:shape.value=weight
    o=a.head.rig['o']
    bpy.context.view_layer.update()
    proxy=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    g=proxy.data
    tree=BVHTree.FromPolygons([v.co.copy() for v in g.vertices],[tuple(p.vertices) for p in g.polygons])
    def on_surface(x,z,offset=.0001):
        p,n,ix,d=tree.ray_cast((x,-.20,z),(0,1,0),.25)
        if p is None:return V((x,-.055,z))
        return p+V((0,-offset,0))
    return on_surface
def eye_details(a):
    brows=a.head.rig['brow']
    neutral=face_surface(a,brows,0);frown=face_surface(a,brows,1)
    brows.value=0
    rng=random.Random(91)
    keys=[]
    mats=[mat('Brow '+c,c,.63,0,luster=.017) for c in ('221914','1d1919','2c2523','403022')]
    for s in [-1,1]:
        vs=[];alt=[];fs=[];mi=[]
        for i in range(298):
            u=rng.uniform(0,.99)
            x=.011+.0364*u
            z=.059+.0059*sin(pi*u*.948)+rng.uniform(-.00223,.00186)*(.59+.436*sin(u*pi))
            if Set.shot==29:z-=.00143*cos(u*2.8)+rng.uniform(-.00105,.00151)
            w=rng.uniform(.000052,.000143)
            h=rng.uniform(.0026,.0069)
            slant=1-u*.69
            c=rng.randrange(len(mats))
            for j in range(5):
                k=j/4
                xx=x+.0057*k*(.39+.666*u)
                zz=z+h*k*slant-.00246*k*k
                amt=w*(1-.91*k)
                dz=-(.00741 if Set.shot==29 else .00656)*weights(xx,.018,.013)
                for width in [-amt,amt]:
                    vs.append(neutral(s*xx,zz+width,rng.uniform(.00023,.00046)))
                    alt.append(frown(s*(xx-.0012),zz+dz+width,.000336))
                if j:
                    k1=len(vs)-2;fs.append((k1-2,k1,k1+1,k1-1));mi.append(c)
        o=mesh('Individual eyebrow hairs',vs,fs,mats,a.face,smooth=True,mid=mi)
        keys.append(skey(o,'Frown',alt))
        x=0
        for j in range(2):
            v=[];v2=[]
            for k in range(15):
                u=k/14
                x=.0067+(.00217 if Set.shot==29 else .00379)*u+.0021*j+.00113*cos(6*u+1.1*j+1.166*s)
                z=.0584+.0166*u
                v.append(neutral(x*s,z,-.000236))
                v2.append(frown(x*s,z-.003*(1-u),.000409 if Set.shot==29 else .000051))
            w=(.000921 if j==0 else .00034) if Set.shot==29 else .00043 if j==0 else .00017
            o=mesh('Tension crease',[p+V((af*w*sin(pi*i/14),0,0)) for i,p in enumerate(v) for af in [-1,1]],grid(2,15),
                   mat('Tension • shadow','773624',.67,alpha=.075 if Set.shot==29 else .136),a.face,smooth=True)
            keys.append(skey(o,'At rest to tense',[p+V((af*w*sin(pi*i/14),0,0)) for i,p in enumerate(v2) for af in [-1,1]]))
    for x0 in ([] if Set.shot==35 else [-.04]):
        v=[];v2=[]
        for k in range(24):
            u=k/23;z=.0524+.0217*u;x=x0-.00573*u+.00041*cos(9*u)
            w=sin(pi*u)*(.000687+.00032*cos(6*u))
            for side in [-1,1]:
                v.append(neutral(x+w*side,z,.0003))
                v2.append(frown(x+w*side-.00021,z-.00077,.0003))
        o=mesh('Old scar',v,grid(2,24),mat('Healed skin','d7bab0' if Set.shot==29 else 'ce9582',.541,alpha=.23 if Set.shot==29 else .709),a.face,smooth=True)
        keys.append(skey(o,'Frown',v2))
    return keys


def raised_brow(a,held):
    """A separate inner-brow raise. Both positions are fitted to the evaluated facial skin."""
    brow=a.head.rig['brow']
    neutral=face_surface(a,held,0)
    brow.value=.736
    sad=face_surface(a,held,1)
    held.value=0;brow.value=0
    rng=random.Random(98)
    result=[]
    mats=[mat('Eyebrow '+c,c,.71) for c in ('141215','211619','140f0c','372722')]
    shade=mat('Crease in skin','502b2c',.61,alpha=.203 if Set.shot==22 else .316)
    for s in (-1,1):
        v=[];w=[];fs=[];mi=[]
        for i in range(365):
            c=rng.randrange(4)
            u=rng.uniform(0,1)
            base=.0116+.0392*u
            z=.0608+.0044*sin(pi*u*.97)-.00132*u+rng.uniform(-.00194,.00186)*(.714+.622*sin(u*pi))
            if Set.shot==22:z-=.00104+.00148*sin(u*pi)
            height=rng.uniform(.0025,.0058)*(1-u*.82)
            width=rng.uniform(.00009,.000215)
            for j in range(4):
                t=j/3
                x=base+.0053*t*(.478+.57*u)
                h=z+height*t-.0024*t*t
                k=weights(x,.016,.013)
                for e in (-1,1):
                    zz=h+e*width*(1-.87*t)
                    v.append(neutral(s*x,zz,.00033))
                    w.append(sad(s*(x-.0034*k),zz+(.00418 if Set.shot==22 else .0037)*k-(.00367 if Set.shot==22 else .0038)*u,.00036))
                if j:
                    q=len(v)-2;fs.append((q-2,q,q+1,q-1));mi.append(c)
        obj=mesh('Lift of the inner brow',v,fs,mats,a.face,mid=mi,smooth=True)
        result.append(skey(obj,'Grief',w))
        for i in range(2):
            v=[];w=[]
            for j in range(21):
                t=j/20
                z=.054+.025*t
                x=.00826+.00377*t*t+.00054*cos(8*t+i)-.0031*i
                for d in (-1,1):
                    xx=x+.00071*d*sin(pi*t)**.7
                    v.append(neutral(s*xx,z,-.00181))
                    w.append(sad(s*xx,z,.00022))
            obj=mesh('Glabella • worry',v,grid(2,21),shade,a.face,smooth=True)
            result.append(skey(obj,'Furrow',w))
    return result
