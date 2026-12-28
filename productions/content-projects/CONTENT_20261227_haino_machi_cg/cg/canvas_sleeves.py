"""Roll-stable cotton sleeves with crease lines converging at the bent elbow.
The cuff of the right glove follows the new forearm without changing the
pressure patch on the switch. The bone path remains in the editable scene.
"""
from cvplayer import *
from anatomy import Skeleton

def retarget(a,root):
    rig=next(o for o in root.children if o.type=='ARMATURE')
    proxy=Skeleton.__new__(Skeleton)
    proxy.rig=rig
    proxy.dims={'arm':(.285,.255)}
    proxy.q={b.name:b.bone.matrix_local.to_quaternion() for b in rig.pose.bones}
    proxy.prev={}
    obs={}
    for s,side in zip([-1,1],['R','L']):
        wrist=a.s.objects[side+' • wrist']
        g=a.s.objects['Rubber gauntlet'+('.001' if s>0 else '')]
        tracks=[]
        for f in a.age:
            a.s.frame_set(int(f))
            bone=rig.pose.bones['Upper arm.'+side]
            tracks.append((bone.head.copy(),bone.tail.copy(),wrist.location.copy(),wrist.rotation_quaternion.copy()))
        readings=[]
        for f,(shoulder,elbow,p,q) in enumerate(tracks,1):
            moving=ease(f,49,76)*ease(f,119,96)
            active=ease(f,48,64)
            if a.n==28:
                if s<0:
                    offset=(1.-active)*V((-.116,-.021,.007))
                    elbow+=V((-.012-.031*moving,-.057-.035*moving,-.003+.068*moving))
                    p+=offset
                else:
                    elbow+=V((-.017,-.031,.011))
                    p+=V((.117,-.011,.008))
                proxy.pose(f,'arm',s,shoulder,p,(s*.5,.31,-.781),elbow)
                put(wrist,f,p)
                if s>0:put(g,f,p,(elbow-p).to_track_quat('Z','Y'))
            if a.n==30 and s<0:
                down=ease(f,18,71)*ease(f,111,83)
                # Raise the elbow on the approach so the trailing cuff clears
                # both the desk corner and the chrome return on the chair.
                elbow.z+=.0135+.0795*down
                elbow.y+=.0168*down
                elbow.x-=.016*down
                proxy.pose(f,'arm',s,shoulder,p,(-.46,.31,-.78),elbow)
                put(g,f,p,(elbow-p).to_track_quat('Z','Y'))
            cuff=.146+.034*moving if a.n==28 and s<0 else .193*g.scale.z
            if a.n in (33,34):cuff=.137
            if a.n==28 and s<0:
                if f==1:a.press=[]
                a.press.append([*(q.inverted()@(elbow-p).normalized()),cuff/wrist.scale.x])
            # Garment length is measured from the bead to the point where the
            # sleeve meets the body. Near the elbow the guides round the bend.
            A=shoulder+V((-.0181*s,.0032,.024 if a.n==30 else .019))
            if a.n in (33,34):A+=V((.005*s,-.004,-.0312))
            B=elbow
            D=p
            E=p+(B-p).normalized()*(cuff-.021)
            readings.append([*A,*B,*D,*E])
        obs[s]=np.array(readings)
    if a.n==28:a.press=np.array(a.press)
    a.s.frame_set(1)
    return obs

def bend_fabric(a,body):
    root=body.parent
    data=retarget(a,root)
    for o in list(root.children):
        if o.name.startswith(('White sleeve •','Sleeve •','Stitch • arm')):hide(o)
    dye=bpy.data.materials['Stained lab coat']
    edge=bpy.data.materials['Seam • washed ecru']
    # A ruled surface lofted along the eased path from biceps to elbow,
    # then through a slightly wider section spanning the turned hem.
    for s,track in data.items():
        nodes=np.linspace(-.249,1.,107)
        angles2=np.arange(48)*pi2/48
        A,B,D,E=np.split(track[:,None,:],4,axis=-1)
        T=nodes[None,:,None]
        upper=B-A
        lower=E-B
        arc=norm(upper)/(norm(upper)+norm(lower)+.00001)
        arc=np.clip(arc,.529,.832)
        first=T/arc[:,:,None]
        last=(T-arc[:,:,None])/(1.-arc[:,:,None])
        arm=A+first*upper
        fore=B+last*lower
        # Soft hinge with continuous tangent at both ends.
        mid=np.minimum(.204,.931*(1.-arc))[:,:,None]
        r=np.clip(.5+.5*(T-arc[:,:,None])/mid,0.,1.)
        p=B-upper*mid/arc[:,:,None]
        q=B+lower*mid/(1.-arc[:,:,None])
        middle=p*(1.-r)**2+2*r*(1.-r)*B+r**2*q
        path=np.where(T<arc[:,:,None]-mid,arm,np.where(T>arc[:,:,None]+mid,fore,middle))
        path[:,:,0]-=s*.0103*cyc(T[:,:,0],.098,-.234)
        path[:,:,2]-=(.0117 if a.n==30 else .0183)*cyc(T[:,:,0],.05,-.211)
        # The geometric tangent can turn by 110 degrees in a space
        # narrower than a sleeve diameter. Spread the rotation over the
        # length of the pattern, leaving a small bias towards the elbow.
        ax=unitv(upper)
        tip=unitv(lower)
        cosine=np.clip((ax*tip).sum(-1,keepdims=True),-.99,.99999)
        angle=np.arccos(cosine)
        xdir=unitv(tip-ax*cosine)
        frac=.098+.768*np.clip((T+.007)/1.111,0.,1.)
        tangent=unitv(np.cos(frac*angle)*ax+np.sin(frac*angle)*xdir)
        nz=unitv(np.cross(tangent,[s*1.,.0,.0]))
        nx=unitv(np.cross(nz,tangent))
        # Twist from the shoulder blends into the cuff over the last third.
        phi=angles2[None,None,:]
        t=nodes[None,:,None]
        front=np.sin(phi);side=np.cos(phi)
        normal=nx[:,:,None,:]*side[:,:,:,None]+nz[:,:,None,:]*front[:,:,:,None]
        inside=unitv(unitv(D-B)-unitv(upper))
        facing=np.sum(inside[:,:,None,:]*normal,axis=-1)
        elbow=t-arc[:,:,None]
        h=np.exp(-((elbow+.014)/.282)**2)
        taper=cyc(t,.69,.968)
        near=cyc(t,1.,.934)
        cap=np.interp(nodes,[-.249,-.212,-.171,-.129,-.076,0,.14,.36,.551,.72,.852,.903,.937,.964,.979,1],
            [.008,.032,.047,.058,.067,.070,.067,.062,.061,.065,.064,.065,.066,.058,.046,.032])[None,:,None]
        if a.n==30:cap=cap*(.928+.072*taper)
        if a.n in (33,34):cap=cap*(.991-.162*taper) + .0026*cyc(t,.27,.013)
        if a.n==28 and s<0:cap=cap+.0081*taper*near
        base=cap*(1.-.107*facing*near*h+.036*np.sin(3.174*phi+7*t))
        # Individual pleats settle into the inside of the elbow. Keep the
        # outside arm round as it reaches across the light.
        shade=cyc(t,.169,.613)*cyc(t,.979,.928)
        z=elbow+.067*np.sin(phi+.91+s*.32)+.037*np.cos(2.*phi+2.*t)+.016*np.sin(3*phi-4.61*t)
        z+=.0087*np.sin(phi*6.02+.16*t)+.00874*np.cos(phi+t*17.6)
        folds=.0056*np.sin(46.3*z+1.7*s+.312*np.sin(phi*3))+ .0047*np.cos(64.3*z-1.291)
        folds-=.00261*np.sin(94.6*z+.21)+.00213*np.cos(128.6*z-2.582)
        folds*=shade*((1.314 if a.n==28 else .894)+.38*facing)
        folds+=.00319*np.sin(91.*z+1.54)*cyc(t,.36,.814)*cyc(t,.965,.911)
        folds-=.00318*np.cos(8*phi+2.61*t)*cyc(t,-.168,.0)*cyc(t,.446,.13)
        folds+=.00278*np.cos(12*phi+6.*t+np.sin(3*phi+13*t))*cyc(t,-.16,.06)*near
        folds+=.00211*np.sin(7*phi+4.1*t+np.cos(phi-19.*t))*near*cyc(t,-.198,.004)
        seam=t-.091-.071*np.sin(phi+1.31)-.036*np.cos(phi*2+.771)
        folds-=.00421*np.exp(-(seam/.011)**2)
        folds+=.00246*np.exp(-((seam-.019)/.014)**2)
        folds-=.0038*np.exp(-((t-.923)/.0081)**2)
        folds+=.00223*np.cos(phi)**258*cyc(t,.063,.11)*near
        if a.n in (33,34):
            # Long stress folds extend along the upper arm. The pressed arc
            # is tighter and crosses the sleeve at the point of the elbow.
            phase=t+.016*np.cos(2*phi+.514)+.00946*np.sin(phi*3+6.*t)+.012*np.sin(13.*t+phi)
            near_elbow=cyc(t,.228,.664)*cyc(t,.961,.863)
            folds*=.523
            folds+=.00649*np.cos(74.69*phase+s*.7)*near_elbow
            folds-=.00374*np.cos(149.38*phase+s*1.4)*near_elbow
            folds+=.00218*np.sin(phi*9.+5.*t)*cyc(t,-.062,.092)*near
        radius=np.maximum(.007,base+folds)
        center=path[:,:,None,:]
        full=center+normal*radius[:,:,:,None]
        if a.n in (33,34) and s>0:
            # The underside of this cuff compresses against the slacks.
            # Raise the low points, without moving the wrist or glove.
            full[:,:,:,2]+=.0087*cyc(t,.761,.947)*cyc(-normal[:,:,:,2],.283,.799)
        fs=walls(len(nodes),len(angles2),True)
        g=surface('Cotton • bent sleeve '+('L' if s>0 else 'R'),full,fs,dye,root,level=1,step=2)
        g.data.materials.append(edge)
        for p in g.data.polygons:
            j,i=divmod(p.index,48)
            if (.921<nodes[j]<.931):p.material_index=1

def press(a,v,regions):
    # Reorient only the flared part of the gauntlet. The palm, fingers
    # and switch keep their original relative positions.
    end=np.flatnonzero(regions==6).reshape(-1,36)
    patch=np.r_[end.ravel(),np.arange(36*6)]
    w=v[:,patch]
    centers=v[:,end[0]].mean(1)
    axis=unitv(centers)
    wanted=a.press[:,:3]
    dist=np.sum(w*axis[:,None],axis=2)
    move=[]
    for q,r in zip(axis,wanted):
        move.append(np.asarray(V(q).rotation_difference(V(r)).to_matrix()))
    dev=np.einsum('fij,fkj->fki',np.stack(move),w)
    shift=(a.press[:,3]-norm(centers))[:,None]*cyc(dist,.009,.133)
    dev+=wanted[:,None]*shift[:,:,None]
    mixture=cyc(dist,.002,.056)
    v[:,patch]+=mixture[:,:,None]*(dev-w)
