"""Attach short individual grey hairs to the seated actor's deforming jaw."""
from cvplayer import *

def add(s,m,step=1):
    dg=bpy.context.evaluated_depsgraph_get()
    s.frame_set(1)
    mesh=m.evaluated_get(dg).data
    n=len(mesh.vertices)
    v=np.empty((n,3),dtype=np.float32)
    mesh.vertices.foreach_get('co',v.ravel())
    ix=np.empty(len(mesh.loops),np.int32)
    mesh.loops.foreach_get('vertex_index',ix)
    a=np.empty((len(ix),2),np.float32)
    mesh.uv_layers['Relief • neutral'].data.foreach_get('uv',a.ravel())
    co=np.zeros((n,2),np.float32)
    co[ix]=a
    x,z=((co-.5)*224.).T
    x=np.abs(x-2.0);z=z+10.
    y=v[:,1]*1e3
    cheek=cyc(x,32.,48.)*cyc(z,-6.,-32.)*cyc(x,78.,53.)
    mustache=cyc(z,-19.3,-16.)*cyc(z,-8.,-12.)*cyc(x,26.,21.)*cyc(x,.0,6.)
    jaw=cyc(z,-44.,-56.)*cyc(z,-81.,-73.)*cyc(x,53.,27.)
    chin=cyc(z,-39.,-51.)*cyc(x,18.,29.)*cyc(x,64.,44.)
    weight=np.maximum.reduce([.74*cheek,mustache,jaw,chin])*cyc(-y,24.,51.)
    # Keep the unmodelled return behind the ear and the bite inserts clear.
    weight*=cyc(-v[:,1],.032,.047)*cyc(-v[:,2],-.002,.018)
    rng=np.random.default_rng(5949)
    tot=min(2624,np.count_nonzero(weight>.01)//2)
    assert tot>400
    ix=rng.choice(np.arange(n),tot,p=weight/weight.sum(),replace=False)
    lengths=rng.lognormal(-6.46,.33,(tot,1)).clip(.00087,.00361)
    lengths*=1.+.224*(mustache[ix,None]>.53)
    widths=rng.uniform(.000046,.000106,(tot,1))
    lean=rng.normal(0.,.267,(tot,3))
    lean[:,2]-=.779
    lean[:,0]+=.311*np.sign(v[ix,0])
    lean[:,1]-=.227
    yarn=rng.integers(0,5,tot)
    yarn[(z[ix]<-49.)&(rng.random(tot)<.21)]=4
    vnorm=np.empty_like(v)
    frames=np.zeros((s.frame_end,tot,4,3),np.float32)
    sample=sorted(set([*range(1,s.frame_end+1,step),s.frame_end]))
    for f in sample:
        s.frame_set(f)
        mesh=m.evaluated_get(dg).data
        assert len(mesh.vertices)==n
        mesh.vertices.foreach_get('co',v.ravel())
        mesh.vertices.foreach_get('normal',vnorm.ravel())
        normal=vnorm[ix].astype(float)
        org=v[ix]
        outward=np.where((normal[:,1:2]>0),-normal,normal)
        d=unitv(lean+.71*outward)
        axis=unitv(np.cross(d,[.13,-.985,.026]))
        start=org-outward*.00017
        tip=org+lengths*d
        frames[f-1]=np.stack([start+axis*widths,start-axis*widths,tip-axis*.22*widths,tip+axis*.22*widths],1)
        if f%24==0:print('Root positions',f,len(ix),flush=True)
    mats=[mat('Stubble • '+c,c,.628,.016) for c in ('302c28','4c423b','786958','a09c91','d5d0c5')]
    s.frame_set(1)
    hair=surface('Grown out • beard',frames,np.arange(tot*4).reshape(-1,4).tolist(),mats,m.parent,mid=yarn,step=step)
    hair['follicles']=tot
    hair['attachment']='Animated on the displaced jaw'
