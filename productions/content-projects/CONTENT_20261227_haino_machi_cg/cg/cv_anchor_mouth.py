"""Measure the brightness of the newsreader's mouth against the same opening in the master.
Landmark coordinates use full resolution. There is no template for unobserved frames.
"""
from finish import *
import cv2 as cv, numpy as np
from scipy.interpolate import PchipInterpolator
cv.setNumThreads(3)
DATA=CACHE/'cast'
Q=QC/'announcer'
BASE19=Cut(19,'read14',46)
TOP=[78,191,80,81,82,13,312,311,310,415,308]
BOTTOM=[78,95,88,178,87,14,317,402,318,324,308]
def map_grid(a,b,r=(-.33,1.43),width=57,height=41):
    u=np.linspace(.076,.924,width)
    def sample(seq):
        arc=np.linalg.norm(np.diff(seq,axis=0),axis=1).cumsum()
        return PchipInterpolator(np.r_[0,arc]/arc[-1],seq)(u)
    m=sample(a)
    n=sample(b)
    return (m[None]+(n-m)[None]*np.linspace(*r,height)[:,None,None]).astype('f')
def measure(im,uv,left=0,top=0):
    pos=map_grid(uv[TOP],uv[BOTTOM])
    picture=cv.remap(im,pos-np.array([left,top],'f'),None,cv.INTER_CUBIC).astype('f')
    luma=picture@np.array([.114,.587,.299])
    # Central incisors, their flanks and the lower inside rim, without the skin.
    crown=luma[9:17,16:41]
    bowl=luma[19:26,16:41]
    band=luma[9:26,14:42]
    red=picture[:,:,2]-picture[:,:,1]
    tail=picture[23:29,17:40]
    lip=picture[31:39,14:43]
    return np.r_[uv[14,1]-uv[13,1],crown.mean(),np.percentile(crown,90),bowl.mean(),
                 np.percentile(band,10),np.std(np.mean(crown,axis=0)),red[19:26,16:41].mean(),
                 red[31:39,14:43].mean(),tail.mean(axis=(0,1))[::-1],lip.mean(axis=(0,1))[::-1]]
def scan(src,original):
    uv=np.load(DATA/'wrap_19.npz')['uv']
    cap=cv.VideoCapture(str(src))
    if original:cap.set(cv.CAP_PROP_POS_FRAMES,BASE19.start)
    rows=[]
    for q in uv:
        ok,im=cap.read();assert ok and im.shape==(1920,1080,3)
        rows.append(measure(im,q))
    cap.release()
    return np.stack(rows)
def read(c,base=False):
    src=MASTER if base else clip(c)[0]
    Q.mkdir(exist_ok=True,parents=True)
    cache=Q/('tone-'+('reference' if base else c.tag)+'.npz')
    digest=sha(src)
    if base:assert digest==SOURCE_SHA
    if not cache.exists():
        np.savez_compressed(cache,readings=scan(src,base),sha=digest)
    db=np.load(cache)
    assert db['sha']==digest
    return db['readings']
def report(a,b,tag,nums=None):
    seq=np.arange(1,121) if nums is None else np.array(nums)
    target=a[seq-1]
    masks=[target[:,0]>4.25,(target[:,0]>1.97)&(target[:,0]<=4.25),target[:,0]<=1.97]
    summaries=[]
    for group,mask in zip(['wide','middle','narrow'],masks):
        if not mask.any():continue
        def med(x):return np.round(np.median(x[mask].astype(float),axis=0),1).tolist()
        entry=dict(category=group,n=int(mask.sum()),src=med(target),cg=med(b),mae=med(abs(b-target)))
        summaries.append(entry)
        print(group,entry['n'],entry['src'],entry['cg'])
    assert tag.isalnum()
    output=Q/('tone-'+tag+'.json')
    result=dict(columns=['gap_px','upper','q90','lower','q10','horizontalSD','inner_RminusG',
            'lip_RminusG','tongue_R','tongue_G','tongue_B','lip_R','lip_G','lip_B'],groups=summaries,frames=seq.tolist())
    if output.exists():
        old=jget(output)
        assert result['columns']==old['columns'] and result['frames']==old['frames']
        assert len(result['groups'])==len(old['groups'])
        for x,y in zip(old['groups'],result['groups']):
            assert x['n']==y['n'] and x['category']==y['category']
            for k in ('mae','src','cg'):assert np.allclose(x[k],y[k],atol=.101)
    else:jput(output,result)
def main(tag):
    c=Cut(19,tag,46)
    a=read(BASE19,True)
    b=read(c)
    report(a,b,tag)
    for f in (10,17,32,42,58,87,93,103,117):
        print(f,np.round(a[f-1,:7],1),np.round(b[f-1,:7],1))
def zone(tag,roi):
    c=Cut(19,tag,46)
    x0,y0,x1,y1=map(float,roi.split(','))
    left=int(x0*1080);top=1920-int((1.-y0)*1920)
    uv=np.load(DATA/'wrap_19.npz')['uv']
    folder=DAILY/(tag+'_detail_'+roi)/c.code
    readings=[];nums=[]
    tone,sat=grade(19)
    for image in sorted(folder.glob('????.png')):
        f=int(image.stem)
        pixels=cv.imread(str(image));h,w=pixels.shape[:2]
        # The 3D image is tested before laying the studio's lower third over it.
        # Use the local framing of this test only. No crop is used for output.
        filters=';'.join(tone)+f',crop={2*(w//2)}:{2*(h//2)}:0:0,scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv444p,eq=saturation={sat},unsharp=5:5:0.29:3:3:0,format=yuv420p,scale=in_color_matrix=bt709,format=bgr24[proof]'
        buf=ff('-i',image,'-filter_complex',filters,'-map','[proof]','-pix_fmt','bgr24',
               '-frames:v','1','-c:v','rawvideo','-threads','1','-f','rawvideo','pipe:1',stdout=sp.PIPE).stdout
        out=np.frombuffer(buf,'uint8').reshape(2*(h//2),2*(w//2),3)
        readings.append(measure(out,uv[f-1],left,top));nums.append(f)
    measured=np.stack(readings)
    target=read(BASE19,True)
    report(target,measured,tag+'sample',nums)
    for f,s in zip(nums,measured):
        print(f,'delta',np.round(s[1:8]-target[f-1,1:8],1))
if __name__=='__main__':
    if len(sys.argv)>2:zone(*sys.argv[1:3])
    else:main(sys.argv[1])
