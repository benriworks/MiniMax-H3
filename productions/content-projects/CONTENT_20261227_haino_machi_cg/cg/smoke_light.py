"""C32. The front window, reddened eyelids and a thin film of tears on the lash line."""
from cvplayer import *
from rain_iris import spots
from hall_wash import adjust,channel,set_value,dim
from ocular import mixrgb,shades
def liquid(s,j,data,level):
    # Keep the measured lower lid. Sweep a slightly thicker meniscus and
    # concentrate reflections on just a few points of the moving surface.
    side='RL'[j]
    take=data['rim'][:,j]
    for label,tube in [('Lower glint',5),('Tear lake',6)]:
        obj=s.objects[label+' • '+side]
        co=np.empty((27,tube,3),'f')
        u=np.linspace(0.,1.,27)
        for f,b in enumerate(obj.data.shape_keys.key_blocks):
            b.data.foreach_get('co',co.ravel())
            mid=co.mean(axis=1)
            wet=np.clip(take[f]/81.,0.,1.21)**1.19
            corners=cyc(u,.511,.91)
            closed=cyc(f,5,8)*cyc(f,14,11)
            if tube==5:
                w=.531+.573*corners+6.142*wet
                w*=.917+.327*np.cos(4573.*mid[:,0]+.048*f)
                w*=1.-closed*.812
                if level>=12:w*=.593+.246*corners
                offset=.000079+.00008*wet
                drop=.000052+.00012*wet
            else:
                w=1.436+1.67*corners+.318*wet
                if level>=12:w*=.398+.13*corners
                offset=.000067+.000078*wet
                drop=.000098*corners
            v=mid[:,None]+w[:,None,None]*(co-mid[:,None])
            v[:,:,1]-=offset[:,None]
            v[:,:,2]-=drop[:,None]
            b.data.foreach_set('co',np.float32(v.ravel()))
            if not f:obj.data.vertices.foreach_set('co',np.float32(v.ravel()))
        obj.data.update()
    t=s.objects['Sclera and cornea • '+side].data.materials[0].node_tree
    ramp=next(q for q in t.nodes if q.type=='VALTORGB').color_ramp
    # Redder corners and a second, very narrow band surrounding the iris.
    palette=['040304','080508','0e070a','221012','19080c','110910','1f0d14','593039','77545a','a87a78','753e48']
    if level>=12:palette=['040304','080509','0b0709','1c1012','150b0d','110b0d','171215','443039','573c41','79636b','563f44']
    for e,c in zip(ramp.elements,palette):
        e.color=color(c)
    window=next(q for q in t.nodes if q.type=='MIX_RGB' and abs(q.location.x+703)<1)
    window.inputs[2].default_value=color('26262c')
    spots(s,j,data['reflections'][:,j],32)
    axis=s.objects['Corneal axis • '+side]
    # A very small adjustment of the aperture towards the end of the shot.
    for f in range(1,121):
        s.frame_set(f)
        a=axis.scale.copy()
        a.x*=.962 if j else .955
        a.y*=.948 if j else .934
        axis.scale=a;key(axis,f,'scale')

def finish(s,level):
    path=DATA/'window_track_32.npz'
    u=np.load(path)
    for j in (0,1):liquid(s,j,u,level)
    s['Window and meniscus']=sha(path)
    gain=2.**-s.view_settings.exposure
    b=channel('Tear meniscus')
    socket(b,'Emission Color',color('f5d2be'));socket(b,'Emission Strength',.893*gain)
    socket(b,'Alpha',.678)
    b=channel('Lower lid • wet tissue')
    socket(b,'Emission Color',color('982d35'));socket(b,'Emission Strength',.142*gain)
    socket(b,'Roughness',.294);socket(b,'Specular IOR Level',.096)
    # A little light on the tragus close to the dark webbing.
    ear=s.objects['Pinna • modelled L']
    b=channel('Pinna • skin')
    t=b.id_data
    attr=ear.data.attributes['Concha falloff']
    w=np.empty((34,68),'f')
    attr.data.foreach_get('value',w.ravel())
    q=np.linspace(.001,1.,31)[:,None]
    u=np.arange(68)[None,:]*np.pi/34.
    x,y=q*np.sin(u),q*np.cos(u)
    w[:31]-=np.cos(q*18.+y*43.)*.048
    rim=np.exp(-((q-.552)/.132)**2)
    w[:31]+=.372*rim+.577*np.exp(-((x+.482)/.207)**2-((y+.194)/.222)**2)
    w[:31]+=np.exp(-((y-.211-.058*x)/.121)**2-((x+.193)/.381)**2)*.511
    w[:31]+=.254*cyc(-y,.493,.911)
    w[:31]=np.clip(w[:31],.013,1.197)
    attr.data.foreach_set('value',w.ravel())
    glow=b.inputs['Emission Color'].links[0].from_node
    for k,c in zip(glow.color_ramp.elements,['0a100e','35261d','645646','92897d','dcd5bb']):
        k.color=color(c)
    socket(b,'Emission Strength',.391*gain)
    adjust('Pinna • skin',(1.21,.919,.971))
    # Silver light grazes the edge of the mask, separate from the warm flash.
    b=channel('The worn seal • nitrile')
    socket(b,'Roughness',.581);socket(b,'Specular IOR Level',.172)
    socket(b,'Emission Strength',.051)
    b=channel('Running through the clasp')
    socket(b,'Emission Color',color('365569'));socket(b,'Emission Strength',.348*gain)
    socket(channel('Latch • dark nickel'),'Emission Strength',.587)
    if level>=12:touch(s,level)
    s.frame_set(1)

def touch(s,level):
    from knit_shadows import fitted
    from hall_wash import bounce
    gain=2.**(-s.view_settings.exposure)
    adjust('Lower lid • wet tissue',(.571,.857,.881),.493,.118,.039*gain)
    b=channel('Lower lid • wet tissue');socket(b,'Emission Color',color('613336'))
    b=channel('Pinna • skin')
    socket(b,'Emission Strength',.224*gain)
    glow=b.inputs['Emission Color'].links[0].from_node
    for q,c in zip(glow.color_ramp.elements,['1e1c17','4a3831','61554a','74675a','b7b5a1']):
        q.color=color(c)
    ear=s.objects['Pinna • modelled L']
    v=ear.data.attributes['Concha falloff']
    a=np.empty(len(v.data),'f');v.data.foreach_get('value',a)
    v.data.foreach_set('value',np.float32(a*.739+.147))
    ear.data.update()
    # The region from the brow to the shoulder is lit by an overhead diffuser.
    # Keep a stronger light below the eye for the instant it closes.
    b=channel('Dermis • nagi')
    t=b.id_data
    for k in t.nodes:
        if k.type=='MATH' and k.operation=='MULTIPLY':
            if abs(k.location.x+1848)<1. and abs(k.location.y+8242)<1:k.inputs[1].default_value=.333
            if abs(k.location.x+2265)<1. and abs(k.location.y+8027)<1:k.inputs[1].default_value=.067
        if k.type=='VALTORGB' and abs(k.location.y+6421)<1:
            for m,c in zip(k.color_ramp.elements,['302421','352421','553c2f','654c40','7d6957','735c45']):
                m.color=color(c)
    # Wet sheen hugs the cheek and glimmers around the lower margin. It
    # follows local facial triangles even after the front camera moves in.
    data=np.load(DATA/'eyelid_32_stand10.npz')
    cheek=data['points']
    coords=(((1034,357,1686),(1036,1035,1687)),((1047,1048,330),(330,1047,1048)),
            ((1366,1183,337),(337,1366,1183)))
    glints=mat('Saline • edge','ebc8a7',.152,.291,.818*gain,alpha=.697)
    meniscus=mat('Saline • film','b18771',.129,.274,.267*gain,alpha=.209)
    curve0=np.linspace(.0,1.,15)[None,:,None]
    pigment=s.objects['Reconstructed skull • OpenCV']
    for i,(start,end) in enumerate(coords):
        first=cheek[:,start].mean(axis=1,keepdims=True)
        last=cheek[:,end].mean(axis=1,keepdims=True)
        if i:
            first=cheek[:,start[0:2]].mean(axis=1,keepdims=True)
            last=.6*first+.4*cheek[:,[end[0]]]
        g=(1.-curve0)*first+curve0*last
        v=unitv(np.cross(cheek[:,start[1]]-cheek[:,start[0]],cheek[:,start[2]]-cheek[:,start[0]]))
        v*=np.where(v[:,1:2]<0.,1.,-1.)
        if not i:v=np.repeat(np.array([[.212,-.915,-.321]]),len(v),axis=0)
        loop=np.sin(pi*curve0[0,:,0])
        arc=np.arange(1,121)[:,None]
        g+=.00022*v[:,None]
        flight=.108+.892*cyc(arc,19.,93.)
        sparkle=.337+.663*(.5+.5*np.cos(arc*.129-1.54*i))
        thick=(.00041 if i==0 else .000292)*flight*(.282+.781*loop[None,:])
        if i==1:thick*=.811
        oil=trace('Sheen on the cheek',g,thick*1.376,meniscus,pigment,k=7)
        oil.visible_shadow=False
        cuts=.69+.576*np.sin(curve0[0,:,0]*9.172)
        rays=thick*cuts*(.526+.471*sparkle)
        trace('Fractured window',g+v[:,None]*thick[:,:,None],rays,glints,pigment,k=5).visible_shadow=False
    # Ease the thick fabric where it gathers above the raised knee. Preserve
    # the front contact and the hem seam by limiting the falloff to the side.
    coat=s.objects['Sweatshirt']
    r=np.arange(109)
    for vertices in fitted(coat):
        p=np.empty((109,96,3),'f')
        vertices.foreach_get('co',p.ravel())
        x,y,z=p.transpose(2,0,1)
        mix=cyc(x,.047,.163)*cyc(y,-.104,-.021)*cyc(z,.339,.146)*cyc(r[:,None],0.,7.)
        k=np.arange(-6,7)
        weight=np.exp(-.5*(k/2.937)**2);weight/=weight.sum()
        smooth=sum(p[np.clip(r+j,0,108)]*w for w,j in zip(weight,k))
        smooth=(smooth*.52+.24*np.roll(smooth,-2,1)+.24*np.roll(smooth,2,1))
        d=np.clip(smooth-p,-.016,.016)
        d[:,:,0]+=.00371*cyc(x,.069,.141)*cyc(z,.028,.16)
        p[:]+=d*mix[:,:,None]*.907
        vertices.foreach_set('co',p.ravel())
    coat.data.update()
    dim(s,[('The corridor behind the raised hood',.697),('Top of the damp sleeve',.841)])
    bounce(s,'Reflection under the left elbow',(.498,-1.217,.277),(.058,-.29,.746),'99bcb9',4.173,.75,(3,4,8),.133,.326)
    b=channel('Running through the clasp');socket(b,'Emission Strength',.164*gain)
    s.frame_set(1)
