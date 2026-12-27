"""Wind deformation of the running man's fringe from stabilised silhouettes."""
from cv_office import *

def wind():
    output=OUT/'wind_18.npz'
    assert not output.exists()
    d=np.load(OUT/'wrap_18_safe.npz');H=align(d)
    cap=cv.VideoCapture(str(MASTER))
    cap.set(cv.CAP_PROP_POS_FRAMES,limits(18)[0])
    corners=[]
    for f in range(49):
        valid,im=cap.read();assert valid
        close=map_image(im,H[f],d['lens'][f],d['center'][f],234,300,208,.0)
        gray=cv.cvtColor(close,cv.COLOR_BGR2GRAY)
        hair=cv.GaussianBlur(gray,(5,5),1.91)<45
        # Ignore the diffuse edge of the sky beyond the dark central mass.
        n,m,stats,_=cv.connectedComponentsWithStats(np.uint8(hair))
        k=np.argmax(np.bincount(m[49:76,115:186].ravel(),minlength=n)[1:])+1
        cut=m==k
        x=range_at(cut)-150.
        vals=[]
        for s,idx in ((-1,0),(1,1)):
            band=x[45:100,idx]*s
            height=np.where(np.isfinite(band),163.-np.arange(len(band)),np.nan)
            width=np.nanpercentile(band,94)
            rising=band>max(47,width-8)
            vals.extend([np.clip(width,61,115),np.nanmedian(height[rising]) if np.any(rising) else 121])
        top=208.-np.argmax(cut,axis=0)
        line=np.where(cut.any(0),top,0.)
        crown=np.percentile(line[113:184],90)
        centre=(line[155:193].mean()-line[105:147].mean())
        spread=np.percentile(line[106:188],25)
        corners.append(vals+[crown,centre,spread])
    cap.release()
    a=np.asarray(corners)
    b=gaussian_filter1d(a,.646,axis=0,mode='nearest')
    print(np.round(np.c_[np.arange(1,len(a)+1),b][::2],1))
    np.savez_compressed(output,raw=a,motion=b,uid=d['sha'])
if __name__=='__main__':wind()
