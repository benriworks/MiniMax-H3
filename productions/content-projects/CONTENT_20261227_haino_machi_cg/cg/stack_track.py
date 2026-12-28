"""C24. Track the stack mouth, the sill, the drive of the settling tank,
the profile and the hanging hand in the roof shot. Film measurements at 540x960."""
from search_track import *

points=np.array([
 [205,319],[211,347],[285,348],[285,500],[230,334],[178,569],[30,589],[71,659],[238,565],[504,526],
 [361,243],[353,284],[346,305],[392,305],[421,331],[439,292],[427,252],[347,370],[382,339],
 [308,636],[303,596],[375,587],[462,577],[411,389],[429,375],[409,408],[472,413],
 [138,735],[137,800],[192,852],[23,820],[448,677],[505,670],[352,923],[444,906]],dtype=float)
def measure():
    file=ROOT/'qa'/'parapet'/'pillar24.npz'
    if file.exists():
        b=np.load(file)
        return b['tr'],b['bounds'],b['sky']
    v=cv.VideoCapture(str(MASTER));v.set(1,limits(24)[0])
    tr=[];bounds=[];sky=[]
    u=(points*2).astype('f')
    for f in range(120):
        ok,im=v.read();assert ok
        g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
        if f:
            u,st,err=cv.calcOpticalFlowPyrLK(prev,g,u,None,winSize=(39,39),maxLevel=3,
                criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,32,.0019))
        prev=g;tr.append(u*.5)
        tile=cv.resize(im,(540,960),interpolation=cv.INTER_AREA)
        row=[]
        l=cv.cvtColor(tile,cv.COLOR_BGR2GRAY)
        # Outlines can cross an eye, so take medians over strips.
        for y in (258,277,303,334,368,416,475,532,582,612,638,660,699,770,817):
            section=l[y-2:y+3,201:]
            span=np.where(section.mean(axis=0)<(95 if y<=320 else 67))[0]
            if len(span):row+=[201+span[0],201+span[-1]]
            else:row+=[999,0]
        x=np.where((l[:254,251:]<71).sum(axis=1)>37)[0]
        row.append(x.min() if len(x) else 999)
        bounds.append(row)
        b,g,r=cv.split(tile[:319,:289].astype(float))
        yellow=np.clip(g-b+12,0,92)
        v0=np.arange(289)
        sky.append([(j,float((v0*np.mean(yellow[j:j+10],axis=0)).sum()/max(1,yellow[j:j+10].sum()*.1)),
               round(float(yellow[j:j+10].sum()),1)) for j in [10,31,60,88,115,146,178,219,270,307]])
    v.release()
    np.savez_compressed(file,tr=tr,bounds=bounds,sky=sky)
    return np.array(tr),np.array(bounds),np.array(sky)
def metrics():
    tr,b,sky=measure()
    for i,a in enumerate(tr.transpose(1,0,2)):
        print(i,a[[0,24,48,65,84,100,119]].round().astype(int).flatten())
    for f in (0,11,24,43,56,63,70,83,96,105,119):
        print(f,b[f,:18],b[f,-1])
    print('plume',sky[[0,29,69,95,119],:,1].round().astype(int))


camera0=Cam((0,-4.717,1.443),(0,0,1.085),27.162)
def view(v):
    x,y,z,pitch,yaw=v
    p=np.array([x,y,z])
    return Cam(p,p+[sin(yaw),cos(yaw),-tan(pitch)],camera0.angle)
def camera_track(tr):
    fixed=[0,1,2,4,5,6,7,8,27,28,29,30,31,32,33,34]
    base=np.vstack([camera0.side(points[[0,1,2,4]],71.861),
           camera0.lift(points[[5,6,7,8]],-6.064),
           camera0.lift(points[[27,28,29,30,31,32,33,34]],np.array([.421,.271,.02,.213,.421,.421,.0,.0]))])
    marks=tr[:,fixed]
    dens=gf(marks,1.944,axis=0)
    p0=np.array([0.,-4.717,1.443,atan2(.358,4.717),0.])
    result=[];e=[]
    for f,row in enumerate(dens):
        weights=np.clip((959-row[:,1])*.042,0.,1.)*np.clip((row[:,0]-2)*.05,0.,1.)*np.clip((536-row[:,0])*.05,0.,1.)
        weights[:8]=1.621
        def obj(v):
            c=view(v)
            return np.r_[((c.project(base)-row)*weights[:,None]).ravel(),(v[2]-1.443)*108.,(v[0]-.065)*13.,
                        (v[3]-p0[3])*159.,(v[4]-p0[4])*38.]
        v=ls(obj,p0 if not result else result[-1],loss='soft_l1',f_scale=1.18,xtol=3e-7).x
        result.append(v);e.extend(np.linalg.norm(view(v).project(base)-row,axis=1)[weights>.793])
    result=gf(np.array(result),2.781,axis=0)
    print('Camera',result[[0,32,60,84,100,119]].round(5))
    print('fit mean, median, p95, max',np.mean(e),np.percentile(e,[50,95,100]))
    return result


def fit():
    tr,b,sky=measure()
    camera=camera_track(tr)
    # Manually disambiguate the beginning of a gust and occasional lost track
    # on the cheek. The witness for the iris disappears during the turn.
    turn=np.array([(1,0),(36,.018),(48,.104),(55,.186),(65,.493),(74,.661),(92,.843),(108,.96),(120,1)])
    ph=PC(turn[:,0],turn[:,1])(np.arange(1,121))
    measured=gf(tr,2.173,axis=0)
    shot=[]
    for i,v in enumerate(camera):
        c=view(v)
        u=ph[i]
        center=((b[i,0]+b[i,1])*.5,(b[i,-1]+tr[i,14,1])*.5)
        shot.append([*c.p,*c.at,u,*measured[i,19],*center,*measured[i,0],*measured[i,26]])
    a=np.array(shot)
    a[:,9:11]=gf(a[:,9:11],2.85,axis=0)
    # Gather the optical centre of the high sulphur plume. Keep the bright
    # plume separate from the blue cast of the surrounding afternoon sky.
    prior=np.array([ [0.,251.,267.,281.,247.,213.,187.,183.],
        [31.,251.,265.,276.,237.,192.,181.,181.],
        [60.,258.,260.,246.,202.,185.,171.,168.],
        [88.,251.,237.,207.,186.,172.,182.,205.],
        [115.,212.,205.,191.,176.,183.,196.,199.],
        [146.,199.,191.,194.,191.,206.,206.,201.],
        [178.,201.,198.,203.,205.,209.,200.,199.],
        [219.,206.,207.,206.,205.,201.,198.,196.],
        [270.,206.,205.,203.,201.,201.,200.,199.],
        [307.,205.,205.,203.,201.,201.,200.,199.]])
    observed=gf(sky[:,:,1],2.45,axis=0)
    clean=[]
    for j in range(10):
        p=PC([0,24,43,61,78,99,119],prior[j,1:])(np.arange(120))
        q=p+np.clip(observed[:,j]-p,-12,12)*np.clip(sky[:,j,2]/1270,0,.862)
        clean.append(q)
    plume=gf(np.array(clean).T,1.817,axis=0)
    jput(SOURCE/'pillar.json',dict(fov=camera0.angle,keys=a.round(7).tolist(),smoke=plume.round(3).tolist(),
                levels=(prior[:,0]+5).tolist(),cast=measured[:,10:27].round(4).tolist()))
    print('actors',a[[0,44,78,119],6:].round(1))
if __name__=='__main__':fit()
