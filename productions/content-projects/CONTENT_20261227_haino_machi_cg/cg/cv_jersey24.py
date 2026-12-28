"""Read sweater values at fixed distances from the measured edge of C24.

The upper two bands can cross the skyline; their contribution to the dye is
reduced. A fixed material, independent of time, keeps the folds alive as the
camera pulls in. Samples at the last two positions lie on the back.
"""
from cv_nape import *
from cv_drape24 import OUT
TAKE=Cut(24,'mist04',48)
ROWS=np.array([743,782,851,943,1043,1130,953,1093])
def samples(p,start,a):
    cap=cv.VideoCapture(str(p))
    cap.set(cv.CAP_PROP_POS_FRAMES,start)
    values=[]
    for f in range(120):
        ok,img=cap.read()
        assert ok and img.shape==(1920,1080,3)
        sample=[]
        for y,x in zip(ROWS,[*a[f,9:15],763,761],strict=True):
            x=int(x)
            q=img[y-6:y+6,x+15:x+56,::-1].reshape(-1,3)
            sample.append(np.median(q,0))
        values.append(sample)
    cap.release()
    return np.array(values)
def reading():
    a,_=measure()
    assert TAKE.checked(True)
    file=clip(TAKE)[0]
    p=OUT/'knit.npz'
    if not p.exists():
        v=samples(MASTER,CUTS[24].start,a)
        old=samples(file,0,a)
        np.savez_compressed(p,original=SOURCE_SHA,scene=sha(TAKE.scene),prior=sha(file),ref=v,before=old,rows=ROWS)
    data=np.load(p)
    assert data['original']==sha(MASTER)==SOURCE_SHA and np.array_equal(data['rows'],ROWS)
    assert data['scene']==sha(TAKE.scene) and data['prior']==sha(file)
    return data
def table(arr):
    return np.median(arr,0).round(2).tolist()
def compare():
    q=reading();a,_=measure()
    c=CUTS[24];file=clip(c)[0]
    assert c.tag!=TAKE.tag and c.checked(True)
    v=samples(file,0,a)
    def errors(u):
        return dict(median_rgb=table(u),mae_channels=float(np.abs(u[:,2:]-q['ref'][:,2:]).mean().round(3)),
             sleeve_rgb=table(np.median(u[:,2:6],1)),back_rgb=table(np.median(u[:,6:],1)))
    result=dict(source=SOURCE_SHA,prior=sha(clip(TAKE)[0]),output=sha(file),scene=sha(c.scene),shot=c.ident,
                samples=720,rows=ROWS[2:].tolist(),image=[1080,1920],
                note='RGB medians of 41 by 12 pixel patches. Four near sleeve, two back. Same locations throughout.',
                ref=errors(q['ref']),before=errors(q['before']),after=errors(v))
    jput(QC/f'knit-{c.ident}.json',result)
    print(result,flush=True)
def final_band():
    from cv_drape24 import read_edge
    tag='harbor03'
    base=OUT/(tag+'.npz')
    edge,camera=read_edge(tag)
    ref,_=measure()
    difference=edge[:,2:]-ref[:,11:15]
    offset=gaussian_filter1d(np.clip(difference,-12.,9.),2.3,axis=0)
    anchor=np.c_[np.zeros(120),offset,np.zeros(120)]
    pts=dict(scene=sha(BUILD/tag/'24.blend'),probe=sha(base),reference=sha(SPOT/'profile.npz'),
             camera=camera,offset=anchor,rows=[772,851,943,1043,1130,1243])
    path=OUT/'hem.npz'
    if path.is_file():
        with np.load(path) as old:
            for k,v in pts.items():assert np.array_equal(v,old[k])
    else:np.savez_compressed(path,**pts)
    print(offset.min(0),offset.max(0))

if __name__=='__main__':
    if sys.argv[-1]=='read':
        d=reading()
        print('median values',table(d['ref']),table(d['before']))
    elif sys.argv[-1]=='fold':final_band()
    elif sys.argv[-1]=='check':compare()
    else:raise SystemExit('read/fold/check')
