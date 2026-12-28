"""Measure the small newsreader head on an exact 1:1 test crop."""
from cv_broadcast import *
ZONE='0.094,0.359,0.433,0.584'
def inspect_crop(tag):
    a,b,c,d=map(float,ZONE.split(','))
    x0=int(a*1080);y0=1920-int((1-b)*1920)
    p=DAILY/(tag+'_detail_'+ZONE)/'19'
    indexes=sorted(int(q.stem) for q in p.glob('????.png'))
    assert indexes
    src=getsource()
    raw=[]
    for f in indexes:
        tone,sat=grade(19)
        filters=';'.join(tone)+f',format=yuv444p,eq=saturation={sat},format=bgr24'
        path=p/f'{f:04}.png'
        h,w=cv.imread(str(path)).shape[:2]
        data=sp.check_output(['ffmpeg','-v','error','-threads','1','-filter_complex_threads','2','-i',str(path),'-filter_complex',filters,
            '-pix_fmt','bgr24','-frames:v','1','-c:v','rawvideo','-threads','1','-f','rawvideo','pipe:1'])
        frame=np.full((1920,1080,3),151,'uint8')
        frame[y0:y0+h,x0:x0+w]=np.frombuffer(data,np.uint8).reshape(h,w,3)
        raw.append(silhouettes(frame))
    out=dict(frames=indexes,scene=sha(BUILD/tag/'19.blend'))
    print(tag,indexes)
    for k in raw[0]:
        z=np.stack([q[k] for q in raw],axis=0)
        delta=src[k][np.array(indexes)-1]-z
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',RuntimeWarning)
            med=np.nanmedian(delta,0)
            error=np.nanmedian(abs(delta),0)
            valid=np.isfinite(delta).sum(0)>=max(1,round(.7*len(indexes)))
            print(k,len(error[valid]),np.round(np.median(error[valid]),2),
                  np.round(np.nan_to_num(med)[::12],1).tolist() if med.ndim==1 else np.round(np.nanmedian(med,axis=0),1))
        out[k]=z
        out['delta_'+k]=med
    np.savez_compressed(QC/f'crop_19_{tag}.npz',**out)
if __name__=='__main__':
    for tag in sys.argv[1:]:inspect_crop(tag)
