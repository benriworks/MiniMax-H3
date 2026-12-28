"""Measure the visible skin, clothes and floor of the plant shots.
All readings are descriptive statistics of the local film and our previous
renders. Do not treat an object-ID mask as ground truth on the source film.
"""
from finish import *
import numpy as np
import cv2 as cv
import sys
cv.setNumThreads(2)
CAST=CACHE/'cast'
GROUPS=['outside','face','eye','chest','sleeve','cuff','shoes','trousers','gloves','mask','hair','hardware','soldier','floor','haze']
BASE={26:('sideH',44),31:('joint6',54),32:('joint6',54)}
def frames(file,index,begin):
    v=cv.VideoCapture(str(file))
    if not v.isOpened():raise FileNotFoundError(file)
    v.set(cv.CAP_PROP_POS_FRAMES,begin)
    for i in range(1,max(index)+1):
        if not v.grab():raise ValueError(i)
        if i in index:
            ok,img=v.retrieve()
            assert ok
            yield cv.resize(img,(405,720),interpolation=cv.INTER_AREA)
    v.release()
def base_data(n):
    tag,spp=BASE[n]
    c=Cut(n,tag,spp)
    data=dict(np.load(CAST/f'plant_id_{n:02d}_{tag}.npz'))
    assert str(data['scene'])==sha(c.scene)
    return c,data
def stats(n,tag=None,spp=49,derive=False):
    prev,data=base_data(n)
    c=Cut(n,tag,spp) if tag else prev
    label=f'{n}_{c.tag}'
    if tag and tag!=prev.tag:
        # A changed pose and focal length must have their own screen-space
        # coverage. Never measure a new shoulder with the previous mask.
        path=CAST/f'plant_id_{n:02d}_{tag}.npz'
        if derive:path=path.with_stem(path.stem+'_test')
        data=dict(np.load(path))
        assert data['scene']==sha(c.scene)
    folder=QC/'plant'
    folder.mkdir(parents=True,exist_ok=True)
    masks=data['masks']
    index=data['index'].tolist()
    if not derive:
        cut=clip(c)[0]
        assert c.checked() and cut.is_file()
        candidate=frames(cut,index,0)
        source=frames(MASTER,index,c.start)
        pairs=list(zip(index,masks,source,candidate))
    else:
        pairs=[]
        for f,m in zip(index,masks):
            p=QC/'preview-hall'/c.tag/c.code/f'{f:04d}.png'
            src=c.path(f,True)
            if not src.is_file():continue
            if not p.is_file():
                p.parent.mkdir(parents=True,exist_ok=True)
                extra,filters=graph(n,f)
                assert not extra
                filters=filters.replace('[out]',',scale=405:720:in_color_matrix=bt709:flags=area,format=rgb24[out]')
                ff('-i',src,'-filter_complex',filters,'-map','[out]','-frames:v','1','-threads','2','-update','1',p)
            result=cv.imread(str(p))
            assert result is not None
            b=next(frames(MASTER,[1],c.start+f-1))
            pairs.append((f,m,b,cv.resize(result,(405,720),interpolation=cv.INTER_AREA)))
    y,x=np.mgrid[0:720,0:405]
    samples=[]
    for f,m,original,cg in pairs:
        assert original.shape==cg.shape==(720,405,3)
        outside=(m==0)
        ground=outside&(y>(456 if n==26 else 492 if n==31 else 564))
        fog=outside&(y>(251 if n==26 else 316))&(y<(399 if n==26 else 503))
        # Exposure percentile and local contrast of the shot, independent
        # of the movement of fluorescent reflections across the floor.
        g=np.stack([cv.cvtColor(v,cv.COLOR_BGR2GRAY) for v in [original,cg]])
        g=np.float32(g)
        detail=np.stack([v-cv.GaussianBlur(v,(0,0),1.72) for v in g])
        for k,name in enumerate(GROUPS):
            area=(m==k) if k<13 else ground if k==13 else fog
            area=cv.erode(np.uint8(area),np.ones((5,5) if k in (3,4,7,12,13,14) else (3,3),np.uint8)).astype(bool)
            if area.sum()<19:continue
            density=g[:,area]
            sample={'frame':int(f),'surface':name,'support':int(area.sum())}
            for j,o in enumerate(['source','cg']):
                rgb=(original if j==0 else cg)[area][:,::-1]
                sample[o]=[float(x) for x in np.round(np.r_[np.percentile(density[j],[20,50,90]),
                   np.percentile(abs(detail[j,area]),77),np.median(rgb,0)],3)]
            samples.append(sample)
    assert len(pairs)>0
    result={}
    print(label,len(pairs),'frames. Each row is original / CG. Median, P90, detail and RGB.',flush=True)
    for name in GROUPS:
        rows=[s for s in samples if s['surface']==name]
        if not rows:continue
        rr=np.round(np.median([[v['source'],v['cg']] for v in rows],axis=0),2)
        result[name]=rr.tolist()
        print(name,rr[:,1:].round(1).tolist())
    jput(folder/(label+('_test' if derive else '')+'.json'),
           {'cut':label,'mask':str(data['scene']),'source':sha(MASTER),'scene':sha(c.scene),'proxy':[405,720],
            'definition':['p20','median','p90','detail77','medianR','medianG','medianB'],
            'section_median':result,'samples':samples})
if __name__=='__main__':
    for item in sys.argv[1:]:
        n,*a=item.split(':')
        stats(int(n),*([] if not a else [a[0],int(a[1]),len(a)>2]))
