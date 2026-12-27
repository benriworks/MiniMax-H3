"""Wind and weight on the last block before the fog, C18."""
from cvplayer import *
from mathutils import Euler
from mathutils.bvhtree import BVHTree
from read_wardrobe import controls

def numb(a,i):
    from dexterity import sculpt
    root=a.head.parent.parent
    tone=['27282d','282931','263036','25282e'][i]
    material=mat('Cold • palm '+str(i),tone,.765,.028,grain=.476,scale=367,bump=.00042)
    b=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    socket(b,'Specular IOR Level',.11)
    for side,label in ((-1,'R'),(1,'L')):
        wrist=next(o for o in root.children if o.name.startswith(label+' • wrist'))
        digits=controls(wrist)
        bones=np.array([[[np.asarray(o.matrix_basis) for o in chain] for chain in digits]])
        for obj in wrist.children_recursive:
            if obj.type in ('MESH','CURVE'):hide(obj)
        # The thumb opposes the fingers. Close it gradually until it just
        # clears the index finger. Each actor has a different resting fist.
        final=None
        for close in [1.,.75,.5,.25,.0]:
            trial=bones.copy()
            for finger in range(5):
                for k in range(3):
                    if finger==4:
                        w=close
                        pose=[(29+5*w,17*side,-side*(22-8*w)),
                              (11.-2*w,9*side,(11+3*w)*side),(21.+2*w,2*side,(13+3*w)*side)][k]
                        mat0=np.asarray(Euler(tuple(np.radians(pose))).to_matrix())
                        trial[0,finger,k,:3,:3]=mat0
                    else:
                        x=([8,11,6,9][finger]+.93*i)*(.71+.29*close)
                        tilt=np.asarray(Euler((np.radians(x),.0,.0)).to_matrix())
                        trial[0,finger,k,:3,:3]=bones[0,finger,k,:3,:3]@tilt
            p,F,idx,tags=sculpt(18,side,trial,False)
            BV=BVHTree.FromPolygons(p[0],F)
            conflicts=[(j,k) for j,k in BV.overlap(BV) if j<k and not set(F[j]).intersection(F[k])]
            if not conflicts:
                final=p[0]
                break
        if final is None:raise RuntimeError(('palm',i,side,len(conflicts)))
        hand=mesh('Stiffened hand • '+str(i)+' '+label,final,F,material,wrist,smooth=True)
        hand.scale=(1.084,1.033,1.013)
        subdiv(hand,1)
        print('Distant hand',i,side,'closure',close,flush=True)

def folds(body,part,i,material):
    """Resample the 12-sided rest loops, then bind to the original armature."""
    from anatomy import Skeleton
    from sleeve_drape import cubic
    arm=part=='arm'
    label='Sleeve •' if arm else 'Cargo trousers •'
    root=body.parent
    rig=Skeleton.__new__(Skeleton)
    rig.rig=next(o for o in root.children if o.type=='ARMATURE')
    rig.dims={'leg':(.402,.405),'arm':(.285,.255)}
    for ob in list(root.children):
        if not ob.name.startswith(label) or ob.hide_render:continue
        s=1 if ob.vertex_groups[0].name.endswith('.L') else -1
        m=12 if len(ob.data.vertices) in (396,360) else 24
        raw=np.array([v.co[:] for v in ob.data.vertices]).reshape(-1,m,3)
        assert len(raw) in [30,33]
        a=np.arange(30)*m/30;idx=np.int32(a)
        loops=cubic(*[raw[:,(idx+k)%m] for k in (-1,0,1,2)],(a-idx)[None,:,None])
        loc=np.arange(len(raw)-1)[:,None]+np.arange(4)[None]*.25
        u=np.r_[loc.ravel(),float(len(raw)-1)];j=np.minimum(len(raw)-2,np.int32(u))
        P=cubic(*[loops[np.clip(j+k,0,len(raw)-1)] for k in (-1,0,1,2)],(u-j)[:,None,None])
        x,y,z=P.transpose(2,0,1)
        R=np.hypot(x,y)
        t=np.arctan2(y,x)*s
        width=np.mean(R,axis=1,keepdims=True)
        h=(z+.011*np.sin(2.*t+.64*i+12.*z)+.00472*np.cos(3.*t-29.*z))
        c=.3*i+.74*s
        if arm:
            # Extend the wrist by about one button breadth and gather excess
            # on the inside of the elbow. A more compressed left coat sleeve
            # prevents a spurious ball at the shoulder.
            widen=.972+.071*cyc(z,.162,.476)-.053*cyc(z,.16,.0)
            b=.735*np.exp(-((z-.29)/.139)**2)+.417*cyc(z,.339,.492)
            freq=174.-7.31*i
            taper=cyc(z,.012,.102)*cyc(z,.513,.464)
        else:
            widen=.937+.007*cyc(z,.202,.611)-.034*cyc(z,.618,.786)
            widen+=[.0,.007,.011,-.026,.0][i]
            if i==4:widen=1.+.048*cyc(z,.243,.571)
            b=.71*np.exp(-((z-.398)/.105)**2)+.982*np.exp(-((z-.69)/.092)**2)
            freq=132.+8.53*i
            taper=cyc(z,.03,.14)*cyc(z,.79,.748)
        phi=h*freq+1.74*np.sin(22.*h+2.*t+c)+c
        bend=.62*np.sin(phi)-.32*np.cos(2.*phi)+.24*np.sin(3.*phi+c)
        wrinkle=.00761*b*bend+.00362*np.cos(10*t+z*47.+c)+.00123*np.cos(phi*.549)
        wrinkle+=.00391*np.sin(4.*t+2*np.cos(3*t+c+11.8*z))
        wrinkle+=.00266*np.sin(t-.43)**202
        factor=.533 if i==4 else .871 if arm else .679
        if not arm and i!=4:
            # Break up concentric cuffs and accumulated rings around the knee.
            width=width*.347+.653*np.interp(z,[.0,.135,.218,.323,.406,.483,.562,.721,.754,.796],
                    [.092,.087,.082,.077,.064,.069,.066,.056,.054,.041])
        R2=(width+.581*(R-width))*widen+taper*wrinkle*factor
        sign=np.maximum(.001,R)
        P[:,:,0]=x*R2/sign
        P[:,:,1]=y*R2/sign
        if arm:
            P[:,:,2]+=.0111*cyc(z,.412,.53)
            P[:,:,:2]*=(1.+.11*cyc(z,.447,.499)*cyc(z,.524,.513))[:,:,None]
        else:
            P[:,:,2]+=.0081*cyc(z,.531,.782)
            P[:,:,:2]*=(1.+.064*cyc(z,.647,.743)*cyc(z,.775,.756))[:,:,None]
        cloth=mesh('Creased '+part+' '+str(i)+' '+str(s),P.reshape(-1,3),walls(len(P),30),material,root,smooth=True)
        hide(ob)
        rig.bind(cloth,part,s)
        subdiv(cloth,1)

def street_wear(actor):
    actor.s.frame_set(1)
    for i,name in enumerate(('sick','sick2','sick.001','sick2.001','runner')):
        root=actor.s.objects['Motion • '+name]
        body=next(o for o in root.children if o.name.startswith('Chest'))
        if i!=4:
            coat=bpy.data.materials['Rain worn field coat '+str(i)]
            folds(body,'arm',i,coat)
        trousers=mat('Damp trousers '+str(i),['222326','1d1e1d','212123','111217','11141b'][i],.799,.044,grain=.674,scale=173,bump=.000763)
        folds(body,'leg',i,trousers)
        for ob in root.children:
            if ob.name.startswith('Stitch • leg'):hide(ob)
        for shoe in [o for o in root.children if ' • instep' in o.name]:
            m=mat('Soles in the fog','161719',.71,.041,grain=.711,scale=187,bump=.00073)
            for o in shoe.children:
                if o.name.startswith(('Boot ankle','Toe box')):
                    if o.data.users>1:o.data=o.data.copy()
                    o.data.materials[0]=m
    # Soft short-range contact on rough asphalt, evaluated against the
    # actual moving boots. It disappears as a shoe lifts from the ground.
    t=bpy.data.materials['Bitumen • cold'].node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    shade=newnode(t,'ShaderNodeAmbientOcclusion',(-682,-627))
    shade.samples=4;socket(shade,'Distance',.236)
    d=newnode(t,'ShaderNodeMath',(-406,-572));d.operation='POWER'
    t.links.new(shade.outputs['AO'],d.inputs[0]);d.inputs[1].default_value=3.11
    tint=newnode(t,'ShaderNodeMixRGB',(-138,-371));tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=.913
    t.links.new(bs.inputs['Base Color'].links[0].from_socket,tint.inputs[1])
    t.links.new(d.outputs[0],tint.inputs[2])
    t.links.new(tint.outputs[0],bs.inputs['Base Color'])
    metal=newnode(t,'ShaderNodeMath',(-196,-601));metal.operation='MULTIPLY'
    t.links.new(d.outputs[0],metal.inputs[0]);metal.inputs[1].default_value=.331
    t.links.new(metal.outputs[0],bs.inputs['Specular IOR Level'])
    actor.s.frame_set(1)
