"""Track the exposed shoe tips, ankles, and kneecaps in the original cut.

Coordinates are screen-space estimates in a 405 x 720 review copy, not ground
truth on hidden joints. Keep the manual positions, optical estimate, and pose
landmarks separate. Unseen positions are a guide for continuity only.
"""
from cv_brace import walk,limits,optflow,sm,smooth,cv,MASTER,OUT,norm,ROOT,np,sha,PchipInterpolator
import sys
# frame, L knee, R knee, L ankle, R ankle, L toe, R toe
POSE={
31:[
 [1,286,361,201,368,308,457,261,478,357,456,308,522],
 [9,291,368,204,370,312,465,267,485,360,463,315,530],
 [17,284,376,197,389,316,465,271,486,369,465,327,538],
 [25,276,394,175,393,340,478,264,502,397,506,315,543],
 [32,249,405,125,424,346,499,238,505,396,536,295,543],
 [38,244,405,85,465,339,506,207,527,390,550,260,542],
 [42,243,411,67,509,333,502,185,526,386,544,246,536],
 [46,250,425,58,532,331,504,179,523,386,544,239,534],
 [50,264,447,66,533,331,507,185,522,383,541,238,539],
 [55,279,459,84,534,331,506,190,514,381,540,239,534],
 [60,279,449,104,536,335,492,199,511,384,530,239,533],
 [64,276,443,106,534,333,485,202,508,382,533,239,533],
 [68,257,429,117,546,323,506,207,510,372,572,242,536],
 [72,228,412,121,542,293,523,208,507,310,595,227,528],
 [76,218,411,130,538,278,551,211,507,250,617,231,520],
 [80,210,407,136,532,274,559,219,509,230,622,237,519],
 [85,215,410,144,530,273,560,227,509,228,621,240,514],
 [94,228,412,149,530,275,567,233,514,244,625,244,515],
 [105,244,423,151,535,284,569,239,514,258,624,249,521],
 [120,257,426,151,537,294,572,246,518,275,625,253,527]],
32:[
 [1,254,417,115,619,291,625,277,572,249,695,288,579],
 [21,258,428,113,633,291,639,276,588,248,718,288,606],
 [45,271,453,98,675,301,681,278,643,250,761,285,657],
 [59,269,464,90,704,300,718,272,660,247,792,292,681],
 [76,275,491,81,754,300,771,269,691,247,854,298,717],
 [94,282,534,75,838,300,883,270,761,249,953,286,812],
 [120,293,595,67,942,312,1012,259,825,252,1159,298,890]]}
def read(n,tag):
    path=OUT/f'foot_marks_{n}_{tag}.npz'
    if path.exists():raise FileExistsError(path)
    data=np.array(POSE[n],float);ids=data[:,0].astype(int)-1
    seed=PchipInterpolator(ids,data[:,1:].reshape(-1,6,2))(np.arange(120))
    current=seed.copy();confidence=np.full((120,6),.731)
    cap=cv.VideoCapture(str(MASTER))
    cap.set(cv.CAP_PROP_POS_FRAMES,limits(n)[0])
    frames=[];enhance=cv.createCLAHE(2.118,(13,16))
    for f in range(120):
        ok,a=cap.read()
        if not ok:raise RuntimeError(f)
        y=cv.cvtColor(cv.resize(a,(405,720),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
        frames.append(enhance.apply(y))
    cap.release()
    for i,j in zip(ids,ids[1:]):
        a,m=walk(range(i,j+1),seed,frames)
        b,h=walk(range(j,i-1,-1),seed,frames)
        r=np.linspace(0.,1.,len(a))[:,None,None]
        current[i:j+1]=(1.-r)*a+r*b[::-1]
        confidence[i+1:j]=.5*m[:-1]+.5*h[::-1][1:]
    pose=np.load(ROOT/f'qa/parapet/pose{n}.npz')['screen'][:,[25,26,27,28,31,32]]
    score=pose[:,:,3]*pose[:,:,4]
    delta=pose[:,:,:2]-current
    weight=.547*score**1.5*np.exp(-np.square(norm(delta)/22.362))
    delta=np.nan_to_num(delta)
    target=sm(current+delta*weight[:,:,None],1.091)
    f=np.arange(1,121)
    x,y=target.transpose(2,0,1)
    visible=smooth(x,403.,381.)*smooth(y,713.,668.)*smooth(x,7.,30.)
    if n==31:
        visible[:,3]*=np.interp(f,[1,41,63,71,83,120],[.736,.902,.957,.237,.068,.03])
        visible[:,5]*=np.interp(f,[1,24,33,55,63,71,81,120],[.864,.921,.723,.717,.639,.231,.034,.051])
    else:
        visible[:,3]*=.091;visible[:,5]*=.068
    print('MEASURED',n,'confidence',np.mean(confidence,0).round(3),'tracked departure',np.percentile(norm(target-seed),[50,95,100]).round(3))
    assert np.all(np.isfinite(target))
    np.savez_compressed(path,points=data,seed=seed,pose=pose,flow=current,target=target,
                        source=sha(MASTER),confidence=confidence,visible=visible,opencv=cv.__version__)
if __name__=='__main__':
    for k in (31,32):read(k,sys.argv[1])
