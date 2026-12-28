"""Dressing for the running rooftop and the arcade. Keep the worn surfaces in
the established shoulder rig so grips and laces travel with the cloth."""
from cvplayer import *

def curve_little(d,shot):
    # The middle phalanx on the shorter fifth finger meets the glove seam
    # sooner. Open the two creases in proportion to the load on the hand.
    from mathutils import Euler
    for j in (0,1):
        b=d['bones'][:,j,3]
        flex=cyc(np.arctan2(b[:,0,2,1],b[:,0,2,2]),R(28.),R(60.))
        angles=([-11.2,-19.8,-10.7] if shot==9 else [-5.2,-11.3,-6.1])
        for i,k in enumerate(flex):
            for q,x in enumerate(angles):
                b[i,q,:3,:3]=b[i,q,:3,:3]@np.array(Euler((R(x*k),.0,.0)).to_matrix())

def dress(a):
    from windcoat import marl,pocket_front
    from heather import neck_opening
    from sleeve_drape import overarm
    from dexterity import tailor
    n=a.n
    body=a.head.parent
    d=dict(np.load(DATA/f'cloth_{a.n:02d}_{a.input}.npz'))
    assert d['sha']==a.data['sha']
    color=marl(a);cloth,rib,seam,shade=color
    shirt=next(ob for ob in body.children if ob.name.startswith('Sweatshirt'))
    for ob in list(body.children_recursive):
        if ob.hide_render or ob.type not in ('MESH','CURVE') or not ob.data.materials:continue
        if ob.name.startswith(('Sweatshirt','Hood • shoulder load','Hood • pull back')):
            ob.data.materials[0]=cloth
        elif ob.name.startswith(('Worn edge','Rolled hood seam','Bottom band','Knit • facing')):
            ob.data.materials[0]=rib
        elif ob.name.startswith(('Seam • facing','Shoulder stitch','Drawstring')):
            ob.data.materials[0]=seam
    if n==8:
        for ob in body.children:
            if ob.name.startswith('Cowl'):hide(ob)
        data=np.load(DATA/'standoff_08.npz')
        assert data['uid']==d['sha']
        d['rise']=data['rise']
        neck_opening(a,body,d,(cloth,rib,seam))
        for v in shirt.data.vertices:
            h=ease(v.co.z,.367,.497)
            v.co.z-=.022*h*ease(-v.co.y,-.027,.099)
            v.co.x*=1.027+.017*h
        pocket_front(body,shirt,cloth,rib)
        surrender(a,body,data,shirt)
    if n==13:
        for ob in list(body.children):
            if ob.name.startswith(('Cowl','Kangaroo pocket','Pocket hem','Left piping','Piping','Shoulder stitch','Woven tag','Bottom band')):
                hide(ob)
        neck_opening(a,body,d,(cloth,rib,seam))
        # Sew the rib band into the base rings. A second intact hem would
        # intermittently obscure the pocket as the hips turn towards camera.
        bm=bmesh.new()
        bm.from_mesh(shirt.data)
        bottom=next(f for f in bm.faces if len(f.verts)==48 and max(v.index for v in f.verts)<48)
        bm.faces.remove(bottom)
        bm.to_mesh(shirt.data)
        bm.free()
        shirt.data.materials[1]=rib
        for j,v in enumerate(shirt.data.vertices):
            i=j//48
            if i<6:
                az=(j%48)*pi2/48
                h,w,r=[(-.095,.184,.151),(-.097,.191,.157),(-.058,.194,.159),
                       (-.052,.195,.16),(-.046,.196,.16),(-.026,.199,.171)][i]
                x=.0031*sin(6.*az+.195*i)
                v.co=(cos(az)*(w+x),sin(az)*(r+x)+.0032*cos(6*az),h+.0052*cos(3*az)+.0034*sin(7*az+.381))
        pocket_front(body,shirt,cloth,rib)
        for v in shirt.data.vertices:
            x,y,z=v.co
            v.co.z-=.0301*ease(z,.392,.467)*ease(-y,-.018,.082)*ease(abs(x),.134,.053)
        carry(a,body,d,'a7')
        fit_waist(a,body)
        trainers(a,body)
        from market_tailor import saturday
        saturday(a.s)
    if n==9:
        refit_straps(a,body,d,'t9')
        knee_hem(a,body,shirt,rib,'b2')
        trainers(a,body)
    overarm(a,body,cloth)
    if n in (9,13):curve_little(d,n)
    if n==9:unclasp(a,d)
    tailor(a,d)
    a.s.frame_set(1)


def carry(a,body,d,version):
    from pullback import arm_rig
    root=body.parent
    data=np.load(DATA/f'carry_13_{version}.npz')
    joints=np.load(DATA/'joints_13_r55e.npz')
    assert data['uid']==d['sha']==joints['uid']
    for ob in list(body.children):
        if ob.name.startswith(('Long handles','Shoulder pad')):hide(ob)
    w=next(o for o in root.children if o.name.startswith('R • wrist'))
    keypose(a.s.objects['Navy bag | swing'],data['bag'])
    pose=data['hand']
    keypose(w,pose)
    shoulder=transform(np.linalg.inv(joints['root']),joints['P'])[:,12]
    rig=arm_rig(root)
    for f,(x,e,u) in enumerate(zip(shoulder,data['elbow'],pose[:,:3,3]),1):
        rig.pose(f,'arm',-1,x,u,(-.71,-.6,-.511),e)
    # Keep the swinging wrist clear of the left hem and trouser leg.
    left=next(o for o in root.children if o.name.startswith('L • wrist'))
    inv=np.linalg.inv(joints['root'])
    swing=inv@d['hands'][:,1]
    chest=inv@d['body']
    left_e=transform(inv,joints['P'])[:,13]
    left_p=transform(inv,joints['P'])[:,11]
    offset=chest[:,:3,0]*.0381
    swing[:,:3,3]+=offset
    keypose(left,swing)
    for f,(x,e,u) in enumerate(zip(left_p,left_e+.551*offset,swing[:,:3,3]),1):
        rig.pose(f,'arm',1,x,u,(.52,.2,-.6),e)
    tube=data['tube']
    n,m=tube.shape[1:3]
    navy=mat('Sling • indigo canvas','213449',.739,.026,grain=.417,scale=615,bump=.000328)
    edge=mat('Sling • lockstitch','324b64',.684,.044,grain=.531,scale=782,bump=.000217)
    fs=walls(n,m,True)
    mid=[int(i%m in (0,6,7,13)) for i in range(len(fs))]
    surface('Cross-body • indigo strap',tube,fs,[navy,edge],body,mid=mid,level=1)
    a.s.frame_set(1)


def surrender(a,body,data,shirt):
    from pullback import arm_rig
    root=body.parent
    rig=arm_rig(root)
    joints=data['joints']
    for j,side in enumerate((-1,1)):
        w=next(o for o in root.children if o.name.startswith('RL'[j]+' • wrist'))
        keypose(w,data['hands'][:,j])
        for f,(p,u,e) in enumerate(zip(joints[:,j],joints[:,2+j],joints[:,4+j]),1):
            rig.pose(f,'arm',side,p,u,(side*.6,-.12,-.652),e)
    points=np.array([v.co[:] for v in shirt.data.vertices])
    assert not shirt.data.shape_keys
    keys=np.repeat(points[None],a.N,axis=0)
    keys[:,:,2]+=data['rise'][:,None]*cyc(points[None,:,2],.19,.449)
    morph(shirt,keys,3)
    a.s.frame_set(1)


def fit_waist(a,body):
    """Smooth correction to the upper thigh under the ribbing. Key the local
    pattern before its armature. Leave the knee and calf chains untouched."""
    root=body.parent
    rig=next(o for o in root.children if o.type=='ARMATURE')
    trousers=[next(o for o in root.children if o.name.startswith('Cargo trousers • '+side)) for side in 'RL']
    matrices=[]
    for f in range(1,a.N+1):
        a.s.frame_set(f)
        m=body.matrix_world.inverted()@rig.matrix_world
        matrices.append([np.array(m@rig.pose.bones['Thigh.'+k].matrix@rig.data.bones['Thigh.'+k].matrix_local.inverted()) for k in 'RL'])
    seams=[ob for ob in root.children if ob.name.startswith('Stitch • leg')]
    for ob in trousers+seams:
        j=int(ob.vertex_groups[0].name.endswith('.L'))
        ref=np.asarray([v.co[:] for v in ob.data.vertices])
        pattern=np.broadcast_to(ref,(a.N,*ref.shape)).copy()
        mask=ref[:,2]<.291
        world=np.asarray(matrices)[:,j]
        x=transform(world,pattern[:,mask])
        h=x[:,:,2]
        rx=.171-.026*cyc(h,-.049,.064)
        ry=.138-.039*cyc(h,-.038,.079)
        r=np.sqrt((x[:,:,0]/rx)**2+(x[:,:,1]/ry)**2)
        # Ease into the crease. A sharp clip makes a ring on the thigh.
        target=1.-np.logaddexp(0.,23.*(1.-r))/23.
        weight=cyc(h,-.229,-.105)*cyc(ref[None,mask,2],.28,.19)
        x[:,:,:2]*=(1.+weight*(target/np.maximum(.0001,r)-1.))[:,:,None]
        pattern[:,mask]=transform(np.linalg.inv(world),x)
        assert not ob.data.shape_keys
        ob.data.vertices.foreach_set('co',np.asarray(pattern[0],dtype='f').ravel())
        morph(ob,pattern)
    a.s.frame_set(1)


def unclasp(a,d):
    # The bare ends of the fingers open as the load comes off the gloves.
    # Only then can the strap slide through the curled hand.
    from mathutils import Euler
    time=np.arange(1,121)
    release=cyc(time,61.8,67.2)*cyc(time,76.,69.7)
    easeout=cyc(time,98.,101.)*cyc(time,105.,101.)
    for j in range(2):
        b=d['bones'][:,j]
        for i in range(120):
            if release[i]+easeout[i]<.001:continue
            for digit,delta in enumerate([(-31,-38,-23),(-36,-47,-29),(-42,-55,-33),(-43,-51,-31),(-17,-3,-16)]):
                for k,u in enumerate(delta):
                    value=u*(release[i]+easeout[i]*.202)
                    b[i,digit,k,:3,:3]=b[i,digit,k,:3,:3]@np.array(Euler((R(value),.0,.0)).to_matrix())


def refit_straps(a,body,d,rev):
    from pullback import arm_rig
    from harness import nylon
    from selvedge import woven,binding,applique
    matweb=woven()
    root=body.parent
    rig=arm_rig(root)
    joints=np.load(DATA/'joints_09_r51f.npz')
    fitted=np.load(DATA/f'cinch09_{rev}.npz')
    assert fitted['uid']==d['sha']==joints['uid']
    coords=transform(np.linalg.inv(joints['root']),joints['P'])
    for j,side in enumerate('RL'):
        label='Shoulder webbing • '+side
        old=a.s.objects[label]
        old.name='Study • '+label
        hide(old)
        old=a.s.objects['D-ring • '+('right' if side=='R' else 'left')]
        keypose(old,fitted['ring'+side])
        tube=fitted['path'+side]
        n,m=tube.shape[1:3]
        fs=walls(n,m,True)
        trim=[int(i%m in (6,7,13,0)) for i in range(len(fs))]
        material=nylon()
        web=surface(label,tube,fs,[material[3],material[2]],None,mid=trim,level=1)
        binding(web,matweb,tube,1.)
        lock=a.s.objects['Sternum clip • '+('socket' if side=='R' else 'tongue')]
        keypose(lock,fitted['clip'+side])
        for idx,text in [('tap','Chest strap • '),('tail','Loose webbing • ')]:
            old=a.s.objects[text+side]
            old.name='Study • '+text+side
            hide(old)
            tube=fitted[idx+side]
            n,m=tube.shape[1:3]
            faces=walls(n,m,True)
            trim=[int(i%m in (6,7,13,0)) for i in range(len(faces))]
            narrow=surface(text+side,tube,faces,[material[3],material[2]],None,mid=trim,level=1)
            binding(narrow,matweb,tube,.58)
        hand=fitted['hand'+side]
        wrist=next(q for q in root.children if q.name.startswith(side+' • wrist'))
        keypose(wrist,hand)
        elbow=fitted['elbow'+side]
        for f,(p,e,v) in enumerate(zip(coords[:,12-j],elbow,hand[:,:3,3]),1):
            rig.pose(f,'arm',2*j-1,p,v,(j*1.2-.6,-.31,-.7),e)
    applique(a)
    # Ease the inner facing below the chin at the deepest point of the nod.
    for ob in body.children:
        if ob.name.startswith(('Hood • shoulder load','Worn edge','Knit • facing','Seam • facing')):
            ob.location.z-=.00867
    a.s.frame_set(1)


def trainers(a,body):
    """Ease the upper round the foot and fold it over the bottom edge of
    the last. Keep the original floor-contact points under the midsole."""
    for side in 'RL':
        root=next(ob for ob in body.parent.children if ob.name.startswith(side+' • instep'))
        def child(prefix):return next(ob for ob in root.children if ob.name.startswith(prefix))
        toe=child('Toe box');sole=child('White midsole')
        basis=np.asarray([v.co[:] for v in toe.data.vertices]).reshape(9,20,3)
        rim=np.asarray([v.co[:] for v in sole.data.vertices]).reshape(9,20,3)
        xx=0.5*(rim[:,:,0].min(1)+rim[:,:,0].max(1))
        ww=0.5*(rim[:,:,0].max(1)-rim[:,:,0].min(1))
        yy=rim[:,0,1]
        theta=np.arange(20)[None,:]*pi2/20
        x=np.cos(theta)
        v=np.sin(theta)
        for ob in root.children:
            if ob.name.startswith('Sole piping'):hide(ob)
            if ob.name.startswith('Quarter seam'):
                ob.scale.x=.922
            if ob.name.startswith('Lugs'):ob.location.x*=.903
        # A small contrast between the off-black outsole and the worn welt.
        shell=mat('Ash • outsole','424444',.765,grain=.39,scale=317,bump=.00044)
        edge=mat('Ash • welt','545657',.824,grain=.45,scale=373,bump=.00038)
        sole.data.materials[0]=shell
        sole.data.materials.append(edge)
        for poly in sole.data.polygons:
            poly.material_index=int(poly.index%20 in (0,1,2,3,4,5,6,7,8,9))
        low=rim[:,:,2].min(1)
        top=rim[:,:,2].max(1)+.00317
        rim[:,:,2]=low[:,None]+(top-low)[:,None]*(.5+.5*np.sign(v)*abs(v)**.419)
        rim[:,:,0]=xx[:,None]+ww[:,None]*np.sign(x)*abs(x)**.52
        sole.data.vertices.foreach_set('co',np.asarray(rim,dtype='f').ravel())
        z=basis[:,:,2].max(1)
        ankle=top-.0094
        arch=np.where(v<0.,.26*cyc(v,-.354,.031),.252+.748*np.maximum(.0,v)**.807)
        basis[:,:,0]=xx[:,None]+.985*ww[:,None]*np.sign(x)*abs(x)**.771
        basis[:,:,2]=ankle[:,None]+(z-ankle)[:,None]*arch
        basis[-1,:,1]+=.0012
        toe.data.vertices.foreach_set('co',np.asarray(basis,dtype='f').ravel())
        thread=mat('Ash • cord','2c3031',.671,grain=.3,scale=481,bump=.00018)
        def join(rows):
            path=np.r_[rows[0],rows[1][::-1]]
            a=rows[0][-1].copy()
            a[0]=xx[-1];a[1]-=.00115
            return np.insert(path,len(rows[0]),a,axis=0)
        edges=[];toes=[]
        for side0 in [-1.,1.]:
            edgepts=np.c_[xx+ww*.965*side0,yy,top-.00346]
            edges.append(edgepts)
            toe_line=np.c_[xx+ww*.849*side0,yy,ankle+.527*(z-ankle)]
            toes.append(toe_line[-4:])
        line('Binding on the last',join(edges),.00148,thread,root)
        line('Foxing • curved seam',join(toes),.00093,thread,root)
        toe.data.materials.append(mat('Toe • waxed bumper','171b1d',.724,.013,grain=.613,scale=422,bump=.00074))
        for p in toe.data.polygons:
            if p.index>139 and p.index!=160:p.material_index=1
        # The laces sit on the raised tongue. An offset loop on each side
        # keeps an uneven bow after the foot changes pitch.
        for ob in root.children:
            if ob.name.startswith('Lace end'):
                ob.location.y+=.0036;ob.location.z+=.00264
            if ob.name=='Lace' or ob.name.startswith('Lace.'):hide(ob)
        for k in [-1.,1.]:
            x=.009*k
            path=[(0,-.049,.062),(x,-.055,.063),(x*3.01,-.072-.005*k,.054),
                  (x*4.13,-.083-.008*k,.047),(x*2.7,-.081-.005*k,.047),(-x,-.056,.063)]
            line('Knot • woven textile',path,.00156,child('Flat lace').data.materials[0],root)
        ball('Bow',(.0,-.055,.063),(.0106,.0052,.0042),child('Flat lace').data.materials[0],root,n=18,k=8)


def knee_hem(a,body,ob,rib,revision):
    from cv_waist import pattern
    data=np.load(DATA/f'hem09_{revision}.npz')
    src=np.load(DATA/'waist_09_r51f.npz')
    assert data['uid']==src['uid']==a.data['sha']
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.remove(next(f for f in bm.faces if len(f.verts)==48 and max(v.index for v in f.verts)<48))
    bm.to_mesh(ob.data);bm.free()
    ob.data.materials[1]=rib
    for f in ob.data.polygons:
        if max(f.vertices)<5*48:f.material_index=1
    def fit(q,co):
        assert not q.data.shape_keys
        q.data.vertices.foreach_set('co',np.asarray(co[0],dtype='f').ravel())
        morph(q,co)
    fit(ob,data['chest'])
    mats=src['mat']
    for leg in body.parent.children:
        if not leg.name.startswith(('Cargo trousers','Stitch • leg')):continue
        j=int(leg.vertex_groups[0].name.endswith('.L'))
        if leg.name.startswith('Cargo trousers'):flat=data['pants'][j]
        else:flat=pattern(mats[:,j],np.array([v.co[:] for v in leg.data.vertices]),j)[0]
        fit(leg,flat)
