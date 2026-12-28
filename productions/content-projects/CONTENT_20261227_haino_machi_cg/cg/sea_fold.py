"""C24. Shape a turned edge and a long asymmetric fold on the slack hood."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from coast_knit import *

def loosen(s):
    ob=s.objects['Hood • slack and returned']
    base=read(ob.data.vertices).reshape(119,119,3)
    # Measurements in mm. Each row travels from one front tie around the
    # nape to the opposite tie. The inner piece turns under at both ends.
    # Half width, central depth, temple depth, lower centre, side height.
    profile=np.array([
       [63,74,4,476,489],[82,91,-8,514,516],[97,107,-17,526,536],
       [112,129,-19,533,542],[119,139,-19,529,542],[121,141,-21,520,539],
       [124,136,-22,508,536],[127,147,-20,498,533],[131,160,-11,489,526],
       [133,165,-9,479,519],[134,163,-5,473,509],[129,154,-4,468,507],
       [127,163,2,454,501],[127,179,4,447,495],[132,190,8,435,490],
       [133,194,10,424,488],[135,198,11,413,480],[133,197,13,402,475],
       [128,190,16,392,468],[115,179,19,386,460],[102,164,22,384,451],
       [89,143,24,383,439],[75,107,24,392,422],[42,46,20,414,410]
    ],float)
    w,d,y,z,h=.001*curve(profile[None],119)[0].T[:,:,None]
    th=np.linspace(-2.11,2.11,119)[None]
    u=np.linspace(0.,1.,119)[:,None]
    sn,cs=np.sin(th),np.cos(th)
    t=cyc(abs(th),.2,1.72)
    sides=cyc(abs(th),1.38,2.11)
    near=cyc(th,.08,1.29)
    loose=cyc(u,.353,.683)
    hem=cyc(u,.906,.59)
    inside=cyc(u,.777,1.)
    swell=np.sin(u*pi)
    top=cyc(u,.41,.123)
    sidefold=.00511*np.cos(5.1*th+3.*u+1.75*np.sin(6.*u))+.00217*np.cos(12.2*th-4.*u)
    sidefold+=.003*loose*np.sin(9.*th+3.7*u)
    x=(w+sidefold)*sn+.00517*np.sin(5.1*u)+.0097*u
    x*=1.-sides*(.34+.12*inside)
    a=y+(d-y)*cs+sidefold*cs
    b=z+(h-z)*(1.-np.maximum(cs,0.)**.87)
    # Gather the far side behind the neck; crease and turn the lip outward.
    a+=.0079*swell*np.cos(6.71*u+2.39*th)+.0037*np.cos(4.18*th-12.5*u)
    b+=.0068*np.cos(4.38*th-8.43*u)+.0029*np.sin(8.2*th+3.*u)
    b+=.0061*near+.0097*top*near-.0047*np.sin(2.6*th+1.9)
    b-=.039*sides+.041*inside*t
    a+=sides*(.033+.024*inside)
    # Bias folds diagonally into the central overlocked seam.
    roll=np.exp(-((u-.572+.073*sn)/.127)**2)
    a-=.0093*roll*(.591+.409*cs)
    b-=.0068*roll+.009*loose*hem*np.cos(4.*th)
    a+=.0038*np.sin(12.9*th-.96*np.sin(8.*u))*loose*hem
    b+=.0071*cyc(u,.352,.655)*cyc(u,.997,.809)*np.sin(3.18*th+2.51*u)
    b-=.0046*np.sin(2.39*th+1.)*top
    a+=.0096*(1.-t)*top
    b-=.0161*top*cyc(th,.69,1.74)
    a+=.0037*top*np.sin(5.1*th+17.1*u)
    model=np.stack([x,a,b],-1)
    # The seam on the inside and both ends are concealed below the cowl.
    p=base+(model-base)*cyc(u,.011,.109)[:,:,None]
    for _ in range(5):
        p[1:-1,1:-1]+=.442*((p[2:,1:-1]+p[:-2,1:-1]+p[1:-1,:-2]+p[1:-1,2:])*.25-p[1:-1,1:-1])
    put_shape(ob.data.vertices,p)
    ob.data.update()
    def trace(name,q):
        l=s.objects[name]
        points=l.data.splines[0].points
        assert len(points)==len(q)
        for pt,v in zip(points,q,strict=True):pt.co=(*v,1.)
    for j in (13,14):
        path=p[j]+np.stack((sn[0]*.00248,cs[0]*.00211,.00189+cs[0]*.0004),1)
        trace('Turned hood • hem'+('' if j==13 else '.001'),path)
    for k,name in enumerate(('Overlocked seam','Overlocked seam.001','Overlocked seam.002')):
        offset=k-1
        v=p[:,59+offset]
        dr=p[:,60,0]-p[:,59,0]
        thickness=np.gradient(v,axis=0)
        normal=unitv(np.cross(thickness,p[:,58]-p[:,60]))
        # The outside of the back faces the camera in local positive y.
        if normal[67,1]<0:normal*=-1.
        v=v+normal*.00246
        v[:,0]-=.612*offset*dr
        trace(name,v)

def narrow(s):
    # Taper below the rib seam, with an everted fold above it.
    def hem(p):
        x,y,z=p.T.copy()
        allow=1.-cyc(x,-.092,-.137)*cyc(y,.052,-.034)
        w=cyc(z,.047,-.018)*allow
        p[:,0]*=1.-(.019+.021*cyc(x,-.061,-.138))*w
        p[:,1]*=1.-.049*w*cyc(y,-.051,.101)
        p[:,2]-=(.0107+.004*cyc(y,.033,.129))*cyc(z,.156,.043)*allow
    for o in s.objects:
        if not o.hide_render and o.name.startswith(('Hem • folded over','Pocket hem','Kangaroo pocket')):
            shape(o,hem)
    o=s.objects['Raglan • fleece']
    guide=OUT/'hem.npz'
    chart=np.load(guide)
    assert chart['scene']==sha(BUILD/'harbor03'/'24.blend')
    assert chart['probe']==sha(OUT/'harbor03.npz') and chart['reference']==sha(DATA/'look_back02'/'profile.npz')
    s['24 • final sleeve']=sha(guide)
    shifts=chart['offset']
    cameras=chart['camera']
    bands=chart['rows']
    rings=np.arange(146*48,292*48).reshape(146,48)
    k=np.arange(146)[:,None]
    for f,block in enumerate(o.data.shape_keys.key_blocks):
        p=read(block.data)
        hem(p[292*48:])
        # Relax the outer four observation bands within the volume. Leave
        # the inside gusset and last centimetres of wrist entry untouched.
        v=p[rings]
        P=cameras[f]
        s0=project(P,v)
        x=s0[...,0:1]/540.-1.
        grad=(P[0,:2]-x*P[3,:2])*540./(v@P[3,:3]+P[3,3])[...,None]
        direct=unitv(grad)
        edge=v[...,:2]-v[...,:2].mean(1,keepdims=True)
        near=cyc(np.sum(edge*direct,-1),.013,-.043)
        d=np.interp(s0[...,1],bands,shifts[f])*.891
        sm=cyc(k,19.,26.)*cyc(k,124.,104.)
        v[...,:2]-=direct*(near*sm*d/norm(grad))[...,None]
        p[rings]=v
        if f==0:put_shape(o.data.vertices,p)
        put_shape(block.data,p)
    o.data.update()

def build(tag):
    src=BUILD/'harbor03'/'24.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    assert s['version']=='harbor03'
    Set.N=120;Set.shot=24;Set.group=s.collection
    s.frame_set(1)
    loosen(s)
    narrow(s)
    s['version']=tag;s['previous']=sha(src)
    configure(s,1080,48,'cpu')
    save(s,BUILD/tag/'24.blend')
if __name__=='__main__':
    tag=sys.argv[-1]
    assert tag.isalnum()
    build(tag)
