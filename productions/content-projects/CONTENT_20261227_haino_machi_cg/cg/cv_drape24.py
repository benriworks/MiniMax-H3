"""Recover a continuous sleeve motion from C24. Preserve the first intensity test.

Use the same three camera heights for both image- and mesh-based comparison.
Compute a smooth change of drape from the projected garment, separate from
light on the arm. Measure all further proposals independently of this fit.
"""
from cv_nape import *
from scipy.ndimage import median_filter
from scipy.interpolate import PchipInterpolator
OUT=CACHE/'cast'/'drape24'

def read_edge(tag):
    with np.load(OUT/f'{tag}.npz') as r:
        assert r['scene']==sha(BUILD/tag/'24.blend')
        x=r['edge'][:,:,0]
        assert np.array_equal(r['y'],[743,782,851,943,1043,1130])
        assert np.isfinite(x[:,2:]).all() and x.shape==(120,6)
        return x,r['camera']
def amounts(tag):
    a,_=measure()
    x,_=read_edge(tag)
    gap=x[:,3:]-a[:,12:15]
    info=dict(samples=int(gap.size),mae=float(np.round(abs(gap).mean(),3)),
        p95=float(np.round(np.percentile(abs(gap),95),3)),
        bands=np.round(abs(gap).mean(0),3).tolist())
    print('Sleeve',tag,info,flush=True)
    return info
def fit():
    src='gale07'
    a,_=measure()
    _,P=read_edge(src)
    x=read_edge(src)[0]
    d=x[:,2:]-a[:,11:15]
    # Ignore flashes near the factory chimneys, not the arm gesture.
    timed=gaussian_filter1d(median_filter(d,size=(5,1),mode='nearest'),2.07,axis=0,mode='nearest')
    y=[619,750,851,943,1043,1130,1225,1450,1600]
    basis=np.c_[np.zeros((120,2)),timed,timed[:,3]*.47,np.zeros((120,2))]
    profile=PchipInterpolator(y,basis,axis=1)(np.arange(1900))
    chart=gaussian_filter1d(profile,17.,axis=1)
    data=dict(scene=sha(BUILD/src/'24.blend'),measure=sha(SPOT/'profile.npz'),input=sha(OUT/(src+'.npz')),
              table=chart,camera=P)
    dst=OUT/'motion.npz'
    if dst.exists():
        with np.load(dst) as z:
            for k,v in data.items():assert np.array_equal(z[k],v)
    else:np.savez_compressed(dst,**data)
    for tag in (PRIOR.tag,src):amounts(tag)
def record():
    take=CUTS[24]
    tags=list(dict.fromkeys([PRIOR.tag,'gale07',take.tag]))
    # Keep the earlier brightness-based result. For a very bright arm,
    # the detected boundary may fall within the fabric. Report it too.
    a,b=measure()
    probe=jget(QC/'tailor'/f'horizon-{take.tag}-all-1.json')
    assert probe['scene']==sha(take.scene) and probe['frames']==list(range(1,121))
    assert len(probe['tests'])==21 and all(v['hits']==v['max']==0 for v in probe['tests'].values())
    takes={c.tag:c for c in (PRIOR,Cut(24,'gale07',44),take)}
    colours={PRIOR.tag:b}
    for tag,c in takes.items():
        if tag!=PRIOR.tag:colours[tag]=scan(clip(c)[0],0)
    assert all(np.isfinite(x).all() for x in colours.values())
    result=dict(source=SOURCE_SHA,output=sha(clip(take)[0]),shot=take.ident,
       observations={k:report(a,v) for k,v in colours.items()},
       clips={k:sha(clip(c)[0]) for k,c in takes.items()},clearance_tests=21*120,
       observation=sha(SPOT/'profile.npz'),unit='px at 1080, evaluated mesh against reference silhouette',
       bands=[943,1043,1130],scenes={tag:sha(BUILD/tag/'24.blend') for tag in tags},
       measurements={tag:amounts(tag) for tag in tags})
    dst=QC/('sleeve-'+take.ident+'.json')
    if dst.exists():assert result==jget(dst)
    else:jput(dst,result)
if __name__=='__main__':
    if sys.argv[1]=='drive':fit()
    elif sys.argv[1]=='check':record()
    else:
        for tag in sys.argv[1:]:amounts(tag)
