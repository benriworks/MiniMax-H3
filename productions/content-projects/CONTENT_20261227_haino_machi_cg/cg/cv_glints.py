"""Locate two small window reflections and intermittent highlights on the cheeks."""
from cv_tearful import *
from scipy.ndimage import gaussian_filter,gaussian_filter1d
def find_spots(gray,centres,uv):
    out=np.zeros((2,8,7))
    for i,(upper,lower) in enumerate(EYES):
        cx,cy,r=centres[i,:3]
        x0=int(cx-r-3);y0=int(cy-r-3)
        block=gray[y0:int(cy+r+3),x0:int(cx+r+3)]
        yy,xx=np.mgrid[:len(block),:block.shape[1]]
        x=xx+x0;y=yy+y0
        a=uv[upper];b=uv[lower]
        if i:a=a[::-1];b=b[::-1]
        area=((x-cx)/(r*.958))**2+((y-cy)/r)**2<.715
        area&=(y>np.interp(x,*a.T)+1)&(y<np.interp(x,*b.T)-1.6)
        if area.sum()<25:continue
        bg=np.median(block[area])
        mask=((block>bg+44)&area).astype('uint8')
        n,seg,stats,mean=cv.connectedComponentsWithStats(mask,connectivity=8)
        data=[]
        for j in range(1,n):
            if stats[j,4]<2 or stats[j,4]>82:continue
            use=seg==j
            gain=block[use]-bg
            w=gain/gain.sum()
            u=np.sum(x[use]*w);v=np.sum(y[use]*w)
            sx=np.sqrt(np.sum(w*(x[use]-u)**2)+.31)
            sy=np.sqrt(np.sum(w*(y[use]-v)**2)+.31)
            data.append([(u-cx)/r,(cy-v)/r,sx/r,sy/r,gain.max(),gain.sum(),len(gain)])
        for k,row in enumerate(sorted(data,key=lambda a:-a[5])[:8]):out[i,k]=row
    return out
def cheek(gray,src,tip,sim=False):
    # Normalised arc length along the measured trail. Look within a narrow band
    # and use the median of the two neighbouring regions to estimate diffuse light.
    y=np.linspace(0.,1.,46)[:,None,None]
    if sim:
        src=src+[[0,0],[14.,-.961]]
        tip=tip+[[0,0],[20.,-2.1]]
    coord=src[None]*(1.-y)+tip[None]*y
    amp=2.71*np.sin(np.pi*y[:,:,0])*np.cos(6.23*y[:,:,0]+np.array([-.981,.981]))
    coord[:,:,0]+=amp
    x,z=coord.transpose(2,1,0)
    delta=np.arange(-16,17)
    out=[]
    for i in range(2):
        grid=np.float32(np.stack(np.broadcast_arrays(x[i,:,None]+delta,z[i,:,None]),axis=-1))
        col=cv.remap(gray,grid,None,cv.INTER_LINEAR)
        back=np.median(col[:,abs(delta)>=10],axis=1)
        near=col[:,abs(delta)<=7]-back[:,None]
        light=np.maximum(near-17.,0.)
        out.append(np.stack([near.max(1),light.sum(1),(near>44).sum(1),back],axis=-1))
    return np.array(out)
def analyse(tag):
    iris=np.load(CAST/'wrap_35.npz')['iris']
    uv=np.load(CAST/'eyelid_35_still7.npz')['uv']
    traj=np.load(CAST/'moisture_35.npz')
    source=MASTER if tag=='source' else CG if tag=='final' else clip(Cut(35,tag,54))[0]
    cap=cv.VideoCapture(str(source))
    if tag in ('source','final'):assert cap.set(cv.CAP_PROP_POS_FRAMES,CUTS[35].start)
    eyes=[];tears=[]
    for f in range(120):
        ok,a=cap.read();assert ok
        gray=cv.cvtColor(a,cv.COLOR_BGR2GRAY)
        eyes.append(find_spots(gray,iris[f],uv[f]))
        tears.append(cheek(gray,traj['source'][f],traj['tip'][f],tag!='source'))
    cap.release()
    eyes=np.array(eyes);tears=np.array(tears)
    folder=QC/'lids';folder.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(folder/f'glints_{tag}.npz',windows=eyes,drops=tears)
    print(tag)
    for low,high in [(1,23),(25,46),(49,61),(62,120)]:
        for j in (0,1):
            a=eyes[low-1:high,j];t=tears[low-1:high,j,5:41]
            rows=[]
            for k in range(2):
                v=a[:,k];v=v[v[:,4]>0]
                if len(v):rows.append([len(v),*np.median(v,0).round(3)[:5].tolist()])
            print(low,j,rows,'cheek',np.median(np.mean(t,1),0).round(2))
def solve():
    src=QC/'lids'/'glints_source.npz'
    target=CAST/'window_track_35.npz'
    if target.exists():
        assert np.load(target)['input']==sha(src)
        return
    ref=np.load(src)
    iris=ref['windows'];cheeks=ref['drops']
    raw=cheeks[:,:,:,1]
    light=np.clip((raw-13.)/218.,0.,1.32)
    intensity=gaussian_filter(light,(1.174,0,.759))
    width=gaussian_filter(cheeks[:,:,:,2],(.879,0,.752))
    path=np.zeros((120,2,3,5))
    pivot=np.zeros((120,2,3,2))
    # Follow highlights in three disjoint regions around the optical axis.
    for i in range(2):
        for j in range(3):
            pos=iris[:,i]
            x,y=pos[:,:,0],pos[:,:,1]
            use=[(x<.183)&(y>=.061),(x>=.183)&(y>=.0),y<.061][j]
            score=pos[:,:,5]*use
            a=np.argmax(score,1)
            data=pos[np.arange(len(a)),a,:5].copy()
            data[score.max(1)==0,:]=0
            t=np.arange(120)
            found=np.flatnonzero(data[:,4]>0)
            if not len(found):continue
            for k in range(4):
                path[:,i,j,k]=gaussian_filter1d(np.interp(t,found,data[found,k]),1.22)
            path[:,i,j,4]=gaussian_filter1d(data[:,4],.79)
    np.savez_compressed(target,input=sha(src),reflections=path,light=intensity,width=width)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        solve() if arg=='solve' else analyse(arg)
