"""Bind each glistening trail and bead to the measured cheek, in millimetres."""
from cvplayer import *
from mathutils.bvhtree import BVHTree
def droplets(a):
    n=a.n
    f=DATA/f'moisture_{n:02d}.npz'
    if not f.exists():return
    d=np.load(f);obs=d['tip'];src=d['source']
    oil=mat('Tear • meniscus','b4c2cb' if n==22 else 'ae9681',.096,.138,.327*a.gain,alpha=.186)
    clear=mat('Tear • body','c8d1d4' if n==22 else 'c7a699',.093,.138,.547*a.gain,alpha=.278)
    spot=mat('Reflection in the drop','ebf8ff',.137,.122,1.481*a.gain,alpha=.663)
    line0=mat('Tear • refraction edge','413c4b' if n==22 else '301c1a',.216,.174,alpha=.362)
    for mat0 in (oil,clear):
        bs=next(p for p in mat0.node_tree.nodes if p.type=='BSDF_PRINCIPLED')
        socket(bs,'Coat Weight',.677);socket(bs,'Coat Roughness',.067)
    # Reconstruct depth by segment/triangle intersection with the actual sculpted
    # vertices, in calibrated camera space. Gaps use the nearest point on the skin.
    skin=a.camera(a.tess)
    faces=[tuple(p.vertices) for p in a.skin.data.polygons[:852*4]]
    bvh=[BVHTree.FromPolygons(p,faces,all_triangles=True) for p in skin]
    for j,s in enumerate((-1,1)):
        mid=src[:,j]
        tip=obs[:,j]
        if n==35 and j==1:
            mid=mid+np.array([14.,-.961])
            tip=tip+np.array([20.,-2.1])
        t=np.linspace(0.,1.,46)
        xy=mid[:,None,:]*(1.-t)[None,:,None]+tip[:,None,:]*t[None,:,None]
        u=np.arange(a.N)
        xy[:,:,0]+=(1.042 if n==22 else 2.71)*np.sin(pi*t)[None,:]*np.cos(6.23*t+s*.981)
        # Every bead starts at the moving lower eyelid.
        rays=np.concatenate([(xy-a.c[:,None,:])/a.lens[:,None,None],np.ones((*xy.shape[:2],1))],2)
        depth=np.empty(xy.shape[:2])
        for i,rayset in enumerate(rays):
            surf=bvh[i]
            last=skin[i,145 if j==0 else 374,2]
            for k,ray in enumerate(rayset):
                hit=surf.ray_cast((0,0,0),ray)[0]
                if hit is not None:last=hit.z
                depth[i,k]=last
        post=a.unproject(xy,depth)
        post[:,1:-1]=post[:,1:-1]*.611+(post[:,:-2]+post[:,2:])*.1945
        normal=unitv(transform(a.undone,depth[:,:,None]*rays*.997)-post)
        normal[:,0]=normal[:,1]
        k0=(.000235 if n==22 else .000167)*(.661+.339*np.cos(18*t+2.83*s))
        if n==22:
            size=.412+.588*cyc(u,28,49)
            glow=1.-cyc(u,98,108)*.929
            k0*=1.-.6*cyc(t,.62,.827)
        else:
            size=(1.-.72*cyc(u,42,61))+.068*np.sin(u*.23)
            glow=.491+.071*np.sin(u*.174)
        # The clear liquid is less apparent inside the shadow of the mask.
        sizes=k0[None,:]*size[:,None]
        center=post+.000173*normal
        layer=trace('Track of moisture',center,sizes*1.553,oil,a.skull)
        layer.visible_shadow=False
        pts=center+.53*sizes[:,:,None]*normal
        gleam=sizes*(.23+.091*np.cos(35*t+1.5*s))*(.88+.12*np.sin(.49*u[:,None]+13*t))*glow[:,None]
        trace('Track • edge light',pts,gleam,spot,a.skull,k=5).visible_shadow=False
        p0=center[:,-1]+normal[:,-1]*.00021
        for k,shader in enumerate([line0,clear,spot,spot]):
            bead=ball(['Tear • rim','Rounded tear','Lower window','Thin catchlight'][k],(0,0,0),1,shader,a.skull,n=18,k=12)
            bead.visible_shadow=False
            for f in range(1,a.N+1):
                amount=size[f-1]
                radius=(.001436 if n==22 else .000759)*amount
                x,y,z=[(0.,.388,-.25),(.102,.0,.0),(.21,-.657,-.42),(-.351,-.578,.662)][k]
                if k>=2:
                    z+=.1*sin(f*.278+s)
                    x+=.089*cos(f*.296+1.7*s)
                q=p0[f-1]+np.array((x*radius,y*radius,z*radius))
                scale=np.asarray([(.974,.526,1.131),(.941,.68,1.244),(.273,.131,.21),(.119,.086,.217)][k])*radius
                if k>1:scale*=.436+.564*glow[f-1]
                put(bead,f,q,sc=scale)
        print('Tear',s,'diameter/mm',round(radius*2000,3),flush=True)
