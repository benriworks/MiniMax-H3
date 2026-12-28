"""Compare iris, sclera and upper eyelid in C35. Measures colour on two variable
masks projected from the actual eyelids. Not an identity or similarity score."""
from finish import *
import cv2 as cv
import numpy as np
cv.setNumThreads(2)
CAST=CACHE/'cast'
CROP='0.376,0.257,0.831,0.414'
EYES=[([33,246,161,160,159,158,157,173,133],[33,7,163,144,145,153,154,155,133]),
      ([263,466,388,387,386,385,384,398,362],[263,249,390,373,374,380,381,382,362])]
FIELDS=['f','eye','area','pixels','b','g','r','y25','y50','y85','y99']
def masks(uv,centres,f):
    for j,(top,bottom) in enumerate(EYES):
        a=uv[f-1,top];b=uv[f-1,bottom]
        if j:a=a[::-1];b=b[::-1]
        cx,cy,r=centres[f-1,j,:3]
        x0=max(0,int(a[0,0]));x1=min(1080,int(a[-1,0]+1))
        y0=max(0,int(a[:,1].min())-43);y1=min(1920,int(b[:,1].max())+24)
        y,x=np.mgrid[y0:y1,x0:x1]
        u=np.interp(x,*a.T);v=np.interp(x,*b.T)
        eye=(y>u+3.5)&(y<v-4.)&(x>x0+12)&(x<x1-12)
        reach=np.hypot((x-cx)*1.07,y-cy)/r
        width=(x-x0)/(x1-x0)
        below=(width>.23)&(width<.77)
        tests=[eye&(reach<.85),eye&(reach>1.22),
               below&(y>u-17.)&(y<u-5.),
               below&(y>u-36.)&(y<u-20.),
               below&(y>v+4.)&(y<v+18.)]
        for k,mask in enumerate(tests):
            if k<2 and (25<=f<=46 or mask.sum()<71):continue
            yield j,k,y[mask],x[mask]
def measure(tag):
    iris=np.load(CAST/'wrap_35.npz')['iris']
    uv=np.load(CAST/'eyelid_35_still7.npz')['uv']
    crop=tag.endswith('-test')
    if crop:
        a,b,c,d=map(float,CROP.split(','))
        x0=int(a*1080);y0=1920-int((1-b)*1920)
        p=DAILY/(tag[:-5]+'_detail_'+CROP)/'35'
        indexes=sorted(int(q.stem) for q in p.glob('????.png'))
        assert indexes
    else:
        x0=y0=0
        source=MASTER if tag=='source' else CG if tag=='final' else clip(Cut(35,tag,54))[0]
        cap=cv.VideoCapture(str(source))
        if tag in ('source','final'):assert cap.set(cv.CAP_PROP_POS_FRAMES,CUTS[35].start)
        indexes=range(1,121)
    rows=[]
    for f in indexes:
        if crop:
            tone,sat=grade(35)
            filters=';'.join(tone)+f',format=yuv444p,eq=saturation={sat},format=bgr24'
            src=p/f'{f:04}.png'
            h,w=cv.imread(str(src)).shape[:2]
            data=sp.check_output(['ffmpeg','-filter_complex_threads','2','-v','error','-threads','1','-i',str(src),'-filter_complex',filters,
                '-pix_fmt','bgr24','-frames:v','1','-c:v','rawvideo','-threads','1','-f','rawvideo','pipe:1'])
            frame=np.frombuffer(data,np.uint8).reshape(h,w,3)
        else:
            ok,frame=cap.read()
            assert ok and frame.shape[:2]==(1920,1080)
        gray=cv.cvtColor(frame,cv.COLOR_BGR2GRAY)
        for j,k,y,x in masks(uv,iris,f):
            inside=(x>=x0)&(y>=y0)&(x<x0+frame.shape[1])&(y<y0+frame.shape[0])
            if inside.mean()<.99:continue
            iy=y[inside]-y0;ix=x[inside]-x0
            med=np.median(frame[iy,ix],0)
            rows.append([f,j,k,len(ix),*med,*np.percentile(gray[iy,ix],[25,50,85,99])])
    if not crop:cap.release()
    out=QC/'lids';out.mkdir(exist_ok=True)
    rows=np.array(rows)
    np.savetxt(out/(tag+'.csv'),rows,delimiter=',',fmt='%.2f',header=','.join(FIELDS))
    return rows
def stats(tags):
    values={t:measure(t) for t in tags}
    if 'source' not in tags:values['source']=np.loadtxt(QC/'lids'/'source.csv',delimiter=',')
    for t,u in values.items():
        base=values['source']
        for l,h in [(1,24),(25,46),(47,120)]:
            q=u[(u[:,0]>=l)&(u[:,0]<=h)]
            if not len(q):continue
            baseline=base[np.isin(base[:,0],q[:,0])]
            print(t,l,h,len(np.unique(q[:,0])),end=' ')
            if t.endswith('-test'):
                # A crop can omit (or bisect) the far eye as she turns. Only
                # compare the exact (frame, eye, band) keys inside the ROI.
                keys=set(map(tuple,q[:,:3]))
                assert len(q)==len(keys)
                if len(q)!=len(baseline):print('partial',len(q),'of',len(baseline),end=' ')
                baseline=baseline[[tuple(row) in keys for row in baseline[:,:3]]]
            for area in range(5):
                z=q[q[:,2]==area]
                if not len(z):continue
                orig=baseline[baseline[:,2]==area]
                assert np.array_equal(z[:,:3],orig[:,:3])
                lum=np.median(z[:,8])
                diff=np.median(np.abs(z[:,8]-orig[:,8]))
                print(('iris','white','lid','orbit','tear')[area],f'{lum:.1f}/{diff:.1f}',end=' ')
            print(flush=True)
if __name__=='__main__':stats(sys.argv[1:])
