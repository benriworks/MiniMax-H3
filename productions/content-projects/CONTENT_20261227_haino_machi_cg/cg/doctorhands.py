"""A fully closed latex glove. The contact patch inherits its calibrated path
from the switch animation. The thenar web and all joints are rebuilt as one piece.
"""
from cvplayer import *
from dexterity import sculpt

def join_cuff(v,fs,regions,old):
    # Old cross sections are local to the moving wrist and already aligned with
    # the elbow. Blend five rings into the back of the hand and the palm.
    n=36
    base=len(regions)
    arm=old[:,:16*n].reshape(len(v),16,n,3).copy()
    palm=v[:,:14*n].reshape(len(v),14,n,3)
    # Offset the negative-y wrist extension along the actual forearm axis.
    a=arm[:,14,17]+arm[:,14,35]-arm[:,15,17]-arm[:,15,35]
    axis=unitv(a)
    for j,(section,w) in enumerate([(12,1.),(14,.983),(14,.661),(15,.447),(16,.239),(17,.154),(18,.04)]):
        target=old[:,n*section:n*(section+1)].copy()
        if j==1:target+=.0019*axis[:,None]
        if j==2:target-=.00387*axis[:,None]
        if j==3:target-=.0041*axis[:,None]
        if j==4:target-=.0021*axis[:,None]
        palm[:,j]+=w*(target-palm[:,j])
    # End the cuff at the sleeve, hidden under a folded bead.
    last=12
    P=arm[:,:last].copy()
    # Relax longitudinal kinks at the wrist but keep the bead sharp.
    tube=np.concatenate([P,palm[:,:6]],axis=1)
    for _ in range(6):
        tube[:,8:-1]+=.347*((tube[:,7:-2]+tube[:,9:])*.5-tube[:,8:-1])
    P[:]=tube[:,:last];palm[:,:6]=tube[:,last:]
    v=np.concatenate([v,P.reshape(len(v),-1,3)],axis=1)
    idx=np.arange(base,len(v[0])).reshape(-1,n)
    levels=[*idx,np.arange(36)]
    assert len(fs[0])==36
    fs[0]=tuple(idx[0,::-1])
    for q,r in zip(levels,levels[1:]):
        for j in range(n):
            k=(j+1)%n;fs.append((q[j],q[k],r[k],r[j]))
    regions=np.r_[regions,np.full(last*n,6,dtype=int)]
    return v,fs,regions

def pad(v,old,regions):
    # Last rows of the calibrated patch run from 14 mm to 25.35 mm
    # distal to the last joint, including the compliant tip.
    finger=np.where(regions==0)[0].reshape(-1,12)
    q=old[:,831:1059].reshape(len(old),19,12,3)
    g=finger[-9:]
    stop=np.stack([(q[:,13]+q[:,14])*.5,q[:,14],.5*(q[:,14]+q[:,15]),.19*q[:,14]+.81*q[:,15],
                  q[:,15],.5*(q[:,15]+q[:,16]),q[:,16],q[:,17],q[:,18]],1)
    blend=np.array([.183,.51,.817,.934,1.,1.,1.,1.,1.])[None,:,None,None]
    v[:,g]+=blend*(stop-v[:,g])

def glove(a):
    d=np.load(DATA/f'cloth_{a.n:02d}_{a.input}.npz')
    assert d['sha']==a.data['sha']
    wrist=a.s.objects['R • wrist']
    o=a.s.objects['Gauntlet • continuous']
    old=np.empty((a.N,len(o.data.vertices)*3),np.float32)
    keys=o.data.shape_keys.key_blocks
    for i in range(a.N):keys[i].data.foreach_get('co',old[i])
    old=old.reshape(a.N,-1,3)
    assert list(o['finger_boundary'])==[1059,1287,1515,1743]
    o.name='Legacy • contact trajectory'
    for t in wrist.children_recursive:
        if t.type in ('CURVE','MESH'):hide(t)
    v,fs,mid,regions=sculpt(28,-1,d['bones'][:,0],True)
    # Thicker latex over the knuckles. The thumb rises from the thenar pad.
    for i in range(5):
        digit=np.where(regions==i)[0].reshape(-1,12)
        q=v[:,digit]
        c=q.mean(2,keepdims=True)
        k=np.interp(np.arange(len(digit)),[0,6,11,27,37],[.992,.981,.996,1.013,1.045])
        v[:,digit]=c+(q-c)*k[None,:,None,None]
    pad(v,old,regions)
    v,fs,regions=join_cuff(v,fs,regions,old)
    from canvas_sleeves import press
    press(a,v,regions)
    for k in range(4):
        digit=np.where(regions==k)[0].reshape(-1,12)
        v[:,digit[1:6],2]+=.00176*np.sin(np.linspace(.1,pi,5))[:,None]
    # The shortest intermediate phalanx needs more cloth on the dorsal side.
    # Roll the creases into the palm along the inner side of the little finger.
    p=v[:,np.flatnonzero(regions==3)].reshape(a.N,-1,12,3)
    p[:,:4,:,1]-=np.array([.71,.81,.76,.32])[None,:,None]*.001
    c=p.mean(2,keepdims=True)
    radius=1.-.037*np.exp(-((np.arange(p.shape[1])-11)/3.93)**2)
    p=c+(p-c)*radius[None,:,None,None]
    for _ in range(13):
        z=p[:,6:18,:5]
        z[:,1:-1]+=.78*((z[:,:-2]+z[:,2:])*.5-z[:,1:-1])
    v[:,np.flatnonzero(regions==3)]=p.reshape(a.N,-1,3)
    # The rubber on the back of a knuckle bridges the prominent joints.
    # Axial thickness and gap at the web must be tuned separately.
    for j in range(4):
        digit=np.where(regions==j)[0].reshape(-1,12)
        p=v[:,digit]
        h=np.array([-.407,-.829,-1.,-.829,-.407,0.,.407,.829,1.,.829,.407,0.])
        k=np.arange(len(digit))[:,None]
        weight=np.maximum(.0,h)**1.06
        reach=(.00362 if j else .00289)*np.exp(-((k-9.)/9.)**2)+.00174*np.exp(-((k-21.)/12.)**2)
        out=p-p.mean(axis=2,keepdims=True)
        p+=unitv(out)*(reach*weight)[None,:,:,None]
        if j==0:p[:,27:]=v[:,digit[27:]]
        v[:,digit]=p
    latex=bpy.data.materials['Protective latex']
    bs=next(t for t in latex.node_tree.nodes if t.type=='BSDF_PRINCIPLED')
    socket(bs,'Roughness',.388);socket(bs,'Coat Weight',.098)
    socket(bs,'Specular IOR Level',.097);socket(bs,'Coat Roughness',.36)
    for label,mul in [('Key light',.794),('Fresnel strip',.791),('Cool line on glove',1.19)]:
        if label in a.s.objects:a.s.objects[label].data.energy*=mul
    g=surface('Gauntlet • continuous',v,fs,latex,wrist,level=2)
    g['finger_boundary']=[int(np.max(np.where(regions==j)[0])+1) for j in range(5)]
    mark=g.data.attributes.new(name='Anatomical region',type='FLOAT',domain='POINT')
    mark.data.foreach_set('value',np.float32(regions))
    attr=g.data.attributes.new(name='Zone',type='INT',domain='FACE')
    attr.data.foreach_set('value',np.array([regions[f[-1]] for f in fs],np.int32))
    print('Latex surface',g.name,len(v[0]),len(fs),flush=True)
