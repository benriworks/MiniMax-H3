"""The diving pose, with a joined underarm and a collapsed hood behind the neck."""
from cvplayer import *
from neckline import readco,writeco
from raglan import layout

def frock(s):
    o=s.objects
    shirt=o['Sweatshirt']
    collar=o['Fleece • folds -1']
    body=shirt.parent
    with np.load(DATA/'cloth_take11_roofA.npz') as u:
        assert u['sha']==sha(BUILD/'roofA'/'11.blend')
        pos,fs,ids,panels,_=layout(u,jump=True)
    x,y,z=pos.transpose(2,0,1)
    # Deepen the sleeve's creases near the inside of each elbow, then
    # decrease their amplitude by the reinforcement at the wrist.
    a=np.abs(x)
    load=np.arange(120)[:,None]*.133
    hi=cyc(a,.205,.377)*cyc(a,.616,.434)
    bias=a+.351*(z-.42)-.0233*np.sin(y*22.+.793*load)+.0069*np.sin(49.*z)
    k=hi*(.00618*np.sin(135.*bias+load)+.0031*np.sin(233.*bias-1.72*load))
    z+=k*cyc(z,.341,.483)
    y+=k*cyc(y,.18,.012)
    # Ease the side on the inside of the harness.
    x*=1.-.052*cyc(z,.45,.336)*cyc(z,.173,.312)*cyc(a,.201,.162)
    mats=list(collar.data.materials)
    mats.append(bpy.data.materials['Rib • double layer'])
    ids=np.where((np.asarray(ids)==1)&(np.asarray(panels)==0),len(mats)-1,np.asarray(ids))
    for piece in [shirt,collar,o['Fleece • folds 1']]:
        piece.hide_render=True
        piece.hide_set(True)
    for piece in body.children:
        if piece.name.startswith(('Shoulder stitch','Pullover • side seam')):hide(piece)
    v=surface('Raglan • fleece',pos,fs.tolist(),mats,body,mid=ids,level=1)
    attr=v.data.attributes.new(name='Panel id',type='INT',domain='FACE')
    attr.data.foreach_set('value',np.int32(panels))
    v.data.update()
    print('One-piece fleece',pos.shape,fs.shape,flush=True)
    fold(s,body,mats)
    return v

def fold(s,body,mats):
    # Two laterally curved surfaces close the folded hood from above. The
    # visible rolled edges turn under along their sides, inside the webbing.
    u=np.linspace(-1.,1.,83)[None]
    v=np.linspace(.0,1.,47)[:,None]
    x=(.121-.025*u**2+.019*np.sin(5.*v))*u
    y=.116+.081*v-.049*u**2+.0043*np.sin(v*11.4+u*3.8)
    z=.523+.072*np.sin(pi*v)**.96-.004*v+.0021*np.abs(u)**3
    z+=.0053*np.sin(v*18.73+u*3.21)+.00331*np.cos(10.71*u+5.314*v)
    z-=.021*np.exp(-((v-.765+.171*u**2)/.143)**2)
    contour=np.stack([x,y,z],axis=2)
    hood=mesh('Rolled hood',contour.reshape(-1,3),grid(83,47),mats[0],body,smooth=True)
    subdiv(hood,1);thick(hood,.009)
    line('Overlocked bias',contour[11],.00321,mats[1],body,roundness=2,bz=False)
    line('Double row',contour[13],.00112,mats[1],body,roundness=2,bz=False)
    line('Fold piping',contour[24],.00428,mats[0],body,roundness=3,bz=False)
    for piece in body.children:
        if piece.name.startswith('Loose end • webbing'):
            # The tail streams along the side of the pack, not away from the body.
            piece.scale=(.934,.823,.743)
    return hood

def rigging(s):
    from harness import route,Strip,nylon
    o=s.objects
    belt=o['Parachute • harness']
    for j,side in enumerate((-1,1)):
        strap=o['Shoulder strap'+('.001' if j else '')]
        p=route(side)
        p[:]=np.array([[.103,.157,.448],[.113,.109,.472],
            [.122,.021,.539],[.117,-.064,.504],[.117,-.114,.457],
            [.109,-.119,.399],[.104,-.102,.344],[.117,-.092,.257],
            [.142,-.070,.178],[.158,.023,.135],[.131,.15,.097]])
        p[:,0]*=side
        vectors=np.array([[1.,side*x,.0] for x in [-.187,-.271,-.038,.093,.262,.349,.303,.583,1.21,2.17,-1.94]])
        vectors[-2]=[.09,side,0.]
        vectors[-1]=[-.89,side*.67,0.]
        st=Strip('Tension • strap',side,len(p),parent=belt)
        v=st.sample(p,vectors,.918)
        writeco(strap.data.vertices,v)
        strap.data.update()
        ring=o['D-ring • '+('right' if side<0 else 'left')]
        ring.location=(side*.119,-.123,.448)
        ring.rotation_euler.z=R(side*14.1)
        buckle=o['Sternum clip • '+('socket' if side<0 else 'tongue')]
        buckle.location.y=-.144
        buckle.location.z=.396
        tie=o['Webbing • chest'+('.001' if j else '')]
        spline=tie.data.splines[0]
        pts=spline.bezier_points
        for q,y,z in zip(pts,[-.144,-.137,-.118],[.396,.394,.394]):
            q.co.y=y;q.co.z=z
        # Webbing wrapped around the folded reservoir. Tuck the end under the flap.
        line('Loop under the clasp',[(side*.096,-.125,.405),(side*.099,-.129,.378),
            (side*.103,-.121,.352)],.00261,nylon()[2],belt)
    for name in ('Hood • cord','Hood • cord.001'):
        v=o[name]
        v.scale=(.88,.677,.882)
        v.location.y+=.0058
    # Reinforce the edge of the parachute cover with an inset seam.
    pack=o['Pack • canopy']
    cover=o['Cover']
    for side in (-1,1):
        line('Raised binding • outer',[(0,.121,.151),(.109*side,.121,.137),(.128*side,.118,.105),
               (.14*side,.105,-.031),(.119*side,.116,-.126),(.082*side,.119,-.147),
               (0,.119,-.154)],.00311,nylon()[2],pack)
    pack.scale=(.893,.718,.836)
    pack.location.y=.192
    pack.location.z=.246
    for ob in pack.children:
        if ob.name.startswith(('Pull /','Grab handle')):ob.scale*=.946
    # Take the boxy shoulder off the outermost panel.
    cover.scale.x*=.911
    cover.scale.z*=.894
    cover.location.y-=.0047


def orbit(s):
    # A shared yaw about her pelvis leaves all keypoints in picture space
    # unchanged. Carry the corner of the wall a little longer on the left
    # before rolling towards the lane and the amber light on the far mast.
    from mathutils import Quaternion
    origin=jget(SOURCE/'plunge.json')
    pivot=empty('Fall • pivot on the waist')
    props=[s.camera,*[s.objects[k] for k in ['Motion • nagi','Cool rim on shoulders',
        'Concrete bounce','Warm side of the horizon','Sunset on the cheek']]]
    for item in props:
        assert not item.parent
        item.parent=pivot
    district=empty('Housing behind the tower')
    for group0 in ('Across town','Narrow lane','District • tiled roofs'):
        for item in bpy.data.collections[group0].all_objects:
            if not item.parent:item.parent=district
    corner=V((-1.947,-3.68,0.))
    q=Quaternion(V((0.,0.,1.)),R(36.5))
    district.rotation_mode='QUATERNION';district.rotation_quaternion=q
    district.location=corner-q@corner
    yaws=[(1,0),(38,0),(42,.56),(44,4.11),(47,16.61),(51,31.41),
          (54,40.9),(57,45.76),(60,47.22),(63,47.12),(66,46.38),
          (70,44.31),(76,41.93),(85,39.04),(93,37.77),(102,36.61),(120,35.33)]
    # A continuous yaw rate avoids stopping briefly at every landmark.
    k=np.arange(120)
    sigma=1.311
    g=np.exp(-.5*((k[:,None]-k)/sigma)**2)
    angle0=g@np.interp(k+1,*np.asarray(yaws).T)/g.sum(1)
    for f in range(1,121):
        angle=float(angle0[f-1])
        q=Quaternion(V((0.,0.,1.)),R(angle))
        # The street fills the upper margin at the end of the turn.
        pitch=path(f,(1,0.),(31,0.),(45,-3.26),(55,-7.39),(66,-3.44),(82,0.),(120,0.))
        axis=V(np.array(origin['frames'][f-1]['lens'])[:,0])
        q=q@Quaternion(axis,R(pitch))
        p=V(origin['frames'][f-1]['pos'])
        put(pivot,f,p-q@p,q)
    s.frame_set(1)


def extremities(s):
    from mathutils import Quaternion
    from road import trainers
    o=s.objects
    body=o['Sweatshirt'].parent
    motion=body.parent
    rig=o['Rig • articulated cloth']
    for ob in list(motion.children):
        if not ob.name.startswith(('Cargo trousers','Stitch • leg')):continue
        p=readco(ob.data.vertices)
        band=cyc(p[:,2],.493,.736)
        p[:,:2]*=(1.-.159*band)[:,None]
        p[:,2]-=.0443*band
        writeco(ob.data.vertices,p)
        ob.data.update()
    trainers(None,body)
    skin=mat('Above the trainer','c29484',.647,grain=.273,scale=223.,bump=.000145,glow=.176)
    cloth=mat('Double turned cuff','191720',.766,grain=.48,scale=422.,bump=.000221)
    for side in 'RL':
        for k,m,rings in [('Ankle',skin,[(.689,.0229,.0243),(.711,.0265,.0274),(.73,.0271,.026),
                (.743,.026,.028),(.77,.0261,.0288),(.787,.028,.028),(.804,.027,.03),(.813,.024,.021)]),
                ('Ribbed trouser cuff',cloth,[(.656,.0415),(.661,.0446),(.676,.045),(.694,.04),
                (.701,.0382),(.703,.0357),(.708,.0357),(.712,.0373),(.716,.036),(.717,.0298),(.715,.0234)])]:
            v=lathe(k+' • '+side,rings,m,motion,n=36)
            bone=v.vertex_groups.new(name='Shin.'+side)
            bone.add(list(range(len(v.data.vertices))),1.,'REPLACE')
            mod=v.modifiers.new('Skin','ARMATURE')
            mod.object=rig;mod.use_deform_preserve_volume=True
            subdiv(v,2)
        wrist=o[side+' • wrist']
        assert wrist.rotation_mode=='QUATERNION'
        # Palm down, then roll out into the wind. Use the same pivot as the
        # glove and keep its wrist inside the elastic.
        for f in range(1,121):
            s.frame_set(f)
            angle=(28.81-19.34*ease(f,3,17)) if side=='R' else -47.96
            turn=angle*ease(f,38,19)
            q=wrist.rotation_quaternion.copy()@Quaternion((0,1,0),R(turn))
            put(wrist,f,rot=q)
    s.frame_set(1)


def sail(pos,darts):
    # The shoulder seam is shared with the front, and the hand turns in the
    # elastic cuff. Small bias folds break up the straight sleeve in between.
    for j,indices in enumerate(darts):
        q=pos[:,indices]
        t=np.arange(len(indices))[None,:,None]
        angle=np.arange(q.shape[2])[None,None,:]*(pi2/q.shape[2])
        phase=np.arange(120)[:,None,None]*.123+2.37*j
        centre=q.mean(2,keepdims=True)
        step=unitv(q-centre)
        band=cyc(t,3.,21.)*cyc(t,126.,64.)
        yoke=cyc(t,9.,25.)*cyc(t,42.,32.)
        ripples=.00421*np.cos(6.*angle+.297*t-.063*phase)
        ripples+=.0037*np.sin(3.*angle+.328*t+1.61+.371*np.sin(phase))
        ripples-=.00426*np.sin(t*.682+2.11*np.sin(4.*angle+.1*t)+.413*phase)
        dark=t-18.71-2.73*np.sin(3.*angle+.314*phase)
        ripples-=.0067*np.exp(-(dark/1.681)**2)
        motion=.613*ripples*band+.00147*np.cos(2.27*t+np.sin(3.*angle)+phase)*yoke
        rad=1.+.045*cyc(t,3.,18.)*cyc(t,117.,58.)
        pos[:,indices]=centre+(q-centre)*rad[...,None]+step*motion[...,None]
