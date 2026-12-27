"""C23. Retain a fully articulated figure under the rotating searchlight."""
from pathlib import Path
from types import SimpleNamespace
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from pullback import arm_rig
from windcoat import marl
from sleeve_drape import overarm
from road import trainers
from dexterity import tailor
from actor import Q
from yoke import sew

def pose(a,body,d,record):
    fit=np.load(DATA/f'crouch23_{record}.npz')
    assert d['sha']==fit['uid']
    p=fit['root']
    rig=arm_rig(body.parent)
    keypose(body,fit['torso'])
    cowl=a.s.objects['Cowl']
    tilt=fit['cowl']
    for f,A in enumerate(tilt,1):
        put(cowl,f,rot=Matrix(A).to_quaternion(),sc=(.979,.941*.986,.966*.978))
        # The face turns with the hood toward the passing patrol.
        mod=Q((0,0,-17.3-2.0*ease(f,48,67)))
        old=Q((-11.14+9.521*ease(f,45,71),4.254,-4.78+4.971*sin((f-1)/12)))
        put(a.head,f,rot=mod@old)
    for j,side in enumerate('LR'):
        sign=1-2*j
        matrix=fit['wrist'+side]
        keypose(a.s.objects[side+' • wrist'],matrix)
        elbow=fit['elbow'+side]
        for i in range(120):
            rig.pose(i+1,'arm',sign,p[i,11+j],matrix[i,:3,3],(sign*.51,.63,-.363),elbow[i])
        foot=a.s.objects[side+' • instep']
        for i in range(120):
            put(foot,i+1,p[i,27+j])
            rig.pose(i+1,'leg',sign,p[i,23+j],p[i,27+j],(sign*.095,-1,0),p[i,25+j])
    a.s.frame_set(1)

def jeans(a,body):
    o=a.s.objects['Hip']
    fabric=o.data.materials[0]
    hide(o)
    def tense(i,t,v):
        x,y,z=v
        # A single unbroken cloth panel stretches around the hip in a squat.
        return (x,y+(.00136*cos(4*t-44*z)+.00175*sin(43*z+6*t))*ease(y,.01,.101),
                z-.00349*cos(3*t)*ease(-z,.018,.138))
    rows=[(-.150,.076,.052,-.046),(-.143,.124,.097,-.042),(-.129,.147,.124,-.032),
          (-.102,.167,.139,-.011),(-.068,.173,.144,-.003),(-.024,.175,.144,0),
          (.013,.164,.132,.001),(.069,.158,.113),(.106,.118,.105)]
    lathe('Selvedge • seat',rows,fabric,body,n=67,soft=2,fn=tense)
    skin=mat('Cool skin • above the shoe','b99780',.723,grain=.48,scale=177,bump=.000198)
    for ob in list(body.parent.children):
        if ob.name.startswith('Ankle'):
            ob.data.materials[0]=skin
            for v in ob.data.vertices:
                v.co.x*=1.094;v.co.y*=1.096
                v.co.z-=.015*ease(v.co.z,.743,.707)
        if not ob.name.startswith(('Cargo trousers','Stitch • leg','Turned-up hem')):continue
        for v in ob.data.vertices:
            z=v.co.z
            factor=.66+.34*ease(z,.058,.223)
            v.co.x*=factor;v.co.y*=factor
            v.co.z-=.0252*ease(z,.586,.712)
        if ob.vertex_groups and ob.vertex_groups[0].name.endswith('.L') and not ob.name.startswith('Turned-up hem'):
            ob.shape_key_add(name='At the ready')
            fold=ob.shape_key_add(name='Tuck behind the knee')
            for v in fold.data:
                z=v.co.z
                rad=1.-.175*ease(z,.274,.363)*ease(z,.537,.451)
                v.co.x*=rad;v.co.y*=rad
            for f,h in [(1,0.),(52,0.),(59,.55),(65,1.),(120,1.)]:
                fold.value=h;key(fold,f,'value')

def jersey(a,body,thread,version):
    panels=np.load(DATA/'parapet23_v1.npz')
    assert a.uid==panels['uid']
    knit,rib,seam,under=thread
    v,p,u=panels['front'].copy(),panels['lower'].copy(),panels['levels']
    for k in (v,p):
        k[:,:,2]+=.0204*cyc(k[:,:,2],.204,.027)*cyc(k[:,:,1],-.13,.02)
    # Compression under the forearm and knuckles on the front as the two
    # sleeves fold into the shadow of the knee. Leave the yoke free.
    x,y,z=p.transpose(2,0,1)
    tuck=cyc(x,-.133,.049)*cyc(-y,.022,.109)*cyc(z,.126,.34)*cyc(z,.52,.454)
    p[:,:,1]+=.093*tuck
    p[:,:,0]-=.047*cyc(x,.092,.199)*cyc(-y,-.055,.089)*cyc(z,.185,.302)*cyc(z,.48,.425)
    R,N=v.shape[:2]
    for ob in list(body.children):
        if ob.name.startswith(('Sweatshirt','Kangaroo pocket','Piping','Pocket hem','Shoulder stitch','Shoulder • overlock',
                               'Woven tag','Collar seam','Trouser cord')):hide(ob)
    polys=walls(R,N,False)
    bands=np.zeros((R-1,N),np.int32)
    bands[u[:-1]<6.1]=1
    bands[abs(u[:-1]-5.31)<.171]=2
    bands[u[:-1]>5.,0]=1;bands[u[:-1]>5.,N//2]=1
    main=mesh('Fleece • diagonal pleats',v.reshape(-1,3),polys,[knit,rib,seam],body,
              mid=bands.ravel().tolist(),smooth=True)
    main.shape_key_add(name='Supported on the left knee')
    k=main.shape_key_add(name='Duck into the shadow',from_mix=False)
    k.data.foreach_set('co',np.asarray(p,dtype='f').ravel())
    for f,value in [(1,0.),(46,0.),(52,.109),(62,.826),(68,1.),(86,.948),(120,1.)]:
        k.value=value;key(k,f,'value')
    subdiv(main,1)
    thick(main,.0031)
    print('Knit',v.shape,len(main.data.polygons),flush=True)

def balaclava(a,thread):
    knit,rib,seam,under=thread
    cowl=a.s.objects['Hood • pull back']
    edge=a.s.objects['Rolled hood seam']
    neck=a.s.objects['Gathered collar']
    cowl.data.materials[0]=knit
    cowl.data.materials[1]=under
    edge.data.materials[0]=rib;neck.data.materials[0]=knit
    # Short folds under the occipital curve, cutting across the face of the
    # hood. Preserve the opening specified by the three old pull-back keys.
    z0=np.asarray([p.co[:] for p in cowl.data.vertices]).reshape(-1,72,3)
    u=np.arange(len(z0))[:,None]/(len(z0)-1)
    t=np.arange(72)[None,:]*pi2/72.
    fold=.0061*np.cos(4.*t+16.*u+.702*np.sin(9*t-11*u))
    fold+=.0031*np.sin(7*t-12.*u)+.00275*np.cos(8.73*t+16.*u)
    fold+=.0064*np.sin(9.*t-5.*u)*cyc(-np.cos(t),-.02,.61)
    fold+=.00184*np.cos(t)**84
    burn=cyc(u,.044,.279)
    w=np.minimum(1.,np.maximum(.0,u*1.4))
    shift=np.stack([fold*np.sin(t),fold*w+.00513*np.sin(3.188*t+35.*u),fold*np.cos(t)],axis=2)
    shift*=.421*burn[:,:,None]*cyc(u,.998,.711)[:,:,None]
    def eased(xyz):
        a=xyz.copy()
        for _ in range(5):
            u0=(np.roll(a,1,0)+np.roll(a,-1,0))*.5
            v0=(np.roll(a,1,1)+np.roll(a,-1,1))*.5
            a+=.666*cyc(u,.018,.269)[:,:,None]*cyc(u,.969,.818)[:,:,None]*(.44*u0+.56*v0-a)
        return a+shift
    tucks=cyc(np.sin(t),-.46,.73)*cyc(u,.083,.348)*cyc(u,1.,.779)
    sharp=.00682*np.cos(t*9.-7.*u+.711*np.sin(7*t+8.*u))*tucks
    sharp+=.00428*np.sin(6.*t+25.*u)*tucks
    shift+=.337*np.stack([sharp*np.sin(t),sharp*w,sharp*np.cos(t)],axis=2)
    for shape in cowl.data.shape_keys.key_blocks:
        xyz=np.array([p.co[:] for p in shape.data]).reshape(z0.shape)
        shape.data.foreach_set('co',np.asarray(eased(xyz),dtype='f').ravel())
    # A double flat-felled top seam follows the outer crown down the nape.
    cp=eased(z0)
    for side in (-1,1):
        seq=np.r_[cp[1:17,0],cp[16:8:-1,36]]
        seq[:,0]=np.convolve(np.pad(seq[:,0],(1,1),mode='edge'),[.23,.54,.23],mode='valid')+side*.00291
        seq[:,1]+=.00163
        line('Hood • outer stitching',seq,.000986,seam if side>0 else rib,cowl.parent,roundness=1)

def shoes(a,body):
    trainers(a,body)
    # Broad light sidewall in the rain, as in the reverse angle on C24.
    rubber=mat('Chalk • brushed sole','d6dcdf',.689,grain=.528,scale=211,bump=.000461)
    edge=mat('Chalk • shoulder','9da7a9',.581,grain=.467,scale=358,bump=.000341)
    grey=mat('Serrated grip','393e3f',.745,grain=.521,scale=375,bump=.000361)
    for side in 'RL':
        foot=a.s.objects[side+' • instep']
        for ob in foot.children:
            if side=='L' and ob.name.startswith(('Toe box','Rolled collar','Pull loop','Tongue','Heel edging','Eyelet','Flat lace','Heel tab')):
                ob.scale.z*=.798
                ob.location.z=.798*ob.location.z-.0103
            if ob.name.startswith('White midsole'):
                ob.data.materials[0]=rubber;ob.data.materials[1]=edge
            if ob.name.startswith(('Tread','Lugs')):ob.data.materials[0]=grey

def stage(version,spp):
    name='r64e'
    original=BUILD/name/'23.blend'
    bpy.ops.wm.open_mainfile(filepath=str(original),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    Set.N=s.frame_end;Set.group=s.collection;Set.shot=23
    s.frame_set(1)
    head=s.objects['Expression | nagi'].parent
    body=head.parent
    a=SimpleNamespace(n=23,N=120,s=s,head=head,gain=.81,uid=sha(original),input=name)
    d=dict(np.load(DATA/'cloth_23_r64e.npz'))
    assert d['sha']==a.uid
    with group('Cold rain • watch'):
        pose(a,body,d,'g13')
        jeans(a,body)
        thread=marl(a)
        jersey(a,body,thread,version)
        overarm(a,body,thread[0])
        sew(a,body)
        balaclava(a,thread)
        shoes(a,body)
        tailor(a,d)
    s.frame_set(1)
    s['underlying_scene']=name
    s['version']=version
    s['actor_fit']='OpenCV polar crease directions, tracked elbow and knee'
    configure(s,1080,spp,'cpu')
    save(s,BUILD/version/'23.blend')

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    stage(args[0],int(args[1]))
