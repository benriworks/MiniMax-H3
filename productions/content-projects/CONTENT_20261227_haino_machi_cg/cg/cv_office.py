"""Read the anchor's jacket, hair part and the dishevelled runner's hair.

Lengths are in local millimetres. Silhouettes are measured once across the
performance. No camera image is used for the suit, hair or environment.
"""
from reconstruction import *
import sys

def align(d):
    # This is the same uniform normalisation used when binding the head.
    H=d['view'].copy()
    Q=d['film']
    v=H[:,:3,3]
    mag=(Q[:,:3,3]*v).sum(1)/(v*v).sum(1)
    H[:,:3]*=mag[:,None,None]
    return H

def map_image(image,H,fl,center,height,width,ceiling,depth=.02):
    z=ceiling-np.arange(height,dtype='f')
    x=np.arange(width,dtype='f')-width/2
    p=H[None,None,:3,3]+.001*(H[None,None,:3,0]*x[None,:,None]+H[None,None,:3,2]*z[:,None,None])
    p+=H[None,None,:3,1]*depth
    uv=(p[:,:,:2]/p[:,:,2:])*fl+center
    return cv.remap(image,np.float32(uv),None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)

def range_at(mask):
    a=np.argmax(mask,1)
    b=mask.shape[1]-1-np.argmax(mask[:,::-1],1)
    return np.where(mask.any(1)[:,None],np.stack([a,b],axis=1),np.nan)

def sample(n):
    cv.setNumThreads(2)
    assert n in (18,19)
    dst=OUT/f'office_{n:02d}.npz'
    assert not dst.exists()
    d=np.load(OUT/f'wrap_{n:02d}_safe.npz' if n==18 else OUT/f'wrap_{n:02d}.npz')
    body=np.load(OUT/f"cloth_{n:02d}_{str(d['tag'])}.npz")
    assert body['sha']==d['sha']
    H=align(d)
    shutters=body['camera']@body['body']
    handle=cv.VideoCapture(str(MASTER),cv.CAP_FFMPEG)
    k=limits(n)[0]
    assert handle.set(cv.CAP_PROP_POS_FRAMES,k)
    assert round(handle.get(cv.CAP_PROP_POS_FRAMES))==k
    luma=[];suit=[];skin=[];idx=[]
    for i in range(120 if n==19 else 52):
        ok,img=handle.read();assert ok
        if n==18 and i>=48:continue
        B=d['lens'][i];c=d['center'][i]
        fg=map_image(img,H[i],B,c,315,330,210,.0)
        gray=cv.cvtColor(fg,cv.COLOR_BGR2GRAY)
        luma.append(gray)
        idx.append(i+1)
        if n==19:
            blazer=map_image(img,shutters[i],B,c,435,560,609,-.131)
            hsv=cv.cvtColor(blazer,cv.COLOR_BGR2HSV)
            blue=cv.inRange(hsv,(88,49,23),(135,255,143))
            blue=cv.morphologyEx(blue,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(7,7)))
            cnt,lab,stats,_=cv.connectedComponentsWithStats(blue,8)
            q=int(np.argmax(stats[1:,4]))+1
            cloth=lab==q
            suit.append(range_at(cloth)-280.)
            skin.append(range_at((~cloth[:,195:365])&(blazer[:,195:365,2]>120))-85.)
    handle.release()
    # At each image-aligned height the trimmed median damps the effect of
    # hair flying across the background and of occasional eyes in shadow.
    L=np.median(luma,axis=0)
    L=cv.GaussianBlur(np.float32(L),(7,7),1.719)
    lo=85 if n==19 else 34
    hair=range_at(L<lo)-165.
    head=range_at(L<118)-165.
    outer=210.-np.argmax(L<lo,axis=0)
    top=np.where((L<lo).any(0),outer,np.nan)
    lower=210.-range_at((L[:141]<lo).T)[:,1]
    data=dict(uid=d['sha'],frames=idx,tool=cv.__version__,crown=top,
        lower=lower,envelope=hair,face=head)
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        if n==19:
            data.update(suit=np.nanmedian(suit,axis=0),throat=np.nanmedian(skin,axis=0))
    print(n,len(idx),'crown',np.c_[top,lower][85:246:16].T)
    print('sides',hair[45:220:16].T)
    if n==19:
        print('coat',np.c_[data['suit'],data['throat']][67:415:24].T)
    np.savez_compressed(dst,**data)
if __name__=='__main__':
    for n in sys.argv[1:]:sample(int(n))
