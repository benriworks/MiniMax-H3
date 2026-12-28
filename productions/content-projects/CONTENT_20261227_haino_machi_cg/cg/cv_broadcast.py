"""Measure the hair part, neckline and blazer in the edited C19 news window."""
from finish import *
import cv2 as cv,numpy as np,warnings

OUT=CACHE/'cast'
UPPER=np.arange(218,355)
SIDES=np.arange(758,875)
JAW=np.arange(832,971)
COAT=np.arange(921,1103)
W=1080;H=1920

def limits_at(mask,rows,a,b,offset=100):
    section=mask[rows-700,a-offset:b-offset]
    lo=section.argmax(1)+a
    hi=b-1-section[:,::-1].argmax(1)
    return np.where(section.any(1)[:,None],np.c_[lo,hi],np.nan)

def entering(mask,columns,start,stop):
    p=mask[start-700:stop-700,columns-100]
    return np.where(p.any(0),p.argmax(0)+start,np.nan)

def silhouettes(im):
    b,g,r=cv.split(cv.GaussianBlur(im[700:1120,100:466],(5,5),1.03).astype('f'))
    dark=(g<86.)&(r<92.)&(b<100.)
    dermis=(g>86.)&(r>105.)&(r>g+8.)&(r>b+14.)
    jacket=(g<93.)&(r<83.)&(b>r+9.)&(b>g+3.)
    def clean(a,d):
        return cv.morphologyEx(a.astype(np.uint8),cv.MORPH_OPEN,np.ones((d,d),np.uint8))
    hair=clean(dark,4)
    skin=clean(dermis,4)
    navy=clean(jacket,6)
    return dict(crown=entering(hair,UPPER,706,824),
                fringe=entering(skin,UPPER,756,824),
                side=limits_at(hair,SIDES,178,386),
                neck=limits_at(skin,JAW,218,357),
                shoulder=limits_at(navy,COAT,108,462))

def sample(media,index):
    cap=cv.VideoCapture(str(media))
    cap.set(1,index)
    series=[]
    for f in range(120):
        valid,im=cap.read()
        if not valid or im.shape!=(1920,1080,3):raise ValueError(str(f))
        series.append(silhouettes(im))
    cap.release()
    return {k:np.stack([d[k] for d in series],0) for k in series[0]}

def difference(candidate,source):
    delta={};error={}
    for field,x in candidate.items():
        y=source[field]
        data=y-x
        on=np.sum(np.isfinite(data),0)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',RuntimeWarning)
            delta[field]=np.nanmedian(data,0)
            error[field]=np.nanmedian(abs(data),0)
        valid=(on>=80)
        error[field][~valid]=np.nan
        delta[field][~valid]=0.
        finite=error[field][valid]
        print(field,'reliable columns or rows',len(finite),'median abs offset',
              np.round(np.median(finite),1) if len(finite) else None,'signed',
              np.round(delta[field][::21],1).tolist())
    return delta,error

def getsource():
    if sha(MASTER)!=SOURCE_SHA:raise ValueError(MASTER)
    file=OUT/'studio_master.npz'
    if not file.exists():
        reference=sample(MASTER,limits(19)[0])
        np.savez_compressed(file,source=SOURCE_SHA,**reference)
    record=dict(np.load(file))
    assert record.pop('source')==SOURCE_SHA
    return record

def main(tag):
    cv.setNumThreads(2)
    c=Cut(19,tag,46)
    path=clip(c)[0]
    assert path.is_file()
    reference=getsource()
    cand=sample(path,0)
    delta,error=difference(cand,reference)
    target=OUT/f'studio_{tag}.npz'
    if target.exists():
        saved=np.load(target)
        assert saved['capture']==sha(path)
        return
    np.savez_compressed(target,shot=c.ident,source=SOURCE_SHA,capture=sha(path),scene=sha(c.scene),
         **{f'raw_{k}':v for k,v in cand.items()},
         **{f'error_{k}':v for k,v in error.items()},**delta,cv=cv.__version__)
if __name__=='__main__':main(sys.argv[1])
