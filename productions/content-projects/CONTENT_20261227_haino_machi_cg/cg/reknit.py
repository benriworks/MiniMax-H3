"""Fit the last courses of each POV sleeve to its planted or turning wrist.

The old rib and glove trim were separately posed tubes. Here the fleece,
ribbing, return and lining use consecutive loops of the same mesh. The
exposed palm and fingertip animation is retained. Save a new take.
"""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from rooftop_view import DIR,EARLY
from cuff_geometry import sides
from neckline import readco,writeco
from counterlight import principal

# Forearm bind distances in mm. The end bends inwards, behind the hand.
PROFILE=[
 (85,46.4),(82,48.8),(79,50.6),(76,51.6),(72,51.1),(68,49.4),
 (65,47.1),(63,45.4),(61,43.5),(59.5,41.4),(58,41.1),(56,43.1),
 (53,43.6),(50.5,41.7),(49,40.5),(48.4,40.2),(47.6,40.94),(46.5,40.98),
 (45.7,40.13),(43,40.1),(40,39.9),(37,39.8),(33,39.6),(29,39.4),
 (25,39.15),(21,38.9),(17,38.7),(13,38.25),(9,37.9),(6,37.7),
 (4.2,37.6),(3.3,37.3),(2.6,36.85),(2.24,36.12),(2.36,35.22),
 (2.9,34.81),(4.2,34.64),(7,34.65),(11,34.68),(16,34.7),(21,34.8)]
# The outer transition uses the centreline of each arm. Close to the wrist
# the section orientation progressively follows the back of the hand.
def profile(T,bind,side,support):
    N=T.shape[0]
    L=len(PROFILE)
    A=np.arange(48)[None,None,:]*(np.pi/24)
    v=bind[-L:][None,:,:,:]*1000.
    z0,r0=np.array(PROFILE,dtype=float).T
    z0=z0[None,:,None]
    r0=r0[None,:,None]
    s=1 if side==1 else -1
    phase=s*(.24+.15*np.sin(4.*A))
    # Ease the first few loops from the existing sleeve.
    y0=T[:,2:3,1,None]
    dT=T[:,:3]
    fold=np.cos(2.*A+phase)*2.64+np.sin(3.*A+s*.79)*2.1
    wrinkle=.88*np.sin(5.*A+z0*.112+s*.35)+.69*np.cos(7.*A-z0*.096)
    radius=r0+(wrinkle+.98*np.sin(3.*A+s*.17+z0*.022))*cyc(z0,10,43)
    radius+=cyc(z0,52,75)*(1.41*np.cos(3.*A-.063*z0)+1.73*np.cos(2.*A-.049*z0+s))
    d=z0+fold*cyc(z0,17,52)
    widthX=radius*np.cos(A);widthY=radius*np.sin(A)
    body=np.stack([widthX,widthY,540.-d],axis=-1)
    # At the junction, support the existing seam and preserve non-uniform
    # spacing of the previous rings, avoiding reversal of the longitudinal axis.
    edge=bind[-L-1]*1000
    alpha=cyc(np.arange(L,dtype=float),0,9)[None,:,None,None]
    blend=1.-alpha
    body=body*alpha+v*blend
    body[:,:, :,2]=np.minimum(body[:,:,:,2],540.-d+2.5)
    for k in range(9):
        low=edge[None,:,2] if k==0 else body[:,k-1,:,2]
        body[:,k,:,2]=np.maximum(low+.56,body[:,k,:,2])
    y=-y0*z0
    natural=(body-np.array([0,0,540.]))@dT[:,None,:,:]
    # The glove is wider than it is tall. Align the turnback at the wrist
    # to avoid a stiff angled cut on the lower side.
    phi=A+np.arctan2(dT[:,0,2],dT[:,0,0])[:,None,None]
    def signed(x):return np.sign(x)*np.abs(x)**.816
    a=radius*signed(np.cos(phi))
    b=(radius-8.31)*signed(np.sin(phi))+.66
    # Centre the lining behind the closed end of the glove.
    axial=y+cyc(z0,14.,2.)*(4.5+1.14*np.sin(3.*A+s*.7)-(-y0*2.24))
    axial=np.where((np.arange(L)>=35)[None,:,None],4.5+(z0-2.24)*1.68,axial)
    axial=axial+0.*a
    final=np.stack([a,axial,b],-1)
    front=cyc(y,147.,11.)
    front[:,35:,:]=1.
    co=(1.-front[...,None])*natural+front[...,None]*final
    # Flatten the underside into a broad patch just above the membrane.
    # The angle of the wrist changes again as Nagi draws up her knees.
    # Compute the load in world space. Modify the cross section in hand
    # coordinates, preserving the fingertip keys and the turnback.
    normal=support[:,:3]
    def floor_height():
        h=np.einsum('fijk,fk->fij',co,normal)+support[:,3,None,None]*1000.
        return h.min((1,2))
    low=floor_height()
    assert (normal[low<14.,2]>2.4).all()
    load=1.41*np.logaddexp(0.,(3.35-low)/1.41)/np.maximum(normal[:,2],2.4)
    # The lining remains closer to the glove. A softer load on its
    # smaller radius preserves the air gap over the lowest knuckle.
    pressure=cyc(-b,23.81,28.62)*cyc(z0,74.,37.)
    co[...,2]+=load[:,None,None]*pressure
    print('Sleeve floor',side,low.min(),floor_height().min(),'mm, underside deflection',load.max(),flush=True)
    assert floor_height().min()>1.55
    rest=co@np.linalg.inv(dT)[:,None,:,:]
    rest[...,2]+=540.
    out=np.broadcast_to(bind,(N,)+bind.shape).copy()
    out[:,-L:]=rest*.001
    assert np.isfinite(out).all()
    return out.reshape(N,-1,3)


def yarn():
    from atmos import mathop,variation,blend,ramp
    m=mat('Binding • rolled wool','4d535b',.91,.008,luster=.091)
    t=m.node_tree
    bs=principal(m)
    tex=newnode(t,'ShaderNodeAttribute',(-2100,600))
    tex.attribute_name='Bound yarn'
    p=tex.outputs['Vector']
    split=newnode(t,'ShaderNodeSeparateXYZ',(-1877,600))
    t.links.new(p,split.inputs[0])
    angle=mathop(t,'ARCTAN2',split.outputs[1],split.outputs[0],(-1629,673))
    dist=mathop(t,'MULTIPLY',angle,91.,(-1379,673))
    rib=mathop(t,'COSINE',dist,None,(-1155,673))
    ridge=mathop(t,'MULTIPLY',rib,.49,(-964,684))
    high=mathop(t,'ADD',ridge,.5,(-783,684))
    fibres=variation(t,p,547.,3.5,.716,(-1666,296))
    broad=variation(t,p,47.,3.24,.71,(-1681,-65))
    ground=ramp(t,high,[(0,'353336'),(.31,'464243'),(.6,'53504e'),(1.,'5a5a58')],(-568,619))
    grain=ramp(t,fibres,[(.196,'4c4442'),(.43,'928587'),(.677,'efe5dd'),(.9,'ffffff')],(-1300,249))
    lint=ramp(t,broad,[(.208,'4d4542'),(.479,'9a9290'),(.74,'ffffff')],(-1290,-65))
    tone=blend(t,ground,lint,.59,(-212,634),'MULTIPLY')
    tone=blend(t,tone,grain,.69,(28,528),'MULTIPLY')
    bump=newnode(t,'ShaderNodeBump',(60,172))
    disp=mathop(t,'ADD',mathop(t,'MULTIPLY',high,.384,(-516,264)),fibres,(-245,196))
    socket(bump,'Strength',.428);socket(bump,'Distance',.000472)
    t.links.new(disp,bump.inputs['Height'])
    t.links.new(bump.outputs[0],bs.inputs['Normal'])
    t.links.new(tone,bs.inputs['Base Color'])
    socket(bs,'Specular IOR Level',.137)
    socket(bs,'Sheen Weight',.134)
    bs.location=(353,510)
    next(o for o in t.nodes if o.type=='OUTPUT_MATERIAL').location=(711,480)
    return m

def sew(s,n,record):
    m=yarn()
    support=[]
    for f in range(1,len(record)+1):
        s.frame_set(f)
        support.append([list(s.objects[side+' • wrist'].matrix_world[2]) for side in 'RL'])
    support=np.array(support)
    s.frame_set(1)
    for side in (0,1):
        items=sides(s,side)
        for name in ('cuff','edge','elastic'):hide(items[name])
        sleeve=items['sleeve']
        g=sleeve.data
        assert not g.shape_keys and len(g.vertices)==48*269
        src=readco(g.vertices).reshape(-1,48,3)
        assert len(g.polygons)==48*268+2
        co=profile(record[:,side],src,side,support[:,side])
        T=np.tile(np.arange(48)*np.pi/24.,(269,1))
        d=src[:,:,2].copy()
        d[-len(PROFILE):,:]=.54-np.array(PROFILE)[:,:1]*.001
        a=T+.011*np.sin(4.*T+31.*d)+.0128*np.sin(46.*d)+side*.01
        pos=np.stack([np.cos(a)*.039,np.sin(a)*.039,d*1.75],axis=-1)
        attr=g.attributes.new(name='Bound yarn',type='FLOAT_VECTOR',domain='POINT')
        attr.data.foreach_set('vector',pos.astype('f').ravel())
        g.materials.append(m)
        # The continuous shell is 48 vertices per course, for every material.
        for p in g.polygons:
            i,l=divmod(p.index,48)
            k=i-(269-len(PROFILE))
            if k<0:continue
            if i==268:p.material_index=0 if l==0 else 2
            elif k<14:p.material_index=int(k==11 or (k<7 and l in (20,44)))
            elif k>=35:p.material_index=2
            else:p.material_index=3
        writeco(g.vertices,co[0]);g.update()
        morph(sleeve,co)
        sleeve['Rows']='Fleece, rolled edge and ribbing share 48 vertices at every join'
        sleeve['Cuff start']=48*(269-len(PROFILE)+14)
    # Soften the return light across the fingers, warm the sleeve highlights.
    light=s.objects['Far brickwork'].data
    light.color=tuple(color('ffc69e')[:3])
    for name,strength in [('Temperature • fingertips',.252),('Nail • pearl',.21)]:
        bs=principal(bpy.data.materials[name])
        socket(bs,'Subsurface Weight',strength)
        socket(bs,'Subsurface Radius',(1.,.45,.28))
        socket(bs,'Subsurface Scale',.00129)
        socket(bs,'IOR',1.414)
    joint=principal(bpy.data.materials['Joint creases'])
    socket(joint,'Emission Color',color('ca8f81'))
    socket(joint,'Emission Strength',.039)
    s.frame_set(1)
    s['wrists']='Continuous sleeves from measured wrist transforms'
    s['retained_pose']=EARLY[n]

def build(n,tag,sky=False):
    src=BUILD/EARLY[n]/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    Set.N=120;Set.shot=n;Set.group=s.collection
    s.frame_set(1)
    if n==1:
        from takeoff_cloth import takeoff
        takeoff(s)
    else:
        survey=np.load(DIR/f'wrists-{n}-{EARLY[n]}.npz')
        assert survey['source']==sha(src)
        sew(s,n,survey['matrices'])
    if sky:
        from evening_glow import twilight,afterglow
        twilight(s,n)
        afterglow(s,n)
    s['version']=tag
    s['provenance']=sha(src)
    configure(s,1080,{1:34,2:39,3:36}[n],'cpu')
    save(s,BUILD/tag/f'{n:02d}.blend')

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for row in args:
        n,tag,*sky=row.split(':')
        assert int(n) in EARLY and tag.isalnum()
        build(int(n),tag,bool(sky))
