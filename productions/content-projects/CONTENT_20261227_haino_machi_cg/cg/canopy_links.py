"""Continuous short webbing junctions and line ties on the inflated and folded cells."""
from cvplayer import *
from effects import make_line,line_between
from mathutils.bvhtree import BVHTree

def locate(cells,lines,dg):
    # Bind each line to a real triangle once, in the inflated position. Avoid
    # closest-surface flicker while the wing is still folded over itself.
    bvh=[]
    for index,o in enumerate(cells):
        ev=o.evaluated_get(dg)
        mesh0=ev.data
        vertices=np.asarray([ev.matrix_world@p.co for p in mesh0.vertices])
        mesh0.calc_loop_triangles()
        tris=np.asarray([tri.vertices[:] for tri in mesh0.loop_triangles])
        tree=BVHTree.FromPolygons(vertices,tris,all_triangles=True)
        bvh.append((tree,vertices,tris))
    distances=[]
    rest=[]
    for line0 in lines:
        p=line0.matrix_world@V((0.,0.,.5))
        gap,(which,item)=min((tree.find_nearest(p)[-1],(i,tree.find_nearest(p))) for i,(tree,vert,tri) in enumerate(bvh))
        _,points,tri=bvh[which]
        q,normal,j,_=item
        ids=tri[j]
        face=points[ids]
        # In the local triangle, not an axis-aligned box.
        m=np.linalg.lstsq((face[1:]-face[0]).T,np.asarray(q)-face[0],rcond=None)[0]
        weights=np.r_[1.-m.sum(),m]
        assert min(weights)>-.0031 and abs(weights.sum()-1.)<1.e-5
        distances.append(gap*1000)
        rest.append((which,ids.tolist(),weights.tolist()))
    print('Wing endpoints, original offset mm',np.round(np.percentile(distances,[0,50,100]),3),flush=True)
    return rest

def reading(cells,fitted,dg):
    current=[o.evaluated_get(dg) for o in cells]
    result=[]
    for index,ids,weights in fitted:
        c=current[index]
        centre=sum((c.data.vertices[j].co*w for j,w in zip(ids,weights)),V())
        result.append(c.matrix_world@centre)
    return result

def all_parts(s):
    lookup=lambda prefix:sorted([o for o in s.objects if o.name.startswith(prefix)],key=lambda o:o.name)
    wing=lookup('Cell ')
    lines=lookup('Line • ')+lookup('Brake thread')
    straps=[o for o in lookup('Riser') if o.name=='Riser' or o.name.startswith('Riser.')]
    assert len(wing)==15 and len(lines)==34 and len(straps)==4
    return wing,lines,straps

def pillows(cells):
    """Fold a continuous lip under the leading edge. Retain the packed shape."""
    trim=mat('Cotton tape • intake','4e5460',.786,.025,grain=.61,scale=308,bump=.00038)
    lining=mat('Rib fabric in shade','393f48',.728,.03,grain=.42,scale=138,bump=.00057)
    for i,ob in enumerate(cells):
        n=24
        fabric,skin,shadow=[m for m in ob.data.materials]
        old=ob.data.shape_keys
        assert len(old.key_blocks)==2 and len(ob.data.vertices)==360
        shapes=[]
        for block in old.key_blocks:
            data=np.asarray([v.co[:] for v in block.data]).reshape(15,n,3)
            # Long stitched seams at the cell walls pull the fabric below
            # its crown, especially towards the leading edge.
            a=np.arange(n)*pi2/n
            b=np.linspace(0,1,15)[:,None]
            recessed=np.abs(np.cos(a))**7
            top=np.maximum(np.sin(a),0.)
            p=data.copy()
            p[:,:,2]+=.0114*top*(1-.358*b)*np.sin(53.16*b+np.sin(a)*3.11+i*.418)
            p[:,:,2]-=.025*recessed*(1.-.377*b)
            p[:,:,2]+=.0078*top*np.cos(35.*b+5.*a+i*.821)
            p[:,:,1]+=.025*recessed*(1.-b)**2
            first=p[0]
            # Opening height is lower than the full cell. Round each corner with
            # a pair of support loops to avoid sharp radial creases on the cap.
            center=first.mean(0)
            axis=(p[2]-p[0]).mean(0)
            tilt=np.linalg.lstsq(np.c_[first[:,0]-center[0],np.ones(n)],first[:,2]-center[2],rcond=None)[0][0]
            local=first-center
            local[:,2]-=tilt*local[:,0]
            # Groove and fabric tension change with the air in the chamber.
            rings=[]
            for x,y,w,h,z,pinch in [
                    (.94,.884,.575,.45,-.022,.028),
                    (.974,.737,.754,.58,-.015,.02),
                    (.99,.413,.862,.663,-.015,.013),
                    (.99,.099,.882,.673,-.013,.011),
                    (1.,.027,.898,.685,-.011,.009),
                    (1.,.003,.92,.746,-.009,.006),
                    (1.,.005,.958,.786,-.008,.004),
                    (1.,.016,.964,.811,-.006,.001),
                    (1.,.042,.966,.838,-.006,.0)]:
                ring=local*[w,x,h]
                ring[:,2]+=z+pinch*np.abs(np.cos(a))**3+tilt*ring[:,0]
                ring[:,1]+=.018*np.sin(a)*np.cos(a)*sin(i*.27)
                rings.append(center+ring+axis*y)
            # The tail is stitched flat, then rounded with a small hem.
            terminal=p[-1].copy()
            last=terminal.mean(0)
            zz=terminal[:,2]-last[2]-tilt*(terminal[:,0]-last[0])
            p[-2,:,2]-=.23*zz
            p[-1,:,2]-=.622*zz
            terminal[:,2]-=.871*zz
            terminal[:,1]+=.027
            final=np.array([*rings,*p[1:],terminal])
            shapes.append(final)
        rows=len(final)
        fs=[tuple(reversed(q)) for q in walls(rows,n)]
        mid=np.array([0 if (j%n)<n/2 else 1 for j in range(len(fs))])
        mid[:n*2]=2
        mid[n*2:n*4]=4
        mid[n*4:n*7]=3
        mid[-2:]=2
        data=bpy.data.meshes.new('Ram-air • inset lining %02d'%(i+1))
        data.from_pydata(shapes[0].reshape(-1,3),[],fs)
        for m in [fabric,skin,shadow,trim,lining]:data.materials.append(m)
        data.polygons.foreach_set('material_index',mid.astype('i'))
        for poly in data.polygons:poly.use_smooth=True
        data.update()
        previous=ob.data
        ob.data=data
        ob.shape_key_add(name='Fully inflated')
        key0=ob.shape_key_add(name='Air fills cells',from_mix=False)
        key0.data.foreach_set('co',shapes[1].astype('f').ravel())
        for f in (1,*range(44,81),120):
            key0.value=1.-ease(f,50.,76.)
            key(key0,f,'value')
        if not previous.users:bpy.data.meshes.remove(previous)

def nylon_slider(objs,frames):
    """Replace seven temporary blocks with connected folded cloth and two hems."""
    for ob in objs:hide(ob)
    dull=mat('Guide • nylon','3b434f',.53,.031,grain=.44,scale=225,bump=.00055)
    seam=mat('Guide • seam','555966',.771,.113,grain=.33,scale=149,bump=.00043)
    dark=mat('Guide • folded inside','1d232b',.713)
    base=np.array([p for p,g in frames])
    gain=np.array([g for p,g in frames])
    nx,ny=71,26
    u=np.linspace(0.,1.,nx)[None,:,None]
    path=curve(base,nx)
    axis=unitv(np.gradient(path,axis=1))
    z=unitv(np.cross(axis,[0.,1.,0.]))
    y=unitv(np.cross(z,axis))
    ang=np.arange(ny)[None,None,:]*pi2/ny
    t=np.arange(len(frames))[:,None,None]/24.
    s=np.sin(pi*u)
    center=path[:,nx//2:nx//2+1]
    scale=gain[:,None,None]
    path=center+(path-center)*scale
    across=.0475*np.cos(ang)*(.834+.256*s)
    edge=.0044*np.sin(7.573*u+2*t+1.542)*np.sin(ang)*s
    roll=np.sin(ang)*(.014-.0056*s)+.009*abs(np.cos(ang))**8
    roll=roll+s*(.00753*np.sin(19.*u+1.3*t-.745)+.00521*np.cos(34.*u-1.711*t))
    roll+=.009*np.sin(3.753*u+1.15*t)*np.cos(ang)
    v=path[:,:,None]+((across+edge)*scale)[:,:,:,None]*y[:,:,None]+(roll*scale)[:,:,:,None]*z[:,:,None]
    fs=grid(ny,nx,True)
    idx=np.arange(ny)
    mid=np.where((idx%13<=1)|(idx%13==12),1,np.where(idx>=13,2,0))
    obj=surface('Slider • cloth sewn',v,fs,[dull,seam,dark],None,mid=np.tile(mid,nx-1),step=1)
    obj['deployed_frames']='45 to 91'

def shoulders(a,risers):
    """The branch point stays outboard of the bob, even in the cross wind.
    Keep the slider between the two bundles as the leading edge unfurls."""
    s=a.s
    find=lambda prefix:sorted((o for o in s.objects if o.name.startswith(prefix)),key=lambda o:o.name)
    slider=find('Slider • cloth')
    rings=find('Slider grommet')
    wing=s.objects['Ram-air canopy • 15 cells']
    body=a.head.parent
    fibre=mat('Woven tab • shoulder','14191e',.734,.021,grain=.71,scale=626,bump=.000221)
    links=[make_line('Shoulder fastening • '+str(j),fibre) for j in range(4)]
    saved=[]
    for f in a.age:
        f=int(f);s.frame_set(f)
        P=a.head.matrix_world;inv=P.inverted()
        rise=ease(f,44.,49.)
        # Keep the deployment bag behind her crown until the cells can clear it.
        pulse=ease(f,44.,46.)*(1.-ease(f,47.,51.))
        delta=P.to_3x3()@V((.0,.197*pulse,.014*pulse))
        put_uplift=(P.to_3x3()@V((0.,.175*ease(f,44.,47.)*(1.-ease(f,53.,61.)),.056*ease(f,47.,51.)*(1.-ease(f,54.,62.)))))
        start=[inv@ob.matrix_world@V((0,0,-.5)) for ob in risers]
        end=[inv@ob.matrix_world@V((0,0,.5)) for ob in risers]
        widths=[float(ob.scale.x) for ob in risers]
        anchors=[]
        for j,side in enumerate([-1.,1.]):
            pair=[2*j,2*j+1]
            reach=min(side*end[ix].x for ix in pair)
            dx=side*float(np.logaddexp(.0,77.*(.172-reach)))/77.
            for ix in pair:
                start[ix].x+=.023*side
                end[ix].x+=dx
                anchors.append(body.matrix_world@V((side*.134,.021 if ix%2==0 else .103,.515 if ix%2==0 else .468)))
        saved.append((delta,[P@p for p in start],[P@p+put_uplift for p in end],anchors,widths))
    for o in [*risers,*slider,*rings]:o.animation_data_clear()
    hubs=[]
    panel=[]
    for f,(delta,starts,ends,anchors,widths) in enumerate(saved,1):
        wing.delta_location=delta
        key(wing,f,'delta_location')
        rise=ease(f,44.,49.)
        for j,o in enumerate(risers):
            line_between(o,starts[j],ends[j],f,widths[j])
            line_between(links[j],anchors[j],starts[j],f,max(.00001,.0138*rise))
        mid=[(ends[j]+ends[j+1])*.5 for j in (0,2)]
        hubs.append(mid)
        gain=max(.00001,rise*(1.-ease(f,83.,92.)))
        points=[]
        for j in range(8):
            u=j/7.
            p=mid[1].lerp(mid[0],u)
            p.z-=((.028+.034*cos((f-1.)/24.*5.432))*sin(pi*u)+.011*sin(u*22.4))*rise
            points.append(p)
        panel.append((points,gain))
        for j,r in enumerate(rings):put(r,f,mid[j],sc=gain)
    nylon_slider(slider,panel)
    s.frame_set(1)
    return hubs

def install(a):
    s=a.s;s.frame_set(104)
    dg=bpy.context.evaluated_depsgraph_get()
    cells,lines,risers=all_parts(s)
    bars=[]
    buckle=mat('Slotted alloy • riser cap','4a555c',.364,.691,grain=.119,scale=311,bump=.000094)
    textile=mat('Line stopper • charcoal','242b30',.664,.137,grain=.317,scale=288,bump=.000217)
    for c in 'RL':
        bars.append(make_line('Riser connector • '+c,textile))
        ball('Soft shackle • '+c,(0,0,0),(.018,.021,.017),buckle,n=16,k=8)
    pillows(cells)
    s.frame_set(104)
    fitted=locate(cells,lines,dg)
    hubs=shoulders(a,risers)
    records=[]
    for f in a.age:
        s.frame_set(int(f))
        starts=[(o.matrix_world@V((0.,0.,-.5)),float(o.scale.x)) for o in lines]
        for i in range(32):
            starts[i]=(hubs[int(f)-1][int(i<16)],starts[i][1])
        # The brake webbing is stowed in the slider until she reaches up.
        for j in range(2):
            grasp,width=starts[32+j]
            stowed=hubs[int(f)-1][j]
            starts[32+j]=(stowed.lerp(grasp,ease(f,58.,68.)),width)
        ties=reading(cells,fitted,dg)
        ends=[o.matrix_world@V((0.,0.,.5)) for o in risers]
        records.append((starts,ties,ends))
    for o,(which,ids,weights) in zip(lines,fitted):
        o.animation_data_clear()
        o['canopy_cell']=which
        o['barycentric_vertices']=ids
        o['barycentric_weights']=weights
    for f,(starts,ties,ends) in enumerate(records,1):
        for o,(p,width),tie in zip(lines,starts,ties):line_between(o,p,tie,f,width)
        for j,side in enumerate('RL'):
            p,q=ends[2*j:2*j+2]
            gain=max(.00001,ease(f,44.,49.))
            line_between(bars[j],p,q,f,.01139*gain)
            ob=s.objects['Soft shackle • '+side]
            put(ob,f,loc=(p+q)*.5,sc=V((.017,.021,.017))*gain)
    s.frame_set(1)
