"""C28. Separate the bright instrument panel from the green lines behind it.

The reflected ray from a vertex meets the control board in world space.
Fit its light strip using the first take's camera and the original timing.
Only a handful of board coordinates go back to Blender.
"""
from visor_rays import *
from finish import clip
import cv2 as cv
from scipy.ndimage import gaussian_filter1d
cv.setNumThreads(2)
BASE=Cut(28,'lens14',54)
CAL=DIR/'lens14'/'rays.npz'
def rays():
    a=np.load(CAL)
    assert a['source']==sha(BASE.scene)
    return a['p']

def scan(path,start,xy):
    v=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
    if start:v.set(cv.CAP_PROP_POS_FRAMES,start)
    y=[]
    try:
        for f,a in enumerate(xy):
            ok,b=v.read()
            assert ok and int(v.get(1))==start+f+1
            q=cv.remap(b,np.ascontiguousarray(a[None,:,:2]),None,cv.INTER_LINEAR)
            y.append(q[0,:,::-1])
    finally:v.release()
    return np.stack(y,axis=0)
def masks(data):
    # Use bright yellow-green for the strip. The lit chart has a distinctly
    # lower red component, and the rim has very little green excess.
    r,g,b=data.astype(float).transpose(2,0,1)
    flash=(r>=176)&(g>=173)&(g>=b+21)&(r>=b+18)&(g>r-17)
    green=(g>r+15)&(g>=b+14)&(g>130)
    return flash,green
def report(p,a,b):
    for idx in (1,18,36,40,43,46,49,52,55,60,65,70,74,78,83,87,91,95,99,103,108,111,114,117,120):
        i=idx-1
        def spec(t):
            sel=t[i]
            if sel.sum()<20:return str(sel.sum())
            return str(sel.sum())+' '+str(np.percentile(p[i,sel,2:4],[4,96],axis=0).round(2).ravel().tolist())
        print(idx,spec(a),'vs',spec(b))
def data_source():
    p=rays();ref=MASTER;test=clip(BASE)[0]
    out=CAL.parent/'strip.npz'
    if out.is_file():
        q=np.load(out)
        assert q['master']==SOURCE_SHA and q['scan']==sha(CAL) and q['old']==sha(test)
        return p,q['a'],q['b']
    assert sha(ref)==SOURCE_SHA
    a=scan(ref,BASE.start,p)
    b=scan(test,0,p)
    np.savez_compressed(out,a=a,b=b,master=SOURCE_SHA,scan=sha(CAL),old=sha(test))
    return p,a,b

def show():
    p,a,b=data_source()
    ma,ga=masks(a);mb,gb=masks(b)
    report(p,ma,mb)
    for name,y,l,g in [('ref',a,ma,ga),('lens14',b,mb,gb)]:
        bright=np.flatnonzero(l.sum(1)>90)+1
        print(name,'time',bright.min(),bright.max(),'glare',int(l.sum()),'RGB',np.median(y[l],axis=0),'map',g[:35].sum())
        for start,end in [(0,35),(55,78),(78,104),(104,116)]:
            q=y[start:end];mask=l[start:end]
            print(start,'visible',int(mask.sum()),np.median(q[~mask],axis=0),np.percentile(q[~mask],90,axis=0))


# X,Z are in metres, with the origin at the lower left of the service wall.
# lx and rx are the horizontal intercepts at z=1.1. A single bevel and
# the top and bottom reflectors keep their positions between measurements.
def initial(f):
    positions=[
        [1,.61,.04,1.88,-.064,.947,1.52],
        [37,.54,.06,1.856,-.088,.946,1.475],
        [46,.491,.171,1.867,-.121,.952,1.476],
        [52,.54,.126,1.981,-.172,.855,1.39],
        [60,.691,.404,2.043,-.061,.793,1.242],
        [70,1.021,.94,2.01,-.08,.82,1.201],
        [84,1.07,.944,1.974,-.215,.879,1.284],
        [94,.996,.972,1.926,-.26,.867,1.298],
        [99,.939,.956,1.875,-.162,.806,1.367],
        [105,.893,.936,1.901,-.197,.813,1.441],
        [110,.527,.749,1.821,-.15,.841,1.539],
        [116,.537,.34,1.811,-.088,.854,1.526],
        [120,.608,.123,1.871,-.059,.914,1.511]]
    a=np.array(positions)
    return np.stack([np.interp(f,a[:,0],v) for v in a.T[1:]],axis=-1)

def beam(x,z,coef):
    x0,m,x1,r,z0,z1=coef
    plane=np.minimum(np.minimum(x-x0-m*(z-1.1),x1+r*(z-1.1)-x),
                     np.minimum(z-z0,z1-z))
    return plane
def lip(x,z):
    # The thinner left part is revealed as the hand lifts.
    return np.minimum(np.minimum(x-.331-1.07*(z-1.031),.612+1.14*(z-1.031)-x),
                      np.minimum(z-.978,1.389-z))
def exposure(f):return float(np.interp(f,[1,91,99,106,112,120],[0.,0.,1.,1.,0.,0.]))

def solve(p,frames):
    from scipy.optimize import least_squares
    from scipy.special import expit
    markers=[1,12,26,34,38,41,44,47,50,53,56,59,62,65,68,71,74,77,80,83,86,
             89,92,95,98,101,104,107,110,113,116,119,120]
    results=[]
    for f in markers:
        prior=initial(f)
        x,z=p[f-1,:,2:4].T.astype(float)
        good=(x>.176)&(x<2.32)&(z>.45)&(z<1.76)
        x=x[good];z=z[good];goal=frames[f-1,good].astype(float)
        side=expit(lip(x,z)/.013)*exposure(f)
        scale=np.array([.117,.276,.105,.263,.089,.092])
        def residual(cp):
            main=expit(beam(x,z,cp)/.016)
            return np.r_[(cp-prior)/scale*1.81, np.maximum(main,side)-goal]
        a=least_squares(residual,prior,bounds=(prior-scale*1.57,prior+scale*1.57),
                        method='trf',ftol=.000012,max_nfev=22)
        results.append(a.x)
    from scipy.interpolate import PchipInterpolator
    smooth=gaussian_filter1d(np.stack(results),.616,axis=0,mode='nearest')
    curve=PchipInterpolator(markers,smooth)(np.arange(1,121))
    return curve,np.array(markers)

def compare(y,standard,select):
    x=y[select];b=standard[select]
    return dict(count=len(x),bright=int(x.sum()),reference=int(b.sum()),
        mean_abs_count=float(np.round(np.abs(x.sum(1)-b.sum(1)).mean(),3)),
        iou=float(np.round(np.sum(x&b)/np.sum(x|b),4)),
        disagreement=int(np.sum(x!=b)))

def fit():
    p,a,b=data_source()
    obs,_=masks(a)
    old,_=masks(b)
    curve,markers=solve(p,obs)
    # Compare the geometric strip at held-out times. This is a proxy for
    # the render. It omits glare from the chart, tone mapping and the frame.
    main=beam(p[:,:,2],p[:,:,3],curve.T[:,:,None])
    left=lip(p[:,:,2],p[:,:,3])
    env=np.array([exposure(k) for k in range(1,121)])
    guess=(main>.0)|((left>.0)&(env[:,None]>.72))
    hold=~np.isin(np.arange(1,121),markers)
    print('hold: prior',compare(old,obs,hold),'estimate',compare(guess,obs,hold))
    for f in (1,35,42,53,59,70,83,92,102,109,116,120):
        print(f,np.round(curve[f-1],3).tolist(),'ref/old/estimate',*[u[f-1].sum() for u in (obs,old,guess)])
    record=CAL.parent/'light-board.npz'
    data=dict(rays=sha(CAL),source=SOURCE_SHA,coeff=curve,markers=markers,side=env)
    if record.exists():
        q=np.load(record)
        assert q['rays']==sha(CAL) and np.allclose(q['coeff'],curve,atol=1.e-6)
    else:np.savez_compressed(record,**data)

def check():
    p,a,b=data_source()
    mov=clip(CUTS[28])[0]
    table=np.load(CAL.parent/'light-board.npz')
    assert table['rays']==sha(CAL) and table['source']==SOURCE_SHA
    other=DIR/CUTS[28].tag/'rays.npz'
    updated=np.load(other)
    assert updated['source']==sha(CUTS[28].scene)
    assert np.allclose(p,updated['p'],atol=.0005)
    c=scan(mov,0,p)
    obs=masks(a)[0];info={}
    hold=~np.isin(np.arange(1,121),table['markers'])
    for tag,data in [(BASE.tag,b),(CUTS[28].tag,c)]:
        mask,green=masks(data)
        first_green=green[:35].sum()
        info[tag]=dict(all=compare(mask,obs,slice(None)),held_out=compare(mask,obs,hold),
            map_early=int(first_green),ref_map_early=int(masks(a)[1][:35].sum()),
            median_lit_rgb=np.round(np.median(data[45:98][mask[45:98]],axis=0),2).tolist())
        print(tag,info[tag])
    jput(QC/'visor28.json',dict(source=SOURCE_SHA,output=sha(mov),survey=sha(CAL),
        metric='Light on common lens projections, not screen area',vertices=p.shape[1],
        samples=p.shape[0],measures=info))
if __name__=='__main__':{'show':show,'fit':fit,'check':check}[sys.argv[1]]()
