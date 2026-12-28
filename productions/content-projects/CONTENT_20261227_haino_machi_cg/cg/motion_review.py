"""Shot-local optical motion and one-frame transition checks.

All measurements are for finding review frames. The corner sets are sampled
independently on the two movies, not anatomical landmarks in correspondence.
No shot transition is treated as a discontinuity within a shot.
"""
from audit import luminance_frames, cv2, np
from reel import *
import argparse, csv
W,H=288,512
OPTS=dict(winSize=(17,17),maxLevel=3,criteria=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,20,.02))
def flow(a,b):
    corners=cv2.goodFeaturesToTrack(a,400,.006,6,blockSize=5)
    if corners is None:return [0.]*7
    q,s,e=cv2.calcOpticalFlowPyrLK(a,b,corners,None,**OPTS)
    r,t,u=cv2.calcOpticalFlowPyrLK(b,a,q,None,**OPTS)
    diff=(q-corners).reshape(-1,2)
    ok=((s*t).ravel()!=0)&(np.linalg.norm((r-corners).reshape(-1,2),axis=1)<1.3)&(e.ravel()<21)
    v=diff[ok]
    if not len(v):return [0.]*7
    centre=np.median(v,axis=0)
    resid=np.linalg.norm(v-centre,axis=1)
    speed=np.linalg.norm(v,axis=1)
    return [len(v),*centre,*np.percentile(speed,(50,93)),*np.percentile(resid,(93,99))]
def transit(prev,now,after):
    # A flash that changes back immediately can also come from a fast edge or a spark.
    # Average over a small area before finding where to look.
    before=cv2.absdiff(prev,now)
    end=cv2.absdiff(now,after)
    through=cv2.absdiff(prev,after)
    impulse=cv2.subtract(cv2.min(before,end),through)
    patch=cv2.boxFilter(impulse,cv2.CV_32F,(19,19),borderType=cv2.BORDER_REPLICATE)
    _,peak,_,(x,y)=cv2.minMaxLoc(patch)
    return [peak,x,y,(impulse>18).mean()*100,cv2.absdiff(now,after).mean()]
def examine(movie):
    planes=luminance_frames(movie,W,H)
    for c in CUTS.values():
        frames=[cv2.GaussianBlur(next(planes),(3,3),.7) for _ in range(c.length)]
        for i in range(1,c.length):
            prev=frames[i-1];now=frames[i]
            vals=flow(prev,now)
            hint=transit(prev,now,frames[i+1]) if i+1<c.length else [0.]*5
            yield [c.n,i+1,c.start+i,*vals,cv2.absdiff(prev,now).mean(),*hint]
    assert next(planes,None) is None
FIELDS='shot frame abs0 samples camera_dx camera_dy speed50 speed93 local93 local99 change flash19 x y flasharea nextchange'.split()
def get(file,folder):
    key=sha(file)
    out=folder/f'{file.stem}-{key[:12]}.csv'
    if not out.exists():
        rows=[]
        for row in examine(file):
            if row[1]==2 and row[0]%6==1:print(file.name,'shot',row[0],flush=True)
            rows.append(row)
        assert len(rows)==TOTAL-len(CUTS)
        with out.open('x',encoding='utf8',newline='') as f:
            writer=csv.writer(f)
            writer.writerow(FIELDS)
            writer.writerows([[round(float(k),5) for k in row] for row in rows])
    data=np.genfromtxt(out,delimiter=',',names=True)
    assert len(data)==TOTAL-len(CUTS) and list(data.dtype.names)==FIELDS
    assert all(np.isfinite(data[k]).all() for k in FIELDS)
    return data,key
def metrics(seq):
    change=seq['change']
    ratio=np.ones(len(change))
    for i,x in enumerate(change):
        neighbours=change[max(i-6,0):i+7]
        ratio[i]=max(0.,x-.4)/(np.median(neighbours)+.25)
    length=len(change)
    t=int(np.argmax(ratio))
    z=int(np.argmax(seq['flash19']))
    m=int(np.argmax(change))
    high=np.percentile(seq['speed93'],95)
    runs=0
    for i,k in enumerate((change<.27).tolist()):
        if not k:start=i+1
        elif i==0:start=0
        if k:runs=max(runs,i+1-start)
    return {k:round(float(y),3) for k,y in dict(
        corners=np.median(seq['samples']),mostly_still_steps=runs,median_change=np.median(change),
        top_motion=high,typical_motion=np.median(seq['speed93']),local_motion=np.median(seq['local93']),
        typical_direction_x=np.median(seq['camera_dx']),typical_direction_y=np.median(seq['camera_dy']),
        max_change=change[m],at_change=m+2,burst=ratio[t],at_burst=t+2,
        flash19=seq['flash19'][z],at_flash=z+2,flash_x=seq['x'][z],flash_y=seq['y'][z],
        max_flash_area=seq['flasharea'].max(),analysed=length).items()}
def main(work):
    folder=QC/'motion'
    folder.mkdir(exist_ok=True,parents=True)
    source,ref=get(MASTER,folder)
    assert ref==SOURCE_SHA
    if work=='source':return
    path=CG if work=='final' else Path(work)
    if path!=CG:
        assert 'Scratch' in path.parts and path.stem.startswith('in-progress-') and path.is_file()
    trial,key=get(path,folder)
    assert np.array_equal(source['abs0'],trial['abs0'])
    cuts=[]
    for c in CUTS.values():
        def part(data):
            p=data[data['shot']==c.n]
            assert np.array_equal(p['frame'],np.arange(2,c.length+1)) and np.all(p['abs0']==p['frame']+c.start-1)
            return metrics(p)
        u=part(source);v=part(trial)
        cuts.append(dict(number=c.n,frames=c.length,reference=u,output=v))
        print(f"{c.code}  M {u['typical_motion']:5.2f} {v['typical_motion']:5.2f} "
              f"still {v['mostly_still_steps']:3.0f}  burst {v['burst']:4.1f}/{int(v['at_burst'])} "
              f"flash {v['flash19']:5.1f}/{int(v['at_flash'])}  {v['max_flash_area']:4.1f}%")
    out=dict(source=ref,output=key,final=path==CG,definition='independent LK samples at 288x512, shot-local adjacent pairs',
             width=W,height=H,steps=len(trial),triplets=len(trial)-len(CUTS),stats=cuts)
    name='final' if path==CG else 'rehearsal-'+key[:12]
    file=folder/(name+'.json')
    if file.exists():assert jget(file)==out
    else:jput(file,out)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('movie',help='source, final, or the path to a scratch rehearsal')
    args=cli.parse_args()
    main(args.movie)
