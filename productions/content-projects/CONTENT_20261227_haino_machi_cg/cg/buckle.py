"""C26. Head of the sentry below the gantry, fitted in the same 3-D camera.

The dislodged mask has an independent position on the concrete. The near
webbing and its fittings follow the helmet. Preserve both the camera and
Nagi's approach. No images or compositing planes are added to the scene.
"""
from pathlib import Path
import sys
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parent))
from look_back import *
from atmos import blend
from anatomical import pinna

OUT=DATA/'sentry26'
def recline(s,head):
    pose=np.load(OUT/'pose03.npz')
    src=np.load(OUT/'drain7.npz')
    assert pose['prior']==sha(OUT/'drain7.npz')
    assert pose['source']==sha(OUT/'observed02.npz')
    assert src['scene']==sha(BUILD/'drain7'/'26.blend')
    assert np.allclose(head.matrix_world,src['head'],atol=2e-6)
    mask=s.objects['Dislodged respirator']
    physical=mask.matrix_world.copy()
    neck=s.objects['Neck']
    change=Matrix(pose['head'])@head.matrix_world.inverted()
    relative=neck.matrix_world.inverted()@change@neck.matrix_world
    # The cowl bends from the sternum, rather than travelling with the head.
    for v in neck.data.vertices:
        v.co=v.co.lerp(relative@v.co,ease(v.co.z,.458,.565))
    neck.data.update()
    # The original pose has a hold key on every frame. Offset the rest
    # frame so those keys still work when the editor changes the shot.
    head.matrix_parent_inverse=head.parent.matrix_world.inverted()@Matrix(pose['head'])@head.matrix_basis.inverted()
    bpy.context.view_layer.update()
    assert np.allclose(head.matrix_world,pose['head'],atol=.00002)
    mask.matrix_parent_inverse=head.matrix_world.inverted()@physical@mask.matrix_basis.inverted()
    bpy.context.view_layer.update()
    assert np.allclose(mask.matrix_world,physical,atol=.000001)
    s['Sentry • position']=sha(OUT/'pose03.npz')

def skin_field(o):
    # The base skull and fitted orbital patch share one continuous shader.
    # Fall off along the temple before reaching the original UV perimeter.
    m=o.data.materials[0]
    assert m.users==1
    for p in o.data.polygons:
        if p.material_index==1:p.material_index=0
    v=read(o.data.vertices)
    f=o.data.attributes['Portrait falloff']
    k=np.empty(len(v),'f')
    f.data.foreach_get('value',k)
    x,y,z=v.T
    x=abs(x)
    k*=cyc(y,-.019,-.067)*cyc(x,.079,.053)
    k[EDGE]=0.
    f.data.foreach_set('value',k)
    t=m.node_tree
    layer=next(n for n in t.nodes if n.type=='MIX_RGB' and n.inputs[0].is_linked
               and n.inputs[0].links[0].from_node.type=='ATTRIBUTE')
    layer.inputs[1].default_value=color('926e5c')
    bs=principal(m)
    a=(x-.031+.00171*np.sign(v[:,0]))
    def oval(u,h):return np.exp(-(a/u)**2-((z-.042)/h)**2)
    deep=(.461*oval(.023,.0083)+.091*oval(.03,.012)) * cyc(y,-.04,-.067)
    beard=(.36*cyc(z,-.006,-.052)+.25*cyc(y,-.023,.012))*cyc(z,.047,-.011)
    temple=.63*cyc(y,-.041,-.019)*cyc(z,.019,.046)+.26*cyc(y,.011,.046)
    for i,(label,weight,pigment) in enumerate([
        ('Lid penumbra',deep,'321f1e'),('Shaved jaw',beard,'372e29'),('Cropped temple',temple,'190f10')]):
        attr=o.data.attributes.new(name=label,type='FLOAT',domain='POINT')
        attr.data.foreach_set('value',np.array(np.clip(weight,0,.976),dtype='f'))
        node=newnode(t,'ShaderNodeAttribute',(-785,2360+i*259));node.attribute_name=label
        pin=bs.inputs['Base Color']
        t.links.new(blend(t,pin.links[0].from_socket,pigment,node.outputs['Fac'],(-414,2317+i*271)),pin)
    socket(bs,'Specular IOR Level',.243)
    socket(bs,'Roughness',.538)
    socket(bs,'Sheen Weight',.021)
    for n in t.nodes:
        if n.type=='BUMP':socket(n,'Distance',.00059)
    o.data.update()

def visage(s,head):
    face=s.objects['Expression | runner']
    for name in ('Breeze','Short cut • underlayer','Lashes L','Lashes R'):
        hide(s.objects[name])
    skin_field(face)
    # The outer helix and bowl use the high density layout of the close-up;
    # refit them to the broader temple and the rim of this steel helmet.
    pinna(SimpleNamespace(n=35,doctor=False,skull=head),'Sentry • auricle')
    for ob in head.children:
        if not ob.name.startswith('Pinna • modelled'):continue
        d=-1 if ' R' in ob.name else 1
        from auricle26 import shape_ear
        shape_ear(ob,d)
    earmat=bpy.data.materials['Sentry • auricle']
    e=principal(earmat)
    nt=earmat.node_tree
    # Soft bounce from the practical lights penetrates the thinner rim.
    pigment=newnode(nt,'ShaderNodeAttribute',(-887,1260))
    pigment.attribute_name='Concha falloff'
    soft=blend(nt,'2e2020','c19389',pigment.outputs['Fac'],(-421,1026))
    nt.links.new(soft,e.inputs['Emission Color'])
    nt.links.new(blend(nt,e.inputs['Base Color'].links[0].from_socket,soft,.512,(-298,1190)),e.inputs['Base Color'])
    socket(e,'Roughness',.544)
    socket(e,'Specular IOR Level',.219)
    socket(e,'Emission Color',color('74332a'))
    socket(e,'Emission Strength',.119)
    bpy.context.view_layer.update()
    evaluated=face.evaluated_get(bpy.context.evaluated_depsgraph_get())
    co=read(evaluated.data.vertices).copy()
    rng=np.random.default_rng(658213)
    hair=[mat('Sentry • dark '+c,c,.644,grain=.164,scale=904,bump=.000077)
         for c in ('0c1113','100f0f','171410','231d19','28231b','3b352b')]
    for m in hair:socket(principal(m),'Specular IOR Level',.168)
    def strands(name,q,r,fraction=.5):
        a,b=q.shape[:2]
        wi=np.sin(np.linspace(.2,pi,b))**fraction
        wi[0]=.76
        g=rng.choice(len(hair),a,p=np.array([.212,.24,.219,.186,.094,.049]))
        return fibre_field('Sentry • '+name,head,q,rng.uniform(.72*r,1.22*r,(a,1))*wi[None,:],hair,g)
    def contact(a,b,axis='eye'):
        origin=(a,-.18,b) if axis=='eye' else (.16,a,b)
        hit,pt,n,_=evaluated.ray_cast(V(origin),V((0,1,0) if axis=='eye' else (-1,0,0)))
        assert hit,(a,b,axis)
        return np.array(pt),np.array(n)
    # Very short swept lashes; the eyelid is closed and retains its crease.
    upper=co[EYES[1][0]]
    tran=curve(upper[None],51)[0]
    path=tran+np.array([0,-.00046,.00026])
    line('Sentry • shut eyelid',path,.00087,hair[2],head,bz=False,
         radii=.13+np.sin(np.linspace(0,pi,len(path)))**.58)
    lower=curve(co[EYES[1][1]][None],51)[0]
    w=np.sin(np.linspace(0,pi,51))
    crease=[]
    for j,p in enumerate(lower[4:-6],4):
        a,n=contact(p[0],p[2]+.00255+.0038*w[j])
        crease.append(a+n*.000118)
    line('Sentry • eyelid fold',crease,.00041,mat('Sentry • fold','432922',.87),head,bz=False,
         radii=np.sin(np.linspace(.02,pi-.02,len(crease)))**.58)
    q=[]
    t=np.linspace(0,1,7)[:,None]
    for i in rng.integers(2,47,82):
        p=path[i]+rng.normal(0,.00034,3)
        mid=rng.uniform(.65,1.)
        v=np.array([.0012+.0021*(1-i/50),-.00407,-.00274])*mid*(1-.62*(i/49)**3)
        q.append(p+t*v+t*t*[.00094,-.00035,.00144])
    strands('lashes',np.array(q),.000164)
    # Sweep over the brow in the direction of the temple.
    q=[]
    for r in rng.uniform(0,1,262):
        a=.011+.043*r
        b=.0557+.0043*sin(3.74*r)+rng.normal(0,.00181)*(.557+.44*sin(pi*r))
        pt,normal=contact(a,b)
        v=np.array([.00598,.0021,.00461-.0072*r])
        v-=normal*normal.dot(v)
        q.append(pt-.00009*normal+t*v*rng.uniform(.64,1.32)+np.sin(t*pi)*normal*.00094+
                 rng.normal(0,.00038,3)*t)
    strands('brow',np.array(q),.000154)
    # Fit a short hairline directly to the side surface under the rim.
    q=[]
    for u in rng.uniform(-.042,.073,5840):
        z=.021+.028*cyc(-u,.021,.041)-.033*cyc(u,.006,.048)
        z+=rng.random()*(.077-.026*cyc(u,.032,.073)-z)
        pt,normal=contact(u,z,'side')
        v=np.array([0.,rng.uniform(.003,.009),rng.uniform(-.011,-.005)])
        v-=normal*normal.dot(v)
        if u<.012:
            v[2]*=.52+.3*float(cyc(-u,.007,.035))
        q.append(pt-normal*.00024+t*v+np.sin(t*pi)*normal*rng.uniform(.0012,.0032))
    strands('short hair',np.array(q),.000508)


def helmet(s,head):
    # A rolled edge drops over the temple. All fittings follow both its
    # contact surface and the physical thickness of the rim.
    shell=s.objects['Combat helmet']
    def notch(v):
        x,y,z=v.T
        v[:,2]-=cyc(z,.148,.085)*(.00387+.01244*cyc(y,-.067,-.021)*cyc(y,.047,-.017))
    for p in [shell,s.objects['Rubber rim']]:shape(p,notch)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    skin=shell.evaluated_get(dg)
    black=mat('Sentry • black oxide','202620',.487,.498,grain=.469,scale=246,bump=.00021)
    light=mat('Sentry • scuff','6a7673',.342,.581,grain=.511,scale=314,bump=.000131)
    for j in range(4):
        r=s.objects['Helmet stud'+('.%03d'%j if j else '')]
        d=1 if j>1 else -1
        y,z=(-.049,.115) if j%2==0 else (.056,.109)
        origin=shell.matrix_local.inverted()@V((d*.158,y,z))
        seen,a,n,_=skin.ray_cast(origin,V((-d,0,0)))
        assert seen
        n=(shell.matrix_local.to_3x3().inverted().transposed()@n).normalized()
        if n.x*d<0:n*=-1.
        p=shell.matrix_local@a
        r.location=p+n*.00131
        r.scale=(.00421,.00421,.00295)
        r.rotation_mode='QUATERNION';r.rotation_quaternion=n.to_track_quat('Z','Y')
        r.data.materials[0]=black
        tube('Sentry • washer',p-.00074*n,p+.00083*n,.00509,black,head,24,.00032)
        line('Sentry • worn edge',[p+n*.00374+V((0,i*.00128,.0006)) for i in (-1,0,1)],
             .00023,light,head,radii=(.34,1.,.34))
    for name in ('Clip.001','Strap.001','Webbing.001'):hide(s.objects[name])
    web=mat('Sentry • woven webbing','344039',.752,.043,grain=.634,scale=702,bump=.000312,luster=.126)
    binder=mat('Sentry • taped edge','1b2623',.715,.05,grain=.527,scale=606,bump=.00022)
    thread=mat('Sentry • thread','5e6456',.867,grain=.36,scale=917,bump=.000147)
    def band(label,path,w,side=True):
        pts=curve(np.asarray(path,dtype=float)[None]*.001,67)[0]
        t=unitv(np.gradient(pts,axis=0))
        n=unitv(pts-np.array([.0,.009,.012]))
        if side:n=unitv(n+[.44,0.,0.])
        r=unitv(np.cross(t,n))
        n=unitv(np.cross(r,t))
        outline=[(-1.,-.00113),(-.946,-.0021),(.946,-.0021),(1.,-.00113),
                 (1.,.00113),(.946,.00212),(.67,.00229),(.215,.00237),
                 (-.266,.00231),(-.72,.00218),(-.946,.00212),(-1.,.00113)]
        v=np.stack([pts+.001*w*a*r+b*n for a,b in outline],axis=1)
        fs=walls(len(pts),len(outline),False)
        o=mesh('Sentry • '+label,v.reshape(-1,3),[x[::-1] for x in fs],[web,binder],
             head,smooth=True,mid=np.tile([1,0,1,1,1,0,0,0,0,0,1,1],len(pts)-1))
        for d in [-1,1]:
            line('Webbing cord',pts+.001*w*.95*d*r+.00191*n,.000622,binder,head,bz=False)
            line('Webbing pick',pts+.001*w*.73*d*r+.00218*n,.000239,thread,head,bz=False)
        return pts
    band('forward strap',[(67,-49,80),(83,-52,61),(83,-47,45),(81,-42,28),(83,-36,9),(84,-32,-8)],9)
    band('rear strap',[(72,49,99),(77,53,72),(81,48,40),(87,33,3),(85,8,-11),(85,-14,-11),(84,-32,-8)],7)
    band('chin strap',[(84,-32,-6),(78,-34,-24),(70,-39,-44),(61,-44,-57),
         (49,-49,-70),(28,-57,-81),(0,-57,-76)],10,False)
    tube('Webbing • internal hanger',(.069,.045,.083),(.077,.058,.073),.00777,black,head,24,.00114)
    tube('Webbing • hinge',(.079,.043,.069),(.079,.061,.074),.00317,light,head,24,.00083)
    # A slotted adjuster, rounded tongue and keeper in the same local frame.
    b=empty('Buckle • slider',(.085,-.032,-.007),head,(-16,14,-21))
    for sign in (-1,1):
        box('Webbing • slide',(.00257,.01165*sign,0),(.00633,.0043,.025),black,b,.00196)
        box('Webbing • cross pin',(.0031,0,.01019*sign),(.00576,.0241,.00447),black,b,.00191)
    box('Webbing • tongue',(.00371,0,-.001),(.0049,.0221,.00438),black,b,.00136)
    box('Webbing • return',(.00438,0,.00387),(.00426,.0174,.00849),web,b,.00135)
    box('Webbing • catch',(.00668,0,-.00188),(.00216,.01362,.00211),light,b,.00081)
    for loc,rot in [((.085,-.049,.054),(-14,-7,-29)),((.074,-.037,-.033),(-18,20,-23))]:
        l=empty('Webbing • guide',loc,head,rot)
        box('Webbing • band',(.00012,0,0),(.0079,.02366,.00978),black,l,.00228)
        box('Webbing • magnetic face',(.00419,0,0),(.0021,.01768,.00513),light,l,.00077)

def build(tag):
    src=BUILD/'drain7'/'26.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    assert s['version']=='sideH'
    Set.N=120;Set.shot=26;Set.group=s.collection
    s.frame_set(1)
    head=s.objects['Face • runner']
    recline(s,head)
    visage(s,head)
    helmet(s,head)
    from crown_contact import press
    bpy.context.view_layer.update()
    press(s)
    glass=s.objects['Lower lens']
    hide(s.objects['Lens glint'])
    glint=bpy.data.materials['Tube under the lamp']
    line('Tube glint',[(.024,-.010,-.004),(.003,-.014,.013),(-.033,-.009,.031)],.00214,glint,glass,radii=(.06,1,.56))
    line('Feather glint',[(.026,-.009,-.005),(.007,-.013,.012),(-.028,-.010,.031)],.00072,glint,glass,radii=(.01,.71,.21))
    # The central cover has recessed slots and a rolled lip catching the light.
    can=s.objects['Filter assembly • sentry']
    alloy=mat('Sentry • tinned rim','607569',.392,.41,grain=.289,scale=343,bump=.000129)
    rubber=bpy.data.materials['Sentry • rubber']
    hoop('Intake • collar',(0.,-.0541,0.),.02089,.00174,alloy,can,(90,0,0),48)
    hoop('Intake • rolled lip',(0.,-.0457,0.),.0511,.00112,alloy,can,(90,0,0),72)
    for y in np.linspace(-.012,.012,7):
        x=sqrt(.0148**2-y*y)
        tube('Intake • slot',(-x,-.0545,y),(x,-.0545,y),.00088,rubber,can,9)
    s.frame_set(1)
    assert np.allclose(head.matrix_world,np.load(OUT/'pose03.npz')['head'],atol=.00002)
    assert np.allclose(s.objects['Dislodged respirator'].matrix_world,np.eye(4),atol=.0000012)
    s['version']=tag;s['previous']=sha(src)
    configure(s,1080,44,'cpu')
    save(s,BUILD/tag/'26.blend')
if __name__=='__main__':
    tag=sys.argv[-1]
    assert tag.isalnum()
    build(tag)
