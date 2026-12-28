"""Act the two close-up lines. The voice is the author's original, in place.

Curves are keyed by ear at 24 fps, with stops for labial consonants and
rounding for the vowels. Resolve local lips on the tracked 3-D performance.
The original head motion, eye action and expression between lines remain.
"""
import numpy as np
from cvplayer import TOP, BOTTOM, SOURCE, jget, cyc, norm, unitv


def rhythm(fr, points):
    t,z=np.array(points).T
    p=np.interp(fr,t,z)
    # Keep plosive closures nearly a full frame long.
    return np.convolve(np.pad(p,(1,1),mode='edge'),[.085,.83,.085],mode='valid')


def passage(a):
    f=a.age
    pressure=np.asarray(jget(SOURCE/'dialogue.json')[str(a.n)]['jaw'])
    if a.n==33:
        # Zannen da na. ... Watashi wo tomete mo.
        change=[(1,0),(13,0),(16,1),(36,1),(42,0),(54,0),(58,1),(90,1),(94,0)]
        aperture=[(15,2),(17,4.3),(19,13.4),(20,10.6),(22,3.2),
            (24,9.8),(26,7.5),(27,3.8),(28,4.6),(30,13.1),(32,6.1),
            (33,6.7),(35,14.4),(37,10.2),(41,8.7),
            (55,1.7),(58,8.6),(60,14.2),(61,12.4),(63,4.2),
            (65,13.6),(66,15.1),(68,2.6),(69,1.9),(70,4.6),
            (72,11.2),(73,9.3),(75,3.6),(76,2.8),(78,11.4),
            (79,6.1),(80,.21),(81,5.5),(82,10.9),(83,4.7),
            (84,9.4),(85,10.1),(86,.25),(87,4.9),(88,10.8),(89,11.2),(92,3.1)]
        roundness=[(1,0),(55,0),(58,.49),(60,.06),(67,0),(69,.21),
              (71,.83),(73,.72),(75,.39),(78,.811),(80,.21),(82,0),(85,0),(86,.31),
              (88,.9),(89,.81),(92,.242),(96,0)]
    else:
        # Kono purojekuto wa ... owaranai. His smile stays in the pause.
        change=[(1,0),(8,0),(12,1),(47,1),(51,0),(58,0),(61,1),(79,1),(84,0)]
        aperture=[(11,2.4),(12,2.1),(13,5.5),(15,12.7),
            (16,9.8),(17,4.8),(19,12.2),(20,10.5),(22,2.4),(24,2.1),
            (26,.04),(27,.18),(29,5.8),(30,6.2),(31,8.4),(32,11.3),
            (33,7.7),(34,3.2),(35,3.5),(36,9.5),(37,9.3),(38,3.8),
            (39,4.1),(40,4.7),(41,9.8),(42,10.7),(43,6.7),(44,10.1),
            (46,14.7),(47,11.2),(49,7),(59,8),(61,6.2),(63,12.6),(65,13.1),
            (67,9.4),(68,7.2),(70,15.7),(71,9.2),(72,13.7),
            (73,11.2),(74,6.3),(75,9.9),(76,14.2),(78,6.8),(80,4.7),(84,8.9)]
        roundness=[(1,0),(10,0),(13,.71),(15,.94),(17,.55),(19,.91),
            (22,.41),(25,.281),(27,.45),(29,.97),(31,.75),(32,.82),
            (34,.285),(36,.04),(38,.53),(39,.81),(41,.77),(42,.81),(43,.5),
            (45,.15),(47,0),(58,0),(61,.57),(63,.923),(66,.86),(68,.57),
            (70,.1),(72,.01),(74,.017),(77,.04),(80,0)]
    # Modulate stressed vowels with measured energy. Don't pull a closed /m/
    # or /p/ apart even if the recording is voiced.
    return (rhythm(f,change),rhythm(f,aperture)*(.927+.136*pressure)*.001,rhythm(f,roundness))


def direct(a,v):
    if a.n not in (33,34):return
    active,size,r=passage(a)
    center=(v[:,13]+v[:,14])*.5
    side=unitv(v[:,291]-v[:,61])
    back=unitv(np.cross([0.,0.,1.],side))
    up=np.cross(side,back)
    axes=np.stack([side,back,up],axis=1)
    tissue=(v-center[:,None])@axes.transpose(0,2,1)
    X,Y,Z=tissue.transpose(2,0,1)
    width=norm(v[:,291]-v[:,61])
    widen=np.clip(.0618-.0157*r-width,-.0156,.0104)*active
    delta=size-(Z[:,13]-Z[:,14])
    # Soft mandibular rotation about the condyles. Extend into both cheeks,
    # while pinning the temporal part of the face and the bridge of the nose.
    theta=.685*delta[:,None]/.084
    jw=cyc(-Z,-.003,.020)*cyc(.091-Y,.003,.071)*cyc(np.abs(X),.077,.046)
    # Only a proxy field. Adjust the precise vermilion contacts below.
    seed=np.zeros_like(tissue)
    close=np.exp(-((X/.043)**4+(Z/.020)**2))*cyc(Y,.050,.013)
    seed[:,:,1]=jw*((Y-.084)*(np.cos(theta)-1)-(Z-.025)*np.sin(theta))-.00339*r[:,None]*close
    seed[:,:,2]=jw*((Z-.025)*(np.cos(theta)-1)+(Y-.084)*np.sin(theta))
    seed[:,:,0]=np.clip(X/width[:,None],-.5,.5)*widen[:,None]*close
    # Set projected crest and trough on a gently asymmetric dental arcade.
    q=np.linspace(-1,1,len(TOP))[None,:]
    profile=(1.-q*q)**1.253*(1.-.031*q)
    profile=profile*(1.-.55*r[:,None]*q**2)
    H=size[:,None]*profile
    dz=H-(Z[:,TOP]-Z[:,BOTTOM])
    dy=-.139*H-(Y[:,TOP]-Y[:,BOTTOM])
    extra=np.abs(q)**2*.00167*r[:,None]
    target=seed.copy()
    for ring,frac in ((TOP,.228),(BOTTOM,-.772)):
        target[:,ring,2]=dz*frac-extra
        target[:,ring,1]=dy*frac-.0035*r[:,None]*(1.-.357*q**2)
        target[:,ring,0]=widen[:,None]*X[:,ring]/width[:,None]
    # Smooth propagation from the constrained rims into the triangular mesh.
    # Diffusion keeps a natural arch where the upper and lower lips join.
    tri=np.array([tuple(p.vertices) for p in a.old.data.polygons[:852]],dtype=np.int32)
    edges=np.column_stack([tri.ravel(),tri[:,[1,2,0]].ravel()])
    mat=np.zeros((468,468))
    mat[edges[:,0],edges[:,1]]=1.
    mat=np.maximum(mat,mat.T)
    mat/=np.maximum(1.,mat.sum(1,keepdims=True))
    anchors=np.array(TOP+BOTTOM[1:-1])
    influences=np.eye(468)[:,anchors]
    for i in range(21):
        influences=.929*mat@influences
        influences[anchors]=np.eye(len(anchors))
    field=seed+influences@(target-seed)[:,anchors]
    v+=active[:,None,None]*(field@axes)
    assert np.isfinite(v).all()
