"""Model a continuous wrist for the right glove in the C30 close-up.
Match the orientation of every annulus to the flexed forearm in each pose.
The cuff bead over the white sleeve stays a separate part.
"""
from cvplayer import *
from neckline import readco,writeco
def transform(m,p):
    return np.einsum('fij,f...j->f...i',m[:,:3,:3],p)+m[:,None,None,:3,3]*1000.
def prepare(p,strength=1.,vol=1.,bend=1.,padding=0.):
    # Arm space, millimeters. Four existing rows plus the new panels make
    # the first 140 mm. Leave the measured thumb and the finger tips intact.
    n=36
    target=p[:,4].copy();behind=p[:,5]
    center=target.mean(1,keepdims=True)
    a=target-center
    az=np.arange(n)[None]*(-2.*np.pi/n)
    phase=np.mean((a[:,:,0]+a[:,:,1]*1j)*np.exp(-1j*az),axis=1)
    assert np.min(np.abs(phase))>10.
    phase=np.unwrap(np.angle(phase))[:,None]
    angle=phase+az
    direction=np.stack([np.cos(angle),np.sin(angle),np.zeros_like(angle)],-1)
    # A rolled seam at the top of the gauntlet. The profile is keyed to
    # forearm height, not a fixed point on the screen.
    s=np.array([0.,.040,.08,.12,.159,.191,.237,.281,.337,.389,.438,.499,.561,.61,.667,
                .717,.764,.812,.856,.908,.944,.969,1.,1.06,1.108,1.154,1.191,1.235,1.282,1.346,1.418,1.523])
    lo=np.clip(s,0.,1.)[:,None,None]
    over=np.maximum(0.,s-1.)[:,None,None]
    last=93.
    end=direction*45.54+[0.,0.,last]
    core=unitv(target-behind)
    up=unitv(.773*core+.227*np.array([.0,.0,1.]))
    control=target+up*17.93*bend
    high=end-direction*4.74-[0.,0.,32.]
    path=target[:,None]*(1.-lo)**3+3.*control[:,None]*lo*(1.-lo)**2
    path+=3.*high[:,None]*lo**2*(1.-lo)+end[:,None]*lo**3
    path+=over*(direction[:,None]*12.68+[0.,0.,last])
    # Fill the hollow where the two tubes previously met. Compare with
    # an oval that follows the thumb during radial deviation.
    line=path.mean(2,keepdims=True)
    u=path-line
    length=np.linalg.norm(u,axis=-1,keepdims=True)
    fit=np.interp(s,[0.,.124,.253,.336,.468,.646,.934,1.15,1.286,1.55],
        [34.,36.12,36.49,35.86,37.31,40.6,44.9,47.6,49.1,44.8])[:,None,None]
    if padding:
        fit=fit+padding*cyc(s,.0,.218)[:,None,None]*cyc(s,1.139,.751)[:,None,None]
    peak=np.cos(2.*az-.617)[None,:,:,None]*cyc(s,.65,.0)[:,None,None]*.077
    amount=cyc(s,.0,.229)[:,None,None]
    corr=(fit*(1.+peak)-length)*vol*amount
    ang=az[:,None,:,None]
    hd=s[None,:,None,None]
    pleat=np.sin(27.4*hd+1.35*np.cos(ang*2.-.42)+.584*np.sin(ang*4.+.712))
    pleat*=.713+.463*np.sin(ang*3.+hd*4.16)
    pleat+=.382*np.cos(45.2*hd+2.2*np.sin(ang*2.+hd*.42))
    pleat+=.807*np.sin(ang*4.+10.4*hd-.434)
    fold=pleat*cyc(hd,.0,.152)*cyc(hd,1.46,1.19)
    path+=unitv(u)*(corr+fold*strength)
    # Smooth the hand-to-forearm connection before creating the shapes.
    comb=np.concatenate([p[:,5:3:-1],path[:,1:]],axis=1)
    for _ in range(3):
        comb[:,1:7]+=.34*(.5*(comb[:,:6]+comb[:,2:8])-comb[:,1:7])
    assert np.isfinite(comb).all()
    return comb[:,1:]
def hem(g):
    # Keep the high bead where it wrapped over the original sleeve.
    p=readco(g.data.vertices)*1000.
    z=p[:,2].copy()
    angle=np.arctan2(p[:,1],p[:,0])
    u=np.linalg.norm(p[:,:2],axis=1)
    height=np.interp(z,[-11.,.0,16.,39.,80.,125.,166.,217.],
                     [91.,96.,99.,104.,118.,132.,166.,217.])
    fade=cyc(z,162.,114.)
    want=np.interp(height,[89.,95.,99.,104.,110.,117.,123.,131.,141.,164.],
                            [39.,41.,43.5,49.,51.,48.9,52.,54.,54.,57.])
    wave=1.16*np.sin(4.*angle+.097*z)+1.24*np.cos(3.*angle-.62)
    p[:,:2]*=1.+(fade*(want+wave-u)/u)[:,None]
    p[:,2]=height+fade*1.52*np.sin(2.*angle+.024*z)
    writeco(g.data.vertices,p*.001)
    g.data.update()
def weight(rec,shape,bulk,travel,plump=0.):
    # Add a rounder roll above the index metacarpal and the web space
    # when pressure on the fingertips creases the latex.
    rel=np.linalg.inv(rec['frames'][:,0])@rec['frames'][:,1]
    q=transform(rel,shape[:,:,None]*1000.)[:,:,0]
    f=np.arange(1.,121.)[:,None]
    on=cyc(f,46.,57.)*cyc(f,106.,88.) if plump else cyc(f,33.,57.)*cyc(f,106.,88.)
    x,y,z=q.transpose(2,0,1).copy()
    arch=cyc(x,-68.,-30.)*cyc(x,55.,31.)*cyc(y,-66.,-26.)*cyc(y,80.,41.)
    top=cyc(z,30.,55.)*cyc(z,104.,75.)
    side=cyc(z,16.,46.)*cyc(z,111.,72.)*cyc(y,-67.,-32.)*cyc(y,91.,39.)
    q[:,:,2]+=bulk*side*top*cyc(x,-83.,-59.)*cyc(x,63.,28.)*on
    q[:,:,0]+=bulk*side*on*.635*cyc(x,-53.,-25.)*cyc(x,60.,19.)
    wrap=on*arch*cyc(z,21.,38.)*cyc(z,89.,61.)
    q[:,:,1]-=travel*wrap
    q[:,:,2]-=travel*.196*wrap*cyc(z,75.,51.)
    if plump:
        # Spread the volume of the web over the back of the hand as the
        # index and middle metacarpals roll over the shoulder of the case.
        palm=cyc(z,31.,62.)*cyc(z,111.,87.)*cyc(y,-47.,9.)*cyc(y,103.,63.)
        adv=np.tanh((x+21.)*.042)
        q[:,:,0]+=plump*palm*adv*on
        q[:,:,1]+=plump*.579*palm*adv*on
        q[:,:,2]+=plump*.39*palm*cyc(z,56.,79.)*on
        # Smooth the material over the knuckles without moving fingertips.
        faces=np.load(CACHE/'cast'/'glove_topology.npz')['quads']
        edge=np.unique(np.concatenate([faces.reshape(-1,1),np.roll(faces,-1,axis=1).reshape(-1,1)],1),axis=0)
        adj=[set() for _ in range(q.shape[1])]
        for i,j in edge:
            if i!=j:adj[i].add(j);adj[j].add(i)
        active=np.flatnonzero((cyc(z,33.,55.)*cyc(z,96.,72.)*on).max(0)>.0005)
        deg=max(len(adj[i]) for i in active)
        weights=np.zeros((len(active),deg))
        idx=np.zeros(weights.shape,dtype=int)
        for k,i in enumerate(active):
            ids=sorted(adj[i])
            idx[k,:len(ids)]=ids
            weights[k,:len(ids)]=1./len(ids)
        smooth=cyc(z,34.,52.)*cyc(z,94.,72.)*cyc(y,-59.,-32.)*cyc(y,85.,63.)
        factor=(smooth*on)[:,active,None]
        for j in range(5):
            mean=np.einsum('fijd,ij->fid',q[:,idx],weights)
            q[:,active]+=.574*(mean-q[:,active])*factor
    # Preserve an air gap above the red button at maximum compression.
    d=(q-[0.,-27.,24.])/[17.7,17.7,9.92]
    ii,jj=np.nonzero((norm(d)<1.16)&(on>0))
    q[ii,jj]+=unitv(d[ii,jj])*(1.16-norm(d[ii,jj]))[:,None]*[17.7,17.7,9.92]
    return transform(np.linalg.inv(rel),q[:,:,None])[:,:,0]*.001
def arm(s,o,amplitude,volume,bend,padding=0.,bulk=0.,travel=0.,plump=0.):
    rec=np.load(CACHE/'cast'/'controller_oil12.npz')
    assert str(rec['scene'])==sha(BUILD/'oil12'/'30.blend')
    wrist=rec['frames'][:,1]
    fore=rec['frames'][:,2]
    M=np.linalg.inv(fore)@wrist
    count=len(o.data.vertices)
    shape=np.array([readco(k.data) for k in o.data.shape_keys.key_blocks],float)
    if bulk or travel:shape=weight(rec,shape,bulk,travel,plump)
    p=shape[:,:504].reshape(120,14,36,3)
    cube=transform(M,p*1000.)
    path=prepare(cube,amplitude,volume,bend,padding)
    # Swap out the mesh data block. Reuse the original object, including
    # local transformations, all light receivers, visibility and rig parent.
    arc=transform(np.linalg.inv(M),path)*.001
    p[:,:5]=arc[:,:5][:,::-1]
    rows=arc[:,5:][:,::-1].reshape(120,-1,3)
    points=np.concatenate((shape,rows),axis=1)
    fs=[tuple(t.vertices) for t in o.data.polygons]
    old=np.empty(count,'f')
    o.data.attributes['Anatomical region'].data.foreach_get('value',old)
    idx=np.arange(count,points.shape[1]).reshape(-1,36)
    levels=[*idx,np.arange(36)]
    assert len(fs[0])==36 and set(fs[0])==set(range(36))
    fs[0]=tuple(int(j) for j in idx[0,::-1])
    for a,b in zip(levels,levels[1:]):
        for j in range(36):
            k=(j+1)%36
            fs.append((int(a[j]),int(a[k]),int(b[k]),int(b[j])))
    tags=np.r_[old,np.full(points.shape[1]-count,5.)].astype('f')
    material=o.data.materials[0]
    mesh=bpy.data.meshes.new('Hand • radial joint and continuous latex')
    mesh.from_pydata(points[0].tolist(),[],fs)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(fs),dtype=np.bool_))
    mesh.materials.append(material)
    mesh.attributes.new('Anatomical region','FLOAT','POINT').data.foreach_set('value',tags)
    mesh.attributes.new('Zone','INT','FACE').data.foreach_set('value',np.array([tags[h[-1]] for h in fs],np.int32))
    mesh.update()
    o.data=mesh
    morph(o,points)
    hem(s.objects['Rubber gauntlet'])
    print('CONTINUOUS',points.shape,len(fs),len(idx),flush=True)
