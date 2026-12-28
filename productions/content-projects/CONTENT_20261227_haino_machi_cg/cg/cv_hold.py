"""C24. Observe the amount of uncovered hand as Nagi turns on the roof.

A color gate is used only within a small window on the cuff and hand. Use a
separate geometric test after fitting for skin, cuff and trouser clearance.
"""
from cv_jersey24 import *

def skeleton(data,cameras):
    m=cameras@data['wrist']
    a=data['glove']
    w=a@m[:,:3,:3].transpose(0,2,1)+m[:,None,:3,3]
    z=a@m[:,3:4,:3].transpose(0,2,1)+m[:,None,3:4,3]
    p=w[:,:,:2]/z*[540,-960]+[540,960]
    return np.round(np.nanmean(np.where(a[:,:,1:2]<-.057,p,np.nan),axis=1)).astype(int)
def skin(img,center):
    x,y=center
    p=img[y-103:y+91,x-81:x+83,:]
    b,g,r=cv.split(cv.GaussianBlur(p,(3,3),.63).astype('f'))
    hit=(r-b>=-3.)&(r>=34.)&(r<156.)&(r-g>=-4.)
    hit=cv.morphologyEx(np.uint8(hit),cv.MORPH_CLOSE,np.ones((6,6),'uint8'))
    _,label,st,centers=cv.connectedComponentsWithStats(hit)
    mask=(st[:,4]>39)&(st[:,4]<6900)
    mask[0]=False
    i,j=np.nonzero(mask[label])
    if len(j)<67:return [np.nan]*5
    l,h=np.percentile(j,[1.5,98.5])+x-81
    t,b=np.percentile(i,[2,98])+y-103
    return [l,t,h,b,len(j)]
def observe(path,start,centre):
    cap=cv.VideoCapture(str(path))
    assert cap.set(cv.CAP_PROP_POS_FRAMES,start)
    seen=[]
    for c in centre:
        ok,img=cap.read()
        assert ok
        seen.append(skin(img,c))
    cap.release()
    return np.asarray(seen)
def measure_hand():
    raw=OUT/'hold.npz'
    data=np.load(raw)
    cameras=np.load(OUT/'mist04.npz')['camera']
    centre=skeleton(data,cameras)
    assert data['scene']==sha(TAKE.scene)
    out=OUT/'hand_area.npz'
    file=clip(TAKE)[0]
    if not out.exists():
        ref=observe(MASTER,CUTS[24].start,centre)
        current=observe(file,0,centre)
        np.savez_compressed(out,digit=sha(raw),prior=sha(file),source=sha(MASTER),
                              ref=ref,old=current,centres=centre)
    rec=np.load(out)
    assert rec['source']==SOURCE_SHA and rec['prior']==sha(file) and rec['digit']==sha(raw)
    refs=rec['ref'];ours=rec['old']
    good=np.isfinite(refs[:,0])
    print('Cuff',good.sum(),np.isfinite(ours[:,0]).sum(),np.nanmedian(refs-ours,0).round(1))
    print(np.c_[np.arange(1,121),refs,ours][::10].round())
    return refs,ours
def final():
    ref,old=measure_hand()
    c=CUTS[24];file=clip(c)[0]
    guide=np.load(OUT/'hand_area.npz')
    current=observe(file,0,guide['centres'])
    keep=np.isfinite(ref[:,0])&np.isfinite(old[:,0])&np.isfinite(current[:,0])
    def stats(s):
        w=s[keep,2]-s[keep,0]
        h=s[keep,3]-s[keep,1]
        return dict(height_median_px=round(float(np.median(h)),3),
                    width_median_px=round(float(np.median(w)),3),
                    height_mae_px=round(float(np.mean(abs(h-(ref[keep,3]-ref[keep,1])))),3),
                    area_median_px=round(float(np.median(s[keep,4])),1))
    topo=np.loadtxt(ROOT/'qa'/'contact'/('topology-24-'+c.tag+'-1.csv'),delimiter=',')
    assert topo.shape==(120,4) and not topo[:,1:].any()
    result=dict(source=SOURCE_SHA,prior=sha(clip(TAKE)[0]),output=sha(file),scene=sha(c.scene),shot=c.ident,
       valid=[int(sum(np.isfinite(p[:,0]))) for p in (ref,old,current)],all_valid=int(keep.sum()),
       evidence='Approximation based on a skin-tone gate below the cuff. Highlights, cool shadows and foreshortening affect the readings.',
       ref=stats(ref),before=stats(old),after=stats(current),self_intersections=0,geometry_frames=120)
    print(result,flush=True)
    jput(QC/f'cuff-{c.ident}.json',result)

if __name__=='__main__':
    if sys.argv[-1]=='check':final()
    else:measure_hand()
