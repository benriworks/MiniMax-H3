"""Finishing the lit, head-on shot with moving eyelids and softer folds."""
from cvplayer import *
from hall_wash import channel,adjust,regrade,set_value,bounce,dim

def canthus(s,j,level):
    side='RL'[j]
    g=2.**-s.view_settings.exposure
    ob=s.objects['Sclera and cornea • '+side]
    skull=ob.parent
    bs=channel(ob.data.materials[0].name)
    t=bs.id_data
    c=next(q for q in t.nodes if q.type=='VALTORGB').color_ramp
    palette=['050304','070508','0e0809','25171a','16090b','10090b','171213','433033','613d41','856369','5b4145']
    for e,col in zip(c.elements,palette):e.color=color(col)
    data=np.empty((120,15,27,3),'f')
    for f,b in enumerate(ob.data.shape_keys.key_blocks):
        b.data.foreach_get('co',data[f].ravel())
    tissue=mat('Canthus • inside margin','6e3434',.417,.043,.137*g,grain=.33,scale=1261,bump=.000166)
    light=mat('Canthus • glint','fae4c7',.221,.131,1.172*g,alpha=.711)
    ball0=np.linspace(.71,1.,22)
    height=np.linspace(0.,1.,11)
    upper,lower=(curve(data[:,z],201)[:,np.rint(200.*ball0).astype(int)] for z in [0,-1])
    cap=cyc(ball0,.767,.978)+.03*np.sin(np.pi*3*ball0)
    cap=np.maximum(.011,cap)
    y=np.sin(height[:,None]*pi)*np.sin((ball0[None,:]-.71)/.29*pi)
    block=lower[:,None]+(upper-lower)[:,None]*cap[None,None,:,None]*height[None,:,None,None]
    block[:,:,:,1]-=.000333+.000837*y
    surface('Medial canthus • '+side,block,grid(len(ball0),len(height)),tissue,skull,level=1)
    contour=block[:,7,10:18].copy()
    contour[:,:,1]-=.000187
    contour[:,:,2]+=.000122
    aspect=norm(upper-lower).max(1)
    line=np.sin(np.linspace(.0,pi,8))**.861
    radius=.000246*line[None]*cyc(aspect[:,None],.0012,.0048)
    radius=np.maximum(.000003,radius)
    trace('Inner eyelid • pinpoint '+side,contour,radius,light,skull)
    # Slightly broader upper root with the thicker end at the outer corner.
    ob=s.objects['Tarsal margin • '+side]
    pts=np.empty((27,6,3),'f')
    abscissa=np.linspace(0.,1.,27)
    for f,b in enumerate(ob.data.shape_keys.key_blocks):
        b.data.foreach_get('co',pts.ravel())
        center=pts.mean(1,keepdims=True)
        w=1.+cyc(abscissa,.849,.079)*cyc(aspect[f],.0014,.005)*.773
        under=center+(pts-center)*w[:,None,None]
        under[:,:,1]-=.000131
        under[:,:,2]-=.000186*cyc(abscissa,.854,.169)[:,None]
        b.data.foreach_set('co',np.float32(under.ravel()))
        if not f:ob.data.vertices.foreach_set('co',np.float32(under.ravel()))
    ob.data.update()
    # The dark scar and the small catchlight should not form a continuous stripe.
    bs=channel('Tear meniscus')
    set_value(bs,'Emission Strength',.746*g)
    set_value(bs,'Alpha',.627)
    set_value(bs,'Emission Color',color('fae5dd'))

def cuff(s,level):
    # Keep the turned edge and its stitched rows. Alternate broad folds inside
    # the elbow crease and small ripples towards the forearm.
    ob=s.objects['Fleece • folds 1']
    p=np.empty((212,48,3),'f')
    ob.data.vertices.foreach_get('co',p.ravel())
    x,y,z=p.transpose(2,0,1)
    d=np.arctan2(y,x)
    r=np.hypot(x,y)
    k=np.arange(-8,9)
    weights=np.exp(-.5*(k/3.51)**2);weights/=weights.sum()
    broad=sum(q*np.roll(r,i,0) for q,i in zip(weights,k))
    broad=.471*broad+.187*(np.roll(broad,1,1)+np.roll(broad,-1,1))+.0775*(np.roll(broad,2,1)+np.roll(broad,-2,1))
    gate=cyc(z,.1145,.165)*cyc(z,.446,.399)
    pinch=np.zeros_like(r)
    for j,(h,amp,rx,ry) in enumerate([(.152,.0026,-.018,.037),(.184,.0032,-.005,.029),(.238,.00318,-.009,.027),
            (.279,.00393,-.023,.022),(.317,.00424,-.027,.017),(.351,.00411,-.041,.032),(.391,.0038,-.031,.014),(.426,.00251,.019,-.018)]):
        wave=z-h+rx*np.sin(d+.112*j)+ry*np.cos(d-.021*j)
        f=.572+.319*np.sin(d+1.841*j)+.1*np.cos(d*2.+j)
        pinch+=f*amp*(.92*np.exp(-((wave+.0073)/.00683)**2)-np.exp(-(wave/.0051)**2))
    q=gate*(.775*(broad-r)+pinch)
    q=np.minimum(q,.00239)
    x+=q*np.cos(d);y+=q*np.sin(d)
    ob.data.vertices.foreach_set('co',p.ravel())
    ob.data.update()
    adjust('Twin needle • faded cotton',(1.237,1.242,1.21),.859,.139,.078)
    adjust('Grey piping • sleeve head',(1.316,1.33,1.343),.716,.191,.041)
    dim(s,[('The corridor behind the raised hood',.548)])
    bounce(s,'The diffuse glow above the arch',(.452,-.293,1.531),(.162,-.477,.761),'cedce4',8.73,.494,(3,4),.213,.417)
    bounce(s,'Inside of the glove',(-.313,-1.079,.704),(-.097,-.356,.762),'d3cdc9',2.117,.369,(8,),.169,.313)

def shoulder(s):
    # Follow the protracted left shoulder into the hollow under the hood.
    # The cap turns towards the chest. Preserve the elbow weights and cuff.
    ob=s.objects['Fleece • folds 1']
    rig=ob.modifiers[0].object
    name=ob.vertex_groups[0].name
    assert name=='Upper arm.L'
    s.frame_set(56)
    bone=rig.pose.bones[name]
    M=np.array(rig.matrix_world@bone.matrix@bone.bone.matrix_local.inverted()@rig.matrix_world.inverted()@ob.matrix_world)
    shift=np.linalg.inv(M[:3,:3])@np.array([-.036,.071,.0243])
    assert shift[2]<-.042
    p=np.empty((212,48,3),'f')
    ob.data.vertices.foreach_get('co',p.ravel())
    x,y,z=p.transpose(2,0,1)
    t=np.arctan2(y,x)
    # One long oblique seam and two shorter compression creases.
    h=z+.013*np.sin(t-.23)+.00374*np.cos(2.*t+z*12.)
    roll=.00591*np.exp(-((h-.032)/.033)**2)
    roll+=.00424*np.exp(-((h-.051)/.0094)**2)-.00231*np.exp(-((h-.067)/.0062)**2)
    roll+=.00391*np.sin(5.*t+.48)*cyc(z,.18,.049)*cyc(z,-.04,.027)
    pull=cyc(z,.106,-.069)
    x+=roll*np.cos(t);y+=roll*np.sin(t)
    p+=pull[:,:,None]*shift[None,None,:]
    ob.data.vertices.foreach_set('co',p.ravel())
    ob.data.update()
    print('FITTING',shift,flush=True)
    s.frame_set(1)

def apply(s,level):
    for j in range(2):canthus(s,j,level)
    cuff(s,level)
    if level>=14:shoulder(s)
    b=channel('Saline • edge')
    socket(b,'Emission Strength',.511*2**-s.view_settings.exposure)
    adjust('Running through the clasp',(1.346,1.139,1.136),.774,.14)
    s.camera.data.dof.aperture_fstop=5.646
    if level>=15:
        import damp_jersey
        damp_jersey.apply(s,level)
    s.frame_set(1)
