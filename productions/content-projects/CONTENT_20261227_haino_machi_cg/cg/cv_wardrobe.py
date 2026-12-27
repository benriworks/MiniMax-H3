"""Measure shoulders, seams, sleeves and the palms against the original film.
405 x 720 staging units. Author landmarks mark open/occluded intervals. Reject
inconsistent tracks, in particular inferred elbows well outside the framing.
"""
from cv_features import *
from scipy.interpolate import PchipInterpolator
GUIDE={
    # shoulder seam top, turn, elbow side, outer cuff, far and near finger ends, neckline
    7:{1:[[171,417],[238,544],[302,617],[343,667],[392,597],[360,603],[236,409]],
       56:[[156,456],[231,618],[320,684],[390,704],[425,663],[388,658],[248,445]],
       113:[[124,527],[194,721],[295,752],[426,829],[474,740],[415,725],[262,502]],
       120:[[121,532],[195,732],[294,764],[427,846],[479,761],[423,749],[269,507]]},
    # shoulder, far shoulder, elbows, wrists, phone top centre
    22:{1:[[112,287],[298,292],[55,439],[350,439],[139,372],[255,372],[202,290]],
       78:[[98,296],[310,298],[41,463],[360,467],[123,394],[267,393],[200,306]],
       94:[[95,293],[316,298],[33,468],[375,480],[124,397],[265,401],[201,313]],
       106:[[87,299],[322,304],[25,479],[384,501],[88,427],[298,422],[192,368]],
       120:[[77,290],[325,302],[17,498],[392,516],[74,418],[303,412],[192,391]]},
    # opening of hood, bent wrist, thumb tip, case corner
    35:{1:[[199,450],[227,644],[355,491],[402,399]],
       36:[[202,472],[215,666],[352,509],[405,428]],
       49:[[202,468],[183,680],[340,529],[412,448]],
       58:[[220,469],[153,732],[266,609],[377,499]],
       68:[[239,470],[60,676],[240,620],[340,641]],
       74:[[239,470],[55,654],[220,623],[306,659]],
       87:[[251,485],[217,874],[326,846],[339,880]],
       120:[[258,506],[310,1421],[333,1217],[325,1364]]}
}
def sample(n):
    guide=GUIDE[n]
    f0,f1=limits(n)
    num=f1-f0
    ref=PchipInterpolator(list(guide),np.array(list(guide.values()),float),axis=0)(np.arange(1,num+1))
    src=cv.VideoCapture(str(MASTER));src.set(1,f0)
    prev=None;rows=[];quality=[]
    for j in range(num):
        ok,m=src.read();assert ok
        b=cv.resize(m,(405,720),interpolation=cv.INTER_AREA)
        gray=cv.cvtColor(b,cv.COLOR_BGR2GRAY)
        now=ref[j].copy()
        q=np.zeros(len(now))
        if prev is not None:
            p=np.float32(rows[-1]).reshape(-1,1,2)
            g=np.float32(now).reshape(-1,1,2)
            opts=dict(winSize=(27,27),maxLevel=3,criteria=(cv.TERM_CRITERIA_COUNT|cv.TERM_CRITERIA_EPS,28,.047))
            moving,v,e=cv.calcOpticalFlowPyrLK(prev,gray,p,g.copy(),flags=cv.OPTFLOW_USE_INITIAL_FLOW,**opts)
            back,v2,_=cv.calcOpticalFlowPyrLK(gray,prev,moving,p.copy(),flags=cv.OPTFLOW_USE_INITIAL_FLOW,**opts)
            conf=smooth(norm(back-p).ravel(),2.4,.171)*smooth(e.ravel(),11.,2.6)*v.ravel()*v2.ravel()
            delta=(moving-g).reshape(-1,2)
            good=np.all((now>[9.,9.])&(now<[396.,711.]),1)
            conf=np.nan_to_num(conf)
            q=conf*smooth(norm(delta),23.,11.)*good
            now+=.923*q[:,None]*delta
        rows.append(now);quality.append(q)
        prev=gray
    src.release()
    dv=sm(np.asarray(rows)-ref,1.93)
    result=ref+dv
    target=OUT/f'wardrobe_{n:02d}.npz'
    np.savez_compressed(target,anchor=ref,measured=result,quality=quality,frames=np.arange(1,num+1))
    print(n,'motion confidence',np.mean(quality,axis=0).round(2),'median delta',np.median(dv,axis=0).round(2).tolist(),flush=True)
if __name__=='__main__':
    cv.setNumThreads(2)
    for n in GUIDE:sample(n)
